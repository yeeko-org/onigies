"""
Declaraciones de catálogo de la app indicator.

Jerarquía Axis (group) → Component (type) → Observable (subtype), más Sector.
Todos se auto-generan. Component lleva full_serializer (retrieve anida
observables; la list cae al auto-gen plano) y filtra por axis; Observable
filtra por component y anida sus cinco familias de preguntas
(question/catalog_schema.py) en el retrieve. El filter group `axes` es
multinivel: eje → componente → observable → preguntas se recorre entero
desde `/dashboard/catalog/axes`.

GeneralGroup (sección «Información base») también es catálogo: su
pregunta hija vive en question/catalog_schema.py. No lleva filter group
porque su PK es un slug, no un id, y el árbol D3 de filtros estratifica
por id; se llega a él por colección, no por `/dashboard/catalog/`.
"""
from django.db.models import Prefetch

from ps_schema.registry import (
    catalog_registry, CatalogSchema, FilterGroupSchema)
from indicator.models import (
    Axis, Component, GeneralGroup, Observable, Sector)
from question.models import ObservableQuestionType
from api.views.confirm_delete import NoDeleteMixin
from api.views.indicator.serializers import (
    ComponentFullSerializer, GeneralGroupCatalogSerializer,
    ObservableCountsSerializer, ObservableFullSerializer)

# Los reversos van sin related_name, de ahí el accesor plano.
OBSERVABLE_COUNT_FIELDS = {
    "a_questions_count": "aquestion",
    "b_questions_count": "bquestion",
    "reach_questions_count": "reachquestion",
    "plan_questions_count": "planquestion",
    "special_questions_count": "specialquestion",
}


TYPE_WEIGHTS_PREFETCH = Prefetch(
    'type_weights',
    queryset=ObservableQuestionType.objects.select_related('question_type'))


class PrefetchObservableRowMixin:
    """Sin esto, tres consultas extra por observable en la lista."""

    def get_queryset(self):
        return super().get_queryset().prefetch_related(
            TYPE_WEIGHTS_PREFETCH, 'reachquestion_set__others_sectors',
            'bquestion_set')


@catalog_registry.register
class AxisSchema(CatalogSchema):
    model = Axis
    level = "category_group"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Eje"                    # Meta.verbose_name es "Materia (Axis)"
    plural_name = "Ejes"


@catalog_registry.register
class ComponentSchema(CatalogSchema):
    model = Component
    level = "category_type"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    icon = "category"
    filterset_fields = ['axis']
    full_serializer_class = ComponentFullSerializer


@catalog_registry.register
class ObservableSchema(CatalogSchema):
    model = Observable
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Observable"             # Meta.verbose_name trae sufijo largo
    plural_name = "Observables"
    icon = "visibility"
    filterset_fields = ['component']
    count_fields = OBSERVABLE_COUNT_FIELDS
    # El retrieve anida las cinco familias de preguntas: el detalle del
    # observable es la superficie donde se corrige el instrumento.
    full_serializer_class = ObservableFullSerializer
    list_serializer_class = ObservableCountsSerializer
    # Los observables los numera y ordena load_questionnaire; desde el
    # dashboard solo se corrigen sus textos.
    extra_mixins = [PrefetchObservableRowMixin, NoDeleteMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class SectorSchema(CatalogSchema):
    model = Sector
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Sector Poblacional"
    plural_name = "Sectores Poblacionales"
    filter_group_key = "sectors"
    # De cada sector cuelgan en cascada las cifras de población de
    # todas las IES: nunca se borra desde el dashboard.
    extra_mixins = [NoDeleteMixin]


@catalog_registry.register
class GeneralGroupSchema(CatalogSchema):
    model = GeneralGroup
    level = "category_type"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Grupo de preguntas base"
    plural_name = "Preguntas base"
    full_serializer_class = GeneralGroupCatalogSerializer
    # Los grupos los crea el seed (load_questionnaire); desde el
    # dashboard solo se editan sus textos y no se borra ninguno.
    extra_mixins = [NoDeleteMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register_filter_group
class AxesFilterGroup(FilterGroupSchema):
    key_name = "axes"
    name = "Eje/Componentes"
    plural_name = "Ejes y Componentes"
    category_group = Axis
    category_type = Component
    category_subtype = Observable
