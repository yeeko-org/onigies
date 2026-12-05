# cp: rulings and answer history

Detail of [SKILL.md](../SKILL.md): read it when touching the reviewer's final values or the history of the answers. The phase in which rulings are written — its statuses, start, close and revert — is skill `flow` → cp.

## Rulings (the reviewer's final value)

In the final ruling (skill `flow` → cp) the reviewer may set a final value for any declared field. It lives **in the same row**, one `final_*` field per declared field (`TypedResponse.RULINGS`; sectorial adds `final_sectors_ruled`, because an empty list of sectors is a valid ruling). `answer/rulings.py` holds every rule: empty = the declared value is accepted; a ruling equal to the declared value is stored as empty, and one on an unanswered question counts; the granted value is the ruling, else the declared one (`granted_values`, the only place that computes it); when the IES saves a different declared value that row's rulings are deleted, and approving a group deletes its rulings. Numeric rulings may go up or down within the capture caps, checked on the granted values when the group is ruled, not on save; a sectorial measure may end with no sector, and `final_not_focalized` overrides the sectors. The initial answer and `population` are not ruled on.

**What the IES sees** (`rulings_visible`, which feeds the payloads, the history endpoint and the «Dictamen» column): nothing while the group is in the phase, and outside it only once that group has reached `cp_ruled` at some point — read from its flow events, so a test that forces a status without an event sees none. Rulings written in a phase that was reverted before resolving the group stay hidden. The reviewer always sees them.

## Answer history

`django-reversion`, recorded only by `answer/history.py` on `status_recorded`: after every status change of a group or observable, a revision of its rows (the observable's initial answer) signed by whoever acted; unchanged rows add nothing, and ordinary saves record nothing. `GET /group_response/{id}/history/` returns the list ready to display; `snapshot_answer_history` takes the baseline (dry-run by default). M2M ids are serialized sorted (`answer/history_serializer.py`) so reordering the sector catalog creates no false versions.
