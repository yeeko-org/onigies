from django.contrib.contenttypes.fields import GenericRelation
from django.db import models

from indicator.models import Observable, Sector
from question.models import (
    QuestionType, ReachQuestion, AQuestion, AOption, PlanQuestion,
    BQuestion, SpecialQuestion)
from survey.models import Survey
from flow.registry import FlowParticipant

INIT_YES = 'yes'
INIT_PARTIAL = 'partial'
INIT_NO = 'no'
INIT_ANSWER_CHOICES = [
    (INIT_YES, 'Sí'),
    (INIT_PARTIAL, 'Parcialmente'),
    (INIT_NO, 'No'),
]


class ObservableResponse(FlowParticipant, models.Model):
    flow_parent = 'axis_value'

    survey = models.ForeignKey(
        Survey, on_delete=models.CASCADE, related_name='observable_responses')
    observable = models.ForeignKey(
        Observable, on_delete=models.PROTECT, related_name='responses')
    axis_value = models.ForeignKey(
        'survey.AxisValue', on_delete=models.CASCADE,
        related_name='observable_responses')
    status = models.ForeignKey(
        'flow.Status', on_delete=models.PROTECT, blank=True,
        related_name='+')
    init_answer = models.CharField(
        max_length=10, choices=INIT_ANSWER_CHOICES, blank=True, null=True,
        verbose_name='Respuesta a pregunta inicial')
    flow_events = GenericRelation('flow.FlowEvent')
    flow_attachments = GenericRelation('flow.Attachment')

    @property
    def has_measure(self) -> bool | None:
        """Lectura booleana de la pregunta inicial: «Parcialmente» sigue
        la rama del «Sí» (adr-0033); nulo = sin responder."""
        if self.init_answer is None:
            return None
        return self.init_answer != INIT_NO

    def validate_flow_transition(self, user, target) -> list[str]:
        """Gancho del motor: sin la pregunta inicial respondida el
        observable no se da por completado, y con la compuerta cerrada la
        IES no lo transiciona."""
        from survey.cp_gate import capture_lock_errors

        errors = capture_lock_errors(user, self.survey)
        if target.commits_content and self.init_answer is None:
            errors.append(
                'Falta responder la pregunta inicial del observable.')
        return errors

    def __str__(self):
        return f"Response to '{self.observable}' ({self.survey})"

    class Meta:
        verbose_name = 'Respuesta observable'
        verbose_name_plural = 'Respuestas observables'
        constraints = [
            models.UniqueConstraint(
                fields=['survey', 'observable'],
                name='unique_observable_response_per_survey'),
        ]


class GroupResponse(FlowParticipant, models.Model):
    flow_parent = 'observable_response'

    observable_response = models.ForeignKey(
        ObservableResponse, on_delete=models.CASCADE,
        related_name='statuses')
    question_type = models.ForeignKey(
        QuestionType, on_delete=models.PROTECT,
        related_name='group_responses')
    status = models.ForeignKey(
        'flow.Status', on_delete=models.PROTECT, blank=True,
        related_name='+')
    value = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True)
    flow_events = GenericRelation('flow.FlowEvent')
    flow_attachments = GenericRelation('flow.Attachment')

    def save(self, *args, **kwargs) -> None:
        """Un grupo aprobado no conserva dictámenes (adr-0031): «Aprobar»
        acepta lo declarado tal cual, llegue desde la dictaminación final,
        desde un reajuste o por la válvula de admin. El catálogo lo marca
        (`Status.clears_rulings`). El motor guarda cada cambio de status
        con un `save()` completo, así que esta es la única puerta por la
        que pasa toda llegada a un status así."""
        super().save(*args, **kwargs)
        if self.status.clears_rulings:
            from answer.rulings import clear_group_rulings
            clear_group_rulings(self)

    def validate_flow_transition(self, user, target) -> list[str]:
        """Gancho del motor: un grupo incompleto o con topes rebasados
        no se da por completado ni se aprueba, por el menú o por la válvula
        de administración (`answer.group_validation`), y con la compuerta
        cerrada la IES no lo transiciona. Un grupo sin captura nace
        aprobado y ahí se queda: `cp_approved` tiene rol ies y ofrecería
        un reajuste de algo que nadie capturó."""
        from answer.group_validation import completion_errors
        from survey.cp_gate import capture_lock_errors

        if (self.status_id == CP_WITHOUT_CAPTURE_STATUS
                and self.question_type.model_response is None):
            return [WITHOUT_CAPTURE_MESSAGE]
        observable_response = self.observable_response
        errors = capture_lock_errors(user, observable_response.survey)
        return errors + completion_errors(self, target)

    def __str__(self):
        return (f"{self.question_type_id} de "
                f"{self.observable_response_id}")

    class Meta:
        verbose_name = 'Grupo de Respuestas (por tipo)'
        verbose_name_plural = 'Grupos de Respuestas (por tipo)'
        constraints = [
            models.UniqueConstraint(
                fields=['observable_response', 'question_type'],
                name='unique_group_response_per_type'),
        ]


CP_INITIAL_STATUS = 'cp_pre_start'
CP_APPROVED_STATUS = 'cp_approved'
# Los grupos cuyo tipo no tiene modelo de respuesta (hoy `population`, cuyo
# dato vive en información base) no tienen nada que capturar ni revisar:
# nacen aprobados.
CP_WITHOUT_CAPTURE_STATUS = CP_APPROVED_STATUS
WITHOUT_CAPTURE_MESSAGE = (
    'Este bloque no lleva captura ni revisión: su dato se registra en la '
    'información base.')


def provision_cp_responses(survey, axis_value) -> None:
    """Crea, si faltan, el ObservableResponse de cada observable del eje
    y el GroupResponse de cada tipo que le aplica (fila puente
    `ObservableQuestionType`). Idempotente y en pocas consultas: lo
    llama `Institution.save` en cada guardado y el comando
    `provision_cp_responses` como backfill.

    `bulk_create` no dispara `post_save`, así que el status inicial se
    fija aquí y no por la señal de `flow`: `cp_pre_start`, salvo los
    grupos sin captura, que nacen en `cp_approved`.
    """
    from question.models import ObservableQuestionType

    observable_ids = list(Observable.objects.filter(
        component__axis_id=axis_value.axis_id).values_list('id', flat=True))
    existing = set(ObservableResponse.objects.filter(
        survey=survey, observable_id__in=observable_ids,
    ).values_list('observable_id', flat=True))
    ObservableResponse.objects.bulk_create([
        ObservableResponse(
            survey=survey, observable_id=observable_id,
            axis_value=axis_value, status_id=CP_INITIAL_STATUS)
        for observable_id in observable_ids
        if observable_id not in existing
    ])

    responses = dict(ObservableResponse.objects.filter(
        survey=survey, observable_id__in=observable_ids,
    ).values_list('observable_id', 'id'))
    bridge = ObservableQuestionType.objects.filter(
        observable_id__in=observable_ids,
    ).values_list('observable_id', 'question_type_id')
    existing_groups = set(GroupResponse.objects.filter(
        observable_response_id__in=responses.values(),
    ).values_list('observable_response_id', 'question_type_id'))
    without_capture = set(QuestionType.objects.filter(
        model_response__isnull=True).values_list('name', flat=True))
    GroupResponse.objects.bulk_create([
        GroupResponse(
            observable_response_id=responses[observable_id],
            question_type_id=type_name,
            status_id=(CP_WITHOUT_CAPTURE_STATUS
                       if type_name in without_capture
                       else CP_INITIAL_STATUS))
        for observable_id, type_name in bridge
        if (responses[observable_id], type_name) not in existing_groups
    ])


def approve_groups_without_capture(groups) -> int:
    """Backfill: lleva a `cp_approved` los grupos sin captura que siguen
    en reposo (`cp_pre_start`) o que un «Sí» anterior a esta regla dejó
    en `cp_filling`, como si hubieran nacido así. No toca los que un «No»
    dejó en `cp_not_present`: volverán a `cp_approved` cuando la IES
    salga del «No». Sin FlowEvent, igual que el aprovisionamiento.
    Devuelve cuántos movió."""
    return groups.filter(
        status_id__in=[CP_INITIAL_STATUS, 'cp_filling'],
        question_type__model_response__isnull=True,
    ).update(status_id=CP_WITHOUT_CAPTURE_STATUS)




# ---------------------------------------------------------------------------
# Respuestas tipadas: lo declarado por la IES y, en la misma fila, el
# dictamen de la revisora (adr-0034). Dictamen vacío = se acepta lo
# declarado; las reglas viven en `answer.rulings`.
# ---------------------------------------------------------------------------

def _count(verbose_name: str) -> models.PositiveSmallIntegerField:
    return models.PositiveSmallIntegerField(
        blank=True, null=True, verbose_name=verbose_name)


class TypedResponse(models.Model):
    """Base de las cinco respuestas tipadas: una fila por (grupo,
    pregunta), clave natural del upsert de la captura."""
    # {campo declarado: campo de dictamen}; ver `answer.rulings`.
    RULINGS: dict[str, str] = {}

    def __str__(self):
        return f"Respuesta a '{self.question.text}'"

    class Meta:
        abstract = True


class AResponse(TypedResponse):
    RULINGS = {'selected_option': 'final_option'}

    group_response = models.ForeignKey(
        GroupResponse, on_delete=models.CASCADE,
        related_name='a_responses')
    question = models.ForeignKey(
        AQuestion, on_delete=models.PROTECT, related_name='responses')
    # Anulable: la revisora puede dictaminar una pregunta que la IES no
    # respondió, y la fila nace con su dictamen.
    selected_option = models.ForeignKey(
        AOption, on_delete=models.PROTECT, blank=True, null=True,
        related_name='a_responses', verbose_name='Respuesta')
    final_option = models.ForeignKey(
        AOption, on_delete=models.PROTECT, blank=True, null=True,
        related_name='ruled_a_responses', verbose_name='Dictamen')

    class Meta:
        verbose_name = 'Respuesta de armonización e institucionalización'
        verbose_name_plural = (
            'Respuestas de armonización e institucionalización')
        constraints = [
            models.UniqueConstraint(
                fields=['group_response', 'question'],
                name='unique_a_response_per_question'),
        ]


class ReachResponse(TypedResponse):
    RULINGS = {'not_focalized': 'final_not_focalized',
               'sectors': 'final_sectors'}

    group_response = models.ForeignKey(
        GroupResponse, on_delete=models.CASCADE,
        related_name='reach_responses')
    question = models.ForeignKey(
        ReachQuestion, on_delete=models.PROTECT, related_name='responses')
    not_focalized = models.BooleanField(
        verbose_name='Cubierto por la planeación general', default=False)
    sectors = models.ManyToManyField(
        Sector, related_name='reach_responses', blank=True,
        verbose_name='Sectores')
    final_not_focalized = models.BooleanField(
        blank=True, null=True,
        verbose_name='Dictamen: cubierto por la planeación general')
    # Un M2M no puede ser nulo: la bandera separa «se acepta lo
    # declarado» (falso) de «dictaminado», que admite quedar sin sectores.
    final_sectors_ruled = models.BooleanField(
        default=False, verbose_name='Sectores dictaminados')
    final_sectors = models.ManyToManyField(
        Sector, related_name='ruled_reach_responses', blank=True,
        verbose_name='Dictamen: sectores')

    class Meta:
        verbose_name = 'Respuesta de transversalidad sectorial'
        verbose_name_plural = 'Respuestas de transversalidad sectorial'
        constraints = [
            models.UniqueConstraint(
                fields=['group_response', 'question'],
                name='unique_reach_response_per_question'),
        ]


class PlanResponse(TypedResponse):
    RULINGS = {
        'media_plans': 'final_media_plans',
        'technical_plans': 'final_technical_plans',
        'superior_plans': 'final_superior_plans',
        'postgraduate_plans': 'final_postgraduate_plans',
    }

    group_response = models.ForeignKey(
        GroupResponse, on_delete=models.CASCADE,
        related_name='plan_responses')
    question = models.ForeignKey(PlanQuestion, on_delete=models.PROTECT)
    media_plans = _count('Planes de nivel medio superior')
    technical_plans = _count('Planes de nivel técnico superior')
    superior_plans = _count('Planes de nivel superior')
    postgraduate_plans = _count('Planes de posgrado')
    final_media_plans = _count('Dictamen: planes de nivel medio superior')
    final_technical_plans = _count(
        'Dictamen: planes de nivel técnico superior')
    final_superior_plans = _count('Dictamen: planes de nivel superior')
    final_postgraduate_plans = _count('Dictamen: planes de posgrado')

    class Meta:
        verbose_name = 'Respuesta de planes de estudio'
        verbose_name_plural = 'Respuestas de planes de estudio'
        constraints = [
            models.UniqueConstraint(
                fields=['group_response', 'question'],
                name='unique_plan_response_per_question'),
        ]


class BResponse(TypedResponse):
    RULINGS = {
        'academic_instances_complying': 'final_academic_instances_complying',
        'admin_instances_complying': 'final_admin_instances_complying',
    }

    group_response = models.ForeignKey(
        GroupResponse, on_delete=models.CASCADE,
        related_name='b_responses')
    question = models.ForeignKey(
        BQuestion, on_delete=models.PROTECT, related_name='responses')
    academic_instances_complying = _count(
        'Instancias académicas que cumplen')
    admin_instances_complying = _count(
        'Instancias administrativas que cumplen')
    final_academic_instances_complying = _count(
        'Dictamen: instancias académicas que cumplen')
    final_admin_instances_complying = _count(
        'Dictamen: instancias administrativas que cumplen')

    class Meta:
        verbose_name = 'Respuesta de transversalidad orgánica'
        verbose_name_plural = 'Respuestas de transversalidad orgánica'
        constraints = [
            models.UniqueConstraint(
                fields=['group_response', 'question'],
                name='unique_b_response_per_question'),
        ]


class SpecialResponse(TypedResponse):
    RULINGS = {'total': 'final_total', 'complying': 'final_complying'}

    group_response = models.ForeignKey(
        GroupResponse, on_delete=models.CASCADE,
        related_name='special_responses')
    question = models.ForeignKey(
        SpecialQuestion, on_delete=models.PROTECT,
        related_name='responses')
    total = _count('Total')
    complying = _count('Cumplen')
    final_total = _count('Dictamen: total')
    final_complying = _count('Dictamen: cumplen')

    class Meta:
        verbose_name = 'Respuesta a pregunta especial'
        verbose_name_plural = 'Respuestas a preguntas especiales'
        constraints = [
            models.UniqueConstraint(
                fields=['group_response', 'question'],
                name='unique_special_response_per_question'),
        ]


# Modelo de respuesta tipada por tipo de pregunta (`QuestionType.name`).
TYPED_RESPONSE_MODELS = {
    'a_questions': ('a_responses', AResponse),
    'b_questions': ('b_responses', BResponse),
    'reach': ('reach_responses', ReachResponse),
    'plans': ('plan_responses', PlanResponse),
    'special': ('special_responses', SpecialResponse),
}
