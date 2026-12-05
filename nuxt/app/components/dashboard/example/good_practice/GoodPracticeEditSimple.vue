<script setup>
import FeatureList from "~/components/dashboard/example/good_practice/FeatureList.vue";
import FlowStatusChip from "~/components/dashboard/flow/FlowStatusChip.vue";
import FlowSaveMenu from "~/components/dashboard/flow/FlowSaveMenu.vue";
import FlowTransitionDialogs from "~/components/dashboard/flow/FlowTransitionDialogs.vue";
import FlowComments from "~/components/dashboard/flow/FlowComments.vue";
import { useFlowActions } from "~/composables/useFlowActions.js"
import SelectGroup from "~/components/dashboard/common/select/SelectGroup.vue";

import { useMainStore } from '~/store/index.js'
import { useDashboardStore } from '~/store/dash.js'
import FlowAttachments from "~/components/dashboard/flow/FlowAttachments.vue";
import { useRules } from "~/composables/useRules.js"
import {
  yearRules, hasAxis, hasDescription, hasResults, vigenciaOk, hasFeature,
} from "~/composables/good_practice_validation.js"
import FlowStatusActions from "~/components/dashboard/flow/FlowStatusActions.vue";
import { useAuthStore } from '~/store/auth.js'
const mainStore = useMainStore()
const dashStore = useDashboardStore()
const { rules } = useRules()

const props = defineProps({
  editable: {
    type: Boolean,
    default: true
  },
  // Paquete de la práctica (raíz del flujo): la práctica solo trae su id.
  // Sin él no hay candado previo y el motor responde 400 al transicionar.
  root: { type: Object, default: null },
})

const isReviewer = computed(() => useAuthStore().is_reviewer)
const isAdmin = computed(() => useAuthStore().is_admin)
// El admin queda fuera de las reglas de la revisión en bp: escribe el
// contenido de la IES (espejo de `split_review_fields` del backend).
const contentReadonly = computed(() => isReviewer.value && !isAdmin.value)

const full_main = defineModel({type: Object, required: true})

const emit = defineEmits(['close', 'saved', 'deleted', 'transitioned'])

const confirmDelete = ref(false)
const loading = ref(false)
const formRef = ref(null)
const showErrorSummary = ref(false)

const isEditing = computed(() => !!full_main.value?.id)

// Garantiza el array donde escribe el v-model de FlowAttachments: una
// práctica recién creada llega sin él hasta el siguiente fetch.
watchEffect(() => {
  if (full_main.value && !Array.isArray(full_main.value.flow_attachments))
    full_main.value.flow_attachments = []
})

// onTransitioned avisa al padre para que refresque la raíz (el paquete puede
// quedar stale si la transición del hijo propaga hacia arriba).
const flowActions = useFlowActions(
  full_main, 'example', 'goodpractice',
  { onTransitioned: (ev) => emit('transitioned', ev),
    root: () => props.root })
const { transitions, currentStatus, sending } = flowActions

// La validez para QUEDARSE en un status es la misma que para entrar: si el
// status actual exige `practice_complete` (bp_completed, bp_adjusted), el
// guardado revalida los campos; en borrador (sin la regla) se guarda incompleto.
const mustBeComplete = computed(
  () => !!currentStatus.value?.entry_rules?.includes('practice_complete'))

// Reglas condicionales para el v-form: vacías cuando no se exige completitud.
// Leen los predicados de good_practice_validation.js (no el valor del campo)
// para compartir la lógica con la compuerta y nunca divergir.
const completeRules = (predicate, msg) =>
  mustBeComplete.value ? [() => predicate(full_main.value) || msg] : []

// Lleva el foco visual al primer campo en rojo tras un guardado inválido.
const scrollToFirstError = () => {
  const el = formRef.value?.$el?.querySelector('.v-input--error')
  el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

// Persiste el contenido. Devuelve true si guardó, SIN cerrar el diálogo, para
// que el split-button pueda guardar y luego transicionar sin cerrar antes.
const persist = async () => {
  if (!isReviewer.value) {
    const { valid } = await formRef.value.validate()
    if (!valid) {
      showErrorSummary.value = true
      await nextTick()
      scrollToFirstError()
      return false
    }
    showErrorSummary.value = false
  }
  loading.value = true
  const msg_error = 'No se pudo guardar la buena práctica'
  try {
    const res = await mainStore.saveSimple(
      ['good_practice', full_main.value], msg_error)
    if (res.errors) return false
    // Guardar un cambio puede devolver la práctica a la captura
    // (`on_save` del catálogo): el status del servidor manda.
    if (res.data?.status) full_main.value.status = res.data.status
    dashStore.showSnackbar('Se guardó la buena práctica')
    emit('saved', res.data)
    return true
  } catch (e) {
    devWarn('Error al guardar:', e)
    return false
  } finally {
    loading.value = false
  }
}

const savePractice = async () => {
  if (await persist()) emit('close')
}

// Guarda contenido y, si guardó, dispara la transición elegida en el caret.
// Cierra solo si la transición se ejecutó (onSelect devuelve el evento; null
// si abrió el diálogo de bloqueo o de comentario).
const saveAndTransition = async (t) => {
  if (!(await persist())) return
  const ev = await flowActions.onSelect(t)
  if (ev) emit('close')
}

// Sin nada que ver ni que subir, la sección de evidencia no se pinta.
const attachmentsEditable = computed(() => !isReviewer.value && props.editable)
const showEvidence = computed(() => isEditing.value
  && (attachmentsEditable.value
    || (full_main.value.flow_attachments || []).length > 0))

const remove = async () => {
  try {
    const res = await mainStore.deleteSimple(
      ['good_practice', full_main.value.id])
    if (res.errors) {
      dashStore.showError('No se pudo eliminar la buena práctica')
      return
    }
    emit('deleted')
  } catch (e) {
    devWarn('Error al eliminar:', e)
  }
}

</script>

<template>
  <v-card>
    <slot name="header">
    </slot>
    <div
      v-if="isEditing"
      class="d-flex align-start justify-space-between px-4 pt-4 pb-3"
    >
      <FlowStatusActions
        v-model="full_main"
        app-label="example"
        model-name="goodpractice"
        :actions="flowActions"
      />

      <FlowComments
        v-model="full_main"
        app-label="example"
        model-name="goodpractice"
        :root="root"
      />
    </div>
    <v-divider class="mb-3"></v-divider>
    <v-card-text
      class="pa-4"
    >
      <v-form ref="formRef" validate-on="input">
        <v-text-field
          v-model="full_main.name"
          :rules="[rules.required]"
          label="Nombre de la buena práctica *"
          :variant="contentReadonly ? 'solo' : 'outlined'"
          :readonly="contentReadonly"
        />
        <div class="d-flex align-center">

          <SelectGroup
            v-model="full_main"
            filter_group_name="axes"
            main_collection_name="good_practice"
            forced_level="type"
            :required="mustBeComplete"
            :width="380"
          />
          <div v-if="!contentReadonly" class="ml-4">
            <div class="text-subtitle-1">
              Periodo de vigencia
            </div>
            <v-input
              :model-value="full_main.start_year + '|' + full_main.end_year"
              :rules="completeRules(vigenciaOk,
                'Indica un periodo de vigencia válido')"
              hide-details="auto"
            >
              <div class="d-flex">
                <v-text-field
                  type="number"
                  label="Año de inicio"
                  variant="outlined"
                  v-model="full_main.start_year"
                  :rules="yearRules(full_main, 'start')"
                  :readonly="contentReadonly"
                  class="mr-4"
                  width="160"
                  density="compact"
                />
                <v-text-field
                  type="number"
                  label="Año de fin"
                  variant="outlined"
                  v-model="full_main.end_year"
                  :rules="yearRules(full_main, 'end')"
                  :readonly="contentReadonly"
                  width="160"
                  density="compact"
                />
              </div>
            </v-input>
          </div>
          <div v-else class="mb-4 ml-4 text-subtitle-1">
            <b>Vigencia:</b> Del {{ full_main.start_year || '----'}}
            al {{ full_main.end_year || '----'}}
          </div>
        </div>

        <v-textarea
          v-model="full_main.description"
          label="Descripción"
          :variant="contentReadonly ? 'solo' : 'outlined'"
          rows="3"
          auto-grow
          max-rows="20"
          :readonly="contentReadonly"
          :counter="5000"
          :rules="completeRules(hasDescription, 'La descripción es obligatoria')"
        />

        <v-textarea
          v-model="full_main.results"
          label="Resultados obtenidos"
          :variant="contentReadonly ? 'solo' : 'outlined'"
          rows="3"
          auto-grow
          max-rows="20"
          :readonly="contentReadonly"
          :counter="5000"
          :rules="completeRules(hasResults, 'Los resultados son obligatorios')"
        />
      </v-form>
      <template v-if="showEvidence">
        <p class="text-subtitle-2 mt-2 mb-1">Evidencias:</p>
        <FlowAttachments
          v-model="full_main.flow_attachments"
          app-label="example"
          model-name="goodpractice"
          :id="full_main.id"
          :editable="attachmentsEditable"
        />
      </template>
      <v-divider class="mt-4"></v-divider>
      <v-input
        v-if="isEditing"
        :model-value="hasFeature(full_main)"
        :rules="completeRules(hasFeature, 'Marca al menos un criterio')"
        hide-details="auto"
      >
        <FeatureList
          :good-practice-id="full_main.id"
          v-model:feature-values="full_main.feature_values"
          :editable="editable"
          :root="root"
          class="mt-4 mb-4 w-100"
          @practice-status="(status) => { full_main.status = status }"
        />
      </v-input>
    </v-card-text>

    <v-expand-transition>
      <v-alert
        v-if="showErrorSummary && !isReviewer"
        type="error"
        variant="tonal"
        density="compact"
        class="mx-4 mb-2 flex-shrink-0"
      >
        Hay campos con errores: revisa los marcados en rojo.
      </v-alert>
    </v-expand-transition>

    <v-card-actions class="mb-3 mx-3">
      <v-btn
        v-if="isEditing && (isAdmin || (!isReviewer && editable))"
        color="error"
        variant="text"
        @click="confirmDelete = true"
      >
        <v-icon start>delete</v-icon>
        Eliminar
      </v-btn>
      <v-spacer />
      <v-btn
        variant="text"
        @click="emit('close')"
        class="mr-3"
      >
        Cerrar
      </v-btn>
      <!-- Sin transiciones (status terminal o no es turno) guarda y cierra
           directo; con ellas, guardar y luego transicionar. -->
      <!-- El admin guarda contenido en cualquier momento (D1, adr-0026);
           el backend ya lo permite. -->
      <FlowSaveMenu
        v-if="editable || isAdmin"
        :transitions="transitions"
        :current-status="currentStatus"
        :loading="loading || sending"
        @save="savePractice"
        @select="saveAndTransition"
      />
    </v-card-actions>

    <FlowTransitionDialogs :actions="flowActions">
      <!-- Escape del diálogo de bloqueo: la práctica no cumple para
           transicionar, pero sí puede guardar su avance y cerrar. -->
      <template #blocked-actions>
        <v-btn variant="text" :loading="loading" @click="savePractice">
          Solo guardar y cerrar
        </v-btn>
      </template>
    </FlowTransitionDialogs>

    <!-- Diálogo de confirmación de eliminación -->
    <v-dialog v-model="confirmDelete" max-width="400">
      <v-card>
        <v-card-title>¿Eliminar buena práctica?</v-card-title>
        <v-card-text>
          Esta acción no se puede deshacer.
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn @click="confirmDelete = false">Cancelar</v-btn>
          <v-btn color="error" @click="remove">Eliminar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>