"""Run 3: cp_model.Tree plus one history bit per observable and group
(my label «touched»: the node has received at least once a decision of
the reviewer — «Requiere ajustes», «Aprobado», «Preliminar aprobado» or
«Resuelto por dictamen» — so its FlowEvent history shows the review
acted on it; requests of the IES (preliminary review, readjust) and the
final-ruling phase itself do not count, and a decision undone by an
admin revert does not either). Only for the hunt of the review-active
residual (F3): the «No» door reads the statuses of today, the bit says
whether the review ever decided on the node.
State layout: observable [status, init, touched]; group [status,
complete, ruling, ruled_hist, touched] (ruled_hist: cp_model, run 4);
the axis is unchanged.
"""
import sys

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree  # noqa: E402

DECISIONS = {'cp_need_changes', 'cp_approved', 'cp_partial_approved',
             'cp_ruled'}


class HistTree(Tree):

    def initial(self):
        s = self.thaw(super().initial())
        for i in range(1, self.n):
            s[i].append(False)
        return self.freeze(s)

    def set_status(self, s, i, t):
        super().set_status(s, i, t)
        if i != 0 and t in DECISIONS and not (
                self.M[i] == 'G' and self.nocap[i]):
            s[i][-1] = True

    def show(self, t_state):
        base = super().show(tuple(tuple(x[:4]) if len(x) > 4 else
                                  (tuple(x[:2]) if self.M[i] == 'O'
                                   else tuple(x))
                                  for i, x in enumerate(t_state)))
        marks = ''.join('*' if (i and t_state[i][-1]) else '.'
                        for i in range(self.n))
        return f'{base}  touched={marks}'
