---
name: bp-validation-ux
description: How the Buenas Prácticas review screens split between the IES and the reviewer, and how the calificación stays hidden from the IES. Use when touching good-practice capture, review or scoring screens.
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# bp-validation-ux

Two audiences work on the **same** bp models from two surfaces. Keep them separate — the rule is the status `role` (whose turn it is) from the [`flow`](../flow/SKILL.md) engine, never a hardcoded status name. Models, statuses, transitions, comments and permissions belong to `flow`; this skill is only the **layout and the audience split**.

| Audience | Route | Entry component | What they do |
|---|---|---|---|
| **IES** (institution) | `/respuestas/[period]` | `GoodPracticeList.vue` | answer `has_good_practices`, write each práctica, mark features, send the envío |
| **Revisora** (reviewer; `is_reviewer`, usually without `is_staff`) | `/dashboard` → «Envíos de buenas prácticas» | `GoodPracticePackageEditSimple.vue` | score each práctica's features, rule each one, finish the envío |

Naming: it is an **«Envío de Buenas Prácticas»**, never «paquete» in UI text; only the code keeps `GoodPracticePackage`.

The cp equivalent does not follow this layout: one component tree serves both audiences through a `review` prop, and there is no scoring yet — see `flow`, «cp: the live surfaces».

## Shared blocks and the two knobs

`GoodPracticeCard` (summary), `GoodPracticeEditSimple` (the práctica detail, opened in a **dialog** by both surfaces) and `FeatureList`/`FeatureItem` (the IES marks, the reviewer scores) serve both surfaces. Two distinct knobs, do not conflate them:

- **Audience** = *who is looking* → marking mode vs scoring mode. Not a prop: each component reads `authStore.is_reviewer`.
- **`editable`** = *may this user edit now*. One prop name across the three, computed differently per surface:
  - IES (`GoodPracticeList`): `!isReviewer && flowStore.canEditContent(obj, goodPracticePackage)` — root-aware, per práctica: once the envío is sent, every práctica is read-only even if its own status is an IES one.
  - Reviewer (`GoodPracticePackageEditSimple`): `canReview` = the envío's status role is `reviewer` (live only in `bp_sent`/`bp_resent`) — package-level and uniform, passed to every card and to the dialog. Off-turn the reviewer can still open a práctica to look.

## IES surface

`GoodPracticeList` owns the IES-only question `has_good_practices` (orthogonal to the flow; `discard`/`reopen`: `flow` → frontend), a grid of cards whose click opens `GoodPracticeEditSimple` in a `v-dialog`, and «Enviar a revisión», which the motor blocks until every práctica is `bp_completed` or discarded and at least one is not discarded. A real change to a completed or adjusted práctica or to its criteria sends it back to capture (the status's `on_save`; the write returns the new status and the criterion payload carries `practice_status`), so it must be marked again. The IES list re-fetches after changes.

## Reviewer surface

`GoodPracticePackageEditSimple` is the reviewer's single control center and deliberately mirrors `GoodPracticeList`. Being an `EditSimple`, the dashboard mounts it with **only** `v-model` (skill `dashboard-collections`). Its «X/Y dictaminadas» chip counts the practices whose status role is `null` (terminal).

The package's full serializer nests each práctica with the **full** práctica serializer, so `openPractice` hands the dialog the **same object reference** from `pkg.good_practices`: mutating its status, events or feature values in the dialog refreshes the card with no reload. A deliberate simplification; keep the nesting if you touch the serializer.

**The empty `GoodPracticePackageSheet.vue`.** `PanelCommon` always renders the resolved `{Model}Sheet` below an `EditSimple`. Without an override the generic Sheet would list `good_practices` a second time, with its filter and massive-edit bar — the mess this layout removed. The file exists and renders nothing; deleting it brings the duplicate back.

## Calificación privacy — the IES never sees the score

Reviewer-only: `FeatureGoodPractice.final_option`, its `comments` and `reviewers`, and `GoodPractice.final_value`. The IES sees only its own marking and the **status**. Enforced at two layers — keep both:

1. **UI** — the scoring block in `FeatureItem` and the «X/Y evaluados» chip in `GoodPracticeCard` render only for `isReviewer`.
2. **Payload** — UI hiding alone still ships the fields. `hide_review_fields` drops them in `to_representation` (`api/api/views/example/serializers.py`), not in `__init__`, because it must also work for the nested `feature_values`: DRF propagates `context` to any depth, while a declared nested serializer is built at import time with no request.

On write, `split_review_fields` keeps each side's own fields and drops the rest silently, and the IES's content writes also follow the turn server-side, so `editable` in the UI is a mirror, not the only lock. The calificación and the criterion note follow the envío's review turn on the server too, so `canReview` mirrors that lock; it and the admin exemption are flow rules: `flow` → permissions and comments. On this surface they show as: `GoodPracticeEditSimple` opens the content fields and «Eliminar» to the admin regardless of `editable`; and the envío travels `GoodPracticeEditSimple :root` → `FeatureList` → `FeatureItem` so the note can compute its lock — without a known root the note stays read-only.
