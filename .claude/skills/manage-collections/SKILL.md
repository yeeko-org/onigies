---
name: manage-collections
description: Create or edit the backend schemas (CatalogSchema, CollectionSchema, FilterGroupSchema) that turn a model into a catalog or a dashboard collection. Use when adding or changing a collection, catalog or filter group.
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# manage-collections

The full attribute reference lives in `ps_schema/schemas.py`; registry logic in `ps_schema/registry.py`. Each app declares its schemas in `{app}/catalog_schema.py`. This skill covers the design decisions only; the frontend consumer is skill `dashboard-collections`.

| Level | Schema | Registry | Router |
|-------|--------|----------|--------|
| `category_group/type/subtype` | `CatalogSchema` | `catalog_registry` | `api/api/views/catalogs/urls.py` |
| `primary/secondary/relational` | `CollectionSchema` | `collection_registry` | `api/api/urls.py` |

Some endpoints are still registered by hand in `api/api/urls.py` (`collection`, `invitation`, `user`, `institution`, and the cp capture write endpoints); the rest come from the registry, and DRF rejects a duplicated basename, so a model moved into the registry loses its manual line.

**Two `institution` endpoints by design — do not collapse them:** `/institution/` (survey flow, the IES manages its own institution) and `/catalogs/institution/` (admin manages the catalog, via registry).

## onigies defaults (`settings.PS_SCHEMA`)

- `base`: keys `generic` (default → `BaseGenericViewSet`), `status` (`BaseStatusViewSet`), `viewset` (`ModelViewSet`). `base="status"` only adds `filterset_fields = ['status']`: it fits only a model with a `status` field, hence the `generic` default.
- `permission`: keys `admin` (default → `IsAdminOrReadOnly`), `editor` (`IsFullEditorOrReadOnly`), `any` (`AllowAny`). A catalog is born read-only for reviewers; one they must edit declares `permission = "editor"` in its schema.

## CatalogSchema — choosing a pattern

| Pattern | When | Key attributes |
|---------|------|----------------|
| **1 — Trivial** | Basic CRUD only | `model`, `level` |
| **2 — Count + filter** | Needs annotations or filters | `count_fields`, `filterset_fields` |
| **3 — Two serializers** | Different list vs retrieve | `list_serializer_class`, `full_serializer_class` |
| **4 — Override** | Custom logic | `viewset_class` |

Instances to copy: `ComponentSchema` (patterns 2 + 3) and `AxesFilterGroup` in `indicator/catalog_schema.py`; `GoodPracticeSchema` in `example/catalog_schema.py` for a `CollectionSchema`.

Set `name` / `plural_name` only when `Meta.verbose_name` diverges from the public name (`AxisSchema`: `name="Eje"` because the verbose_name is "Materia (Axis)"). For a simple filter group (a single `category_subtype`, no group/type siblings), declare `filter_group_key` on the catalog schema itself (`SectorSchema`); a `FilterGroupSchema` is for groups that need `category_type` + `category_subtype` (or also `category_group`).

## Attributes shared by both schemas

`name_field` overrides the derived row title (default: first of `name`/`title`); set it when `name` is an internal key, as in `QuestionTypeSchema` (`name_field = "public_name"`). `icon` and `color` are accepted by catalogs too and travel in `collections_data`; `HeaderChip` uses them, so give them to any catalog that will be counted in a parent's header (the five question families).

`count_fields` (instance: `ObservableSchema`) annotates `Count(<reverse accessor>, distinct=True)` on the list queryset and injects a `ReadOnlyField` per key into the auto serializer; with a hand-written `list_serializer_class` declare those fields yourself. The catalog dump in `/catalogs/all/` is annotation-free by design — and it also ignores `serializer_class`: it always uses the auto-generated flat serializer, so a computed field a catalog needs in `cats` must be a real column (`QuestionnaireSettingsSerializer.title` exists only on the endpoint).

Two reusable viewset mixins live in `api/api/views/content_gate.py`: `SingleRowMixin` (a one-row catalog: no POST, no DELETE) and `ContentGateMixin` (POST/DELETE allowed only while `QuestionnaireSettings.content_open`, checked in `initial()` because `http_method_names` is read once per process). Pair the gate with a `ContentGatedSerializer` subclass declaring `open_fields` / `open_create_fields` (`api/api/views/question/serializers.py`).

## CollectionSchema

`viewset_class` is required. `mini_viewset_class` auto-registers a `{snake}_mini` endpoint for lightweight selectors (optional).

`icon` and `color` are **initial defaults only**: written to the `Collection` table when `migrate_ps_schemas` first creates the row and never overwritten, so frontend edits are preserved. `help_text` and `description` are DB-only (no schema attribute); edit them via the admin or the frontend.

`cat_params` travels as-is and the frontend spreads it onto the collection. `extra_sorts` (`[{"title", "value"}]`) adds sort options of its own to that collection's selector; each `value` must be admitted by the ViewSet's `ordering_fields`, and the initial order stays the ViewSet's `ordering`. No schema uses it today; the frontend reads it in `composables/cats.js`.

`ComponentFilter` takes a frontend widget by name (`RangeDates`, `UserSelect`, `TripleBooleanFilter`, `OnlyByFilter`). `OnlyByFilter` takes its choices from `custom_options` (list of `{plural_name, value}`) or, without them, from `options`; real instance of `custom_options`: the «Estatus» filter of `AxisValueSchema` in `api/survey/catalog_schema.py`, built from the cp statuses of the seed.

## Auto-discovery (new apps only)

A new app imports its `catalog_schema` in `AppConfig.ready()`; without it nothing registers.

## After touching a CollectionSchema

`python manage.py migrate_ps_schemas` creates the `Collection` row of any new CollectionSchema (every level, not only primaries) and, on an existing row, syncs only `level`. It does not resync `icon`/`color`, and a changed `snake_name` creates a new row rather than renaming the old one. Catalogs never touch the DB.
