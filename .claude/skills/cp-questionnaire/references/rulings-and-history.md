# cp: rulings and answer history

Detail of [SKILL.md](../SKILL.md): read it when touching the reviewer's final values or the history of the answers. The phase in which rulings are written — its statuses, start, close and revert — is skill `flow` → cp.

## Rulings (the reviewer's final value)

In the final ruling (skill `flow` → cp) the reviewer may set a final value for any declared field. It lives **in the same row**, one `final_*` field per declared field (`TypedResponse.RULINGS`; sectorial adds `final_sectors_ruled`, because an empty list of sectors is a valid ruling). `answer/rulings.py` holds every rule: empty = the declared value is accepted; a ruling equal to the declared value is stored as empty when the reviewer writes it, and one on an unanswered question counts; the granted value is the ruling, else the declared one (`granted_values`, the only place that computes it); nothing the IES saves deletes a ruling, even when the declared value changes — one left equal to the declared value just stops counting (`has_ruling`) — and approving a group deletes its rulings. Numeric rulings may go up or down within the capture caps; the caps, and a granted value for every question, are checked when the group is ruled, not on save; a sectorial measure may end with no sector, and `final_not_focalized` overrides the sectors. The initial answer and `population` are not ruled on.

**What the IES sees** (`rulings_visible`, which feeds the payloads, the history endpoint and the «Dictamen» column): nothing while the group is in the phase, and outside it only a ruling in force (`ruling_in_force`: different from the declared value and formalized by an arrival at `cp_ruled` that no revert undid and no later approval cleared) — read from its flow events and the axis's phase marks, so a test that forces a status without an event sees none. Rulings written or resolved in a phase that was reverted stay hidden until the group is ruled again. The reviewer always sees them.

## Answer history

`django-reversion`, recorded only by `answer/history.py` on `status_recorded`: after every status change of a group or observable, a revision of its rows (the observable's initial answer) signed by whoever acted; unchanged rows add nothing, and ordinary saves record nothing. `GET /group_response/{id}/history/` returns the list ready to display; `snapshot_answer_history` takes the baseline (dry-run by default). M2M ids are serialized sorted (`answer/history_serializer.py`) so reordering the sector catalog creates no false versions.
