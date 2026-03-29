<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">Dashboard</div>
        <h1 class="section-title">任务总览、进度走势和临期提醒都在这里。</h1>
        <p class="page-subtitle">
          这个页面对应 PRD 里的首页 / 仪表盘，重点展示统计卡片、完成率、分类分布和即将到期任务。
        </p>
      </div>
      <RouterLink class="pill-button primary" to="/todos/new">快速创建任务</RouterLink>
    </header>

    <div v-if="loading" class="glass-card loading-card">正在加载统计数据...</div>

    <template v-else>
      <section class="hero-panel glass-card">
        <div>
          <div class="eyebrow">Pulse</div>
          <h2 class="panel-title">当前完成率 {{ overview.completion_rate }}%</h2>
          <p class="muted">
            共 {{ overview.total_count }} 条任务，待处理 {{ overview.pending_count }} 条，逾期 {{ overview.overdue_count }} 条。
          </p>
        </div>
        <div class="action-row">
          <span class="chip">即将到期 {{ overview.upcoming_count }}</span>
          <span class="chip">已完成 {{ overview.completed_count }}</span>
        </div>
      </section>

      <ReactStatisticsPanel :overview="overview" />

      <section class="glass-card focus-panel">
        <div class="focus-head">
          <div>
            <div class="eyebrow">Focus Queue</div>
            <h2 class="panel-title">最该先处理的 5 条任务</h2>
          </div>
          <RouterLink class="pill-button secondary" to="/todos/overdue">查看逾期任务</RouterLink>
        </div>

        <div v-if="overview.focus_items?.length" class="focus-list">
          <RouterLink
            v-for="item in overview.focus_items"
            :key="item.id"
            :to="`/todos/${item.id}`"
            class="focus-item"
          >
            <div>
              <strong>{{ item.title }}</strong>
              <p class="muted">{{ formatDateTime(item.deadline) }}</p>
            </div>
            <span :class="['priority-badge', item.priority]">{{ getPriorityLabel(item.priority) }}</span>
          </RouterLink>
        </div>
        <EmptyState v-else title="没有临期任务" description="节奏不错，当前没有需要特别预警的事项。" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink } from "vue-router"

import { fetchOverview } from "@/api/statistics"
import EmptyState from "@/components/common/EmptyState.vue"
import ReactStatisticsPanel from "@/components/dashboard/ReactStatisticsPanel.vue"
import { formatDateTime, getPriorityLabel } from "@/utils/format"


const loading = ref(true)
const overview = ref({
  total_count: 0,
  completed_count: 0,
  pending_count: 0,
  overdue_count: 0,
  upcoming_count: 0,
  completion_rate: 0,
  category_breakdown: [],
  completion_trend: [],
  focus_items: [],
})

const loadOverview = async () => {
  loading.value = true
  try {
    const { data } = await fetchOverview()
    overview.value = data
  } catch {
    ElMessage.error("统计数据加载失败")
  } finally {
    loading.value = false
  }
}

onMounted(loadOverview)
</script>

<style scoped>
.loading-card,
.hero-panel,
.focus-panel {
  padding: 22px;
}

.hero-panel {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 18px;
}

.focus-panel {
  margin-top: 18px;
}

.focus-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 18px;
}

.focus-list {
  display: grid;
  gap: 12px;
}

.focus-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 18px;
  border-radius: 16px;
  background: rgba(18, 75, 108, 0.05);
}

.focus-item p {
  margin: 6px 0 0;
}
</style>
