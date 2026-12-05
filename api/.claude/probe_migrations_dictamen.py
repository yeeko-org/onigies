"""Sonda desechable: las migraciones de la dictaminación final con datos.

Baja `answer` a 0008 y `question` a 0012 en la base de pruebas, siembra
filas con la forma vieja (booleano inicial, opción entera, porcentajes,
conteos enteros) y vuelve a subir. Comprueba lo que escribe cada paso y
que el UPDATE seguido del DROP COLUMN no choque en Postgres («pending
trigger events»). Desde `api/`:

    venv/bin/pytest api/.claude/probe_migrations_dictamen.py -q -p no:cacheprovider
"""
from decimal import Decimal

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

OLD = [('answer', '0008_technical_plans_in_plan_response'),
       ('question', '0012_alter_generalquestion_options')]
NEW = [('answer', '0009_final_ruling_and_cleanup'),
       ('question', '0013_aoption_decimal_and_partial')]


class DictamenMigrationProbe(TransactionTestCase):

    def migrate(self, targets):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        # Las demás apps, en su última migración: su estado histórico
        # debe tener las columnas que ya existen en la base.
        moved = {app for app, _ in targets}
        targets = targets + [
            node for node in executor.loader.graph.leaf_nodes()
            if node[0] not in moved and node[0] != 'reversion']
        executor.migrate(targets)
        return executor.loader.project_state(targets).apps

    def test_forward_with_data(self):
        old = self.migrate(OLD)
        AOption = old.get_model('question', 'AOption')
        AOption.objects.create(text='Sí', value=1)
        AOption.objects.create(text='No', value=0)
        Survey = old.get_model('survey', 'Survey')
        Institution = old.get_model('ies', 'Institution')
        Period = old.get_model('ies', 'Period')
        Axis = old.get_model('indicator', 'Axis')
        Component = old.get_model('indicator', 'Component')
        Observable = old.get_model('indicator', 'Observable')
        AxisValue = old.get_model('survey', 'AxisValue')
        ObservableResponse = old.get_model('answer', 'ObservableResponse')
        period = Period.objects.create(year=2026)
        institution = Institution.objects.create(
            name='X', acronym='X', is_test=False)
        survey = Survey.objects.create(institution=institution, period=period)
        axis = Axis.objects.create(name='E', color='blue', order=1)
        component = Component.objects.create(name='C', axis=axis)
        axis_value = AxisValue.objects.create(survey=survey, axis=axis)
        for number, value in (('1', True), ('2', False), ('3', None)):
            observable = Observable.objects.create(
                component=component, number=number, order=int(number),
                name=number)
            ObservableResponse.objects.create(
                survey=survey, observable=observable, axis_value=axis_value,
                value=value)

        new = self.migrate(NEW)
        AOption = new.get_model('question', 'AOption')
        self.assertEqual(
            sorted(AOption.objects.values_list('text', 'value')),
            [('No', Decimal('0.00')), ('Parcialmente', Decimal('0.50')),
             ('Sí', Decimal('1.00'))])
        ObservableResponse = new.get_model('answer', 'ObservableResponse')
        self.assertEqual(
            dict(ObservableResponse.objects.values_list(
                'observable__number', 'init_answer')),
            {'1': 'yes', '2': 'no', '3': None})
        # Re-correr el paso de datos no duplica la opción.
        self.migrate(OLD)
        new = self.migrate(NEW)
        self.assertEqual(new.get_model(
            'question', 'AOption').objects.count(), 3)
