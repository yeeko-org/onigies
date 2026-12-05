"""Vuelca el catálogo de status del seed al fixture de Vitest."""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from flow.seed import catalog_rows

FIXTURE_PATH = (Path(settings.BASE_DIR).parent / 'nuxt' / 'tests' / 'unit'
                / 'fixtures' / 'flow_catalog.json')


def render_catalog() -> str:
    """El fixture tal como se escribe: estable para que el diff solo
    muestre cambios del seed."""
    return json.dumps(catalog_rows(), ensure_ascii=False, indent=2) + '\n'


class Command(BaseCommand):
    help = ("Escribe el catálogo de status de flow/seed.py en "
            "nuxt/tests/unit/fixtures/flow_catalog.json (no toca la base).")

    def handle(self, *args, **options) -> None:
        FIXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE_PATH.write_text(render_catalog(), encoding='utf-8')
        self.stdout.write(self.style.SUCCESS(
            f'Catálogo escrito en {FIXTURE_PATH}'))
