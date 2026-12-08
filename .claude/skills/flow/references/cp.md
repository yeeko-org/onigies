# cp in the flow engine

Detail of the cp group (`AxisValue` → `ObservableResponse` → `GroupResponse`) of [SKILL.md](../SKILL.md): read it when touching cp statuses, child rules, the initial answer, the final ruling, or the capture/review components. The answer gate (`cp_capture`) and the content lock: [permissions.md](permissions.md).

## cp catalog

A = `AxisValue` (the unit of send), O = `ObservableResponse` (the unit of work), G = `GroupResponse` (one per question type of the observable, the unit of save). The seed (`api/flow/seed.py`) is the source of every field, edge and child rule; this table is the map.

| status | applies | role | note |
|---|---|---|---|
| `cp_pre_start` | A, O, G | ies | default; the whole tree is born here, except the groups without capture; saving moves it to `cp_filling` |
| `cp_filling` | A, O, G | ies | propagates up |
| `cp_completed` | O, G | reviewer | IES marked it complete; reviewed once the axis is sent; editing it sends it back to `cp_filling` |
| `cp_sent` / `cp_resent` | A | reviewer | axis sent / resent |
| `cp_in_review` | A | reviewer | |
| `cp_need_changes` | A, O, G | ies | reviewer returns it; comment required; saving moves it to `cp_in_adjustment` |
| `cp_in_adjustment` | A, O, G | ies | propagates up; also the manual «Iniciar ajustes» |
| `cp_adjusted` | O, G | reviewer | fixes applied; editing it sends it back to `cp_in_adjustment` |
| `cp_postponed` | O, G | ies | answer later; still editable |
| `cp_partial` / `cp_partial_approved` | O | reviewer / ies | «En revisión preliminar» / «Preliminar aprobado»: an observable that goes to review with some groups completed and others postponed; reviewed with the axis sent, like everything else. Asking for it needs at least one group with capture postponed (`has_postponed_group`). Editing one of its groups cancels the request (`cp_partial` → `cp_filling`); once approved, the IES finishes the postponed groups. With every group approved or without the measure the reviewer approves the observable directly (`cp_partial` → `cp_approved`, decided by the child rule) |
| `cp_voluntary_readjust` | A, O, G | reviewer | IES asks to reopen a closed answer; propagates up |
| `cp_final_ruling` | A, O, G | reviewer | «En dictaminación final»: the only `ruling_editable` status; no edge reaches it |
| `cp_approved` | A, O, G | ies | public; clears the object's rulings; groups without capture are born here |
| `cp_ruled` | A, O, G | ies | «Resuelto por dictamen»: public; closed with at least one value set by the reviewer; protected comment |
| `cp_not_present` | O, G | None | «Sin la medida» |

`cp_not_present` is **terminal by domain, not by the motor**: no `next_statuses` point to it or leave it. The IES's «No» to the observable's initial question (`init_answer`: yes / partial / no; «Parcialmente» follows the «Sí» branch) sets it on the observable and all its groups through `assign_status_tree`, and changing the answer back leaves it the same way (to `cp_filling`; the groups without capture, to `cp_approved`). Both need the axis in the IES's turn, **not closed** (a public status: on a closed axis «Sin la medida» is final) and the answer gate open — nothing else: the «No» passes whatever the review already did (approved groups, a pending preliminary review), and going back to «Sí» returns every group with capture to `cp_filling`, to be marked and reviewed again. It counts as 0 in the average (a decided rule; scoring is not built yet) and is never reviewed, so it is a valid child in every child rule that moves a parent forward. There is no «no aplica» at the observable level: partial applicability is declared in gen.

Groups without capture (type with `QuestionType.model_response` null, today `population`, whose data lives in gen) are born in `cp_approved` and stay there: their `validate_flow_transition` refuses every menu transition, since `cp_approved` has the ies role and would offer a readjust of something nobody captured. So `cp_approved` is also a valid group in the observable child rules that move it forward.

Child rules worth knowing: every status with a rule that a parent and its child can both hold is a valid child of itself (the two preliminary statuses are observable-only, so they list no self); `cp_need_changes` accepts neither `cp_completed`/`cp_adjusted` nor `cp_voluntary_readjust` children, so the reviewer decides and returns **bottom-up** — group, observable, axis, each transitioned separately; `cp_postponed` requires every group resolved or postponed itself, and a postponed group stops its observable neither from being marked `cp_adjusted` nor from `cp_partial_approved`; `cp_ruled` is a valid child only of `cp_ruled`, and an approved parent never holds a ruled child.

What the IES can type is guarded by `answer/group_validation.py` on every status with `Status.commits_content` (reviewer role + `content_editable`: `cp_completed`, `cp_adjusted`) and by the answer gate on everything (skill `cp-questionnaire`). The same completion check runs on every arrival of a group at a `clears_rulings` status: «Aprobado» means declared content complete and within caps through any door, the admin valve included.

## Reopening what was closed

Entry rules in `answer/flow_rules.py` (twins in `flowRules.js`) decide by the axis, read through catalog flags:

- **Axis closed** (`cp_approved`, `cp_ruled`): the IES asks «Solicitar reajuste» — by hand only on a group; the observable and the axis receive it by propagation, which hands the turn to the reviewer.
- **Axis open on the IES side in an adjustment round**: an approved group reopens directly (`cp_approved` → `cp_in_adjustment`), no authorization; the reviewer sees it again on the resend.
- **While any group of the axis holds a ruling in force, nothing returns to the IES**: «Solicitar ajustes» is refused on axis, observable and group (`nothing_ruled_in_axis`). A ruling in force (`answer.rulings.ruling_in_force`) is a ruling that differs from the declared value, formalized by an arrival at `cp_ruled` that no revert undid and no later approval cleared — read from the events, never from the current status, since a readjust takes the group out of `cp_ruled` with its ruling intact. Rulings written in a phase that was reverted do not count: the reviewer can return those again. The reviewer answers a readjust by keeping the close (back to `cp_ruled`), by approving the declared value of the group (which deletes its ruling — the only thing that lifts the lock, since the IES never deletes one), or by starting the final ruling again and correcting the values herself.

## The final ruling

An extraordinary phase per axis in which the reviewer sets the final value of any answer the IES did not correct. Rulings live in the answer rows (skill `cp-questionnaire`).

- **Start**: `POST /axis_value/{id}/start-final-ruling/` (`answer/final_ruling.py`), any reviewer, from any axis status, with a required reason. Everything not already resolved — public or terminal — moves to `cp_final_ruling`; the reason travels on the axis's event and is protected. The IES gets an email.
- **Inside the phase** the reviewer writes rulings (autosaved, one control at a time) and closes each object: «Aprobar» (`cp_approved`, deletes that group's rulings; the dialog warns when there are any; it needs the declared content complete and within the capture caps) or «Dictaminar» (`cp_ruled`: a group needs at least one ruling different from what was declared and a granted value — declared or ruled — for every question, within the capture caps; an observable or axis needs at least one ruled child). The reviewer's menu pre-blocks both with the reasons.
- **Revert**: `POST …/revert-final-ruling/`, admin only, only while the axis is still in the phase and only when no group of the axis held a ruling in force when the phase started (`revert_rule_errors`): it undoes a phase started by mistake over an axis never closed by ruling, while a phase started after a readjust is closed from inside, with «Dictaminar» or «Aprobar». Every object the start moved goes back to its previous status; rulings are kept. The axis payload's `revert_errors` carries the refusal.
- What the IES sees of the rulings, and when: skill `cp-questionnaire` → rulings and history.
- The admin valve cannot put an object into the phase.

## cp: the live surfaces

cp also runs end to end, with one tree of components under `components/dashboard/answer/capture/` serving both audiences through a `review` prop (the IES's content read-only; transitions, comments and attachments stay; rulings in the phase):

- **IES** → `/respuestas/[period]`, one `CpAxisCapture` per axis. Each observable is a `CpObservablePanel` (initial question — three options — saved on change, with a confirmation before a «No» that replaces a previous answer; the observable's status, groups consultable before answering and editable only after «Sí»); each group a `CpGroupCard` with its own «Guardar» that appears only with changes — **save is per group**, no autosave — and one `CpQuestions{A,B,Reach,Plan,Special}` body per type. The axis payload's `cp_capture` (`{open, reason, open_at}`) drives the gate: closed, the IES sees the whole questionnaire but captures and transitions nothing.
- **Reviewer** → collection «Ejes del cuestionario» (`AxisValue`): `AxisValueHeader` (row with `CpStatusCounts`), `AxisValueEditSimple` (the same `CpAxisCapture` with `review`), `AxisValueSheet` empty on purpose. The axis chip's menu carries the phase actions («Iniciar dictaminación final»; «Revertir…» for admins, shown blocked with the reason when `revert_errors` is not empty) through `FlowStatusActions`' `extraActions`. The survey detail (`SurveyEditSimple`) adds `CpSurveyAxes` below `GeneralGroupList`: the survey's axes, each opening the same review detail in a dialog.

cp is published to real IES (`PUBLISHED_SECTIONS` in `nuxt/app/utils/sections.js`); whether a given IES can capture is the answer gate (rule: skill `cp-questionnaire`). `/respuestas/[period]` also offers, on the axis tabs only, the public Word download of the questionnaire (`utils/public_documents.js`).

Next steps are **offered, never taken**: after a group transition, `CpObservablePanel` offers the observable the same status when the child rule now passes; after an observable change, `CpAxisCapture` offers the axis step (or highlights the axis chip when there is more than one destination). The offer is a snackbar with an action (skill `snackbar`). The pure logic — draft per group, PATCH payload with only the changed rows (the backend upserts and never deletes by omission), status counts — lives in `utils/cp_capture.js`, free of Vue so it can be tested alone. O and G pass `options.root` (the axis) to `useFlowActions`.

**Rulings on the card.** While a group is `ruling_editable` and the axis is in the reviewer's turn, each body shows the declared value read-only under «Declarado» and a ruling control under «Dictamen a aplicar» whose empty state reads «Se acepta»: a select to the right in A (options = the scale minus the declared value) and in sectorial (one row per sector, «☐ Quitar» / «☑ Agregar»), a second row of number fields below in B, plans and special (`CpCountFields`). `useCpRulings` saves each change on its own and replaces the rows with the server's normalized response; the 900px column widens while rulings show. Outside the phase a group with rulings shows them read-only under «Dictamen» («Se aceptó» on untouched rows) — that is all the IES ever sees of them. A read-only empty control reads «Sin respuesta». `CpGroupHistory` (the `history` icon in the card header) opens the group's answer history on demand.
