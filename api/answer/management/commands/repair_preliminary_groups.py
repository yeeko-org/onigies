"""
Saca a los bloques de preguntas de la revisión preliminar.

«En revisión preliminar» (`cp_partial`) y «Preliminar aprobado»
(`cp_partial_approved`) aplican solo al observable desde 2026-12-05;
antes también a cada `GroupResponse`, y en producción hay bloques en esos
status. Este comando los lista y, con `--apply`, devuelve a la captura
(`cp_filling`) los que se pueden mover sin decidir nada:

- Solo con el eje del lado de la IES y sin cerrar. Con el eje en turno
  de la revisión, un bloque en captura debajo de un observable que la
  revisión debe resolver la deja sin salida; con el eje cerrado no hay
  ronda que lo reciba. Esos casos se listan y no se tocan: requieren
  decisión.
- Si el observable queda en un status de la revisión que declara
  `on_save` («En revisión preliminar», «Completado», «Ajustes
  atendidos»), recibe ese `on_save`, como si la IES hubiera editado el
  bloque: un observable marcado no puede llevar un bloque en captura. El
  eje no se mueve.

Cada cambio queda como evento de dominio (`FlowEvent.kind`) firmado por
la cuenta de `--user`, con el motivo en el comentario. No envía correos.
Re-ejecutable: una segunda corrida ya no encuentra esos bloques.
Dry-run por omisión; `--apply` persiste.
"""
from argparse import ArgumentParser

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from answer.models import GroupResponse
from flow.models import KIND_DOMAIN, Status
from flow.services import record_status
from ies.models import User

PRELIMINARY = ('cp_partial', 'cp_partial_approved')
CAPTURE = 'cp_filling'
REASON = ('Ajuste de datos: la revisión preliminar ya solo se pide sobre '
          'el observable completo, no sobre cada bloque de preguntas; el '
          'bloque vuelve a «En llenado».')


def axis_case(axis_status: Status) -> str:
    """Dónde está el eje: `ies` (se mueve), `reviewer` o `closed`."""
    if axis_status.is_public or axis_status.role is None:
        return 'closed'
    return axis_status.role


class Command(BaseCommand):
    help = ("Devuelve a «En llenado» los bloques de preguntas que quedaron "
            "en revisión preliminar (status que ya es solo del "
            "observable). Sin --apply solo reporta.")

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            '--apply', action='store_true',
            help="Persiste los cambios (por omisión solo simula).")
        parser.add_argument(
            '--user', type=int,
            help="Id de la cuenta que firma los eventos; obligatorio con "
                 "--apply.")

    def handle(self, *args, **options) -> None:
        apply_changes = options['apply']
        user = None
        if apply_changes:
            if options['user'] is None:
                raise CommandError("--apply requiere --user <id>.")
            user = User.objects.filter(pk=options['user']).first()
            if user is None:
                raise CommandError(f"No existe la cuenta {options['user']}.")
        else:
            self.stdout.write(self.style.WARNING(
                "Modo simulación: no se escribirá nada. "
                "Usa --apply --user <id> para persistir."))

        groups = (GroupResponse.objects
                  .filter(status_id__in=PRELIMINARY)
                  .select_related(
                      'status', 'question_type',
                      'observable_response__status',
                      'observable_response__observable',
                      'observable_response__axis_value__status',
                      'observable_response__survey__institution',
                      'observable_response__survey__period')
                  .order_by('observable_response__survey__institution_id',
                            'observable_response__observable__order',
                            'question_type__order'))
        totals = {'ies': 0, 'reviewer': 0, 'closed': 0, 'observables': 0}
        with transaction.atomic():
            capture = Status.objects.get(name=CAPTURE)
            touched = set()
            for group in groups:
                observable = group.observable_response
                case = axis_case(observable.axis_value.status)
                totals[case] += 1
                self.stdout.write(self.describe(group, case))
                if case != 'ies':
                    continue
                if apply_changes:
                    record_status(user, group, capture, REASON, KIND_DOMAIN)
                if observable.pk not in touched:
                    touched.add(observable.pk)
                    totals['observables'] += self.demote_observable(
                        user, observable, apply_changes)

        self.stdout.write(self.style.MIGRATE_HEADING("Totales"))
        self.stdout.write(
            f"  Bloques devueltos a «En llenado»: {totals['ies']}\n"
            f"  Observables que reciben su on_save: "
            f"{totals['observables']}\n"
            f"  Con el eje en turno de la revisión (no tocados): "
            f"{totals['reviewer']}\n"
            f"  Con el eje cerrado (no tocados): {totals['closed']}")
        if totals['reviewer'] or totals['closed']:
            self.stdout.write(self.style.WARNING(
                "  Los no tocados requieren decisión manual."))

    def demote_observable(self, user, observable, apply_changes: bool) -> int:
        """Aplica el `on_save` del observable si está en un status de la
        revisión; 1 si lo movió (o lo movería), 0 si no."""
        status = observable.status
        target = status.on_save
        if status.role != 'reviewer' or target is None:
            return 0
        self.stdout.write(
            f"    observable id={observable.pk}: {status.name} → "
            f"{target.name}")
        if apply_changes:
            record_status(user, observable, target, REASON, KIND_DOMAIN)
        return 1

    @staticmethod
    def describe(group, case: str) -> str:
        observable = group.observable_response
        survey = observable.survey
        verdict = {'ies': 'se mueve', 'reviewer': 'NO SE TOCA (revisión)',
                   'closed': 'NO SE TOCA (eje cerrado)'}[case]
        return (
            f"  {survey.institution.acronym} {survey.period.year} · "
            f"obs. {observable.observable.number} · "
            f"{group.question_type_id} · grupo id={group.pk} "
            f"{group.status_id} · observable {observable.status_id} · "
            f"eje {observable.axis_value.status_id} → {verdict}")
