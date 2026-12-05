"""
Completitud de una buena práctica y calificación de sus criterios.

Gemelo servidor de `nuxt/app/composables/good_practice_validation.js`:
mismas reglas y mismos rótulos, para que la compuerta del navegador y la
del motor no diverjan. Las nombra el catálogo de status por
`entry_rules` (`practice_complete`, `features_rated` y, en el envío,
`has_active_practice`) y las resuelve `flow.entry_rules`.

Una regla que no aplica al modelo del objeto devuelve `[]`, como las de
cp: a mano se puede pedir un status del otro nivel, y el motor sigue
evaluando tras su error de «no aplica».
"""
from django.utils import timezone

YEAR_MIN = 2000


def _has_text(value: str | None) -> bool:
    return bool(value and value.strip())


def _year_in_range(value: int | None) -> bool:
    return value is not None and YEAR_MIN <= value <= timezone.now().year


def _valid_term(practice) -> bool:
    """Vigencia válida: ambos años presentes, en rango e inicio ≤ fin."""
    start, end = practice.start_year, practice.end_year
    if not (_year_in_range(start) and _year_in_range(end)):
        return False
    return start <= end


def _has_feature(practice) -> bool:
    return practice.feature_values.filter(has_attribute=True).exists()


CHECKS = (
    ('Eje y componente', lambda p: p.axis_id is not None),
    ('Descripción', lambda p: _has_text(p.description)),
    ('Resultados obtenidos', lambda p: _has_text(p.results)),
    ('Periodo de vigencia', _valid_term),
    ('Al menos un criterio marcado', _has_feature),
)


def _is_practice(obj) -> bool:
    from example.models import GoodPractice
    return isinstance(obj, GoodPractice)


def _is_package(obj) -> bool:
    from example.models import GoodPracticePackage
    return isinstance(obj, GoodPracticePackage)


def missing_fields(practice) -> list[str]:
    """Regla `practice_complete`: un faltante por campo incompleto."""
    if not _is_practice(practice):
        return []
    return [f'Falta completar: {label}'
            for label, check in CHECKS if not check(practice)]


def unrated_feature_errors(practice) -> list[str]:
    """Regla `features_rated`: cada criterio marcado por la IES lleva la
    calificación de la revisión (`final_option`). La opción abierta
    «Otra» (`is_other`) no tiene escala, así que queda exenta."""
    if not _is_practice(practice):
        return []
    unrated = (practice.feature_values
               .filter(has_attribute=True, final_option__isnull=True,
                       feature__is_other=False)
               .select_related('feature')
               .order_by('feature__order', 'feature__name'))
    return [f'Falta calificar el criterio: {fv.feature.name}'
            for fv in unrated]


DISCARDED = 'bp_discarded'
NO_ACTIVE_PRACTICE = (
    'Para enviar a revisión hace falta al menos una buena práctica sin '
    'descartar. Si no tienes buenas prácticas que reportar, responde '
    '«No / No deseo responder».')


def active_practice_errors(package) -> list[str]:
    """Regla `has_active_practice` del envío: al menos una práctica que
    no esté descartada; quien no tiene ninguna usa el «No» del paquete,
    no un envío vacío."""
    if not _is_package(package):
        return []
    if package.good_practices.exclude(status_id=DISCARDED).exists():
        return []
    return [NO_ACTIVE_PRACTICE]
