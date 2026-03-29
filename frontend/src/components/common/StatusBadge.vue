<template>
  <span class="status-badge" :class="variant">{{ label }}</span>
</template>

<script setup>
defineProps({
  label: {
    type: String,
    required: true,
  },
  variant: {
    type: String,
    default: "pending",
  },
})
</script>
