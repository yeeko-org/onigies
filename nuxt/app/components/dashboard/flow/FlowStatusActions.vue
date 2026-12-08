<script setup>
/**
 * Control unificado de estado: muestra el status (FlowStatusChip) y, cuando es
 * el turno del usuario y hay transiciones aplicables, vuelve el chip activador
 * de un menú (FlowTransitionMenu). El `hint` del status va como guía
 * persistente bajo el chip (`hint="box"`) o, donde varios niveles conviven
 * y los recuadros se apilarían, dentro del tooltip del chip con una
 * bandera al lado cuando es tu turno (`hint="tooltip"`).
 *
 * Toda la lógica (transiciones disponibles, entry_rules, comentario,
 * ejecución y mutación en sitio) vive en el kernel useFlowActions; aquí solo se
 * aporta el activador-chip y se montan los diálogos compartidos.
 */
import { useAuthStore } from '~/store/auth'
import { useFlowStore } from '~/store/flow.js'
import { useFlowActions } from '~/composables/useFlowActions.js'
import FlowStatusChip from '~/components/dashboard/flow/FlowStatusChip.vue'
import FlowTransitionMenu from '~/components/dashboard/flow/FlowTransitionMenu.vue'
import FlowTransitionDialogs from '~/components/dashboard/flow/FlowTransitionDialogs.vue'
import FlowAdminOverride from
  '~/components/dashboard/flow/FlowAdminOverride.vue'

const props = defineProps({
  appLabel:  { type: String, required: true },
  modelName: { type: String, required: true },
  // Kernel ya construido por el padre, para compartir transiciones y diálogos
  // con otro disparador (p.ej. un botón inferior). Si se omite, se crea propio.
  actions: { type: Object, default: null },
  // Tamaño y variante del chip: la jerarquía eje › observable › grupo se
  // lee en ellos cuando los tres conviven en una pantalla.
  size: { type: String, default: 'default' },
  variant: { type: String, default: 'elevated' },
  // 'box' | 'tooltip': dónde va el hint del status.
  hint: { type: String, default: 'box' },
  // Acciones de dominio que no son transiciones del grafo (p. ej. iniciar
  // la dictaminación final del eje): van al final del mismo menú, tras un
  // divisor. Cada una `{ key, title, subtitle, icon, color, onSelect }`;
  // con `blocked` (motivos) se pinta deshabilitada, como una transición
  // bloqueada del menú.
  extraActions: { type: Array, default: () => [] },
})

// Registro completo (con status y flow_events): única fuente del display, el
// hint y las acciones. El kernel lo muta en sitio al transicionar.
const record = defineModel({ type: Object, required: true })

const flowStore = useFlowStore()
const authStore = useAuthStore()
const st = computed(() => flowStore.getStatus(record.value?.status))

// Presentación del hint según a quién le habla: 'mine' = es tu turno
// (hint, énfasis accent), 'theirs' = espera al otro rol (hint_wait, gris),
// 'terminal' = cerrado (hint neutro, tenue). Un status público también es
// un cierre (aprobado, resuelto por dictamen): aunque tenga rol para pedir
// un reajuste, no es trabajo pendiente y no lleva «Te toca»; su texto
// sigue siendo el del rol de quien lo ve. Null = sin hint que mostrar.
const isMine = computed(() => !!st.value?.role
  && st.value.role === authStore.flow_role)
const hintText = computed(() => {
  if (!st.value) return null
  if (!st.value.role || isMine.value) return st.value.hint
  return st.value.hint_wait || st.value.hint
})
const hintMode = computed(() => {
  if (!st.value) return null
  if (!st.value.role || st.value.is_public)
    return hintText.value ? 'terminal' : null
  return isMine.value ? 'mine' : 'theirs'
})
const hintWho = computed(() => {
  if (hintMode.value === 'mine') return 'Te toca'
  return st.value?.role === 'reviewer'
    ? 'En espera de la revisión' : 'En espera de la institución'
})

const inTooltip = computed(() => props.hint === 'tooltip'
  && !!hintMode.value && !!hintText.value)
// El tooltip no llega al lector de pantalla ni al teclado: el hint se
// repite en un texto oculto al que apuntan el chip y la bandera.
const hintId = useId()
const describedBy = computed(() => (inTooltip.value ? hintId : undefined))

const actions = props.actions || useFlowActions(
  record, () => props.appLabel, () => props.modelName)
const { sending, transitions, hasActions, onSelect } = actions
const hasMenu = computed(
  () => hasActions.value || props.extraActions.length > 0)

// La válvula de admin solo existe sobre descendientes: el kernel expone la
// raíz que le dio el consumidor.
const hasRoot = computed(() => !!actions.root())
const adminSize = computed(
  () => (props.size === 'default' ? 'small' : 'x-small'))
</script>

<template>
  <div v-if="st">
    <div class="d-inline-flex align-center ga-1">
      <!-- Con acciones: el chip es activador del menú de transiciones. -->
      <v-menu v-if="hasMenu" location="bottom start">
        <template #activator="{ props: menuProps }">
          <FlowStatusChip
            v-bind="menuProps"
            :aria-describedby="describedBy"
            :status="record.status"
            :size="size"
            :variant="variant"
          >
            <v-progress-circular
              v-if="sending"
              indeterminate
              size="16"
              width="2"
              class="ml-2"
            />
            <v-icon v-else end>expand_more</v-icon>
            <template v-if="inTooltip" #tooltip>
              <div class="mt-2">
                <b v-if="hintMode !== 'terminal'">{{ hintWho }}:</b>
                {{ hintText }}
              </div>
            </template>
          </FlowStatusChip>
        </template>

        <FlowTransitionMenu
          :transitions="transitions"
          @select="onSelect"
        >
          <template v-if="extraActions.length" #append>
            <v-divider v-if="transitions.length" class="my-1" />
            <v-list-item
              v-for="item in extraActions"
              :key="item.key"
              :title="item.title"
              :subtitle="item.blocked?.length
                ? item.blocked.join(' · ') : item.subtitle"
              :disabled="!!item.blocked?.length"
              :data-testid="`flow-extra-${item.key}`"
              @click="item.onSelect()"
            >
              <template #prepend>
                <v-icon :color="item.color || 'primary'">
                  {{ item.blocked?.length
                    ? 'lock' : (item.icon || 'arrow_forward') }}
                </v-icon>
              </template>
            </v-list-item>
          </template>
        </FlowTransitionMenu>
      </v-menu>

      <!-- Sin acciones: solo display, reusando el mismo chip. -->
      <FlowStatusChip
        v-else
        :aria-describedby="describedBy"
        :status="record.status"
        :size="size"
        :variant="variant"
      >
        <template v-if="inTooltip" #tooltip>
          <div class="mt-2">
            <b v-if="hintMode !== 'terminal'">{{ hintWho }}:</b>
            {{ hintText }}
          </div>
        </template>
      </FlowStatusChip>

      <!-- El set de íconos `ms` no reenvía atributos al <i>: la etiqueta
           accesible va en el envoltorio. -->
      <span
        v-if="hint === 'tooltip' && hintMode === 'mine'"
        class="d-inline-flex"
        role="img"
        aria-label="Te toca"
        :aria-describedby="describedBy"
        data-testid="flow-hint-flag"
      >
        <v-icon color="warning" size="18">flag</v-icon>
        <v-tooltip activator="parent" location="top">Te toca</v-tooltip>
      </span>
      <span v-if="inTooltip" :id="hintId" class="d-sr-only">
        <template v-if="hintMode !== 'terminal'">{{ hintWho }}:</template>
        {{ hintText }}
      </span>

      <FlowAdminOverride
        v-if="hasRoot"
        v-model="record"
        :app-label="appLabel"
        :model-name="modelName"
        :root="actions.root"
        :size="adminSize"
        @transitioned="actions.afterTransition"
      />
    </div>

    <!-- Hint persistente, sensible al turno: recuadro warning cuando te
         toca, gris en espera del otro rol, texto tenue en terminales. -->
    <div
      v-if="hint === 'box' && hintMode && hintText"
      class="flow-hint mt-1"
      :class="`flow-hint--${hintMode}`"
    >
      <v-icon v-if="hintMode !== 'terminal'" size="14" class="mt-1">
        {{ hintMode === 'mine' ? 'flag' : 'schedule' }}
      </v-icon>
      <div>
        <div v-if="hintMode !== 'terminal'" class="flow-hint__who">
          {{ hintWho }}
        </div>
        {{ hintText }}
      </div>
    </div>

    <!-- Si el kernel es externo, el padre monta los diálogos (no duplicar). -->
    <FlowTransitionDialogs v-if="!props.actions" :actions="actions" />
  </div>
</template>

<style scoped>
.flow-hint {
  display: flex;
  gap: 6px;
  align-items: flex-start;
  max-width: 360px;
  font-size: 0.75rem;
  line-height: 1.4;
  border-radius: 6px;
  padding: 6px 10px;
}
/* Fondo tonal del token (12 %, como variant="tonal"); el texto queda en
   on-surface porque el warning puro sobre su tonal no da contraste para
   letra de 12 px. */
.flow-hint--mine {
  background: rgba(var(--v-theme-warning), 0.12);
  color: rgba(var(--v-theme-on-surface), var(--v-high-emphasis-opacity));
}
.flow-hint--mine .v-icon {
  color: rgb(var(--v-theme-warning));
}
.flow-hint--theirs {
  background: rgba(var(--v-theme-on-surface), 0.05);
  color: rgba(var(--v-theme-on-surface), var(--v-medium-emphasis-opacity));
}
.flow-hint--terminal {
  background: none;
  padding: 2px 0 0;
  color: rgba(var(--v-theme-on-surface), var(--v-medium-emphasis-opacity));
}
.flow-hint__who {
  font-size: 0.62rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  margin-bottom: 1px;
  opacity: 0.75;
}
</style>