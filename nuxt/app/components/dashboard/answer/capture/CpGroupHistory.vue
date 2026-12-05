<script setup>
/**
 * Historial de las respuestas de un grupo cp: botón de ícono en el
 * encabezado de la tarjeta y un diálogo propio con lo que cambió en cada
 * cambio de status (`GET /group_response/{id}/history/`, del más antiguo al
 * más reciente, con los valores ya legibles). Mínimo a propósito: es un
 * apoyo ocasional; toma el aspecto del «Historial de comentarios y cambios»
 * (FlowTimeline). La IES no recibe los cambios de dictamen hasta que su
 * grupo se resuelve: lo filtra el servidor.
 */
import { useDates } from '~/composables/useDates.js'
import { useApiError } from '~/composables/useApiError.js'
import { useFlowStore } from '~/store/flow.js'
import FlowStatusChip from '~/components/dashboard/flow/FlowStatusChip.vue'

const props = defineProps({
  groupId: { type: Number, required: true },
  title: { type: String, default: '' },
})

const { $api } = useNuxtApp()
const { formatDate } = useDates()
const { notifyApiError } = useApiError()
const flowStore = useFlowStore()

const open = ref(false)
const loading = ref(false)
const items = ref([])

// Se pide cada vez que se abre: el historial crece con cada cambio de
// status y no viaja en el grupo.
async function load() {
  loading.value = true
  try {
    const { data } = await $api.get(`/group_response/${props.groupId}/history/`)
    items.value = data || []
  } catch (e) {
    notifyApiError(e, 'No se pudo cargar el historial')
  } finally {
    loading.value = false
  }
}

watch(open, (isOpen) => { if (isOpen) load() })

const dotColor = (item) => flowStore.getStatus(item.status)?.color
  || 'light-blue'
const shown = (value) => (value === null || value === undefined || value === ''
  ? '—' : value)
</script>

<template>
  <span class="d-inline-flex">
    <v-btn
      icon
      variant="text"
      size="small"
      aria-label="Historial de respuestas"
      data-testid="cp-group-history-button"
      @click="open = true"
    >
      <v-icon color="grey-darken-1">history</v-icon>
      <v-tooltip activator="parent" location="top">
        Historial de respuestas
      </v-tooltip>
    </v-btn>

    <v-dialog v-model="open" max-width="640" scrollable>
      <v-card data-testid="cp-group-history">
        <v-card-title class="d-flex align-center">
          <v-icon start>history</v-icon>
          <span class="text-wrap">
            Historial de respuestas<template v-if="title">: {{ title }}</template>
          </span>
          <v-spacer />
          <v-btn
            icon
            variant="text"
            aria-label="Cerrar"
            @click="open = false"
          >
            <v-icon>close</v-icon>
          </v-btn>
        </v-card-title>
        <v-card-text>
          <v-progress-linear v-if="loading" indeterminate color="accent" />
          <v-timeline
            v-else-if="items.length"
            side="end"
            density="compact"
            truncate-line="both"
            class="my-2"
          >
            <v-timeline-item
              v-for="item in items"
              :key="item.id"
              :dot-color="dotColor(item)"
              size="small"
              width="100%"
            >
              <div class="d-flex align-center flex-wrap ga-2">
                <span class="text-caption">
                  {{ item.user_name || 'Sin persona registrada' }}
                </span>
                <span class="text-caption text-medium-emphasis">
                  · {{ formatDate(item.date) }}
                </span>
                <FlowStatusChip
                  v-if="item.status"
                  :status="item.status"
                  size="x-small"
                />
              </div>
              <ul class="cp-history-changes text-body-2 mt-1">
                <li v-for="(change, i) in item.changes" :key="i">
                  <span class="text-medium-emphasis">
                    {{ change.question }} ·
                  </span>
                  {{ change.label }}: {{ shown(change.before) }}
                  <v-icon size="14" aria-label="cambió a">arrow_forward</v-icon>
                  {{ shown(change.after) }}
                </li>
              </ul>
            </v-timeline-item>
          </v-timeline>
          <p v-else class="text-caption text-medium-emphasis my-2">
            Sin cambios registrados todavía.
          </p>
        </v-card-text>
      </v-card>
    </v-dialog>
  </span>
</template>

<style scoped>
.cp-history-changes {
  padding-left: 18px;
}
</style>
