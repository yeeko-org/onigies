<script setup>
// Sector no tiene campos propios que agregar al formulario común: este
// archivo existe para que no cargue el respaldo `EditGeneric`, cuyo
// volcado visible señala una colección sin su Edit.

defineProps({
  is_massive_edit: Boolean,
  is_edit: Boolean,
})

defineModel({type: Object, required: true})
</script>

<template>
  <span></span>
</template>
