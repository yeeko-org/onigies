"""
Declaraciones de catálogo de la app question.
"""
from ps_schema.registry import (
    catalog_registry, CatalogSchema, FilterGroupSchema)
from question.models import (
    AOption, AQuestion, BQuestion, GeneralQuestion, ObservableQuestionType,
    PlanQuestion, QuestionType, QuestionnaireSettings, ReachQuestion,
    SpecialQuestion)
from api.views.confirm_delete import NoDeleteMixin
from api.views.content_gate import ContentGateMixin, SingleRowMixin
from api.views.question.serializers import (
    AOptionSerializer, AQuestionCatalogSerializer, BQuestionCatalogSerializer,
    GeneralQuestionCatalogSerializer, ObservableQuestionTypeSerializer,
    PlanQuestionCatalogSerializer, QuestionTypeCatalogSerializer,
    QuestionnaireSettingsSerializer, ReachQuestionCatalogSerializer,
    SpecialQuestionCatalogSerializer)


class ObservableQuestionSchema(CatalogSchema):
    """Base sin registrar de las cinco preguntas por observable; el alta
    y la baja dependen del interruptor del cuestionario."""
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    filterset_fields = ['observable']
    extra_mixins = [ContentGateMixin]
    # Las altas van por el editor del observable, que ya pone el
    # observable; la lista suelta no tiene a qué colgarlas.
    cat_params = {"hide_create": True}


class TextOnlyMixin:
    """Filas fijas: ni alta ni baja desde la API, solo se corrige el
    texto."""
    http_method_names = ['get', 'put', 'patch', 'head', 'options']


@catalog_registry.register
class AOptionSchema(CatalogSchema):
    """La escala Sí / Parcialmente / No es la del puntaje (adr-0033):
    las revisoras corrigen el texto, nunca el valor ni las filas."""
    model = AOption
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    serializer_class = AOptionSerializer
    extra_mixins = [TextOnlyMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class QuestionTypeSchema(CatalogSchema):
    model = QuestionType
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Tipo de pregunta"
    plural_name = "Tipos de pregunta"
    # `name` es la clave interna (PK de texto), no el rótulo a leer.
    name_field = "public_name"
    serializer_class = QuestionTypeCatalogSerializer
    count_fields = {"observables_count": "observable_weights"}
    # Los seis tipos los fija migrate_initial_data y el código los busca
    # por `name`: solo se editan rótulos y ponderaciones.
    extra_mixins = [NoDeleteMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class ObservableQuestionTypeSchema(CatalogSchema):
    """No se lista suelta: se llega por el detalle del observable o por
    el del tipo de pregunta. De ahí los dos filtros."""
    model = ObservableQuestionType
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    filterset_fields = ['observable', 'question_type']
    serializer_class = ObservableQuestionTypeSerializer
    extra_mixins = [ContentGateMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class QuestionnaireSettingsSchema(CatalogSchema):
    model = QuestionnaireSettings
    level = "category_subtype"
    name = "Ajustes del cuestionario"
    plural_name = "Ajustes del cuestionario"
    name_field = "title"
    icon = "tune"
    color = "deep-purple"
    serializer_class = QuestionnaireSettingsSerializer
    extra_mixins = [SingleRowMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class GeneralQuestionSchema(CatalogSchema):
    model = GeneralQuestion
    level = "category_subtype"
    # Lo edita la revisión desde el dashboard (el default es admin).
    permission = "editor"
    name = "Pregunta del grupo"
    plural_name = "Preguntas del grupo"
    filterset_fields = ['general_group']
    serializer_class = GeneralQuestionCatalogSerializer
    # La FK de GeneralQuestionResponse es PROTECT: borrar no es opción.
    extra_mixins = [NoDeleteMixin]
    cat_params = {"hide_create": True}


@catalog_registry.register
class AQuestionSchema(ObservableQuestionSchema):
    model = AQuestion
    icon = "gavel"
    color = "indigo"
    serializer_class = AQuestionCatalogSerializer


@catalog_registry.register
class BQuestionSchema(ObservableQuestionSchema):
    model = BQuestion
    icon = "account_tree"
    color = "indigo"
    serializer_class = BQuestionCatalogSerializer


@catalog_registry.register
class ReachQuestionSchema(ObservableQuestionSchema):
    model = ReachQuestion
    icon = "groups"
    color = "indigo"
    serializer_class = ReachQuestionCatalogSerializer


@catalog_registry.register
class PlanQuestionSchema(ObservableQuestionSchema):
    model = PlanQuestion
    plural_name = "Preguntas de planes de estudio"
    icon = "menu_book"
    color = "deep-purple"
    serializer_class = PlanQuestionCatalogSerializer


@catalog_registry.register
class SpecialQuestionSchema(ObservableQuestionSchema):
    model = SpecialQuestion
    icon = "star"
    color = "deep-purple"
    serializer_class = SpecialQuestionCatalogSerializer


@catalog_registry.register_filter_group
class AOptionsFilterGroup(FilterGroupSchema):
    key_name = "a_options"
    name = "Opción de respuesta de armonización e institucionalización"
    plural_name = (
        "Opciones de respuesta de armonización e institucionalización")
    category_subtype = AOption
