"""Run 5 reproductions with the real engine, rewritten for run 6
(2026-12-07). Run 5 found two trap families in the revert world; Ricardo
closed them with a rule (option 1): the revert of the final ruling exists
only when no group of the axis held a ruling in force when the phase
started (`answer.final_ruling.revert_rule_errors`). Each scenario now
walks the run-5 path up to the revert, asserts the refusal, and closes
the axis with the reviewer's own exits. Labels are mine:
  R5a «dictamen revivido»: a group ruled in an earlier phase, reopened
      by a readjust; the reviewer empties its ruling inside the new
      phase. Run 5: the admin reverted that phase and, after a second
      reverted phase, the IES held a ruling in force. Run 6: the revert
      is refused; «Aprobar» closes the group and the axis.
  R5b «reajuste incompleto sin dictamen»: a group ruled with its
      declared content incomplete, reopened by a readjust, its ruling
      emptied inside the phase while a sibling keeps a ruling in force.
      Run 5: after the revert nobody could approve, rule or return it.
      Run 6: the revert is refused; «Aprobar» stays refused (incomplete)
      and «Dictaminar» closes it once the reviewer writes the ruling.
  R5c «cláusula viva» (evidence for the report): the «after the last
      approval» clause of `ruling_formalized` is still reachable under
      the new rule: a ruled group approved on a readjust, reopened again,
      ruled inside a phase that is reverted (allowed: nothing was in
      force at its start). With the clause the ruling is not in force;
      without it, it would be.
Run from the repo root:
TOX_PARALLEL_ENV=seedaudit6_repro5 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro5.py -q -p no:cacheprovider -s
"""
from unittest.mock import patch

from answer.final_ruling import (
    HAD_RULINGS_IN_FORCE, FinalRulingError, revert_final_ruling,
    start_final_ruling)
from answer.models import AResponse, GroupResponse, SpecialResponse
from answer.rulings import ruling_in_force, rulings_visible
from answer.services import set_init_value
from answer.test_flow_dead_ends import DeadEndTestCase
from flow.services import assign_auto_status


class Run5Repro(DeadEndTestCase):

    def ruled_close_g2(self):
        """O1 «No», O2 «Sí» with its A block declared; phase, G2 ruled,
        O2 and axis closed by ruling."""
        set_init_value(self.ies, self.o1, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        AResponse.objects.create(group_response=self.g2, question=self.aq2,
                                 selected_option=self.yes)
        assign_auto_status(self.ies, GroupResponse.objects.get(pk=self.g2.pk))
        self.fresh()
        start_final_ruling(self.reviewer, self.axis, 'Cerramos.')
        self.fresh()
        AResponse.objects.filter(group_response=self.g2).update(
            final_option=self.no)
        self.go(self.reviewer, self.g2, 'cp_ruled', 'Valor final.')
        self.go(self.reviewer, self.o2, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')

    def refused_revert(self):
        with self.assertRaises(FinalRulingError) as ctx:
            revert_final_ruling(self.admin, self.axis, 'Fue un error.')
        self.assertEqual(ctx.exception.args[0], [HAD_RULINGS_IN_FORCE])
        self.fresh()
        self.assertEqual(self.axis.status_id, 'cp_final_ruling')

    def test_r5a_revert_refused_then_approved(self):
        self.ruled_close_g2()
        self.go(self.ies, self.g2, 'cp_voluntary_readjust', 'Corregir.')
        start_final_ruling(self.reviewer, self.axis, 'Otra vez.')
        self.fresh()
        self.assertEqual(self.g2.status_id, 'cp_final_ruling')
        AResponse.objects.filter(group_response=self.g2).update(
            final_option=None)
        self.refused_revert()
        print('\n--- R5a revert refused; exits of G2:',
              {t: self.errors(self.reviewer, self.g2, t)
               for t in ('cp_approved', 'cp_ruled')})
        self.go(self.reviewer, self.g2, 'cp_approved')
        self.go(self.reviewer, self.o2, 'cp_approved')
        self.go(self.reviewer, self.axis, 'cp_approved')
        g2 = GroupResponse.objects.get(pk=self.g2.pk)
        self.assertEqual(self.axis.status_id, 'cp_approved')
        self.assertFalse(ruling_in_force(g2))
        self.assertFalse(rulings_visible(self.ies, g2))

    def test_r5b_revert_refused_then_ruled(self):
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'yes')
        # O1's A block declared, its special block left empty; O2 declared.
        AResponse.objects.create(group_response=self.ga, question=self.aq1,
                                 selected_option=self.yes)
        AResponse.objects.create(group_response=self.g2, question=self.aq2,
                                 selected_option=self.yes)
        self.fresh()
        start_final_ruling(self.reviewer, self.axis, 'Cerramos.')
        self.fresh()
        SpecialResponse.objects.create(group_response=self.gs,
                                       question=self.sq, final_total=5,
                                       final_complying=3)
        AResponse.objects.filter(group_response=self.g2).update(
            final_option=self.no)
        self.go(self.reviewer, self.ga, 'cp_approved')
        self.go(self.reviewer, self.gs, 'cp_ruled', 'Valor final.')
        self.go(self.reviewer, self.o1, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.g2, 'cp_ruled', 'Valor final.')
        self.go(self.reviewer, self.o2, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')
        self.go(self.ies, self.gs, 'cp_voluntary_readjust', 'Corregir.')
        start_final_ruling(self.reviewer, self.axis, 'Otra vez.')
        SpecialResponse.objects.filter(group_response=self.gs).update(
            final_total=None, final_complying=None)
        self.refused_revert()
        errors = {t: self.errors(self.reviewer, self.gs, t)
                  for t in ('cp_approved', 'cp_ruled')}
        print('\n--- R5b revert refused; exits of GS before ruling:', errors)
        self.assertTrue(errors['cp_approved'])
        SpecialResponse.objects.filter(group_response=self.gs).update(
            final_total=5, final_complying=3)
        self.go(self.reviewer, self.gs, 'cp_ruled', 'Valor final.')
        self.go(self.reviewer, self.o1, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')
        self.assertEqual(self.axis.status_id, 'cp_ruled')
        gs = GroupResponse.objects.get(pk=self.gs.pk)
        self.assertTrue(ruling_in_force(gs))

    def test_r5c_after_approval_clause_is_live(self):
        self.ruled_close_g2()
        # Readjust answered by keeping the close with «Aprobar».
        self.go(self.ies, self.g2, 'cp_voluntary_readjust', 'Corregir.')
        self.go(self.reviewer, self.g2, 'cp_approved')
        self.go(self.reviewer, self.o2, 'cp_approved')
        self.go(self.reviewer, self.axis, 'cp_approved')
        # Reopened again; a phase where only a ruling is written, reverted.
        self.go(self.ies, self.g2, 'cp_voluntary_readjust', 'Otra vez.')
        start_final_ruling(self.reviewer, self.axis, 'Dictaminemos.')
        AResponse.objects.filter(group_response=self.g2).update(
            final_option=self.no)
        revert_final_ruling(self.admin, self.axis, 'Fue un error.')
        g2 = GroupResponse.objects.get(pk=self.g2.pk)
        self.assertEqual(g2.status_id, 'cp_voluntary_readjust')
        self.assertFalse(ruling_in_force(g2))
        with patch('answer.rulings._clearing_statuses', return_value=set()):
            g2 = GroupResponse.objects.get(pk=self.g2.pk)
            without_clause = ruling_in_force(g2)
        print('\n--- R5c in force without the approval clause:',
              without_clause)
        self.assertTrue(without_clause)
