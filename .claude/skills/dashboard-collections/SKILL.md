---
name: dashboard-collections
description: How the schema-driven dashboard renders any collection — per-model components loaded by file name, generic fallbacks, filter bar, child lists. Use when adding or editing a dashboard view, or when a generic fallback renders.
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# dashboard-collections (frontend)

The dashboard is **100% schema-driven**. One backend payload (`/catalogs/all/`) describes every collection; the frontend renders lists, filters, detail panels and edit forms generically. To customize a model you do **not** register anything — you drop a `.vue` file with the right name in the right folder and it is loaded by convention. The payload is produced by the backend registry: skill `manage-collections`.

## 1. Data flow

`middleware/dashboard.js` → `store.fetchCatalogs()` → `GET /catalogs/all/` → `calculateSchemas` (`composables/cats.js`) builds `store.schemas`, `calculateNewCats` (`composables/nodes.js`) the D3 trees in `store.all_nodes`. `store.schemas.collections_dict[snake_name]` is the **`collection_data`** object passed down through almost every component; it drives all rendering. Its shape is typed in `app/types/collection.js`. Field-derived metadata (`pk`, `name_field`, `has.*`) is computed once on the backend (`ps_schema/registry.py::_derive_field_meta`) — the frontend no longer recomputes it; `cats.js` adds only what needs full field objects (`is_category`, `child_relation_fields`, `collection_filters`, `available_sorts`, `other_fields`). Sort options of one collection come from `cat_params.extra_sorts` (skill `manage-collections`); the list opens without sending `ordering`, so the initial order is the ViewSet's default, never a frontend rule.

Pages are thin: `pages/dashboard/[group].vue` renders `<CollectionDisplay v-if="cats_ready" />`; the `[group]` param sets `current_collection` via the middleware.

## 2. The auto-load convention (the core)

Optional per-model components are resolved by **dynamic import of a path built from the name**. No registry:

```
components/dashboard/{app_label}/{snake_name}/{model_name}{Suffix}.vue
```

If the file does not exist, a generic fallback loads instead:

| Suffix | Resolved in | Fallback | Role |
|---|---|---|---|
| `Header` | `PanelList` | `HeaderGeneric` | collapsed row with slots `#icon`, `#title` (default `TitleCommon`), `#details`; status chips and the description tooltip come from `HeaderCommon` |
| `Sheet` | `PanelList`, `DialogEdit` | `SheetCommon` | expanded read-only detail + **child collections** (§4) |
| `Edit` | `PanelCommon`, `PanelsResult`, `DialogEdit` | `EditGeneric` | form fields, mounted inside `EditCommon`'s `#edit` slot |
| `EditSimple` | `PanelCommon` | *(none)* | full inline editor that **replaces** `EditCommon` entirely |
| `Card` | `CardComponent` | `CardGeneric` | compact card of one object |

Resolution is centralized in `composables/useDynamicComponent.js` (one `import.meta.glob` lazy registry + a suffix → generic map); callers pass only the suffix. In dev it warns when a per-model component is missing, so a typo does not fall back silently. The glob is **relative** (`../components/dashboard/**/*.vue`): `import.meta.glob` does not resolve the `~/` alias. Because nothing imports these files, a zero-importer grep never means dead code.

### Edit vs EditSimple

- **`{Model}EditSimple` exists** → rendered inline with `v-model="full_main"` and its optional `@item-saved`. It owns the whole detail/edit UI: no generic fields, no save/delete from `EditCommon`. **It is the reviewer's detail view in the dashboard.** IES survey content does not go here (that lives in `/respuestas`).
- **No `EditSimple`** → `EditCommon` renders the generic fields (`EditCommonFields`) + your `{Model}Edit` inside `#edit`, with the Guardar/Eliminar buttons.

> Gotcha: `EditSimple` receives **only** `v-model`. If it declares another prop with a default, that default always wins in the dashboard. Who is looking comes from the store (`authStore.is_reviewer`), not from a prop.

**Read-only data inside an editor** is a field of the same kind with `readonly` (`v-text-field`, `v-checkbox`, `v-switch`), never a chip: chips belong to headers and filters, and a chip inside a form breaks the reading logic the whole detail is built on. Instance: `QuestionTypeEditSimple.vue`.

**`order` is never an input in any editor**, generic frame or `EditSimple`: ordering is changed from the list with the «Reordenar» switch of `PanelsResult`. The primary key is never an editable input either: `EditCommonFields` disables it unless the element `is_new`.

**Row ↔ detail sync.** The collapsed row (`{Model}Header`) reads the *list* object; the panel edits the *detail* object — two objects that do not sync by themselves. An `EditSimple` that changes something visible in the row emits `item-saved` (`{res, is_new: false}`, `res` = at least the pk plus the changed keys); `PanelCommon` forwards it and `PanelList.addItem` merges it into the row. Real case: `SurveyEditSimple` re-emits the `general_package` after a flow transition so the row's status chip updates.

## 3. List view and filters

`CollectionDisplay` (entry point) owns filters, debounced search, sort, paging and the fetch as **local** refs — there is no module-level fetch composable — and renders `PanelsResult` (actions bar, add/edit dialog, pagination) → `PanelList` (resolves Header + Sheet) → `PanelCommon` (one expansion panel; resolves Edit + EditSimple). `PanelCommon.openMain()` fetches the full object only when the row is expanded: the list endpoint returns light rows, the detail endpoint the full object.

The filter bar is assembled in `cats.js` into `collection_data.collection_filters` (sorted by `order`) from the `all_filters` declared on the backend `CollectionSchema` plus, for a category, its `FilterGroupSchema`; `FiltersList.vue` dispatches each one to a widget by shape. A filter by flow status is declared per collection, not generated: `axis_value` builds its `OnlyByFilter` options from the seed because the schema is assembled at import time, before any query. All widgets write into the single `final_filters` ref, whose deep-watch triggers the debounced refetch.

## 4. Related-objects (child collection) lists

`SheetCommon` iterates `collection_data.child_relation_fields` and, for each related collection, either renders `PanelsResult` inline with `in_sheet` when the detail payload nests the children (`full_main['{snake}s']`, no extra fetch), or a nested `CollectionDisplay` filtered by the parent when it only carries a count (`full_main['{snake}s_count']`). That gives every parent working child lists with zero per-model code. There is no per-child switch: a child collection is hidden only by owning the Sheet.

- **Suppress every child list**: an empty-template `{Model}Sheet.vue` (`GoodPracticePackageSheet.vue`, `QuestionTypeSheet.vue`, `AxisValueSheet.vue`). Deleting the file brings the automatic lists back.
- **Keep some children, drop others** (`GoodPractice` has FKs to `Axis` and `Component`, so both sheets listed good practices): `ComponentSheet.vue` renders only the nested `full_main.observables`; `AxisSheet.vue` builds the components from the in-memory tree `all_nodes.axes`, because `category_group` rows never fetch a detail (`PanelCommon.openMain` short-circuits) and the Sheet only sees the list row.

Counts in a collapsed row use `HeaderChip` (`common/utils/HeaderChip.vue`): `count` + `collection_name` give icon, color and label from the catalog. Catalogs carry `icon`/`color` in their schema for this (skill `manage-collections`). Per-type counts on list rows come from `count_fields` (`ObservableSchema`, constant `OBSERVABLE_COUNT_FIELDS` shared with the component detail serializer).

Design rule when adding a collection view: decide up front what goes in each part — the Header's three slots, `Edit` (inside the generic frame) or `EditSimple` (replaces it), and the Sheet — instead of accepting the fallbacks and patching later.

## 5. CRUD routing and contract

`composables/save_elements.js` routes every write by `is_category`: a regular collection goes to `/{snake_name}/` with the `*Simple` store actions; a category to `/catalogs/{snake_name}/` with the `*Catalog` actions, which also mutate `store.cats` in place and rebuild `all_nodes`. `EditCommon` calls `saveElement`/`deleteElement`; it never talks to the API directly. The `{data}|{errors}` return contract and the optional `error_msg`: `nuxt/CLAUDE.md` § Stores; `EditCommon` passes no `error_msg` because it shows errors inline.

Templates use **kebab-case** event listeners (`item-saved`, `item-deleted`, `open-panel`, …).

### Template canaries (intentional)

A few visible fallbacks are **on purpose** (they should never show in normal flow; if they do, something is mis-wired): `{{full_main}}` in `EditGeneric`, `EDICIÓN 1 (REPORTAR…)` in `EditCommon`, `Sheet genérico 3` in `PanelCommon`. Keep them; they are not debug leftovers.

## 6. Adding a custom view

Confirm the collection exists in the backend registry (`manage-collections`), pick the lightest suffix that does the job — a richer row (`Header`), a custom read-only detail or child layout (`Sheet`), custom fields inside the generic frame (`Edit`), or a fully bespoke inline detail (`EditSimple`, which only gets `v-model` and emits `item-saved` if the row must reflect the change) — and put it under `components/dashboard/{app_label}/{snake_name}/` with the exact `{model_name}{Suffix}.vue` name (PascalCase model, snake folder). No import, no registration.

`TitleCommon` clips titles at two lines on purpose; the full title is in its tooltip. It needs `white-space: normal` next to `text-wrap: pretty`: Vuetify's `v-toolbar-title` is `nowrap`, and `text-wrap: pretty` alone is ignored by Firefox. A row that stacks a caption above the title needs a taller row (`HeaderCommon` `height` prop; `ObservableHeader` uses 78).
