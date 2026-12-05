<script setup>
/**
 * Split-button de guardado de un objeto del flujo: «Guardar ▾» abre un menú
 * encabezado por el guardado y seguido de cada transición disponible, que el
 * padre resuelve guardando primero y transicionando después. Sin
 * transiciones queda un botón de guardado simple.
 *
 * El rótulo del guardado sale del catálogo: si el status actual declara
 * `on_save`, guardar lleva el objeto a ese status («Guardar y pasar a En
 * llenado», también cuando un completado vuelve a la captura); si no,
 * «Guardar y mantener como …». La transición que el guardado ya hace no se
 * repite en el menú, salvo que sea una acción con nombre propio (p. ej.
 * «Iniciar ajustes», que se puede pedir sin cambios que guardar).
 *
 * Presentacional: quien lo monta aporta el guardado (`@save`), el
 * guardar-y-transicionar (`@select`) y los diálogos del kernel
 * (FlowTransitionDialogs), igual que los split-buttons de gen y bp.
 */
import { useFlowStore } from '~/store/flow.js'
import FlowTransitionMenu from
  '~/components/dashboard/flow/FlowTransitionMenu.vue'

const props = defineProps({
  transitions: { type: Array, default: () => [] },
  // Status actual resuelto del catálogo, para nombrar el guardado.
  currentStatus: { type: Object, default: null },
  loading: Boolean,
  disabled: Boolean,
  // Apaga solo el guardado simple (p. ej. sin cambios que guardar); las
  // transiciones siguen disponibles.
  saveDisabled: Boolean,
})

const emit = defineEmits(['save', 'select'])

const flowStore = useFlowStore()

const saveTarget = computed(
  () => flowStore.getStatus(props.currentStatus?.on_save))
const menuTransitions = computed(() => props.transitions.filter(
  (t) => t.name !== saveTarget.value?.name || t.action_name))
const saveTitle = computed(() => (saveTarget.value
  ? `Guardar y pasar a ${saveTarget.value.public_name}`
  : `Guardar y mantener como ${props.currentStatus?.public_name}`))
</script>

<template>
  <v-btn
    v-if="!menuTransitions.length"
    variant="flat"
    prepend-icon="save"
    :loading="loading"
    :disabled="disabled || saveDisabled"
    @click="emit('save')"
  >
    {{ saveTarget ? saveTitle : 'Guardar' }}
  </v-btn>
  <v-menu v-else location="bottom end">
    <template #activator="{ props: menuProps }">
      <v-btn
        v-bind="menuProps"
        variant="flat"
        prepend-icon="save"
        append-icon="expand_more"
        :loading="loading"
        :disabled="disabled"
      >
        Guardar
      </v-btn>
    </template>
    <FlowTransitionMenu
      :transitions="menuTransitions"
      @select="(t) => emit('select', t)"
    >
      <template #lead>
        <v-list-item
          :title="saveTitle"
          :disabled="saveDisabled"
          @click="emit('save')"
        >
          <template #prepend>
            <v-icon color="accent">save</v-icon>
          </template>
        </v-list-item>
        <v-divider />
      </template>
    </FlowTransitionMenu>
  </v-menu>
</template>
