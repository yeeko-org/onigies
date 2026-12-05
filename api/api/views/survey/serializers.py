"""
Serializers de Survey — el contenedor donde vive el contenido de las
preguntas generales (grupo de flujo `gen`).

Las respuestas se escriben SIEMPRE contra el Survey, no contra el grupo:
las escalares son filas de `GeneralQuestionResponse` (task-117) y las
poblaciones/autoridades son filas de `PopulationQuantity`, donde también
vive su existencia (`is_present`, adr-0012).
Los `GeneralGroupResponse` solo llevan flujo (ver `general_serializers`).
"""
from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from survey.models import (
    Survey, PopulationQuantity, GeneralQuestionResponse)
from api.views.keyed_upsert import (
    KeyedUpsertChildMixin, KeyedUpsertListSerializer)
from api.views.ies.serializers import (
    AxisValueSerializer, InstitutionSimpleSerializer, PeriodSimpleSerializer)
from api.views.survey.general_serializers import (
    GeneralPackageBriefSerializer, GeneralPackageFullSerializer)


class PopulationQuantitySerializer(KeyedUpsertChildMixin,
                                   serializers.ModelSerializer):
    """Fila de población por sector, anidada en el Survey; upsert por
    `(survey, sector)`.

    `survey` no se declara: lo fija el padre en la sincronización, y
    aceptarlo abriría la puerta a escribir en el survey de otra IES.
    """
    upsert_key = 'sector'
    duplicate_message = 'Hay sectores repetidos en la lista de poblaciones.'

    class Meta:
        model = PopulationQuantity
        fields = [
            'id', 'sector', 'no_apply', 'name', 'is_present',
            'number_women', 'number_men', 'number_non_binary']
        list_serializer_class = KeyedUpsertListSerializer

    def upsert_row(self, obj, data: dict, m2m: dict, created: bool) -> None:
        # Una población ausente o no aplicable no puede quedarse con
        # conteos viejos: se limpian del lado del servidor.
        if data.get('is_present') is False or data.get('no_apply'):
            data.update(
                number_women=None, number_men=None, number_non_binary=None)
        super().upsert_row(obj, data, m2m, created)


class GeneralQuestionResponseSerializer(KeyedUpsertChildMixin,
                                        serializers.ModelSerializer):
    """Respuesta a una pregunta general, anidada en el Survey: el «No
    aplica» y el valor escalar en la columna que dicta su `q_type`.
    Upsert por `(survey, general_question)`.

    `survey` no se declara, por lo mismo que en las poblaciones: lo fija
    el padre en la sincronización.
    """
    VALUE_FIELDS = ('value_integer', 'value_boolean')
    upsert_key = 'general_question'
    duplicate_message = 'Hay preguntas repetidas en la lista de respuestas.'

    class Meta:
        model = GeneralQuestionResponse
        fields = ['id', 'general_question', 'no_apply',
                  'value_integer', 'value_boolean']
        list_serializer_class = KeyedUpsertListSerializer

    def upsert_row(self, obj, data: dict, m2m: dict, created: bool) -> None:
        # El valor y su exención viven en la misma fila: el «No aplica»
        # limpia ahí mismo, no puede quedarse un dato viejo debajo.
        if data.get('no_apply'):
            data.update(value_integer=None, value_boolean=None)
        super().upsert_row(obj, data, m2m, created)

    def to_internal_value(self, data: dict) -> dict:
        """La cadena vacía es un vacío, no un error de tipo: el input
        vaciado del frontend puede llegar como `''` y significa lo mismo
        que el nulo (sin responder)."""
        data = dict(data)
        for field in self.VALUE_FIELDS:
            if data.get(field) == '':
                data[field] = None
        return super().to_internal_value(data)


GEN_GROUP_NOT_WRITABLE = (
    'No puedes modificar este grupo de información base en su estado '
    'actual.')


def gen_turn_errors(user, survey: Survey) -> list[str]:
    """Por qué la IES no escribe hoy la información base: el paquete
    (la raíz del flujo gen) no está en su turno. Lista vacía = puede."""
    from flow.permissions import ROOT_CLOSED_MESSAGE, user_holds_root_turn

    package = survey.general_package
    if user_holds_root_turn(user, package):
        return []
    if package.status.role == 'reviewer':
        return [package.root_in_review_message]
    return [ROOT_CLOSED_MESSAGE]


class SurveySerializer(serializers.ModelSerializer):
    """Escritura y lectura del contenido de las generales.

    `population_quantities` y `question_responses` se sincronizan por
    upsert: las filas que llegan se crean o actualizan y las ausentes se
    quedan como están — una fila contestada sin conteos debe sobrevivir
    (adr-0012).

    La IES escribe solo con el paquete en su turno, y cada grupo cuyo
    contenido cambia debe ser editable para ella
    (`user_can_edit_flow_content`, la misma regla que cp); si no, 403
    `not_editable` y no se guarda nada. La administración y la revisión
    no pasan por aquí (la revisión no es dueña del survey).
    """
    population_quantities = PopulationQuantitySerializer(
        many=True, required=False)
    question_responses = GeneralQuestionResponseSerializer(
        many=True, required=False)
    # Contrato heredado: el frontend lee `sectors` como lista de ids.
    # Ahora es derivado y de solo lectura (adr-0012).
    sectors = serializers.ReadOnlyField()

    class Meta:
        model = Survey
        # `sectors_legacy` no se expone: es la fuente histórica que ya no
        # se escribe (adr-0012) y con `__all__` viajaba como M2M editable,
        # o sea una segunda forma de declarar presencia que contradice a
        # `is_present`.
        exclude = ['sectors_legacy']
        read_only_fields = ('institution', 'period')

    NESTED = ('population_quantities', 'question_responses')

    @transaction.atomic
    def update(self, instance: Survey, validated_data: dict) -> Survey:
        """Guarda la sección y, si guarda la IES, aplica el `on_save` del
        catálogo a cada grupo cuyo contenido cambió: un grupo completado
        que se modifica vuelve a la captura."""
        from survey.general_validation import group_contents

        user = self._request_user()
        tracks = user is not None and not user.is_reviewer
        if tracks:
            errors = gen_turn_errors(user, instance)
            if errors:
                raise PermissionDenied(
                    {'detail': errors[0], 'code': 'not_editable'})
        before = group_contents(instance.pk) if tracks else {}
        nested = {key: validated_data.pop(key, None) for key in self.NESTED}
        survey = super().update(instance, validated_data)
        self._upsert_nested(survey, nested)
        self._clear_non_binary(survey, validated_data)
        if tracks:
            self._content_saved(user, survey, before)
        return survey

    def _request_user(self):
        request = self.context.get('request')
        return getattr(request, 'user', None)

    @staticmethod
    def _content_saved(user, survey: Survey, before: dict) -> None:
        """Por cada grupo cuyo contenido cambió: exige que la IES pueda
        editarlo (un grupo ya aprobado no se toca; la excepción revierte
        el guardado entero) y aplica su `on_save`."""
        from flow.permissions import user_can_edit_flow_content
        from flow.services import assign_auto_status
        from survey.general_validation import group_contents
        from survey.models import GeneralGroupResponse

        after = group_contents(survey.pk)
        changed = [pk for pk, content in after.items()
                   if before.get(pk) != content]
        groups = list(GeneralGroupResponse.objects.filter(
            pk__in=changed).select_related('status'))
        if not all(user_can_edit_flow_content(user, group)
                   for group in groups):
            raise PermissionDenied(
                {'detail': GEN_GROUP_NOT_WRITABLE, 'code': 'not_editable'})
        for group_response in groups:
            assign_auto_status(user, group_response)

    def to_representation(self, instance: Survey) -> dict:
        """Tras un guardado viaja el status de cada grupo de generales
        (`general_group_statuses`): el guardado puede haber devuelto
        alguno a la captura y el PATCH no trae el paquete."""
        data = super().to_representation(instance)
        view = self.context.get('view')
        if getattr(view, 'action', None) in ('update', 'partial_update'):
            data['general_group_statuses'] = dict(
                instance.general_group_responses.values_list(
                    'id', 'status_id'))
        return data

    @transaction.atomic
    def create(self, validated_data: dict) -> Survey:
        nested = {key: validated_data.pop(key, None) for key in self.NESTED}
        survey = super().create(validated_data)
        self._upsert_nested(survey, nested)
        self._clear_non_binary(survey, validated_data)
        return survey

    def _upsert_nested(self, survey: Survey, nested: dict) -> None:
        """Upsert por clave natural; nunca borra por omisión (una fila
        contestada sin conteos debe sobrevivir)."""
        for key, rows in nested.items():
            if rows is not None:
                self.fields[key].upsert({'survey': survey}, rows)

    @staticmethod
    def _clear_non_binary(survey: Survey, validated_data: dict) -> None:
        """Apagar la pregunta previa borra los conteos no binarios ya
        capturados. Solo un `false` explícito limpia (mismo criterio que
        `is_present`): el nulo es «sin contestar», no un «no».
        Corre después del upsert para ganarle a los conteos que hayan
        llegado en el mismo request.
        """
        if validated_data.get('measures_non_binary') is not False:
            return
        survey.population_quantities.update(number_non_binary=None)


class SurveyListSerializer(SurveySerializer):
    """Lista del dashboard: institución, periodo y el paquete de
    generales resumido (status y avance del renglón colapsado)."""
    institution_full = InstitutionSimpleSerializer(
        read_only=True, source='institution')
    period_full = PeriodSimpleSerializer(read_only=True, source='period')
    general_package = GeneralPackageBriefSerializer(read_only=True)


class SurveyFullSerializer(SurveyListSerializer):
    """Detalle: agrega el paquete de generales con sus grupos y flujo, y
    los ejes del cuestionario principal con su avance y compuerta."""
    general_package = GeneralPackageFullSerializer(read_only=True)
    axis_values = AxisValueSerializer(many=True, read_only=True)
    cp_capture = serializers.SerializerMethodField()

    def get_cp_capture(self, obj: Survey) -> dict:
        from survey.cp_gate import capture_state
        return capture_state(obj)
