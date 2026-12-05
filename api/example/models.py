from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from indicator.models import Axis, Component
from ies.models import User
from survey.models import Survey
from flow.registry import FlowParticipant


class Feature(models.Model):
    name = models.CharField(max_length=255)
    complement = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    reason_text = models.TextField(
        blank=True, null=True,
        verbose_name="Texto para justificar la calificación")
    order = models.IntegerField(default=0)
    is_other = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Criterio a calificar"
        verbose_name_plural = "Criterios a calificar"
        ordering = ['order']


class FeatureOption(models.Model):
    feature = models.ForeignKey(
        Feature, on_delete=models.CASCADE, related_name='options')
    name = models.CharField(max_length=255)
    value = models.IntegerField()

    def __str__(self):
        return f"{self.feature.name} - {self.name}"

    class Meta:
        ordering = ['feature__order', 'value']
        verbose_name = "Opción de criterio"
        verbose_name_plural = "Opciones de criterios"


PACKAGE_NOT_SENT_MESSAGE = (
    'Las buenas prácticas aún no se han enviado a revisión; la revisión '
    'podrá actuar sobre esta práctica cuando la institución las envíe.')
PACKAGE_RETURNED_MESSAGE = (
    'Las buenas prácticas están en ajustes de la institución; la revisión '
    'podrá actuar sobre esta práctica cuando la institución las reenvíe.')
PACKAGE_DISCARDED_MESSAGE = (
    'La institución descartó su participación en buenas prácticas; la '
    'revisión vuelve a actuar sobre esta práctica solo si la institución '
    'la reabre y envía el paquete.')


class GoodPracticePackage(FlowParticipant, models.Model):
    @property
    def root_not_sent_message(self) -> str:
        """Por qué la revisión espera con el paquete del lado de la IES:
        descartado, devuelto con ajustes o aún sin enviar (banderas del
        catálogo). Motivo de `flow.permissions.root_turn_errors` para sus
        prácticas."""
        if not self.status.content_editable:
            return PACKAGE_DISCARDED_MESSAGE
        if self.status.review_started:
            return PACKAGE_RETURNED_MESSAGE
        return PACKAGE_NOT_SENT_MESSAGE

    root_in_review_message = (
        'Las buenas prácticas están en turno de la revisión; podrás actuar '
        'sobre esta práctica cuando la revisión te las devuelva.')

    # institution = models.ForeignKey(
    #     Institution, on_delete=models.CASCADE, related_name='packages')
    # period = models.ForeignKey(
    #     Period, on_delete=models.CASCADE, related_name='packages')
    survey = models.ForeignKey(
        Survey, on_delete=models.CASCADE, blank=True, null=True,
        related_name='packages')
    has_good_practices = models.BooleanField(
        blank=True, null=True, verbose_name="Tiene buenas prácticas")
    status = models.ForeignKey(
        'flow.Status', on_delete=models.PROTECT, blank=True,
        related_name='+')
    sent_at = models.DateTimeField(blank=True, null=True)
    flow_events = GenericRelation('flow.FlowEvent')
    flow_attachments = GenericRelation('flow.Attachment')

    def save(self, *args, **kwargs):
        # Registra la fecha de envío la primera vez que el motor
        # transiciona a bp_sent o bp_resent (sent_at no se borra al resend).
        if (self.sent_at is None
                and self.status_id in ('bp_sent', 'bp_resent')):
            from django.utils import timezone
            self.sent_at = timezone.now()
        super().save(*args, **kwargs)

    def validate_flow_transition(self, user, target) -> list[str]:
        """Gancho del motor (flow.services.validate_transition): con el
        periodo cerrado la IES no puede transicionar el envío. La
        revisora sí sigue dictaminando después del cierre, y una
        institución de prueba nunca queda atrapada por el cierre."""
        if not self.survey.period.is_bp_submission_closed:
            return []
        if user.is_reviewer or self.survey.is_test:
            return []
        return ['El periodo de envío ya cerró; '
                'no puedes enviar a revisión.']

    def __str__(self):
        return (f"Envío de Buenas Prácticas - "
                f"{self.survey.institution.acronym} - {self.survey.period.year}")

    class Meta:
        ordering = ['-survey__period__year', 'survey__institution__acronym']
        verbose_name = "Envío de Buenas Prácticas"
        verbose_name_plural = "Envío de Buenas Prácticas"


class GoodPractice(FlowParticipant, models.Model):
    flow_parent = 'package'

    package = models.ForeignKey(
        GoodPracticePackage, on_delete=models.CASCADE,
        related_name='good_practices')
    axis = models.ForeignKey(
        Axis, blank=True, null=True,
        on_delete=models.CASCADE, related_name='good_practices')
    component = models.ForeignKey(
        Component, blank=True, null=True,
        on_delete=models.CASCADE, related_name='good_practices')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    results = models.TextField(blank=True, null=True)
    start_year = models.IntegerField(blank=True, null=True)
    end_year = models.IntegerField(blank=True, null=True)
    final_value = models.IntegerField(blank=True, null=True)
    status = models.ForeignKey(
        'flow.Status', on_delete=models.PROTECT, blank=True,
        related_name='+')
    flow_events = GenericRelation('flow.FlowEvent')
    flow_attachments = GenericRelation('flow.Attachment')

    def save(self, *args, **kwargs):
        is_create = self._state.adding
        super().save(*args, **kwargs)
        if is_create:
            all_features = Feature.objects.all()
            for feature in all_features:
                FeatureGoodPractice.objects.create(
                    good_practice=self,
                    feature=feature,
                )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Buena Práctica"
        verbose_name_plural = "Buenas Prácticas"
        ordering = ['pk']


class FeatureGoodPractice(models.Model):
    # No participa del flujo (no tiene status propio), pero sí admite
    # adjuntos: sus permisos son los de la práctica de la que cuelga.
    flow_delegate = 'good_practice'

    good_practice = models.ForeignKey(
        GoodPractice, on_delete=models.CASCADE, related_name='feature_values')
    feature = models.ForeignKey(
        Feature, on_delete=models.CASCADE, related_name='good_practice_values')
    has_attribute = models.BooleanField(default=False)
    final_option = models.ForeignKey(
        FeatureOption, on_delete=models.CASCADE, blank=True, null=True)
    justification = models.TextField(blank=True, null=True)
    comments = models.TextField(blank=True, null=True)
    reviewers = models.ManyToManyField(User, blank=True)
    flow_attachments = GenericRelation('flow.Attachment')

    def __str__(self):
        return f"{self.good_practice.name} - {self.feature.name}"

    class Meta:
        verbose_name = "Valor de criterio de Buena Práctica"
        verbose_name_plural = "Valores de criterios de Buenas Prácticas"
