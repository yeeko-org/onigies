"""El catálogo que leen las pruebas de Vitest sale del seed, nunca a mano."""
from django.test import TestCase

from flow.management.commands.dump_flow_catalog import (
    FIXTURE_PATH, render_catalog)
from flow.models import Status
from flow.seed import catalog_rows, seed_flow
from flow.serializers import StatusSerializer

STALE = ('El fixture de Vitest no coincide con flow/seed.py; corre '
         '`python manage.py dump_flow_catalog` y súbelo con el cambio.')


class CatalogFixtureTests(TestCase):

    def test_fixture_matches_seed_and_api(self):
        self.assertTrue(FIXTURE_PATH.exists(), STALE)
        self.assertEqual(
            FIXTURE_PATH.read_text(encoding='utf-8'), render_catalog(),
            STALE)
        # Y tiene la forma de `GET /flow/statuses/`: lo que el seed deja en
        # la base, serializado, es lo mismo que el volcado.
        seed_flow()
        served = StatusSerializer(
            Status.objects.order_by('group', 'order'), many=True).data
        dumped = catalog_rows()
        self.assertEqual([row['name'] for row in served],
                         [row['name'] for row in dumped])
        for api_row, dump_row in zip(served, dumped):
            api_row = dict(api_row)
            api_row.pop('admin_targets')
            api_row['applicable_models'] = sorted(
                list(pair) for pair in api_row['applicable_models'])
            self.assertEqual(api_row, dump_row, dump_row['name'])
