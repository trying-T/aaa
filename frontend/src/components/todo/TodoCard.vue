<template>
  <article class="todo-card glass-card">
    <div class="todo-card__head">
      <div>
        <div class="action-row compact">
          <StatusBadge :label="todo.status_label" :variant="variant" />
          <span :class="['priority-badge', todo.priority]">{{ priorityLabel }}</span>
        </div>
        <h3>{{ todo.title }}</h3>
      </div>
      <span class="chip">{{ todo.category_name || "未分类" }}</span>
    </div>

    <p class="muted">{{ todo.description || "这条任务还没有补充描述。" }}</p>

    <div class="todo-card__meta">
      <div>
        <small>截止时间</small>
        <strong>{{ formatDateTime(todo.deadline) }}</strong>
      </div>
      <div>
        <small>更新时间</small>
        <strong>{{ formatDateTime(todo.update_time) }}</strong>
      </div>
    </div>

    <div class="action-row">
      <RouterLink class="pill-button secondary" :to="`/todos/${todo.id}`">查看详情</RouterLink>
      <RouterLink class="pill-button secondary" :to="`/todos/${todo.id}/edit`">编辑</RouterLink>
      <button
        class="pill-button secondary"
        @click="$emit(todo.status === 'completed' ? 'restore' : 'complete', todo.id)"
      >
        {{ todo.status === "completed" ? "恢复未完成" : "标记完成" }}
      </button>
      <button class="pill-button secondary danger" @click="$emit('remove', todo.id)">删除</button>
    </div>
  </article>
</template>

<script setup>
import { computed } from "vue"
import { RouterLink } from "vue-router"

import StatusBadge from "@/components/common/StatusBadge.vue"
import { formatDateTime, getPriorityLabel, getStatusVariant } from "@/utils/format"


const props = defineProps({
  todo: {
    type: Object,
    required: true,
  },
})

defineEmits(["complete", "restore", "remove"])

const variant = computed(() => getStatusVariant(props.todo))
const priorityLabel = computed(() => getPriorityLabel(props.todo.priority))
</script>

<style scoped>
.todo-card {
  display: grid;
  gap: 18px;
  padding: 22px;
}

.todo-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.todo-card__head h3 {
  margin: 12px 0 0;
  font-size: 1.2rem;
}

.todo-card__meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.todo-card__meta small {
  display: block;
  color: var(--muted);
  margin-bottom: 4px;
}

.compact {
  gap: 10px;
}

.danger {
  color: var(--danger);
}

@media (max-width: 720px) {
  .todo-card__head,
  .todo-card__meta {
    grid-template-columns: 1fr;
    display: grid;
  }
}
</style>
