<template>
  <div class="empty-state">
    <p class="panel-title">{{ title }}</p>
    <p class="muted">{{ description }}</p>
  </div>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    default: "还没有数据",
  },
  description: {
    type: String,
    default: "从第一条任务开始，慢慢把节奏掌握在自己手里。",
  },
})
</script>
