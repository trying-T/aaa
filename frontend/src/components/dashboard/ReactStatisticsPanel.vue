<template>
  <div ref="container" class="react-widget-host glass-card"></div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from "vue"
import { mountStatisticsWidget, unmountStatisticsWidget } from "@widgets/embed.jsx"


const props = defineProps({
  overview: {
    type: Object,
    required: true,
  },
})

const container = ref(null)

const renderWidget = () => {
  if (!container.value) return
  mountStatisticsWidget(container.value, { overview: props.overview })
}

onMounted(renderWidget)

watch(
  () => props.overview,
  () => renderWidget(),
  { deep: true },
)

onBeforeUnmount(() => {
  if (container.value) {
    unmountStatisticsWidget(container.value)
  }
})
</script>

<style scoped>
.react-widget-host {
  min-height: 420px;
  padding: 18px;
}
</style>
