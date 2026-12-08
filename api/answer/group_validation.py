"""
Compuerta de contenido de un grupo del cuestionario principal (flujo
`cp`), del lado del servidor. Espejo de `survey/general_validation.py`
para los grupos por tipo de pregunta: un grupo vacío no se da por
completado ni por API directa.

Reglas por tipo (skill `cp-questionnaire`):
- A: cada AQuestion del observable con una opción elegida.
- B: los conteos que la pregunta incluye (académico siempre; admin solo
  con `includes_admin`) no nulos y sin rebasar las instancias declaradas
  en información base.
- Reach: al menos un sector, o `not_focalized` donde la pregunta ofrece
  la salida de planeación general (1.4 y 1.9).
- Plans (1.12): un conteo por nivel que la IES declaró en información
  base, sin rebasar los planes declarados.
- Special (1.14): total y cumplen no nulos, cumplen ≤ total.
- population (1.7): su contenido vive y se valida en información base;
  aquí nunca bloquea.

Donde la regla depende de información base y esta no tiene el dato, no
se bloquea: la falta viaja como advertencia (`warnings`), no como error.

La compuerta completa también frena la llegada a un status que publica
lo declarado tal cual (`clears_rulings`: «Aprobar»), venga de donde
venga: desde la dictaminación final, un reajuste o la válvula de
administración, lo declarado puede no haber pasado por «Completado».
«Aprobado» significa completo y dentro de los topes.

Con `granted=True` las mismas reglas leen el valor otorgado (el dictamen
y, si no hay, lo declarado; `answer.rulings.granted_values`): es lo que
exige «Dictaminar», donde la revisión completa lo que falte dictaminando.
En sectorial, un dictamen explícito sin sectores es un valor (la medida
puede quedar sin población alcanzada).
"""

MAX_LISTED_ISSUES = 8

# Pregunta general (por `name`) que fija el denominador de cada conteo.
B_DENOMINATORS = {
    'academic_instances_complying': ('academic_instances', 'académicas'),
    'admin_instances_complying': ('admin_instances', 'administrativas'),
}
PLAN_LEVELS = {
    'media_plans': ('media_plans', 'nivel medio superior'),
    'technical_plans': ('technical_plans', 'nivel técnico superior'),
    'superior_plans': ('superior_plans', 'nivel superior'),
    'postgraduate_plans': ('postgraduate_plans', 'posgrado'),
}


class Completion:
    """Resultado de la compuerta: errores bloquean, advertencias no."""

    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []


def gen_values(rows) -> dict:
    """{name: (valor entero o None, no_apply)} a partir de filas de
    GeneralQuestionResponse; una pregunta sin fila cuenta como sin
    dato. Las filas pueden venir ya prefetcheadas (lectura del eje)."""
    return {
        row.general_question.name: (row.value_integer, row.no_apply)
        for row in rows
    }


def survey_gen_values(survey) -> dict:
    """`gen_values` de todas las respuestas generales del survey."""
    return gen_values(
        survey.question_responses.select_related('general_question'))


def short_text(text: str, limit: int = 80) -> str:
    """El texto en una línea, recortado a `limit` con «…»."""
    text = ' '.join((text or '').split())
    return text if len(text) <= limit else text[:limit - 1] + '…'


def _row_values(row, granted: bool) -> dict:
    """{campo declarado: valor} de una fila tipada: lo declarado o, con
    `granted`, el valor otorgado. Los M2M, como conjunto de ids; sin
    fila, vacío (todo falta)."""
    from answer.rulings import declared_value, granted_values

    if row is None:
        return {}
    if granted:
        return granted_values(row, as_ids=True)
    return {field: declared_value(row, field) for field in row.RULINGS}


def _by_question(rows) -> dict:
    return {row.question_id: row for row in rows}


def _a_issues(group, observable, result: Completion, granted: bool) -> None:
    rows = _by_question(group.a_responses.all())
    for question in observable.aquestion_set.all():
        values = _row_values(rows.get(question.id), granted)
        if values.get('selected_option') is None:
            result.errors.append(
                f'Falta responder: {short_text(question.text)}')


def _count_within(value, name, label, gen: dict, what: str,
                  result: Completion) -> None:
    """Un conteo no puede rebasar su denominador de información base;
    sin denominador solo se advierte."""
    if name not in gen or gen[name][0] is None:
        result.warnings.append(
            f'Información base no declara {what} {label}; el conteo no '
            'se pudo contrastar.')
        return
    if value is not None and value > gen[name][0]:
        result.errors.append(
            f'El conteo de {what} {label} ({value}) rebasa lo declarado '
            f'en información base ({gen[name][0]}).')


def _b_issues(group, observable, gen: dict, result: Completion,
              granted: bool) -> None:
    rows = _by_question(group.b_responses.all())
    for question in observable.bquestion_set.all():
        values = _row_values(rows.get(question.id), granted)
        fields = ['academic_instances_complying']
        if question.includes_admin:
            fields.append('admin_instances_complying')
        for field in fields:
            gen_name, label = B_DENOMINATORS[field]
            value = values.get(field)
            if value is None:
                result.errors.append(
                    f'Falta el número de instancias {label} que cumplen.')
                continue
            _count_within(value, gen_name, label, gen, 'instancias', result)


def _reach_issues(group, observable, result: Completion,
                  granted: bool) -> None:
    rows = _by_question(group.reach_responses.all())
    for question in observable.reachquestion_set.all():
        row = rows.get(question.id)
        values = _row_values(row, granted)
        escape = question.has_general_planning and values.get(
            'not_focalized')
        ruled = granted and row is not None and row.final_sectors_ruled
        if not (escape or values.get('sectors') or ruled):
            result.errors.append(
                'Falta indicar a qué poblaciones alcanza la medida.')


def _plan_issues(group, observable, gen: dict, result: Completion,
                 granted: bool) -> None:
    rows = _by_question(group.plan_responses.all())
    for question in observable.planquestion_set.all():
        values = _row_values(rows.get(question.id), granted)
        for field, (gen_name, label) in PLAN_LEVELS.items():
            declared = gen.get(gen_name)
            if declared is None or declared[0] is None:
                if not (declared and declared[1]):
                    text = short_text(question.text)
                    result.warnings.append(
                        f'Información base no declara planes de {label}; '
                        f'no se exige ese nivel en «{text}».')
                continue
            if declared[1]:
                continue
            value = values.get(field)
            if value is None:
                result.errors.append(
                    f'Falta el conteo de {label} en: '
                    f'{short_text(question.text)}')
            elif value > declared[0]:
                result.errors.append(
                    f'El conteo de {label} ({value}) rebasa los planes '
                    f'declarados en información base ({declared[0]}) en: '
                    f'{short_text(question.text)}')


def _special_issues(group, observable, result: Completion,
                    granted: bool) -> None:
    rows = _by_question(group.special_responses.all())
    for question in observable.specialquestion_set.all():
        values = _row_values(rows.get(question.id), granted)
        total, complying = values.get('total'), values.get('complying')
        if total is None:
            result.errors.append(
                f'Falta el total en: {short_text(question.text)}')
        if complying is None:
            result.errors.append(
                f'Falta cuántos cumplen en: {short_text(question.text)}')
        if (total is not None and complying is not None
                and complying > total):
            result.errors.append(
                f'Los que cumplen ({complying}) rebasan el total ({total}) '
                f'en: {short_text(question.text)}')


def group_completion(group_response, gen: dict | None = None,
                     granted: bool = False) -> Completion:
    """Qué le falta al grupo para poder darse por completado; con
    `granted`, sobre el valor otorgado (lo que exige «Dictaminar»).

    `gen` (salida de `gen_values`) se pasa cuando quien llama ya tiene
    las generales del survey a la mano —el eje completo las resuelve
    una vez para sus ~50 grupos—; sin él se consultan aquí.
    """
    result = Completion()
    observable_response = group_response.observable_response
    observable = observable_response.observable
    type_name = group_response.question_type_id

    def gen_or_query() -> dict:
        return gen if gen is not None else survey_gen_values(
            observable_response.survey)

    if type_name == 'a_questions':
        _a_issues(group_response, observable, result, granted)
    elif type_name == 'b_questions':
        _b_issues(group_response, observable, gen_or_query(), result,
                  granted)
    elif type_name == 'reach':
        _reach_issues(group_response, observable, result, granted)
    elif type_name == 'plans':
        _plan_issues(group_response, observable, gen_or_query(), result,
                     granted)
    elif type_name == 'special':
        _special_issues(group_response, observable, result, granted)
    return result


def listed(issues: list[str]) -> list[str]:
    """Los primeros `MAX_LISTED_ISSUES` y un resumen del resto."""
    hidden = len(issues) - MAX_LISTED_ISSUES
    errors = issues[:MAX_LISTED_ISSUES]
    if hidden > 0:
        errors.append(
            f'… y {hidden} pendiente{"" if hidden == 1 else "s"} más.')
    return errors


def completion_errors(group_response, target) -> list[str]:
    """Errores del gancho del motor para la transición pedida: todo lo
    que falta al entrar a los status que comprometen el grupo ante la
    revisión o que publican lo declarado tal cual (`clears_rulings`)."""
    if not (target.commits_content or target.clears_rulings):
        return []
    return listed(group_completion(group_response).errors)
