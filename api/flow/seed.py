"""
Seed del catálogo de status del flujo de validación.

Cada status se declara completo en un solo StatusDef (textos, flags,
estética, prompts y diálogos de confirmación). Las relaciones del
grafo — transiciones (NEXT_STATUSES) y reglas padre-hijo
(VALID_CHILD_STATUSES) — viven aparte porque son aristas, no
atributos: juntas se leen como el board de Miró.

El seed es la fuente de verdad de TODOS los campos, incluidos color,
icon y priority: re-sembrar sobreescribe cualquier ajuste hecho en el
admin (el admin sirve para experimentar, no para persistir).
_validate() truena ante typos en el grafo antes de tocar la BD.

Idempotente: upsert por PK y reconstrucción de los M2M con .set().
"""
from dataclasses import dataclass, field

from django.contrib.contenttypes.models import ContentType

from flow.models import Status

# Labels de los modelos participantes (abreviados para las tablas).
P = "example.goodpracticepackage"     # GoodPracticePackage
GP = "example.goodpractice"           # GoodPractice
A = "survey.axisvalue"                # AxisValue
O = "answer.observableresponse"       # ObservableResponse
G = "answer.groupresponse"            # GroupResponse
GPK = "survey.generalpackage"         # GeneralPackage (raíz gen)
GEN = "survey.generalgroupresponse"   # GeneralGroupResponse (hijo gen)


@dataclass(frozen=True)
class StatusDef:
    """
    Definición completa de un status: una sola fuente por status.

    Flags: default (is_default), public (is_public),
    comment (comment_type=required), comment_opt (optional),
    up (propagates_up), down (propagates_down), edit (content_editable),
    rule (ruling_editable), protect (comment_protected),
    reviewed (review_started), clear (clears_rulings).
    Un diálogo en `confirm` implica requires_confirmation. `on_save`
    nombra el status al que pasa el objeto cuando la IES guarda su
    contenido estando en este (`Status.on_save`).
    """
    name: str
    public_name: str          # estado que muestra el chip
    action_name: str | None   # verbo del botón que transiciona HACIA él
    description: str          # tooltip del chip
    role: str | None = None   # ies / reviewer / None = terminal
    flags: set = field(default_factory=set)
    applies: list = field(default_factory=list)
    color: str = "grey"       # vuetify material color
    icon: str = "trip_origin"  # material symbol
    priority: int = 0         # mayor = más urgente, se muestra primero
    hint: str | None = None   # guía para quien tiene el turno (bajo el chip)
    hint_wait: str | None = None  # variante para el rol que espera
    comment_prompt: str | None = None  # rótulo de la caja de comentario
    confirm: tuple | None = None       # (título, cuerpo) del diálogo
    entry_rules: list = field(default_factory=list)
    on_save: str | None = None


S = StatusDef

# Escala de priority: 90s = correcciones pendientes, 70s-80s = turno de
# la revisión, 50s-60s = trabajo de la IES en curso, 30s-40s = latente,
# <=20 = cerrado. Colores: azul = captura, cian = completado esperando
# envío, morados = en revisión, naranja/ámbar = correcciones, teal =
# corregido, verde = aprobado, café = pausa/abandono y rechazo,
# gris azulado = cerrado neutro.
STATUSES = {
    "bp": [
        S("bp_draft", "Borrador", "Reabrir",
          "En captura. La IES edita libremente y marca cada práctica "
          "como completada antes de enviar el paquete.",
          role="ies", flags={"default", "down", "edit"},
          applies=[P, GP], color="blue", icon="edit_note", priority=50,
          hint="Edita tus buenas prácticas, marca cada una como "
               "completada y envía el paquete a revisión.",
          hint_wait="La institución está capturando sus buenas "
                    "prácticas; aún no envía el paquete.",
          confirm=("¿Reabrir lo descartado?",
                   "Vuelve a «Borrador»: podrás editarlo y enviarlo a "
                   "revisión con el paquete mientras el periodo siga "
                   "abierto.")),
        S("bp_completed", "Completada", "Marcar como completada",
          "La IES dio por terminada esta práctica; entrará a revisión "
          "cuando se envíe el paquete.",
          role="reviewer", flags={"edit"},
          applies=[GP], color="cyan", icon="task_alt", priority=60,
          hint="Práctica completada por la IES; en espera de que se "
               "envíe el paquete para revisarla.",
          hint_wait="Marcaste esta práctica como completada. Envía el "
                    "paquete cuando todas estén listas; si la modificas, "
                    "vuelve a «Borrador».",
          entry_rules=["practice_complete"], on_save="bp_draft"),
        S("bp_sent", "Enviado a revisión", "Enviar a revisión",
          "El paquete se envió; las prácticas están en revisión.",
          role="reviewer", flags={"comment_opt"},
          applies=[P], color="deep-purple", icon="send", priority=75,
          hint="Paquete en revisión. Dictamina cada práctica o "
               "solicita ajustes.",
          entry_rules=["has_active_practice"],
          hint_wait="Tu paquete está en revisión. Te avisaremos si se "
                    "requieren ajustes o cuando haya dictamen.",
          confirm=("¿De verdad quieres enviar a revisión las buenas "
                   "prácticas?",
                   "Una vez enviadas, no podrás realizar "
                   "modificaciones ni agregar nuevas.")),
        S("bp_adjusted", "Ajustes atendidos",
          "Marcar ajustes como atendidos",
          "La IES incorporó las correcciones; la práctica espera una "
          "nueva revisión.",
          role="reviewer", flags={"edit", "comment_opt"},
          applies=[GP], color="teal", icon="published_with_changes",
          priority=80,
          hint="Ajustes incorporados; en espera de nueva revisión.",
          hint_wait="Marcaste los ajustes como atendidos. Reenvía el "
                    "paquete para una nueva revisión; si la modificas, "
                    "vuelve a «Requiere ajustes».",
          comment_prompt="Si gustas, describe a la persona revisora "
                         "los ajustes que realizaste.",
          entry_rules=["practice_complete"], on_save="bp_need_changes"),
        S("bp_resent", "Reenviado a revisión", "Reenviar a revisión",
          "El paquete se reenvió con los ajustes incorporados.",
          role="reviewer", flags={"comment_opt"},
          applies=[P], color="indigo", icon="forward_to_inbox",
          priority=78,
          hint="Paquete reenviado con ajustes. Continúa la revisión.",
          entry_rules=["has_active_practice"],
          hint_wait="Reenviaste el paquete con tus ajustes; la "
                    "revisión está en curso.",
          confirm=("¿Reenviar el paquete a revisión?",
                   "Asegúrate de haber atendido todas las "
                   "correcciones; no podrás modificar las prácticas "
                   "durante la revisión.")),
        S("bp_for_ruling", "Recibida para dictamen",
          "Recibir para dictamen",
          "La práctica cumplió los criterios y pasa a la etapa de "
          "dictamen.",
          role=None, flags={"public", "comment_opt"},
          applies=[GP], color="green", icon="verified", priority=30,
          hint="Práctica recibida para dictamen. Sin acciones "
               "pendientes aquí.",
          comment_prompt="Si gustas, agrega un mensaje para la "
                         "institución.",
          entry_rules=["features_rated"]),
        S("bp_finished", "Finalizado", "Finalizar",
          "La revisión del paquete concluyó; sin acciones pendientes.",
          role=None, applies=[P], color="green-darken-2",
          icon="sports_score", priority=10,
          hint="Revisión del paquete concluida."),
        S("bp_need_changes", "Requiere ajustes", "Solicitar ajustes",
          "La revisión solicitó correcciones para que la IES las "
          "atienda.",
          role="ies", flags={"comment", "edit", "reviewed"},
          applies=[P, GP], color="orange", icon="new_releases",
          priority=90,
          hint="La revisión solicitó correcciones. Ajusta las "
               "prácticas y reenvía el paquete.",
          hint_wait="En espera de que la institución atienda las "
                    "correcciones solicitadas."),
        S("bp_rejected", "No acreditada", "Marcar como no acreditada",
          "La práctica no cumplió los criterios mínimos de la "
          "convocatoria.",
          role=None, flags={"comment"},
          applies=[GP], color="brown", icon="unpublished", priority=20,
          hint="No pasó los filtros mínimos de la convocatoria.",
          comment_prompt="Explica a la institución por qué la "
                         "práctica no fue acreditada.",
          confirm=("¿Marcar esta práctica como no acreditada?",
                   "La práctica quedará fuera del dictamen; esta "
                   "decisión no podrá deshacerse desde la "
                   "plataforma.")),
        S("bp_discarded", "Descartada", "Descartar",
          "Descartado por la IES: no entra a la revisión. En el envío "
          "completo significa que la institución optó por no reportar "
          "buenas prácticas (reabrible mientras el periodo siga "
          "abierto).",
          role="ies", flags={"down"},
          applies=[P, GP], color="brown", icon="do_not_disturb_on",
          priority=15,
          hint="Descartado; no entra a la revisión. Mientras el periodo "
               "siga abierto, puedes reabrirlo para cambiar tu respuesta.",
          hint_wait="La institución lo descartó; no entra a la "
                    "revisión.",
          confirm=("¿Confirmas el descarte?",
                   "Lo descartado no entra a la revisión: si es el "
                   "paquete completo, tu institución no reportará buenas "
                   "prácticas; si es una práctica, el paquete se envía "
                   "sin ella. Mientras el periodo siga abierto, podrás "
                   "reabrirlo.")),
    ],
    "cp": [
        S("cp_pre_start", "Por iniciar", None,
          "Aún no hay respuestas capturadas.",
          role="ies", flags={"default", "edit"},
          applies=[A, O, G], color="grey-darken-1",
          icon="hourglass_empty", priority=35,
          hint="Comienza a capturar las respuestas; cada bloque de "
               "preguntas se guarda con su propio botón.",
          hint_wait="La institución aún no comienza a capturar estas "
                    "respuestas.",
          on_save="cp_filling"),
        S("cp_filling", "En llenado", None,
          "La IES está capturando estas respuestas.",
          role="ies", flags={"up", "edit"},
          applies=[A, O, G], color="blue", icon="edit_note",
          priority=50,
          hint="Continúa la captura y marca cada respuesta como "
               "completada cuando esté lista.",
          hint_wait="La institución está capturando estas "
                    "respuestas."),
        S("cp_completed", "Completado", "Marcar como completado",
          "La IES dio por terminada la respuesta; entrará a revisión "
          "cuando se envíe el eje.",
          role="reviewer", flags={"edit"},
          applies=[O, G], color="cyan", icon="task_alt", priority=60,
          hint="Respuesta completada por la institución: apruébala "
               "o solicita ajustes. Si el eje aún no se envía, podrás "
               "hacerlo cuando la institución lo envíe.",
          hint_wait="Marcaste esta respuesta como completada. Se "
                    "revisará cuando envíes el eje; si la modificas, "
                    "vuelve a «En llenado».",
          on_save="cp_filling"),
        S("cp_sent", "Enviado a revisión", "Enviar a revisión",
          "El eje se envió; sus respuestas están en revisión.",
          role="reviewer", flags={"comment_opt"},
          applies=[A], color="deep-purple", icon="send", priority=75,
          hint="Eje enviado. Inicia la revisión para aprobar sus "
               "respuestas o solicitar ajustes.",
          hint_wait="Enviaste el eje a revisión. Te avisaremos cuando "
                    "la revisión inicie.",
          confirm=("¿Enviar el eje a revisión?",
                   "Una vez enviado no podrás modificar sus "
                   "respuestas mientras esté en revisión; solo podrás "
                   "corregirlas si la revisión te solicita ajustes.")),
        S("cp_in_review", "En revisión", "Iniciar revisión",
          "La revisión del eje está en curso.",
          role="reviewer", applies=[A], color="purple",
          icon="fact_check", priority=72,
          hint="Revisión en curso. Aprueba cada respuesta o solicita "
               "ajustes.",
          hint_wait="Tu eje está siendo revisado. Te avisaremos si "
                    "se requieren ajustes."),
        S("cp_need_changes", "Requiere ajustes", "Solicitar ajustes",
          "La revisión solicitó correcciones para que la IES las "
          "atienda.",
          role="ies", flags={"comment", "edit", "reviewed"},
          applies=[A, O, G], color="orange", icon="new_releases",
          priority=90,
          hint="La revisión solicitó correcciones. Atiende los "
               "señalamientos y reenvía el eje.",
          hint_wait="En espera de que la institución atienda las "
                    "correcciones solicitadas.",
          entry_rules=["nothing_ruled_in_axis"],
          on_save="cp_in_adjustment"),
        S("cp_in_adjustment", "En ajustes", "Iniciar ajustes",
          "La IES está capturando las correcciones solicitadas.",
          role="ies", flags={"up", "edit", "reviewed"},
          applies=[A, O, G], color="amber", icon="construction",
          priority=70,
          hint="Estás atendiendo las correcciones: marca cada respuesta "
               "corregida como «Ajustes atendidos» y, al terminar, "
               "reenvía el eje.",
          hint_wait="La institución está capturando las correcciones "
                    "solicitadas.",
          entry_rules=["reopen_approved_group"]),
        S("cp_adjusted", "Ajustes atendidos",
          "Marcar ajustes como atendidos",
          "La IES incorporó las correcciones; la respuesta espera "
          "una nueva revisión.",
          role="reviewer", flags={"edit", "comment_opt", "reviewed"},
          applies=[O, G], color="teal", icon="published_with_changes",
          priority=80,
          hint="Ajustes incorporados; en espera de nueva revisión.",
          hint_wait="Marcaste los ajustes como atendidos. Reenvía el "
                    "eje para una nueva revisión; si la modificas, "
                    "vuelve a «En ajustes».",
          comment_prompt="Si gustas, describe a la persona revisora "
                         "los ajustes que realizaste.",
          on_save="cp_in_adjustment"),
        S("cp_resent", "Reenviado a revisión", "Reenviar a revisión",
          "El eje se reenvió con los ajustes incorporados.",
          role="reviewer", flags={"comment_opt"},
          applies=[A], color="indigo", icon="forward_to_inbox",
          priority=78,
          hint="Eje reenviado con ajustes. Continúa la revisión.",
          hint_wait="Reenviaste el eje con tus ajustes; la revisión "
                    "está en curso.",
          confirm=("¿Reenviar el eje a revisión?",
                   "Asegúrate de haber atendido todas las "
                   "correcciones solicitadas.")),
        S("cp_postponed", "Pospuesta", "Posponer",
          "La IES decidió responder esto más adelante.",
          role="ies", flags={"edit"}, applies=[O, G],
          color="brown-lighten-1", icon="snooze", priority=40,
          hint="Respuesta pospuesta. Retómala y márcala como completada "
               "antes del cierre del periodo.",
          hint_wait="La institución pospuso esta respuesta."),
        # Solo se pide a mano sobre un grupo, y solo con el eje cerrado;
        # sube al observable y al eje por propagación (entry_rules).
        S("cp_voluntary_readjust", "Reajuste solicitado",
          "Solicitar reajuste",
          "La IES pidió reabrir una respuesta ya cerrada (aprobada o "
          "resuelta por dictamen); la revisión decide si la devuelve para "
          "ajustes, mantiene el cierre o corrige el valor final.",
          role="reviewer", flags={"comment", "up", "reviewed"},
          applies=[A, O, G], color="pink", icon="lock_open",
          priority=85,
          hint="La IES pidió reabrir esta respuesta. Devuélvela "
               "solicitando ajustes (bloque, observable y eje, en ese "
               "orden) o mantén el cierre anterior. Mientras algún bloque "
               "del eje conserve un dictamen vigente, el eje no se "
               "devuelve: mantén el cierre, aprueba lo declarado en ese "
               "bloque (se descarta su dictamen) o inicia de nuevo la "
               "dictaminación final para corregirlo.",
          hint_wait="Pediste reabrir esta respuesta. La revisión decidirá "
                    "si te la devuelve para ajustes, mantiene el cierre o "
                    "corrige el valor final en una nueva dictaminación.",
          comment_prompt="Explica qué necesitas corregir y por qué "
                         "pides reabrir la respuesta.",
          entry_rules=["readjust_closed_axis"]),
        # Solo del observable: va a revisión con unos bloques
        # completados y otros pospuestos, y se revisa con el eje enviado,
        # como todo lo demás. Modificar uno de sus bloques cancela la
        # solicitud (`on_save`).
        S("cp_partial", "En revisión preliminar",
          "Pedir revisión preliminar",
          "La institución manda este observable a revisión con unos "
          "bloques de preguntas completados y otros pospuestos; se "
          "revisa cuando se envíe el eje.",
          role="reviewer", flags={"comment", "reviewed"},
          applies=[O], color="lime-darken-2", icon="rule",
          priority=65,
          hint="Observable con bloques completados y otros pospuestos. "
               "Con el eje en revisión, revisa los bloques completados; "
               "luego aprueba lo entregado o solicita ajustes. Si todos "
               "sus bloques quedan aprobados, puedes aprobar el "
               "observable directamente.",
          hint_wait="Pediste la revisión preliminar de este observable: "
                    "sus bloques completados se revisarán cuando envíes "
                    "el eje. Si modificas uno de sus bloques, la solicitud "
                    "se cancela y el observable vuelve a «En llenado».",
          comment_prompt="Explica qué bloques de preguntas están listos y "
                         "por qué pospones los demás.",
          entry_rules=["has_postponed_group"],
          on_save="cp_filling"),
        S("cp_partial_approved", "Preliminar aprobado",
          "Aprobar respuestas preliminares",
          "La revisión aprobó los bloques completados de este observable; "
          "los pospuestos siguen pendientes de la institución.",
          role="ies", flags={"edit", "reviewed"},
          applies=[O], color="light-green",
          icon="incomplete_circle", priority=55,
          hint="La revisión aprobó los bloques completados de este "
               "observable. Completa los pospuestos y marca el observable "
               "como completado antes de reenviar el eje.",
          hint_wait="En espera de que la institución complete los bloques "
                    "pospuestos de este observable."),
        # Fase por eje. Ninguna arista llega
        # aquí: se entra solo por la acción de dominio
        # (`answer.final_ruling`), que mueve también a los hijos no
        # resueltos; `rule` abre los campos de dictamen.
        S("cp_final_ruling", "En dictaminación final",
          "Iniciar dictaminación final",
          "La revisión está fijando el valor final de las respuestas "
          "que lo requieren, para cerrar el eje y que pueda publicarse "
          "la información.",
          role="reviewer",
          flags={"comment", "rule", "protect", "reviewed"},
          applies=[A, O, G], color="blue", icon="rate_review",
          priority=74,
          hint="Dictaminación final en curso. Fija el valor final solo "
               "donde no coincida con lo declarado; aprueba lo que esté "
               "bien o resuelve el grupo por dictamen.",
          hint_wait="La revisión está terminando de resolver esta "
                    "respuesta para que pueda publicarse la información; "
                    "no necesitas hacer nada por ahora.",
          comment_prompt="Explica a la institución por qué se inicia la "
                         "dictaminación final de este eje.",
          confirm=("¿Iniciar la dictaminación final del eje?",
                   "Todas las respuestas del eje que no estén aprobadas, "
                   "resueltas o sin la medida pasarán a la dictaminación "
                   "final: la institución ya no podrá modificarlas y tú "
                   "fijarás su valor final donde haga falta. La "
                   "institución recibirá un correo con el motivo. Solo "
                   "administración puede revertirlo.")),
        S("cp_approved", "Aprobado", "Aprobar",
          "La respuesta fue validada por la revisión.",
          role="ies",
          flags={"public", "comment_opt", "reviewed", "clear"},
          applies=[A, O, G], color="green", icon="done_all",
          priority=10,
          hint="Aprobado. Si necesitas modificar un bloque de preguntas, "
               "solicita su reajuste desde el bloque; mientras el eje "
               "esté en ajustes, retómalo directamente.",
          hint_wait="Aprobado. La institución puede solicitar el "
                    "reajuste de un bloque de preguntas si lo necesita."),
        S("cp_ruled", "Resuelto por dictamen", "Dictaminar",
          "La revisión fijó el valor final de una o más respuestas; "
          "la información ya puede publicarse.",
          role="ies",
          flags={"public", "comment", "protect", "reviewed"},
          applies=[A, O, G], color="green-darken-2", icon="verified",
          priority=12,
          hint="Resuelto por dictamen. No te preocupes por no haberlo "
               "cerrado: la revisión terminó de resolverlo para que "
               "pueda publicarse la información. Si necesitas modificar "
               "un bloque de preguntas, puedes solicitar su reajuste "
               "desde el bloque; mientras conserve el dictamen no se te "
               "devolverá para capturarlo de nuevo: la revisión mantendrá "
               "el cierre, aprobará lo que declaraste o corregirá el "
               "valor final en una nueva dictaminación.",
          hint_wait="Resuelto por dictamen. La institución puede "
                    "solicitar el reajuste de un bloque de preguntas si "
                    "lo necesita.",
          comment_prompt="Explica a la institución qué valor final se "
                         "fijó y por qué.",
          confirm=("¿Resolver por dictamen?",
                   "Se fijará el valor final que capturaste en las "
                   "respuestas dictaminadas. La institución verá lo que "
                   "declaró junto al valor final."),
          entry_rules=["group_ruling_ready", "has_ruled_child"]),
        # Terminal por dominio, no por el motor: lo asigna
        # `answer.services.set_init_value` cuando la IES responde «No» a
        # la pregunta inicial, y lo revierte la misma vía. Vale cero en
        # el promedio y no se revisa; por eso no tiene next_statuses y
        # nadie lo alcanza desde el menú de transiciones.
        S("cp_not_present", "Sin la medida", None,
          "La IES declaró que no cuenta con la medida; la respuesta "
          "vale cero y no se revisa.",
          role=None, applies=[O, G], color="blue-grey", icon="block",
          priority=20,
          # Terminal: el mismo texto vale para la IES y para la
          # revisión (FlowStatusActions muestra `hint` a ambas).
          hint="La institución declaró que no cuenta con la medida; "
               "este observable no lleva preguntas ni revisión. La "
               "respuesta inicial puede cambiarse desde el observable "
               "mientras el eje esté en turno de la institución y no se "
               "haya cerrado.",
          hint_wait="La institución declaró que no cuenta con la "
                    "medida; este observable no lleva preguntas ni "
                    "revisión."),
    ],
    "gen": [
        S("gen_draft", "Borrador", None,
          "En captura. La IES edita las preguntas generales y marca "
          "cada grupo como completado antes de enviar.",
          role="ies", flags={"default", "edit"},
          applies=[GPK, GEN], color="blue", icon="edit_note",
          priority=50,
          hint="Edita las preguntas generales, marca cada grupo como "
               "completado y envía a revisión.",
          hint_wait="La institución está capturando sus preguntas "
                    "generales."),
        S("gen_completed", "Completado", "Marcar como completado",
          "La IES dio por terminado este grupo; entrará a revisión "
          "cuando se envíen las generales.",
          role="reviewer", flags={"edit"},
          applies=[GEN], color="cyan", icon="task_alt", priority=60,
          hint="Grupo completado por la IES; en espera de que se "
               "envíen las generales.",
          hint_wait="Marcaste este grupo como completado. Envía las "
                    "generales cuando todos estén listos; si lo "
                    "modificas, vuelve a «Borrador».",
          on_save="gen_draft"),
        S("gen_sent", "Enviado a revisión", "Enviar a revisión",
          "Las preguntas generales se enviaron; están en revisión.",
          role="reviewer", flags={"comment_opt"},
          applies=[GPK], color="deep-purple", icon="send", priority=75,
          hint="Preguntas generales en revisión. Aprueba cada grupo "
               "o solicita ajustes.",
          hint_wait="Tus preguntas generales están en revisión. Te "
                    "avisaremos si se requieren ajustes.",
          confirm=("¿Enviar las preguntas generales a revisión?",
                   "Una vez enviadas no podrás modificarlas hasta "
                   "que la revisión concluya o solicite ajustes.")),
        S("gen_need_changes", "Requiere ajustes", "Solicitar ajustes",
          "La revisión solicitó correcciones para que la IES las "
          "atienda.",
          role="ies", flags={"comment", "edit", "reviewed"},
          applies=[GPK, GEN], color="orange", icon="new_releases",
          priority=90,
          hint="La revisión solicitó correcciones. Ajusta y reenvía "
               "las preguntas generales.",
          hint_wait="En espera de que la institución atienda las "
                    "correcciones solicitadas."),
        S("gen_adjusted", "Ajustes atendidos",
          "Marcar ajustes como atendidos",
          "La IES incorporó las correcciones; el grupo espera una "
          "nueva revisión.",
          role="reviewer", flags={"edit", "comment_opt"},
          applies=[GEN], color="teal", icon="published_with_changes",
          priority=80,
          hint="Ajustes incorporados; en espera de nueva revisión.",
          hint_wait="Marcaste los ajustes como atendidos. Reenvía "
                    "las generales para una nueva revisión; si lo "
                    "modificas, vuelve a «Requiere ajustes».",
          comment_prompt="Si gustas, describe a la persona revisora "
                         "los ajustes que realizaste.",
          on_save="gen_need_changes"),
        S("gen_resent", "Reenviado a revisión", "Reenviar a revisión",
          "Las preguntas generales se reenviaron con los ajustes "
          "incorporados.",
          role="reviewer", flags={"comment_opt"},
          applies=[GPK], color="indigo", icon="forward_to_inbox",
          priority=78,
          hint="Preguntas generales reenviadas con ajustes. Continúa "
               "la revisión.",
          hint_wait="Reenviaste las preguntas generales; la revisión "
                    "está en curso.",
          confirm=("¿Reenviar las preguntas generales?",
                   "Asegúrate de haber atendido todas las "
                   "correcciones solicitadas.")),
        # gen_approved y gen_finished son terminales absolutos, sin
        # reapertura: los generales alimentan el arranque de cp y
        # modificarlos después invalidaría todo lo que depende de ellos.
        S("gen_approved", "Aprobado", "Aprobar",
          "El grupo fue validado por la revisión.",
          role=None, flags={"public", "comment_opt"},
          applies=[GEN], color="green", icon="done_all", priority=15,
          hint="Grupo aprobado; sin acciones pendientes.",
          comment_prompt="Si gustas, agrega un mensaje para la "
                         "institución."),
        S("gen_finished", "Finalizado", "Finalizar",
          "La revisión de las preguntas generales concluyó; sin "
          "acciones pendientes.",
          role=None, applies=[GPK], color="green-darken-2",
          icon="sports_score", priority=10,
          hint="Revisión de las preguntas generales concluida."),
    ],
}

# En las listas mixtas el motor filtra por applicable_models según el
# nivel del objeto; se anota a qué nivel aplica cada destino.
NEXT_STATUSES = {
    # Buenas prácticas — P = paquete, GP = práctica
    "bp_draft": ["bp_completed",        # GP
                 "bp_sent",             # P
                 "bp_discarded"],       # P y GP
    "bp_discarded": ["bp_draft"],
    "bp_completed": ["bp_need_changes", "bp_for_ruling", "bp_rejected"],
    "bp_adjusted": ["bp_need_changes", "bp_for_ruling", "bp_rejected"],
    "bp_need_changes": ["bp_adjusted",  # GP
                        "bp_resent",    # P
                        "bp_discarded"],  # P y GP
    "bp_sent": ["bp_finished", "bp_need_changes"],
    "bp_resent": ["bp_finished", "bp_need_changes"],
    # Cuestionario principal — A = eje, O/G = respuestas
    "cp_pre_start": ["cp_filling"],
    "cp_filling": ["cp_completed",      # O y G
                   "cp_sent",           # A
                   "cp_postponed",      # O y G
                   "cp_partial"],       # O
    "cp_completed": ["cp_approved", "cp_need_changes"],
    "cp_sent": ["cp_in_review"],
    "cp_in_review": ["cp_approved", "cp_need_changes"],
    "cp_adjusted": ["cp_approved", "cp_need_changes"],
    "cp_resent": ["cp_in_review"],
    "cp_postponed": ["cp_completed",    # O y G
                     "cp_partial"],     # O
    # Con el eje cerrado, la IES pide reajuste; con el eje abierto de su
    # lado retoma el grupo sin autorización (entry_rules de cada destino).
    "cp_approved": ["cp_voluntary_readjust",
                    "cp_in_adjustment"],  # G
    "cp_voluntary_readjust": ["cp_need_changes", "cp_approved",
                              "cp_ruled"],
    "cp_final_ruling": ["cp_approved", "cp_ruled"],
    "cp_ruled": ["cp_voluntary_readjust"],
    "cp_need_changes": ["cp_in_adjustment"],
    "cp_in_adjustment": ["cp_adjusted",   # O y G
                         "cp_resent",     # A
                         "cp_postponed"],  # O y G
    # «Aprobar» directo: cuando la IES ya completó lo que había pospuesto,
    # la regla de hijos de cp_approved lo decide.
    "cp_partial": ["cp_need_changes", "cp_partial_approved",
                   "cp_approved"],
    "cp_partial_approved": ["cp_completed", "cp_partial"],
    # Generales — GPK = paquete, GEN = grupo (espejo de bp)
    "gen_draft": ["gen_completed",      # GEN
                  "gen_sent"],          # GPK
    "gen_completed": ["gen_need_changes", "gen_approved"],
    "gen_adjusted": ["gen_need_changes", "gen_approved"],
    "gen_need_changes": ["gen_adjusted",  # GEN
                         "gen_resent"],   # GPK
    "gen_sent": ["gen_finished", "gen_need_changes"],
    "gen_resent": ["gen_finished", "gen_need_changes"],
}

# Para mover el PADRE al status clave, TODOS sus hijos deben estar en
# alguno de los status de la lista (auto-loops incluidos).
VALID_CHILD_STATUSES = {
    "bp_sent": ["bp_completed", "bp_discarded"],
    "bp_discarded": ["bp_discarded", "bp_draft", "bp_need_changes"],
    # Incluye los dictámenes: en rondas mixtas (unas prácticas ya
    # dictaminadas, otras ajustadas) el paquete debe poder reenviarse. Una
    # práctica descartada en la ronda de ajustes no frena ni el reenvío
    # ni el cierre.
    "bp_resent": ["bp_adjusted", "bp_completed", "bp_for_ruling",
                  "bp_rejected", "bp_discarded"],
    "bp_finished": ["bp_for_ruling", "bp_rejected", "bp_discarded"],
    # cp_not_present es un hijo válido en todo lo que avanza o se
    # revisa: un «no cuenta con la medida» está resuelto de origen y no
    # puede frenar al observable ni al eje. cp_approved también, en todo
    # lo que mueve al observable: los grupos sin captura (population)
    # nacen aprobados y tampoco pueden frenarlo.
    #
    # cp_ruled solo vale en el cierre por dictamen: un padre con un hijo
    # resuelto por dictamen no puede quedar «Aprobado», y un
    # eje con un dictamen vigente —todo bloque llega a «Resuelto por
    # dictamen» con uno, por el menú o por la válvula de admin
    # (`group_ruling_ready`)— no vuelve a la IES (`nothing_ruled_in_axis` en
    # cp_need_changes), así que ninguna regla
    # de ronda —las que mueve la IES o la revisión con el eje abierto—
    # llega a ver un hijo así.
    "cp_approved": ["cp_approved", "cp_not_present"],
    "cp_ruled": ["cp_approved", "cp_ruled", "cp_not_present"],
    "cp_completed": ["cp_completed", "cp_approved", "cp_not_present"],
    # Un grupo pospuesto no impide dar por atendidos los ajustes del
    # observable: se retoma en otra ronda.
    "cp_adjusted": ["cp_adjusted", "cp_completed", "cp_approved",
                    "cp_postponed", "cp_not_present"],
    # cp_partial y cp_partial_approved son solo del observable: en las
    # reglas que comparten eje y observable valen para los observables
    # del eje, nunca para los bloques.
    "cp_sent": ["cp_completed", "cp_postponed", "cp_partial",
                "cp_not_present"],
    "cp_resent": ["cp_completed", "cp_adjusted", "cp_approved",
                  "cp_postponed", "cp_partial", "cp_not_present"],
    # Sin cp_voluntary_readjust: la revisión devuelve un reajuste de abajo
    # hacia arriba (bloque, observable, eje).
    "cp_need_changes": ["cp_need_changes", "cp_approved", "cp_postponed",
                        "cp_partial_approved", "cp_not_present"],
    "cp_partial": ["cp_completed", "cp_postponed", "cp_approved",
                   "cp_not_present"],
    # Sin esta regla un observable pospuesto podía viajar en cp_sent con
    # grupos que nadie tocó (cp_pre_start / cp_filling): posponer el
    # observable exige que cada grupo esté resuelto o pospuesto a su vez.
    "cp_postponed": ["cp_completed", "cp_postponed", "cp_approved",
                     "cp_not_present"],
    # Lo entregado queda aprobado y lo pospuesto sigue pendiente; un
    # bloque «no cuenta con la medida» no forma parte de la revisión.
    "cp_partial_approved": ["cp_approved", "cp_postponed",
                            "cp_not_present"],
    # Generales (espejo de bp)
    "gen_sent": ["gen_completed"],
    "gen_resent": ["gen_adjusted", "gen_completed", "gen_approved"],
    "gen_finished": ["gen_approved"],
}

# Rótulos por defecto de la caja de comentario, según el role del
# status destino (= a quién le toca el turno después = quién leerá el
# mensaje). Los obligatorios usan redacción imperativa; los status con
# comment_prompt propio ignoran estos defaults.
REQUIRED_PROMPT_BY_ROLE = {
    "ies": "Describe las correcciones que la institución debe atender.",
    "reviewer": "Describe el motivo de tu solicitud para la revisión.",
}
OPTIONAL_PROMPT_BY_ROLE = {
    "reviewer": "Si gustas, agrega un mensaje para la persona revisora.",
    "ies": "Si gustas, agrega un mensaje para la institución.",
    None: "Si gustas, agrega un mensaje.",
}


def _content_type(label: str) -> ContentType:
    app_label, model = label.split(".")
    return ContentType.objects.get_by_natural_key(app_label, model)


def _validate() -> None:
    """Mata los typos silenciosos: todo nombre usado en el grafo y en
    `on_save` debe existir en STATUSES (y `on_save`, en el mismo
    grupo)."""
    names = {s.name for rows in STATUSES.values() for s in rows}
    graphs = [("NEXT_STATUSES", NEXT_STATUSES),
              ("VALID_CHILD_STATUSES", VALID_CHILD_STATUSES)]
    for label, graph in graphs:
        for origin, targets in graph.items():
            unknown = {origin, *targets} - names
            if unknown:
                raise ValueError(
                    f"{label}: status desconocidos {sorted(unknown)}")
    for group, rows in STATUSES.items():
        own = {s.name for s in rows}
        for s in rows:
            if s.on_save is not None and s.on_save not in own:
                raise ValueError(
                    f"{s.name}: on_save desconocido o de otro grupo "
                    f"({s.on_save})")


def _comment_fields(s: StatusDef) -> tuple:
    """Deriva (comment_type, comment_prompt) de los flags, con
    defaults por rol y prompt obligatorio garantizado."""
    if "comment" in s.flags:
        prompt = s.comment_prompt or REQUIRED_PROMPT_BY_ROLE.get(s.role)
        if not prompt:
            raise ValueError(
                f"{s.name}: comentario obligatorio sin prompt "
                f"(role={s.role} no tiene default)")
        return "required", prompt
    if "comment_opt" in s.flags:
        prompt = s.comment_prompt or OPTIONAL_PROMPT_BY_ROLE[s.role]
        return "optional", prompt
    return "none", None


def status_defaults(group: str, order: int, s: StatusDef) -> dict:
    """Columnas escalares de la fila `Status` de `s`, tal como las
    escribe `seed_flow` (sin la PK ni las relaciones)."""
    comment_type, comment_prompt = _comment_fields(s)
    confirm_title, confirm_text = s.confirm or (None, None)
    return {
        "group": group,
        "public_name": s.public_name,
        "action_name": s.action_name,
        "description": s.description,
        "role": s.role,
        "order": order,
        "priority": s.priority,
        "color": s.color,
        "icon": s.icon,
        "is_default": "default" in s.flags,
        "is_public": "public" in s.flags,
        "comment_type": comment_type,
        "comment_prompt": comment_prompt,
        "requires_confirmation": s.confirm is not None,
        "confirm_title": confirm_title,
        "confirm_text": confirm_text,
        "propagates_up": "up" in s.flags,
        "propagates_down": "down" in s.flags,
        "review_started": "reviewed" in s.flags,
        "clears_rulings": "clear" in s.flags,
        "content_editable": "edit" in s.flags,
        "ruling_editable": "rule" in s.flags,
        "comment_protected": "protect" in s.flags,
        "hint": s.hint,
        "hint_wait": s.hint_wait,
        "entry_rules": s.entry_rules,
    }


def catalog_rows() -> list[dict]:
    """El catálogo que `seed_flow` deja en la base, sin tocarla: una fila
    por status con la forma de `GET /flow/statuses/` (salvo
    `admin_targets`, que se deriva de la base). Orden del catálogo
    (`group`, `order`), también en las listas de status. Lo vuelca el
    comando `dump_flow_catalog` para las pruebas del frontend."""
    _validate()
    position = {}
    rows = []
    for group in sorted(STATUSES):
        for order, s in enumerate(STATUSES[group], start=1):
            position[s.name] = (group, order)
            rows.append((s, {"name": s.name,
                             **status_defaults(group, order, s)}))

    def ordered(names: list[str]) -> list[str]:
        return sorted(names, key=position.__getitem__)

    result = []
    for s, row in rows:
        row["on_save"] = s.on_save
        row["applicable_models"] = sorted(
            label.split(".") for label in s.applies)
        row["next_statuses"] = ordered(NEXT_STATUSES.get(s.name, []))
        row["valid_child_statuses"] = ordered(
            VALID_CHILD_STATUSES.get(s.name, []))
        result.append(row)
    return result


def seed_flow() -> dict:
    """
    Crea o actualiza el catálogo completo de Status y sus M2M.
    Devuelve conteos {created, updated} para reporte.
    """
    _validate()
    created_count = 0
    updated_count = 0
    applicability: dict[str, list] = {}
    saves_to: dict[str, str | None] = {}

    # Limpia is_default de los grupos gestionados antes del upsert: evita
    # chocar con unique_default_per_group cuando el default de un grupo
    # cambió de nombre (p.ej. gen_pre_start → gen_draft). El loop lo
    # reasigna enseguida.
    Status.objects.filter(group__in=STATUSES).update(is_default=False)

    for group, rows in STATUSES.items():
        for order, s in enumerate(rows, start=1):
            _, created = Status.objects.update_or_create(
                name=s.name, defaults=status_defaults(group, order, s))
            if created:
                created_count += 1
            else:
                updated_count += 1
            applicability[s.name] = s.applies
            saves_to[s.name] = s.on_save

    for name, labels in applicability.items():
        cts = [_content_type(label) for label in labels]
        Status.objects.get(name=name).applicable_models.set(cts)

    # Se recorren TODOS los status, no solo las claves de los dicts: un
    # status que sale de NEXT_STATUSES (p.ej. al volverse terminal) debe
    # quedar sin aristas, no conservar las de la siembra anterior. Lo
    # mismo con `on_save`, que apunta a filas ya creadas arriba.
    all_names = set(applicability)
    for name in all_names:
        status = Status.objects.get(name=name)
        status.next_statuses.set(NEXT_STATUSES.get(name, []))
        status.valid_child_statuses.set(
            VALID_CHILD_STATUSES.get(name, []))
        Status.objects.filter(name=name).update(on_save_id=saves_to[name])

    # Baja de status obsoletos de los grupos gestionados (p.ej. el gen
    # viejo de un solo nivel, reemplazado por el flujo con GeneralPackage).
    # Si algún FlowEvent aún los referencia (PROTECT), la baja falla: hay
    # que migrar esos eventos antes de re-sembrar.
    Status.objects.filter(group__in=STATUSES).exclude(
        name__in=all_names).delete()

    return {"created": created_count, "updated": updated_count}
