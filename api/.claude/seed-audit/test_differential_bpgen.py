"""Differential check of the bp and gen models (bp_gen_model.Flat)
against the real engine on the TEST database (run 3, HEAD 2a01453).
For EVERY state the model reaches (gen: the union of the 'nolock' world,
a superset of what the server and the UI allow; bp: the regular world) it
forces the package and child statuses and the children's content into
the DB and compares:
- validate_transition (every NEXT target, both roles) vs Flat.validate
- execute_transition effects (propagation) vs Flat.apply
- gen: the real Survey PATCH (HTTP) changing one group's content, for
  complete True/False: 200/403 parity with the model's 'server' save
  (turn lock: package in the IES turn and the group content_editable)
  and the resulting statuses (on_save)
- bp: the real GoodPractice PATCH (HTTP, a content change keeping or
  breaking completeness): 200/403 parity with the model's edit and its
  on_save effect; user_can_edit_flow_content on the package vs the
  model's create condition
- validate_admin_transition vs the model's valve
Run from the repo root:
TOX_PARALLEL_ENV=seedaudit3_bpgen api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_differential_bpgen.py -q -p no:cacheprovider -s
"""
import sys
from collections import Counter

from django.db import transaction
from rest_framework.test import APITestCase

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from bp_gen_model import Flat  # noqa: E402
from catalog import NEXT  # noqa: E402
from explore import REGULAR, explore  # noqa: E402

from example.models import (Feature, FeatureGoodPractice,  # noqa: E402
                            FeatureOption, GoodPractice,
                            GoodPracticePackage)
from flow.models import Status  # noqa: E402
from flow.permissions import user_can_edit_flow_content  # noqa: E402
from flow.seed import seed_flow  # noqa: E402
from flow.services import (execute_transition,  # noqa: E402
                           validate_admin_transition, validate_transition)
from ies.models import Institution, Period, User  # noqa: E402
from indicator.models import Axis, GeneralGroup  # noqa: E402
from question.models import GeneralQuestion  # noqa: E402
from survey.models import (GeneralGroupResponse,  # noqa: E402
                           GeneralPackage, GeneralQuestionResponse)


class Rollback(Exception):
    pass


def rolled(fn, read):
    holder = {}
    try:
        with transaction.atomic():
            holder['ret'] = fn()
            holder['got'] = read()
            raise Rollback
    except Rollback:
        pass
    return holder.get('ret'), holder['got']


class Base(APITestCase):
    group = None

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        cls.period = Period.objects.create(year=2025)
        cls.groups = [
            GeneralGroup.objects.create(name=f'grupo_{k}',
                                        public_name=f'Grupo {k}', order=k)
            for k in (1, 2)]
        cls.questions = {
            g.name: [GeneralQuestion.objects.create(
                general_group=g, name=f'q_{g.name}_{j}', text='¿?',
                order=j) for j in (1, 2)]
            for g in cls.groups}
        cls.axis = Axis.objects.create(name='Eje', color='blue', order=1)
        cls.feature = Feature.objects.create(name='Criterio 1')
        cls.option = FeatureOption.objects.create(
            feature=cls.feature, name='Alto', value=3)
        cls.institution = Institution.objects.create(
            name='IES', acronym='IES')
        cls.survey = cls.institution.surveys.get(period=cls.period)
        cls.ies = User.objects.create_user(
            'ies', password='x', institution=cls.institution)
        cls.rev = User.objects.create_user('rev', password='x',
                                           reviewer=True)
        cls.admin = User.objects.create_user('adm', password='x',
                                             is_staff=True)

    def setUp(self):
        self.mismatch = []
        self.coverage = Counter()
        self.crashes = {}

    def users(self):
        return {'ies': self.ies, 'reviewer': self.rev}

    def note(self, what, state, detail):
        self.mismatch.append((what, self.model.show(state), detail))

    def report(self, n):
        kinds = {}
        for what, state, detail in self.mismatch:
            kinds.setdefault(what, []).append((state, detail))
        for what, rows in kinds.items():
            print(f'\n{self.group} {what}: {len(rows)} mismatches')
            for state, detail in rows[:6]:
                print('   ', state)
                print('      ', detail)
        print(f'\n{self.group} validate_transition raised (object level, '
              f'from, target -> error): {len(self.crashes)}')
        for key, err in sorted(self.crashes.items()):
            print('   ', key, '->', err)
        print(f'\n{self.group} coverage: {dict(self.coverage)}')
        print(f'{self.group} TOTAL mismatches: {len(self.mismatch)} over '
              f'{n} states')

    def check_transitions(self, state):
        root, kids = state
        kids_l = [list(k) for k in kids]
        objs = [self.root_obj()] + self.child_objs()
        for idx, obj in zip([None] + list(range(len(kids))), objs):
            cur = root if idx is None else kids[idx][0]
            for t in NEXT[cur]:
                target = Status.objects.get(name=t)
                for role, user in self.users().items():
                    obj.refresh_from_db()
                    model = self.model.validate(root, kids_l, role, idx, t)
                    try:
                        real = validate_transition(user, obj, target,
                                                   'motivo')
                    except AttributeError as exc:
                        # an entry rule run on a model it does not apply
                        # to; recorded apart (my label «crash»)
                        self.crashes[(type(obj).__name__, cur, t)] = (
                            f'{exc}; model says {model}')
                        continue
                    self.coverage['validate'] += 1
                    if bool(real) != bool(model):
                        self.note('validate', state,
                                  (idx, cur, t, role, real, model))
                    if not real and not model:
                        r2, k2 = self.model.apply(root, kids_l, idx, t)
                        exp = self.model.freeze(r2, k2)
                        _, got = rolled(lambda: execute_transition(
                            user, obj, target, 'motivo'), self.read)
                        self.coverage['effect'] += 1
                        if got != self.view(exp):
                            self.note('effect', state,
                                      (idx, t, got, self.view(exp)))
        model_valve = {(m[2].split(':')[0], m[2].split('=>')[1])
                       for m in self.model.moves(state, admin=True)
                       if m[1] == 'valve'}
        for k, obj in enumerate(self.child_objs()):
            for t in sorted(self.model.targets):
                obj.refresh_from_db()
                real = validate_admin_transition(
                    self.admin, obj, Status.objects.get(name=t), 'motivo')
                model = (f'C{k + 1}', t) in model_valve
                self.coverage['valve'] += 1
                if (not real) != model:
                    self.note('valve', state, (k, obj.status_id, t, real))


class GenDifferential(Base):
    group = 'gen'

    def root_obj(self):
        return GeneralPackage.objects.get(survey=self.survey)

    def child_objs(self):
        return [GeneralGroupResponse.objects.get(
            survey=self.survey, general_group=g) for g in self.groups]

    def write(self, state):
        root, kids = state
        GeneralPackage.objects.filter(survey=self.survey).update(
            status_id=root)
        GeneralQuestionResponse.objects.filter(survey=self.survey).delete()
        for g, (status, complete) in zip(self.groups, kids):
            GeneralGroupResponse.objects.filter(
                survey=self.survey, general_group=g).update(
                    status_id=status)
            q1, q2 = self.questions[g.name]
            GeneralQuestionResponse.objects.create(
                survey=self.survey, general_question=q1, value_integer=1)
            GeneralQuestionResponse.objects.create(
                survey=self.survey, general_question=q2,
                value_integer=2 if complete else None)

    def read(self):
        # the DB keeps group order; the model sorts, so compare sorted
        return [self.root_obj().status_id] + sorted(
            o.status_id for o in self.child_objs())

    def view(self, state):
        root, kids = state
        return [root] + sorted(k[0] for k in kids)

    def test_gen(self):
        self.model = Flat('gen', fixed_children=2, gen_save='server')
        nolock = Flat('gen', fixed_children=2, gen_save='nolock')
        res = explore(nolock, REGULAR)
        states = res['states']
        print(f'\ngen: {len(states)} states (nolock world)')
        for state in states:
            # write in the model's order: group k of the DB = kid k
            self.write(state)
            self.coverage['states'] += 1
            self.check_transitions(state)
            self.check_patch(state)
        self.report(len(states))
        self.assertEqual(self.mismatch, [])

    def check_patch(self, state):
        root, kids = state
        for k, (status, complete) in enumerate(kids):
            for target_complete in (True, False):
                q1, q2 = self.questions[self.groups[k].name]
                rows = [{'general_question': q1.pk, 'value_integer': 7}]
                rows.append({'general_question': q2.pk,
                             'value_integer': 8 if target_complete
                             else None})
                allowed = any(
                    m[1] == 'save'
                    and m[2].startswith(f'C{k + 1}:save(complete='
                                        f'{target_complete})')
                    for m in self.model.moves(state, admin=False))

                def patch():
                    self.client.force_authenticate(self.ies)
                    r = self.client.patch(
                        f'/api/survey/{self.survey.pk}/',
                        {'question_responses': rows}, format='json')
                    self.client.force_authenticate(None)
                    return r.status_code

                code, got = rolled(patch, self.read)
                self.coverage['patch'] += 1
                if (code == 200) != allowed:
                    self.note('patch_perm', state, (k, target_complete,
                                                    code, allowed))
                elif allowed:
                    k2 = self.model.save_child(
                        [list(x) for x in kids], k, target_complete)
                    exp = self.model.freeze(root, k2)
                    if got != self.view(exp):
                        self.note('patch_effect', state,
                                  (k, target_complete, got,
                                   self.view(exp)))


class BpDifferential(Base):
    group = 'bp'

    def root_obj(self):
        return GoodPracticePackage.objects.get(survey=self.survey)

    def child_objs(self):
        return list(GoodPractice.objects.filter(
            package__survey=self.survey).order_by('pk'))

    def write(self, state):
        root, kids = state
        package = self.root_obj()
        GoodPracticePackage.objects.filter(pk=package.pk).update(
            status_id=root)
        GoodPractice.objects.filter(package=package).delete()
        for k, (status, complete) in enumerate(kids):
            practice = GoodPractice.objects.create(
                package=package, name=f'P{k}', axis=self.axis,
                description='d' if complete else '', results='r',
                start_year=2020, end_year=2021)
            GoodPractice.objects.filter(pk=practice.pk).update(
                status_id=status)
            FeatureGoodPractice.objects.filter(
                good_practice=practice).update(
                    has_attribute=True, final_option=self.option)

    def read(self):
        return [self.root_obj().status_id] + sorted(
            o.status_id for o in self.child_objs())

    def view(self, state):
        root, kids = state
        return [root] + sorted(k[0] for k in kids)

    def test_bp(self):
        self.model = Flat('bp', max_children=2)
        res = explore(self.model, REGULAR)
        states = res['states']
        print(f'\nbp: {len(states)} states')
        for state in states:
            self.write(state)
            self.coverage['states'] += 1
            self.check_transitions(state)
            self.check_writes(state)
        self.report(len(states))
        self.assertEqual(self.mismatch, [])

    def check_writes(self, state):
        root, kids = state
        moves = self.model.moves(state, admin=False)
        # the model's create condition without its 2-practice cap
        from catalog import flag, role
        can_create = role(root) == 'ies' and flag(root, 'edit')
        real = user_can_edit_flow_content(self.ies, self.root_obj())
        self.coverage['create_perm'] += 1
        if real != can_create:
            self.note('create_perm', state, (real, can_create))
        for k, obj in enumerate(self.child_objs()):
            for target_complete in (True, False):
                allowed = any(
                    m[1] == 'edit'
                    and m[2].startswith(f'C{k + 1}:edit(complete='
                                        f'{target_complete})')
                    for m in moves)
                payload = {'description': 'd2' if target_complete else ''}
                if not target_complete and not kids[k][1]:
                    payload = {'results': 'r2'}    # change, stays incomplete

                def patch():
                    self.client.force_authenticate(self.ies)
                    r = self.client.patch(f'/api/good_practice/{obj.pk}/',
                                          payload, format='json')
                    self.client.force_authenticate(None)
                    return r.status_code

                code, got = rolled(patch, self.read)
                self.coverage['patch'] += 1
                if (code == 200) != allowed:
                    self.note('patch_perm', state, (k, target_complete,
                                                    code, allowed))
                elif allowed:
                    k2 = self.model.save_child(
                        [list(x) for x in kids], k, target_complete)
                    if got != [root] + sorted(x[0] for x in k2):
                        self.note('patch_effect', state,
                                  (k, target_complete, got, k2))
