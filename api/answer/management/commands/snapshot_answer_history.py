"""
Línea base del historial de respuestas (django-reversion, adr-0034).

El historial solo fotografía las filas al cambiar el status de su grupo
u observable (`answer.history`); lo capturado antes de instalarlo no
tiene versión, y el primer cambio de cada fila se leería contra nada.
Este comando toma esa primera foto de todo lo que existe: una revisión
por grupo con sus respuestas tipadas y una por observable con su
respuesta inicial, sin persona usuaria y con el status actual como
comentario.

Idempotente: con `ignore_duplicates` una fila igual a su última versión
no agrega nada, así que una segunda corrida no escribe. Dry-run por
omisión; `--apply` persiste.
"""
from argparse import ArgumentParser

from django.core.management.base import BaseCommand
from django.db.models import Q

from answer.history import snapshot_rows, take_snapshot
from answer.models import (
    GroupResponse, ObservableResponse, TYPED_RESPONSE_MODELS)


class Command(BaseCommand):
    help = ("Toma la foto inicial del historial de respuestas (grupos y "
            "respuesta inicial). Sin --apply solo reporta.")

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            '--apply', action='store_true',
            help="Persiste las revisiones (por omisión solo simula).")

    def handle(self, *args, **options) -> None:
        apply_changes = options['apply']
        if not apply_changes:
            self.stdout.write(self.style.WARNING(
                "Modo simulación: no se escribirá nada. "
                "Usa --apply para persistir."))
        has_rows = Q()
        for related, _ in TYPED_RESPONSE_MODELS.values():
            has_rows |= Q(**{f'{related}__isnull': False})
        groups = (GroupResponse.objects.filter(has_rows).distinct()
                  .order_by('pk'))
        observables = ObservableResponse.objects.order_by('pk')
        for _, model in TYPED_RESPONSE_MODELS.values():
            self.stdout.write(
                f"  {model.__name__}: {model.objects.count()} filas")
        self.stdout.write(
            f"  Grupos con respuestas: {groups.count()} | "
            f"observables: {observables.count()}")
        if not apply_changes:
            return
        for obj in list(groups) + list(observables):
            take_snapshot(snapshot_rows(obj), None, obj.status_id or '')
        self.stdout.write(self.style.SUCCESS("Línea base tomada."))
