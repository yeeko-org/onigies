"""
Serializers de la captura del cuestionario principal (flujo `cp`).

Lectura: el eje (`AxisValue`) trae sus observables en orden, cada uno
con su `ObservableResponse` (respuesta inicial + status), sus
`GroupResponse` por tipo con las respuestas tipadas ya guardadas, y el
instrumento (preguntas A/B/Reach/Plan/Special del observable) para que
el frontend no cruce catálogos. Las preguntas viajan con serializers de
solo lectura propios: los del catálogo (`api/views/question`) son
escritores bajo la compuerta del cuestionario y consultan el interruptor
en cada instanciación, un costo inútil en 41 observables.

Escritura: `ObservableResponse.init_answer` (dominio en
`answer.services`) y las respuestas tipadas de un `GroupResponse`, por
upsert sobre `(group_response, question)`: lo declarado por la IES y,
durante la dictaminación final, el dictamen de la revisora.
"""
from django.db import transaction
from rest_framework import serializers

from answer.final_ruling import PHASE, revert_rule_errors
from answer.group_validation import gen_values, group_completion
from answer.models import (
    INIT_NO, INIT_YES, AResponse, BResponse, GroupResponse,
    ObservableResponse, PlanResponse, ReachResponse, SpecialResponse)
from answer.rulings import (
    M2M_RULINGS, group_has_ruling, normalize_rulings, ruling_errors,
    ruling_field_names, ruling_in_force, rulings_visible)
from api.views.keyed_upsert import (
    KeyedUpsertChildMixin, KeyedUpsertListSerializer)
from flow.serializers import AttachmentSerializer, FlowEventSerializer
from indicator.models import Axis, Observable, Sector
from question.models import (
    AOption, AQuestion, BQuestion, PlanQuestion, ReachQuestion,
    SpecialQuestion)
from survey.models import AxisValue


# ---------------------------------------------------------------------------
# Instrumento (solo lectura)
# ---------------------------------------------------------------------------

class AOptionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = AOption
        fields = ['id', 'text', 'value']


class SectorReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sector
        fields = ['id', 'name', 'description', 'needs_name', 'order']


class AQuestionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = AQuestion
        fields = ['id', 'text', 'order']


class BQuestionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = BQuestion
        fields = ['id', 'text', 'order', 'includes_academic',
                  'includes_admin']


class ReachQuestionReadSerializer(serializers.ModelSerializer):
    """`sectors` es la lista efectiva de poblaciones a marcar: las
    principales (si `has_main_sectors`) más las propias, en su orden,
    sin las que la IES declaró ausentes en generales."""
    sectors = serializers.SerializerMethodField()

    class Meta:
        model = ReachQuestion
        fields = ['id', 'text', 'has_main_sectors', 'has_general_planning',
                  'sectors']

    def get_sectors(self, obj: ReachQuestion) -> list:
        rows = list(obj.others_sectors.all())
        if obj.has_main_sectors:
            rows = list(self.context['main_sectors']) + rows
        # La IES ya dijo que no tiene esa población o marcó «No aplica»
        # (autoridades); nulo no se oculta.
        absent = self.context.get('absent_sector_ids', set())
        rows = [s for s in rows if s.id not in absent]
        rows.sort(key=lambda s: (s.order, s.id))
        return SectorReadSerializer(rows, many=True).data


class PlanQuestionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanQuestion
        fields = ['id', 'text', 'order']


class SpecialQuestionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecialQuestion
        fields = ['id', 'text']


class ObservableReadSerializer(serializers.ModelSerializer):
    component_name = serializers.CharField(
        source='component.name', read_only=True)
    a_questions = AQuestionReadSerializer(
        many=True, read_only=True, source='aquestion_set')
    b_questions = BQuestionReadSerializer(
        many=True, read_only=True, source='bquestion_set')
    reach_questions = ReachQuestionReadSerializer(
        many=True, read_only=True, source='reachquestion_set')
    plan_questions = PlanQuestionReadSerializer(
        many=True, read_only=True, source='planquestion_set')
    special_questions = SpecialQuestionReadSerializer(
        many=True, read_only=True, source='specialquestion_set')

    class Meta:
        model = Observable
        fields = ['id', 'number', 'order', 'name', 'description',
                  'init_question', 'a_main_question', 'a_main_subtitle',
                  'note', 'component', 'component_name', 'a_questions',
                  'b_questions', 'reach_questions', 'plan_questions',
                  'special_questions']


# ---------------------------------------------------------------------------
# Respuestas tipadas (lectura y escritura anidada)
# ---------------------------------------------------------------------------

def _request_user(serializer):
    request = serializer.context.get('request')
    return getattr(request, 'user', None)


class TypedResponseSerializer(KeyedUpsertChildMixin,
                              serializers.ModelSerializer):
    """Base de las cinco respuestas tipadas: todos los campos de la fila
    salvo el grupo, que fija el padre. Lo declarado lo escribe la IES; el
    dictamen (`final_*`, adr-0034), la revisora durante la dictaminación
    final. Cada lado ve descartados en silencio los campos del otro, como
    en bp: así un formulario que reenvía la fila completa no choca.

    Guardado por upsert sobre `(group_response, question)`. Nada que
    guarde la IES borra un dictamen, aunque cambie lo declarado; un
    dictamen igual a lo declarado se normaliza a vacío solo cuando
    escribe la revisión (`answer.rulings`).
    """
    upsert_key = 'question'
    duplicate_message = 'Hay preguntas repetidas en la lista.'

    class Meta:
        exclude = ('group_response',)
        list_serializer_class = KeyedUpsertListSerializer

    def validate(self, attrs: dict) -> dict:
        model = self.Meta.model
        user = _request_user(self)
        if user is not None and user.is_reviewer:
            dropped = set(model.RULINGS)
        else:
            dropped = ruling_field_names(model)
        for name in dropped:
            attrs.pop(name, None)
        return attrs

    def upsert_row(self, obj, data: dict, m2m: dict, created: bool) -> None:
        for name, value in data.items():
            setattr(obj, name, value)
        for declared, (final, flag) in M2M_RULINGS.items():
            # Mandar la lista del dictamen es dictaminar; la bandera en
            # falso es volver a «se acepta».
            if final in m2m and data.get(flag) is not False:
                setattr(obj, flag, True)
        obj.save()
        for name, value in m2m.items():
            getattr(obj, name).set(value)
        for declared, (final, flag) in M2M_RULINGS.items():
            if declared in obj.RULINGS and not getattr(obj, flag):
                getattr(obj, final).clear()
        # La normalización también vaciaría un dictamen: con lo declarado
        # por la IES nunca corre, aunque llegue a coincidir con él.
        user = _request_user(self)
        if user is not None and user.is_reviewer:
            normalize_rulings(obj)


class AResponseSerializer(TypedResponseSerializer):
    class Meta(TypedResponseSerializer.Meta):
        model = AResponse


class BResponseSerializer(TypedResponseSerializer):
    class Meta(TypedResponseSerializer.Meta):
        model = BResponse


class ReachResponseSerializer(TypedResponseSerializer):
    class Meta(TypedResponseSerializer.Meta):
        model = ReachResponse

    def validate(self, attrs: dict) -> dict:
        attrs = super().validate(attrs)
        question = attrs.get('question')
        if question is None or question.has_general_planning:
            return attrs
        for name in ('not_focalized', 'final_not_focalized'):
            if attrs.get(name):
                raise serializers.ValidationError({
                    name: 'Esta pregunta no ofrece la opción de '
                          'planeación general.'})
        return attrs


class PlanResponseSerializer(TypedResponseSerializer):
    class Meta(TypedResponseSerializer.Meta):
        model = PlanResponse


class SpecialResponseSerializer(TypedResponseSerializer):
    class Meta(TypedResponseSerializer.Meta):
        model = SpecialResponse


# (clave del payload, serializer, tipo de pregunta al que pertenece)
TYPED_RESPONSES = (
    ('a_responses', AResponseSerializer, 'a_questions'),
    ('b_responses', BResponseSerializer, 'b_questions'),
    ('reach_responses', ReachResponseSerializer, 'reach'),
    ('plan_responses', PlanResponseSerializer, 'plans'),
    ('special_responses', SpecialResponseSerializer, 'special'),
)


class GroupResponseSerializer(serializers.ModelSerializer):
    """Grupo por tipo con sus respuestas tipadas. Las cinco listas
    viajan siempre (vacías en los tipos que no aplican) para que el
    payload sea uniforme.

    En escritura solo se acepta la lista del tipo del grupo, y cada
    pregunta debe pertenecer al observable del grupo: así una fila no
    puede colgarse del grupo equivocado. La IES no recibe los campos de
    dictamen hasta que su grupo se resuelve (`rulings_visible`).
    """
    a_responses = AResponseSerializer(many=True, required=False)
    b_responses = BResponseSerializer(many=True, required=False)
    reach_responses = ReachResponseSerializer(many=True, required=False)
    plan_responses = PlanResponseSerializer(many=True, required=False)
    special_responses = SpecialResponseSerializer(many=True, required=False)

    class Meta:
        model = GroupResponse
        fields = ['id', 'observable_response', 'question_type', 'status',
                  'a_responses', 'b_responses', 'reach_responses',
                  'plan_responses', 'special_responses']
        read_only_fields = ['observable_response', 'question_type',
                            'status']

    def validate(self, attrs: dict) -> dict:
        group: GroupResponse = self.instance
        observable_id = group.observable_response.observable_id
        for key, _, type_name in TYPED_RESPONSES:
            rows = attrs.get(key)
            if rows is None:
                continue
            if type_name != group.question_type_id:
                raise serializers.ValidationError({
                    key: f'Este grupo es de tipo «{group.question_type_id}»; '
                         f'no admite {key}.'})
            foreign = [row['question'] for row in rows
                       if row['question'].observable_id != observable_id]
            if foreign:
                raise serializers.ValidationError({
                    key: 'Una de las preguntas no pertenece a este '
                         'observable.'})
        return attrs

    @transaction.atomic
    def update(self, instance: GroupResponse, validated_data: dict):
        for key, _, _ in TYPED_RESPONSES:
            rows = validated_data.pop(key, None)
            if rows is not None:
                self.fields[key].upsert({'group_response': instance}, rows)
        return instance

    def to_representation(self, instance: GroupResponse) -> dict:
        data = super().to_representation(instance)
        if rulings_visible(_request_user(self), instance):
            return data
        for key, serializer_class, _ in TYPED_RESPONSES:
            hidden = ruling_field_names(serializer_class.Meta.model)
            data[key] = [
                {k: v for k, v in row.items() if k not in hidden}
                for row in data[key]]
        return data


class GroupResponseFullSerializer(GroupResponseSerializer):
    """`completion` {errors, warnings}: la compuerta de contenido sobre
    lo declarado, para que el frontend anticipe «Marcar como completado»
    y «Aprobar» (`clears_rulings`) sin otra llamada. `ruling`
    {has_rulings, in_force, errors}: si el grupo tiene algún dictamen
    distinto a lo declarado (la advertencia de «Aprobar» y la primera
    condición de «Dictaminar»), si es un dictamen vigente (lo que impide
    devolver el eje a la IES, `nothing_ruled_in_axis`) y qué falta o
    rebasa en sus valores otorgados (lo demás que frena «Dictaminar»);
    nulo para la IES mientras no vea el dictamen. Con
    `context['gen_values']` (lectura del eje) no consulta las generales
    por grupo."""
    flow_events = FlowEventSerializer(many=True, read_only=True)
    flow_attachments = AttachmentSerializer(many=True, read_only=True)
    completion = serializers.SerializerMethodField()
    ruling = serializers.SerializerMethodField()

    class Meta(GroupResponseSerializer.Meta):
        fields = GroupResponseSerializer.Meta.fields + [
            'value', 'flow_events', 'flow_attachments', 'completion',
            'ruling']
        read_only_fields = GroupResponseSerializer.Meta.read_only_fields + [
            'value']

    def get_completion(self, obj: GroupResponse) -> dict:
        completion = group_completion(obj, self.context.get('gen_values'))
        return {'errors': completion.errors,
                'warnings': completion.warnings}

    def get_ruling(self, obj: GroupResponse) -> dict | None:
        if not rulings_visible(_request_user(self), obj):
            return None
        return {'has_rulings': group_has_ruling(obj),
                'in_force': ruling_in_force(obj),
                'errors': ruling_errors(obj, self.context.get('gen_values'))}


class CommentRequestSerializer(serializers.Serializer):
    """Payload de las acciones de dominio del eje: el motivo."""
    comment = serializers.CharField(
        required=False, allow_blank=True, default='')


# Compatibilidad mientras el frontend publicado siga mandando y leyendo el
# booleano `value` (API y Netlify se despliegan por separado, adr-0033).
LEGACY_INIT_VALUES = {True: INIT_YES, False: INIT_NO, None: None}


class ObservableResponseSerializer(serializers.ModelSerializer):
    """Escritura de la pregunta inicial: solo `init_answer` (`yes`,
    `partial`, `no` o nulo) es editable, y su efecto sobre el flujo lo
    aplica la vista vía `answer.services`. Durante la transición acepta
    también `value` booleano y lo devuelve derivado (`partial` → true)."""

    class Meta:
        model = ObservableResponse
        fields = ['id', 'survey', 'observable', 'axis_value', 'status',
                  'init_answer']
        read_only_fields = ['survey', 'observable', 'axis_value', 'status']

    def to_internal_value(self, data) -> dict:
        if 'init_answer' not in data and 'value' in data:
            legacy = data['value']
            if not isinstance(legacy, (bool, type(None))):
                raise serializers.ValidationError(
                    {'value': 'Debe ser verdadero, falso o nulo.'})
            data = {'init_answer': LEGACY_INIT_VALUES[legacy]}
        return super().to_internal_value(data)

    def to_representation(self, instance: ObservableResponse) -> dict:
        data = super().to_representation(instance)
        data['value'] = instance.has_measure
        return data


class ObservableResponseFullSerializer(ObservableResponseSerializer):
    observable_full = ObservableReadSerializer(
        read_only=True, source='observable')
    group_responses = GroupResponseFullSerializer(
        many=True, read_only=True, source='statuses')
    flow_events = FlowEventSerializer(many=True, read_only=True)

    class Meta(ObservableResponseSerializer.Meta):
        fields = ObservableResponseSerializer.Meta.fields + [
            'observable_full', 'group_responses', 'flow_events']


# ---------------------------------------------------------------------------
# Eje
# ---------------------------------------------------------------------------

class AxisReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Axis
        fields = ['id', 'order', 'name', 'short_name', 'slug', 'icon',
                  'color', 'hex_color', 'description']


def count_by_status(rows) -> dict:
    """{status: cuántos} sobre hijos ya prefetcheados."""
    result: dict = {}
    for row in rows:
        result[row.status_id] = result.get(row.status_id, 0) + 1
    return result


class AxisValueSerializer(serializers.ModelSerializer):
    """Lista: eje + institución/periodo resumidos + conteo de observables
    por status (para el encabezado y los íconos)."""
    axis_full = AxisReadSerializer(read_only=True, source='axis')
    institution = serializers.IntegerField(
        source='survey.institution_id', read_only=True)
    institution_acronym = serializers.CharField(
        source='survey.institution.acronym', read_only=True)
    period = serializers.IntegerField(
        source='survey.period_id', read_only=True)
    observables_by_status = serializers.SerializerMethodField()
    # Motivos de `flow.permissions.root_turn_errors` para quien no tiene el
    # turno de la raíz; constantes de clase, sin query.
    not_sent_message = serializers.ReadOnlyField(
        source='root_not_sent_message')
    in_review_message = serializers.ReadOnlyField(
        source='root_in_review_message')

    class Meta:
        model = AxisValue
        fields = ['id', 'survey', 'axis', 'status', 'axis_full',
                  'institution', 'institution_acronym', 'period',
                  'observables_by_status', 'not_sent_message',
                  'in_review_message']

    def get_observables_by_status(self, obj: AxisValue) -> dict:
        return count_by_status(obj.observable_responses.all())


GEN_DENOMINATORS = ('academic_instances', 'admin_instances', 'media_plans',
                    'technical_plans', 'superior_plans', 'postgraduate_plans')


class AxisValueFullSerializer(AxisValueSerializer):
    """Detalle: el cuestionario del eje con respuestas, más lo que la
    captura necesita a mano: las opciones A globales, los denominadores
    declarados en información base y el estado de la compuerta."""
    observable_responses = ObservableResponseFullSerializer(
        many=True, read_only=True)
    flow_events = FlowEventSerializer(many=True, read_only=True)
    a_options = serializers.SerializerMethodField()
    gen_denominators = serializers.SerializerMethodField()
    cp_capture = serializers.SerializerMethodField()
    revert_errors = serializers.SerializerMethodField()

    class Meta(AxisValueSerializer.Meta):
        fields = AxisValueSerializer.Meta.fields + [
            'value', 'observable_responses', 'flow_events', 'a_options',
            'gen_denominators', 'cp_capture', 'revert_errors']

    def to_representation(self, obj: AxisValue) -> dict:
        # Las generales del survey vienen prefetcheadas; se resuelven una
        # vez para el `completion` de todos los grupos del eje.
        self.context['gen_values'] = gen_values(
            obj.survey.question_responses.all())
        return super().to_representation(obj)

    def get_a_options(self, obj) -> list:
        return AOptionReadSerializer(
            AOption.objects.order_by('-value'), many=True).data

    def get_gen_denominators(self, obj: AxisValue) -> dict:
        """{name: {value, no_apply}} de las preguntas generales que
        acotan los conteos de B y de planes; null cuando no hay fila."""
        rows = {
            row.general_question.name: {
                'value': row.value_integer, 'no_apply': row.no_apply}
            for row in obj.survey.question_responses.all()
            if row.general_question.name in GEN_DENOMINATORS
        }
        return {name: rows.get(name) for name in GEN_DENOMINATORS}

    def get_cp_capture(self, obj: AxisValue) -> dict:
        from survey.cp_gate import capture_state
        return capture_state(obj.survey)

    def get_revert_errors(self, obj: AxisValue) -> list[str]:
        """Por qué no se revierte la dictaminación final en curso, para
        que el menú de administración lo muestre antes del POST; vacío
        fuera de la fase, donde la acción no se ofrece."""
        if obj.status_id != PHASE:
            return []
        return revert_rule_errors(obj)
