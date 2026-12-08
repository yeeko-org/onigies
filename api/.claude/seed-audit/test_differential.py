"""Differential check (run 2, HEAD 7329bcc; run 4 adds the group's
ruled_hist bit, written as a FlowEvent to cp_ruled, and drops the PATCH
clearing a ruling; run 6 checks the revert refusal where the model has
ruled_hist (`Tree.revert_allowed`); run 5 reads ruled_hist back with
`answer.rulings.ruling_formalized` and the ruling bit with
`group_has_ruling` (only a ruling that differs from the declared value),
writes rulings that leave the granted values complete, and approves
inside the reverted phase only a complete group, as «Aprobar» now
requires):
the abstract cp model
(cp_model.py) against the real engine on the TEST database. For states
sampled by random walks on the model (all move kinds: menu, save, init
yes/partial/no, rule, final ruling start, start+revert macro, admin
valve) plus the states around every trap of an exploration, it forces
the statuses, initial answers, content completeness and rulings into the
DB and compares, move by move:
- validate_transition (every NEXT target, both roles) vs model.validate
  (now with axis_without_rulings, flag-based closed axis / adjustment)
- execute_transition effects (statuses AND ruling bits) vs model.apply
- set_init_value errors/effects for 'yes', 'partial' and 'no'
- user_can_edit_flow_content / user_can_edit_rulings
- assign_auto_status (on_save chain) vs model.assign_auto
- the real GroupResponse PATCH (HTTP) on the A-question groups: 200/403
  parity with the model's content permission, and its effects (on_save
  chain + the serializer clearing a ruling when the declared value
  changes)
- start_final_ruling effects; start -> one approval -> revert (statuses
  back); start -> rulings/approval in the phase -> revert vs the model's
  start+revert macro (statuses and ruling bits)
- validate_admin_transition vs the model's valve
Env: WALKS (default 160), FINAL=1 (trap states of the final world),
REVERT=1 (trap states of the revert world), SHARD=k/N (check only the
k-th of N slices of the deterministic sample; run N processes with
distinct TOX_PARALLEL_ENV).
Run from the repo root:
TOX_PARALLEL_ENV=seedaudit3 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_differential.py -q -p no:cacheprovider -s
"""
import os
import random
import sys
from collections import Counter
from datetime import timedelta

from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, ADMIN_TARGETS  # noqa: E402
from catalog import NEXT  # noqa: E402

from answer.final_ruling import (  # noqa: E402
    HAD_RULINGS_IN_FORCE, FinalRulingError, revert_final_ruling,
    start_final_ruling)
from answer.models import (AResponse, GroupResponse,  # noqa: E402
                           ObservableResponse, SpecialResponse)
from answer.rulings import group_has_ruling, ruling_formalized  # noqa
from answer.services import InitValueError, set_init_value  # noqa: E402
from django.contrib.contenttypes.models import ContentType  # noqa: E402

from flow.models import FlowEvent, Status  # noqa: E402
from flow.permissions import (user_can_edit_flow_content,  # noqa: E402
                              user_can_edit_rulings)
from flow.seed import seed_flow  # noqa: E402
from flow.services import (assign_auto_status, execute_transition,  # noqa
                           validate_admin_transition, validate_transition)
from ies.models import Institution, Period, User  # noqa: E402
from indicator.models import Axis, Component, Observable  # noqa: E402
from question.initial_data import InitQuestionTypes  # noqa: E402
from question.models import (AOption, AQuestion,  # noqa: E402
                             ObservableQuestionType, SpecialQuestion)
from survey.models import AxisValue  # noqa: E402


class Rollback(Exception):
    pass


class DifferentialTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        InitQuestionTypes()
        cls.yes = AOption.objects.create(text='Sí', value=1)
        cls.no = AOption.objects.create(text='No', value=0)
        axis = Axis.objects.create(name='Eje 1', color='blue', order=1)
        comp = Component.objects.create(name='C1', axis=axis)
        cls.ob1 = Observable.objects.create(
            component=comp, number='1.1', order=1, name='O1',
            init_question='¿?')
        cls.ob2 = Observable.objects.create(
            component=comp, number='1.2', order=2, name='O2',
            init_question='¿?')
        cls.aq = [AQuestion.objects.create(observable=o, text='q', order=1)
                  for o in (cls.ob1, cls.ob2)]
        cls.sq = SpecialQuestion.objects.create(
            observable=cls.ob1, text='Proyectos')
        for o, types in ((cls.ob1, ('a_questions', 'special', 'population')),
                         (cls.ob2, ('a_questions',))):
            for t in types:
                ObservableQuestionType.objects.create(
                    observable=o, question_type_id=t)
        cls.period = Period.objects.create(
            year=2026, cp_open_at=timezone.now() - timedelta(days=1))
        cls.inst = Institution.objects.create(name='IES', acronym='IES')
        cls.survey = cls.inst.surveys.get(period=cls.period)
        type(cls.survey.general_package).objects.filter(
            pk=cls.survey.general_package.pk).update(status_id='gen_finished')
        cls.ies = User.objects.create_user('ies', password='x',
                                           institution=cls.inst)
        cls.rev = User.objects.create_user('rev', password='x',
                                           reviewer=True)
        cls.admin = User.objects.create_user('adm', password='x',
                                             is_staff=True)

    def setUp(self):
        self.tree = Tree([(2, True), (1, False)])
        av = AxisValue.objects.get(survey=self.survey)
        o1 = ObservableResponse.objects.get(axis_value=av,
                                            observable=self.ob1)
        o2 = ObservableResponse.objects.get(axis_value=av,
                                            observable=self.ob2)
        g = {(gr.observable_response_id, gr.question_type_id): gr
             for gr in GroupResponse.objects.all()}
        # node index -> (model class, pk, kind)
        # Same order as Tree.M: A, O1, G1a, G1b, G1p, O2, G2a
        self.nodes = [
            (AxisValue, av.pk, 'A'), (ObservableResponse, o1.pk, 'O'),
            (GroupResponse, g[(o1.pk, 'a_questions')].pk, 'a'),
            (GroupResponse, g[(o1.pk, 'special')].pk, 's'),
            (GroupResponse, g[(o1.pk, 'population')].pk, 'p'),
            (ObservableResponse, o2.pk, 'O'),
            (GroupResponse, g[(o2.pk, 'a_questions')].pk, 'a'),
        ]
        assert self.tree.M == ['A', 'O', 'G', 'G', 'G', 'O', 'G']
        assert self.tree.nocap == [False, False, False, False, True,
                                   False, False]
        self.aq_by_obs = {o1.pk: self.aq[0], o2.pk: self.aq[1]}
        self.mismatch = []
        self.coverage = Counter()

    # ---- DB <-> model --------------------------------------------------
    def obj(self, i):
        cls, pk, _ = self.nodes[i]
        return cls.objects.get(pk=pk)

    def write(self, s):
        group_ct = ContentType.objects.get_for_model(GroupResponse)
        FlowEvent.objects.all().delete()
        for i, (cls, pk, kind) in enumerate(self.nodes):
            cls.objects.filter(pk=pk).update(status_id=s[i][0])
            if cls is GroupResponse and s[i][3]:
                FlowEvent.objects.create(
                    content_type=group_ct, object_id=pk,
                    from_status_id='cp_final_ruling', to_status_id='cp_ruled',
                    user=self.rev, comment='historia')
            if kind == 'O':
                cls.objects.filter(pk=pk).update(init_answer=s[i][1])
            elif kind in ('a', 's'):
                g = GroupResponse.objects.get(pk=pk)
                complete, ruling = s[i][1], s[i][2]
                if kind == 'a':
                    AResponse.objects.filter(group_response=g).delete()
                    if complete or ruling:
                        AResponse.objects.create(
                            group_response=g,
                            question=self.aq_by_obs[g.observable_response_id],
                            selected_option=self.yes if complete else None,
                            final_option=self.no if ruling else None)
                else:
                    SpecialResponse.objects.filter(group_response=g).delete()
                    if complete or ruling:
                        SpecialResponse.objects.create(
                            group_response=g, question=self.sq,
                            total=5 if complete else None,
                            complying=3 if complete else None,
                            final_total=6 if ruling else None,
                            final_complying=3 if ruling else None)

    def read(self):
        """Statuses, plus the ruling and ruled_hist bits of every capture
        group."""
        out = []
        for cls, pk, kind in self.nodes:
            o = cls.objects.get(pk=pk)
            if kind in ('a', 's'):
                out.append((o.status_id, group_has_ruling(o),
                            ruling_formalized(o)))
            else:
                out.append(o.status_id)
        return out

    def model_view(self, s):
        out = []
        for i, (_, _, kind) in enumerate(self.nodes):
            if kind in ('a', 's'):
                out.append((s[i][0], bool(s[i][2]), bool(s[i][3])))
            else:
                out.append(s[i][0])
        return out

    def canon(self, view):
        """O1's two capture groups (nodes 2, 3) as a multiset: the model's
        canonical order is not the DB's after a move."""
        out = list(view)
        out[2:4] = sorted(out[2:4])
        return out

    def note(self, what, s, detail):
        self.mismatch.append((what, self.tree.show(s), detail))

    def rolled(self, fn):
        try:
            with transaction.atomic():
                fn()
                got = self.read()
                raise Rollback
        except Rollback:
            pass
        return got

    # ---- checks --------------------------------------------------------
    def users(self):
        return {'ies': self.ies, 'reviewer': self.rev}

    def check_state(self, s, effects=True):
        tree = self.tree
        self.write(s)
        st = tree.thaw(s)
        self.coverage['states'] += 1
        for i in range(tree.n):
            cur = s[i][0]
            for t in NEXT[cur]:
                target = Status.objects.get(name=t)
                for role, user in self.users().items():
                    obj = self.obj(i)
                    real = validate_transition(user, obj, target, 'motivo')
                    model = tree.validate(st, role, i, t)
                    self.coverage['validate'] += 1
                    if bool(real) != bool(model):
                        self.note('validate', s, (tree.name(i), cur, t, role,
                                                  real, model))
                    if effects and not model and not real:
                        ms = tree.thaw(s)
                        tree.apply(ms, i, t)
                        got = self.rolled(lambda: execute_transition(
                            user, self.obj(i), target, 'motivo'))
                        self.coverage['effect'] += 1
                        if got != self.model_view(ms):
                            self.note('effect', s, (tree.name(i), t, got,
                                                    self.model_view(ms)))
        # content and ruling permissions + on_save chain
        for gi in tree.groups:
            obj = self.obj(gi)
            real = user_can_edit_flow_content(self.ies, obj)
            if real != tree.can_edit_content(st, gi) and not tree.nocap[gi]:
                self.note('can_edit', s, (tree.name(gi), real))
            realr = user_can_edit_rulings(self.rev, obj)
            if realr != tree.can_edit_rulings(st, gi):
                self.note('can_rule', s, (tree.name(gi), realr))
            if real and effects:
                ms = tree.thaw(s)
                tree.assign_auto(ms, gi)
                got = self.rolled(lambda: assign_auto_status(
                    self.ies, self.obj(gi)))
                self.coverage['on_save'] += 1
                if got != self.model_view(ms):
                    self.note('on_save', s, (tree.name(gi), got,
                                             self.model_view(ms)))
        # the real PATCH on the A-question groups (nodes 2 and 6; node 2 is
        # an A group in the DB whichever capture group the model put there)
        if effects:
            for gi in (2, 6):
                _, pk, _ = self.nodes[gi]
                obj = self.obj(gi)
                url = reverse('group_response-detail', args=[pk])
                question = self.aq_by_obs[obj.observable_response_id]
                payload = {'a_responses': [
                    {'question': question.pk,
                     'selected_option': self.yes.pk}]}
                holder = {}

                def patch():
                    self.client.force_authenticate(self.ies)
                    holder['code'] = self.client.patch(
                        url, payload, format='json').status_code

                got = self.rolled(patch)
                allowed = tree.can_edit_content(st, gi)
                self.coverage['patch'] += 1
                if (holder['code'] == 200) != allowed:
                    self.note('patch_perm', s, (tree.name(gi),
                                                holder['code'], allowed))
                elif allowed:
                    ms = tree.thaw(s)
                    # run 4: an IES save never clears a ruling
                    ms[gi][1] = True
                    tree.assign_auto(ms, gi)
                    if got != self.model_view(ms):
                        self.note('patch_effect', s, (
                            tree.name(gi), got, self.model_view(ms)))
        # initial answer door
        for oi in tree.obs:
            for ans in ('yes', 'partial', 'no'):
                merr = tree.init_errors(st, oi, ans)
                try:
                    with transaction.atomic():
                        set_init_value(self.ies, self.obj(oi), ans)
                        got = self.read()
                        raise Rollback
                except InitValueError:
                    got = None
                except Rollback:
                    pass
                self.coverage[f'init_{ans}'] += 1
                if (got is None) != bool(merr):
                    self.note('init', s, (tree.name(oi), ans, got, merr))
                elif got is not None and effects:
                    ms = tree.thaw(s)
                    tree.init_effect(ms, oi, ans)
                    if self.canon(got) != self.canon(self.model_view(ms)):
                        self.note('init_effect', s,
                                  (tree.name(oi), ans, got,
                                   self.model_view(ms)))
        if s[0][0] == 'cp_final_ruling' or not effects:
            self.check_valve(s)
            return
        # final ruling start
        ms = tree.final_start(s)
        got = self.rolled(lambda: start_final_ruling(
            self.rev, self.obj(0), 'motivo'))
        self.coverage['final_start'] += 1
        if self.canon(got) != self.canon(self.model_view(ms)):
            self.note('final_start', s, (got, self.model_view(ms)))
        approved = Status.objects.get(name='cp_approved')
        # run 6: from a state with ruled_hist the revert is refused (the
        # model has no start+revert macro there); the engine must refuse
        # with the rule's message, whatever the phase did.
        if not tree.revert_allowed(s):
            def start_and_revert():
                start_final_ruling(self.rev, self.obj(0), 'motivo')
                revert_final_ruling(self.admin, self.obj(0), 'motivo')
            try:
                got = self.rolled(start_and_revert)
            except FinalRulingError as exc:
                got = exc.args[0]
            self.coverage['revert_refused'] += 1
            if got != [HAD_RULINGS_IN_FORCE]:
                self.note('revert_refused', s, got)
            if tree.revert_moves(s):
                self.note('revert_macro_refused', s, 'model offers macro')
            self.check_valve(s)
            return
        # start, one approval inside the phase, admin revert: every object
        # back where it was

        def approve_one_and_revert():
            start_final_ruling(self.rev, self.obj(0), 'motivo')
            for gi in tree.groups:
                # run 5: «Aprobar» needs the declared content complete
                if (self.obj(gi).status_id == 'cp_final_ruling'
                        and s[gi][1]):
                    execute_transition(self.rev, self.obj(gi), approved,
                                       'ok')
                    break
            revert_final_ruling(self.admin, self.obj(0), 'motivo')

        got = self.rolled(approve_one_and_revert)
        self.coverage['revert_status'] += 1
        if [x if isinstance(x, str) else x[0] for x in got] != \
                [x[0] for x in s]:
            self.note('revert', s, (got, self.model_view(s)))
        # start, then in the phase: the first moved capture group gets a
        # ruling, the second is approved, the rest untouched; revert. The
        # outcome must be one of the model's start+revert macro states.
        moved = [g for g in tree.moved_by_start(s)
                 if tree.M[g] == 'G' and not tree.nocap[g]]
        expected = tree.thaw(s)
        plan = {}
        for k, g in enumerate(moved[:2]):
            if k == 0:
                plan[g] = 'rule'
                expected[g][2] = True
            elif s[g][1]:
                plan[g] = 'approve'
                expected[g][2] = expected[g][3] = False

        def rulings_and_revert():
            start_final_ruling(self.rev, self.obj(0), 'motivo')
            for g, action in plan.items():
                obj = self.obj(g)
                if action == 'rule':
                    self.write_ruling(g)
                else:
                    execute_transition(self.rev, obj, approved, 'ok')
            revert_final_ruling(self.admin, self.obj(0), 'motivo')

        got = self.rolled(rulings_and_revert)
        self.coverage['revert_rulings'] += 1
        exp = tree.freeze(expected)
        macro = {m[3] for m in tree.revert_moves(s)} | {s}
        if got != self.model_view(expected):
            self.note('revert_rulings', s, (got, self.model_view(expected)))
        elif exp not in macro:
            self.note('revert_macro', s, tree.show(exp))
        self.check_valve(s)

    def write_ruling(self, g):
        _, pk, kind = self.nodes[g]
        grp = GroupResponse.objects.get(pk=pk)
        if kind == 'a':
            question = self.aq_by_obs[grp.observable_response_id]
            AResponse.objects.update_or_create(
                group_response=grp, question=question,
                defaults={'final_option': self.no})
        else:
            SpecialResponse.objects.update_or_create(
                group_response=grp, question=self.sq,
                defaults={'final_total': 6, 'final_complying': 3})

    def check_valve(self, s):
        tree = self.tree
        model_valve = {(m[2].split(':')[0], m[2].split('=>')[1])
                       for m in tree.admin_moves(s) if m[1] == 'valve'}
        for i in range(1, tree.n):
            for t in sorted(ADMIN_TARGETS | {'cp_final_ruling'}):
                target = Status.objects.get(name=t)
                real = validate_admin_transition(self.admin, self.obj(i),
                                                 target, 'motivo')
                model = (tree.name(i), t) in model_valve
                self.coverage['valve'] += 1
                if (not real) != model:
                    self.note('valve', s, (tree.name(i), s[i][0], t, real))

    def test_differential(self):
        import pickle
        path = os.environ.get(
            'SAMPLES', os.path.join(os.path.dirname(__file__),
                                    'out', 'diff_samples.pkl'))
        if not os.path.exists(path):
            from make_samples import build
            build(path)
        with open(path, 'rb') as fh:
            samples = pickle.load(fh)
        print(f'\nsampled {len(samples)} distinct states ({path})')
        shard = os.environ.get('SHARD')
        if shard:
            k, n = (int(x) for x in shard.split('/'))
            picked = [(j, x) for j, x in enumerate(samples) if j % n == k]
        else:
            picked = list(enumerate(samples))
        for j, s in picked:
            self.check_state(s, effects=(j % 2 == 0))
        kinds = {}
        for what, state, detail in self.mismatch:
            kinds.setdefault(what, []).append((state, detail))
        for what, rows in kinds.items():
            print(f'\n{what}: {len(rows)} mismatches')
            for state, detail in rows[:6]:
                print('   ', state)
                print('      ', detail)
        print(f'\ncoverage: {dict(self.coverage)}')
        print(f'\nTOTAL mismatches: {len(self.mismatch)} over '
              f'{len(picked)} states (shard {shard or "all"})')
