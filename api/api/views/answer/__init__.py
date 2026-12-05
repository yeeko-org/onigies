"""
ViewSets de la captura del cuestionario principal (flujo `cp`).

- `AxisValueViewSet` (colección `axis_value`): lectura del eje con su
  cuestionario y respuestas; la unidad de envío.
- `ObservableResponseViewSet` (`observable_response`): PATCH de la
  respuesta inicial, con la lógica de dominio de `answer.services`.
- `GroupResponseViewSet` (`group_response`): PATCH de las respuestas
  tipadas de un grupo; promueve a `cp_filling` en el primer guardado de
  la IES. Durante la dictaminación final, la revisora guarda por el
  mismo PATCH su dictamen (campos `final_*`), control por control.
  `GET history/`: el historial de las respuestas del grupo.
- `AxisValueViewSet`: además, las acciones de dominio
  `start-final-ruling/` y `revert-final-ruling/` (`answer.final_ruling`).

Ambos PATCH devuelven, además del objeto, el status de sus ancestros
tras la propagación (`observable_status`, `axis_status`): el cliente
no tiene que releer el observable ni el eje por cada guardado.

Las transiciones, comentarios y adjuntos van por los endpoints
genéricos de `flow` (`/flow/answer/<model>/<pk>/…`). Quién escribe
contenido: la IES dueña, con el status propio editable, la raíz en su
turno y la compuerta de respuesta abierta (`user_can_edit_flow_content`
+ `survey.cp_gate`). La revisión solo lee, salvo el dictamen: lo escribe
con el grupo en un status `ruling_editable` y la raíz en su turno
(`user_can_edit_rulings`).
"""
from django.db.models import Prefetch, Q
from django_filters import CharFilter, FilterSet, NumberFilter
from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from answer.final_ruling import (
    FinalRulingError, revert_final_ruling, start_final_ruling)
from answer.history import group_history
from answer.models import GroupResponse, ObservableResponse
from answer.rulings import rulings_visible
from answer.services import InitValueError, set_init_value
from api.views.answer.serializers import (
    AxisValueFullSerializer, CommentRequestSerializer, AxisValueSerializer,
    GroupResponseFullSerializer, ObservableResponseFullSerializer,
    ObservableResponseSerializer)
from api.views.common_views import BaseGenericViewSet
from flow.permissions import (
    IsFlowInstitutionOwnerOrReviewer, user_can_edit_flow_content,
    user_can_edit_rulings)
from flow.services import assign_auto_status
from indicator.models import Sector
from survey.cp_gate import check_capture_open
from survey.models import AxisValue, PopulationQuantity

FLOW_PREFETCH = ('flow_events__user', 'flow_events__attachments')
TYPED_PREFETCH = (
    'a_responses', 'b_responses', 'reach_responses__sectors',
    'reach_responses__final_sectors', 'plan_responses',
    'special_responses')


def _errors_response(errors: list[str]) -> Response:
    return Response(
        {'detail': errors[0] if len(errors) == 1 else errors},
        status=status.HTTP_400_BAD_REQUEST)


def absent_sector_ids(**survey_lookup) -> set:
    """Sectores que la IES declaró ausentes (`is_present=False`) o que
    marcó «No aplica» (`no_apply`, el escape de las autoridades) en
    generales; vacío fuera de un detalle (sin `pk` no hay encuesta)."""
    if any(value is None for value in survey_lookup.values()):
        return set()
    return set(PopulationQuantity.objects.filter(
        Q(is_present=False) | Q(no_apply=True),
        **survey_lookup).values_list('sector_id', flat=True))


def group_responses_prefetch(prefix: str = '') -> Prefetch:
    """Grupos con sus respuestas tipadas y timeline, en el orden del
    bloque (`QuestionType.order`)."""
    queryset = GroupResponse.objects.select_related(
        'question_type').prefetch_related(
            *TYPED_PREFETCH, 'flow_attachments',
            *FLOW_PREFETCH).order_by('question_type__order')
    return Prefetch(f'{prefix}statuses', queryset=queryset)


def observable_responses_prefetch(prefix: str = '') -> Prefetch:
    """Observables del eje en el orden del instrumento, con instrumento,
    grupos y timeline resueltos."""
    queryset = ObservableResponse.objects.select_related(
        'observable__component').prefetch_related(
            'observable__aquestion_set', 'observable__bquestion_set',
            'observable__reachquestion_set__others_sectors',
            'observable__planquestion_set',
            'observable__specialquestion_set',
            group_responses_prefetch(), *FLOW_PREFETCH,
        ).order_by('observable__order')
    return Prefetch(f'{prefix}observable_responses', queryset=queryset)


class InstitutionScopedMixin:
    """Las revisoras ven todo; una IES solo lo de su institución."""
    survey_path = 'survey'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_anonymous:
            return qs.none()
        if user.is_reviewer:
            return qs
        if user.institution_id:
            return qs.filter(**{
                f'{self.survey_path}__institution_id': user.institution_id})
        return qs.none()


class ContentWriteMixin:
    """403 con `code` cuando la persona usuaria no puede escribir el
    contenido del objeto hoy."""

    def check_content_write(self, obj, survey) -> None:
        user = self.request.user
        if user.is_reviewer:
            raise PermissionDenied({
                'detail': 'La revisión no captura respuestas de la IES.',
                'code': 'reviewer_read_only'})
        check_capture_open(user, survey)
        if not user_can_edit_flow_content(user, obj):
            raise PermissionDenied({
                'detail': 'No puedes editar esta respuesta en su estado '
                          'actual.',
                'code': 'not_editable'})


class AxisValueFilter(FilterSet):
    institution = NumberFilter(field_name='survey__institution')
    period = NumberFilter(field_name='survey__period')
    status = CharFilter(field_name='status')

    class Meta:
        model = AxisValue
        fields = {}


class AxisValueViewSet(InstitutionScopedMixin, BaseGenericViewSet):
    """Raíz del flujo cp, solo lectura (`http_method_names`): nace de
    `Institution.save` y su status lo mueve el motor."""
    permission_classes = [IsAuthenticated, IsFlowInstitutionOwnerOrReviewer]
    queryset = AxisValue.objects.all().select_related(
        'axis', 'survey__institution', 'survey__period', 'status')
    serializer_class = AxisValueSerializer
    search_fields = [
        'survey__institution__name', 'survey__institution__acronym']
    ordering_fields = [
        'id', 'axis__order', 'survey__period__year',
        'survey__institution__name', 'status__order', 'status__priority']
    ordering = ['survey__institution__name', 'axis__order']
    filterset_class = AxisValueFilter
    # POST solo para las acciones de dominio; el alta no existe.
    http_method_names = ['get', 'post', 'head', 'options']

    def create(self, request, *args, **kwargs):
        raise MethodNotAllowed('POST')

    def _final_ruling(self, request, run) -> Response:
        axis_value = self.get_object()
        payload = CommentRequestSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        try:
            run(request.user, axis_value, payload.validated_data['comment'])
        except FinalRulingError as exc:
            return _errors_response(exc.args[0])
        axis_value = self.get_queryset().get(pk=axis_value.pk)
        return Response(AxisValueFullSerializer(
            axis_value, context=self.get_serializer_context()).data)

    @action(detail=True, methods=['post'], url_path='start-final-ruling')
    def start_final_ruling(self, request, pk=None) -> Response:
        """«Iniciar dictaminación final» (`{comment}` obligatorio):
        cualquier revisora, desde cualquier status del eje; devuelve el
        eje completo ya movido."""
        if not request.user.is_reviewer:
            raise PermissionDenied(
                'Solo la revisión inicia la dictaminación final.')
        return self._final_ruling(request, start_final_ruling)

    @action(detail=True, methods=['post'], url_path='revert-final-ruling')
    def revert_final_ruling(self, request, pk=None) -> Response:
        """«Revertir dictaminación final» (`{comment}` obligatorio):
        solo administración, con el eje aún en la fase."""
        if not request.user.is_admin:
            raise PermissionDenied(
                'Solo una cuenta de administración revierte la '
                'dictaminación final.')
        return self._final_ruling(request, revert_final_ruling)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action in ('retrieve', 'start_final_ruling',
                           'revert_final_ruling'):
            return qs.select_related('survey__general_package') \
                .prefetch_related(
                    observable_responses_prefetch(),
                    'survey__question_responses__general_question',
                    *FLOW_PREFETCH)
        return qs.prefetch_related(Prefetch(
            'observable_responses',
            queryset=ObservableResponse.objects.only(
                'id', 'status', 'axis_value')))

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AxisValueFullSerializer
        return self.serializer_class

    def get_serializer_context(self) -> dict:
        context = super().get_serializer_context()
        # Una consulta para todas las ReachQuestion estándar del eje.
        context['main_sectors'] = list(
            Sector.objects.filter(is_main=True).order_by('order', 'id'))
        context['absent_sector_ids'] = absent_sector_ids(
            survey__axis_values__pk=self.kwargs.get('pk'))
        return context


class ObservableResponseViewSet(InstitutionScopedMixin, ContentWriteMixin,
                                mixins.RetrieveModelMixin,
                                mixins.UpdateModelMixin, GenericViewSet):
    """PATCH `{init_answer}` (o el `{value}` booleano de antes): la
    respuesta a la pregunta inicial."""
    permission_classes = [IsAuthenticated, IsFlowInstitutionOwnerOrReviewer]
    queryset = ObservableResponse.objects.all().select_related(
        'survey__period', 'survey__general_package', 'axis_value__status',
        'status')
    serializer_class = ObservableResponseSerializer
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == 'retrieve':
            return self._with_detail(qs)
        return qs

    @staticmethod
    def _with_detail(qs):
        return qs.select_related('observable__component').prefetch_related(
            'observable__aquestion_set', 'observable__bquestion_set',
            'observable__reachquestion_set__others_sectors',
            'observable__planquestion_set',
            'observable__specialquestion_set',
            group_responses_prefetch(), *FLOW_PREFETCH)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ObservableResponseFullSerializer
        return self.serializer_class

    def get_serializer_context(self) -> dict:
        context = super().get_serializer_context()
        context['main_sectors'] = list(
            Sector.objects.filter(is_main=True).order_by('order', 'id'))
        context['absent_sector_ids'] = absent_sector_ids(
            survey__observable_responses__pk=self.kwargs.get('pk'))
        return context

    def update(self, request, *args, **kwargs):
        """Guarda `init_answer` y aplica su efecto sobre el flujo.

        No pasa por `check_content_write`: el observable en
        `cp_not_present` no es editable por status, pero la vuelta a
        «Sí» debe poder salir de ahí. `answer.services` verifica turno,
        compuerta y revisión activa por sí mismo.
        """
        obj = self.get_object()
        if request.user.is_reviewer:
            raise PermissionDenied({
                'detail': 'La revisión no responde por la IES.',
                'code': 'reviewer_read_only'})
        check_capture_open(request.user, obj.survey)
        serializer = self.get_serializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if 'init_answer' not in serializer.validated_data:
            return Response(
                {'detail': 'Falta `init_answer`.'},
                status=status.HTTP_400_BAD_REQUEST)
        try:
            set_init_value(
                request.user, obj, serializer.validated_data['init_answer'])
        except InitValueError as exc:
            return _errors_response(exc.args[0])
        obj = self._with_detail(self.get_queryset()).get(pk=obj.pk)
        data = ObservableResponseFullSerializer(
            obj, context=self.get_serializer_context()).data
        data['axis_status'] = obj.axis_value.status_id
        return Response(data)


class GroupResponseViewSet(InstitutionScopedMixin, ContentWriteMixin,
                           mixins.RetrieveModelMixin,
                           mixins.UpdateModelMixin, GenericViewSet):
    """PATCH con las respuestas tipadas del grupo; la respuesta trae el
    grupo completo (con `completion` y `ruling`) más el status del
    observable y del eje ya propagados.

    La IES escribe lo declarado (`check_content_write`); la revisora,
    solo el dictamen y solo con el grupo en la fase
    (`user_can_edit_rulings`), fuera de ella sigue el 403
    `reviewer_read_only`. Lo del otro lado se descarta en silencio."""
    permission_classes = [IsAuthenticated, IsFlowInstitutionOwnerOrReviewer]
    survey_path = 'observable_response__survey'
    queryset = GroupResponse.objects.all().select_related(
        'observable_response__survey__period',
        'observable_response__survey__general_package',
        'observable_response__axis_value__status',
        'observable_response__observable', 'status', 'question_type',
    ).prefetch_related(*TYPED_PREFETCH, 'flow_attachments', *FLOW_PREFETCH)
    serializer_class = GroupResponseFullSerializer
    http_method_names = ['get', 'patch', 'head', 'options']

    def retrieve(self, request, *args, **kwargs):
        group = self.get_object()
        return Response(self._payload(group))

    def update(self, request, *args, **kwargs):
        group = self.get_object()
        user = request.user
        if user.is_reviewer:
            if not user_can_edit_rulings(user, group):
                raise PermissionDenied({
                    'detail': 'La revisión solo fija valores finales '
                              'durante la dictaminación final.',
                    'code': 'reviewer_read_only'})
        else:
            self.check_content_write(
                group, group.observable_response.survey)
        serializer = self.get_serializer(
            group, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if not user.is_reviewer:
            assign_auto_status(user, group)
        group = self.get_queryset().get(pk=group.pk)
        return Response(self._payload(group))

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None) -> Response:
        """Historial de las respuestas del grupo (django-reversion), del
        más antiguo al más reciente. La IES no ve los cambios de dictamen
        hasta que su grupo se resuelve."""
        group = self.get_object()
        return Response(group_history(
            group, include_rulings=rulings_visible(request.user, group)))

    def _payload(self, group: GroupResponse) -> dict:
        data = self.get_serializer(group).data
        observable_response = group.observable_response
        data['observable_status'] = observable_response.status_id
        data['axis_status'] = observable_response.axis_value.status_id
        return data
