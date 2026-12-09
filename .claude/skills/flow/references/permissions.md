# Permissions: who may transition, edit, comment, attach

Detail behind «Two permissions, and the root governs» in [SKILL.md](../SKILL.md). All helpers live in `api/flow/permissions.py`; the client mirrors in `app/store/flow.js`.

## Membership

`user_can_act_on_flow_object(user, obj)`: reviewers act on any object; an IES user only on objects of their own institution, resolved by walking to the root (`resolve_flow_root`) and reading `root.survey.institution`. Every `/flow/…` view runs it (403); the participants' viewsets restrict list reads in `get_queryset` and use `IsFlowInstitutionOwnerOrReviewer` for object access.

## Content edit

`user_can_edit_flow_content(user, obj)` = membership **and** own status `content_editable` **and** `user_holds_root_turn` **and** no `content_lock_errors`. The client helper `flowStore.canEditContent(obj, root = obj)` knows the first three; `root` defaults to `obj` for roots, descendants pass it explicitly (the caller already holds the nested tree).

`content_lock_errors(user, root)` is a hook on the root model (duck typing, like `validate_flow_transition`): `AxisValue.content_lock_errors` closes all cp content — typed answers, the initial answer, attachments — while the answer gate is closed (`survey.cp_gate.capture_lock_errors`; reviewers never locked). The frontend gets that state as `cp_capture` (`{open, reason, open_at}`) in the axis and survey payloads instead of re-deriving it. The gate's own rule — the opening date, the `gen_finished` prerequisite, the 403 codes — is skill `cp-questionnaire`.

Content writes check it on the server in the three sections. gen: the `Survey` PATCH follows the package's turn and each changed group's `content_editable` (skill `gen-general-info`). cp, per group, through `user_can_write_content` (`flow/permissions.py`, the single answer to «may this user write this object today»: the IES its content, the reviewer its rulings via `user_can_edit_rulings` — own status `ruling_editable` and the root in its turn; one 403, code `not_editable`, after the gate's own), bp through its sibling `PracticeContentWriteMixin` (`api/api/views/example/__init__.py`) — an IES create/update/delete of a practice or criterion needs `user_can_edit_flow_content` on the practice (criteria via `flow_delegate`; a new practice is checked against the package, since the default `bp_draft` is IES-role even under `bp_discarded`), `confirm-delete/` included; the reviewer is exempt from the lock but the serializers keep only its review fields (`PRACTICE_REVIEW_FIELDS`, `FEATURE_REVIEW_FIELDS`) and drop the rest silently, as they drop the review fields from the IES. The reviewer never deletes a practice or criterion (403 on `DELETE` and `confirm-delete/`), and `status` is read-only in the practice and package serializers, so it changes only through the `/flow/…/transitions/` endpoints. The admin (`User.is_admin`) is exempt from the three bp reviewer rules — it creates, deletes and writes content with no turn lock (`split_review_fields` keeps everything via `is_admin_request`) —, but the review-turn lock on the calificación and the criterion note (`check_review_turn`, root turn; [comments.md](comments.md)) applies to it like to any reviewer.

## Root turn

`user_holds_root_turn(user, obj)`: the root's status role equals the user's flow role; a terminal root (`role=None`) belongs to nobody. It is the one check for every timeline write ([comments.md](comments.md)) and for the bp calificación and criterion note.

`root_turn_errors(user, obj)`: why the user cannot transition a descendant today — non-empty whenever the root's role is not the user's flow role, in both directions; the motor calls it in `validate_transition` for every participant. The message is named by the root (duck typing, generic fallbacks in `permissions.py`): `root_not_sent_message` when the root waits on the IES (a property on the three roots, decided by catalog flags: the axis tells not sent, returned and closed; the bp package not sent, returned and discarded; the gen package not sent and returned), `root_in_review_message` when it waits on the reviewer, a fixed «closed» text for a terminal root. The root serializers expose them as `not_sent_message` / `in_review_message`; `flowStore.getRootNotInTurn(root)` is the client mirror, applied by `useFlowActions` when given `options.root`. The admin valve and the domain doors do not run it.

## The model hooks

`validate_flow_transition(user, target) → list[str]`, read by both `validate_transition` and `validate_admin_transition`. Domain vetoes only — the turn rules are the motor's. What each participant vetoes today:

- `GoodPracticePackage`, `GeneralPackage`: the send when the period is closed (`Period.is_bp_submission_closed` / `is_gen_submission_closed`); reviewers and test institutions are exempt.
- `GeneralGroupResponse`: completeness of the group's answers for the statuses with `Status.commits_content` (`gen_completed`, `gen_adjusted`; `survey.general_validation`).
- `AxisValue`: the answer gate for the IES (`capture_lock_errors`), plus the send and resend (`cp_sent`, `cp_resent`) when the period is closed (`Period.is_cp_submission_closed`); reviewers and test institutions are exempt from the latter.
- `ObservableResponse`: gate + the initial question answered for the statuses with `commits_content`.
- `GroupResponse`: a group without capture refuses every menu transition (it sits in `cp_approved`, an IES-role status that would offer a readjust of nothing); then gate + `answer.group_validation.completion_errors`, which checks the statuses with `commits_content` and every `clears_rulings` arrival.

**The completeness rule** — the one place it is written. Entering a status with `Status.commits_content` (reviewer role + `content_editable`: `cp_completed`, `cp_adjusted`, `gen_completed`, `gen_adjusted`) demands the whole block: a gen group through `survey.general_validation`, a cp group through `answer/group_validation.py` (its per-type rules: skill `cp-questionnaire`), a cp observable through its initial answer. A cp group also passes `group_validation` on every arrival at a `clears_rulings` status (`cp_approved`), since «Aprobar» publishes the declared values as they are: «Aprobado» means declared content complete and within caps. The hooks run on the menu and on the admin valve alike; the only domain door that lands a group on `cp_approved` moves groups without capture, which have nothing to check. bp's `bp_completed` / `bp_adjusted` carry `commits_content` too, but no bp hook reads it: bp gates with its `practice_complete` entry rule. «Dictaminar» checks the same rules over the granted values (`answer.rulings.ruling_errors`), as an entry rule of `cp_ruled`, so only on the menu.

The bp package's `discard/` and `reopen/` actions check the period and the IES turn themselves before calling `execute_transition`.

## Attachments (`api/flow/attachment_views.py`)

Anchored to the **object** (`GenericFK target`), never to a timeline event (`event` stays null), so the history does not change when a file is uploaded or deleted. Reading = membership; writing (upload, delete) = **the IES only** — a reviewer always gets 403, even on an object it may act on — plus `user_can_edit_flow_content` on the owner (so a sent package is closed). Satellites go through `flow_delegate` (`FeatureGoodPractice` → its practice). Downloads go through `download/`, which re-checks the reader (an `is_public` attachment skips it) and redirects to `file.url` on each call: with `USE_S3_FILES` the bucket is private and that URL is freshly signed, otherwise it is the disk path. `AttachmentSerializer.url` is that endpoint, never `file.url`. No extension or content-type filtering on purpose (IES evidence arrives in any format); the only cap is 30 MB. The physical file is deleted by a `post_delete` signal so the GenericRelation cascade also reaches it.

Frontend: `FlowAttachments` (`v-model` = the embedded `flow_attachments`, prop `editable` decided by the parent with `canEditContent`), mutations in place like `FlowComments`.
