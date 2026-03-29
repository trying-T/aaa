<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">Task Detail</div>
        <h1 class="section-title">任务详情</h1>
        <p class="page-subtitle">这里集中展示任务字段、时间信息和下一步操作。</p>
      </div>
      <div class="action-row">
        <RouterLink class="pill-button secondary" to="/todos">返回列表</RouterLink>
        <RouterLink class="pill-button primary" :to="`/todos/${route.params.id}/edit`">编辑任务</RouterLink>
      </div>
    </header>

    <section v-if="todo" class="detail-card glass-card">
      <div>
        <div class="action-row">
          <StatusBadge :label="todo.status_label" :variant="variant" />
          <span :class="['priority-badge', todo.priority]">{{ getPriorityLabel(todo.priority) }}</span>
          <span class="chip">{{ todo.category_name || "未分类" }}</span>
        </div>
        <h2 class="panel-title detail-title">{{ todo.title }}</h2>
      </div>

      <div class="detail-grid">
        <div class="detail-item">
          <small>任务描述</small>
          <p>{{ todo.description || "暂无描述" }}</p>
        </div>
        <div class="detail-item">
          <small>备注</small>
          <p>{{ todo.remark || "暂无备注" }}</p>
        </div>
        <div class="detail-item">
          <small>截止时间</small>
          <p>{{ formatDateTime(todo.deadline) }}</p>
        </div>
        <div class="detail-item">
          <small>创建时间</small>
          <p>{{ formatDateTime(todo.create_time) }}</p>
        </div>
        <div class="detail-item">
          <small>更新时间</small>
          <p>{{ formatDateTime(todo.update_time) }}</p>
        </div>
        <div class="detail-item">
          <small>完成时间</small>
          <p>{{ formatDateTime(todo.finish_time) }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink, useRoute } from "vue-router"

import { fetchTodoDetail } from "@/api/todo"
import StatusBadge from "@/components/common/StatusBadge.vue"
import { formatDateTime, getPriorityLabel, getStatusVariant } from "@/utils/format"


const route = useRoute()
const todo = ref(null)
const variant = computed(() => (todo.value ? getStatusVariant(todo.value) : "pending"))

onMounted(async () => {
  try {
    const { data } = await fetchTodoDetail(route.params.id)
    todo.value = data
  } catch {
    ElMessage.error("任务详情加载失败")
  }
})
</script>

<style scoped>
.detail-card {
  padding: 24px;
  display: grid;
  gap: 22px;
}

.detail-title {
  margin-top: 14px;
  font-size: 2rem;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.detail-item {
  padding: 18px;
  border-radius: 18px;
  background: rgba(18, 75, 108, 0.05);
}

.detail-item small {
  display: block;
  color: var(--muted);
  margin-bottom: 8px;
}

.detail-item p {
  margin: 0;
}
</style>
