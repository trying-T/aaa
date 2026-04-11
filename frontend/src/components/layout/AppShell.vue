<template>
  <div class="app-shell">
    <aside class="sidebar glass-card">
      <div>
        <div class="eyebrow">Task Atelier</div>
        <h1 class="brand-title">个人待办事项管理系统</h1>
        <p class="muted brand-copy">
          用更清晰的视图把今天、这周和接下来要做的事安排明白，也让 AI 直接读懂你的待办节奏。
        </p>
      </div>

      <nav class="nav-list">
        <RouterLink v-for="item in navItems" :key="item.to" :to="item.to" class="nav-link">
          <span>{{ item.label }}</span>
          <small>{{ item.caption }}</small>
        </RouterLink>
      </nav>

      <div class="sidebar-footer">
        <div class="chip">{{ authStore.user?.username }}</div>
        <button class="pill-button secondary" @click="handleLogout">退出登录</button>
      </div>
    </aside>

    <main class="content-shell">
      <header class="topbar glass-card">
        <div>
          <div class="eyebrow">Today Focus</div>
          <h2 class="topbar-title">{{ todayText }}</h2>
        </div>
        <div class="action-row">
          <RouterLink class="pill-button secondary" to="/assistant">AI 助手</RouterLink>
          <RouterLink class="pill-button secondary" to="/todos">任务列表</RouterLink>
          <RouterLink class="pill-button primary" to="/todos/new">新增任务</RouterLink>
        </div>
      </header>

      <section class="content-panel">
        <RouterView />
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink, RouterView, useRouter } from "vue-router"

import { logout } from "@/api/auth"
import { useAuthStore } from "@/stores/auth"


const router = useRouter()
const authStore = useAuthStore()

const navItems = [
  { to: "/assistant", label: "AI 助手", caption: "总结、问答与代办操作" },
  { to: "/dashboard", label: "仪表盘", caption: "统计总览与节奏提醒" },
  { to: "/todos", label: "全部任务", caption: "搜索、筛选与排序" },
  { to: "/todos/completed", label: "已完成", caption: "回顾完成记录" },
  { to: "/todos/overdue", label: "逾期任务", caption: "优先处理风险项" },
  { to: "/categories", label: "分类管理", caption: "维护你的任务结构" },
]

const todayText = computed(() =>
  new Intl.DateTimeFormat("zh-CN", {
    year: "numeric",
    month: "long",
    day: "numeric",
    weekday: "long",
  }).format(new Date()),
)

const handleLogout = async () => {
  try {
    await logout()
  } catch {
    // Keep logout resilient when the token has already expired.
  }

  authStore.clearSession()
  ElMessage.success("已退出登录")
  router.push({ name: "login" })
}
</script>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 18px;
  padding: 18px;
}

.sidebar {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 26px;
  gap: 28px;
}

.brand-title,
.topbar-title {
  font-family: "Fraunces", serif;
  margin: 10px 0 0;
}

.brand-title {
  font-size: 2.1rem;
  line-height: 1.05;
}

.brand-copy {
  margin: 12px 0 0;
}

.nav-list {
  display: grid;
  gap: 10px;
}

.nav-link {
  display: grid;
  gap: 4px;
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(18, 75, 108, 0.05);
  border: 1px solid transparent;
}

.nav-link.router-link-active {
  background: rgba(18, 75, 108, 0.1);
  border-color: rgba(18, 75, 108, 0.1);
}

.nav-link span {
  font-weight: 800;
}

.nav-link small {
  color: var(--muted);
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.content-shell {
  display: grid;
  gap: 18px;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 22px 24px;
}

.content-panel {
  min-width: 0;
}

@media (max-width: 1100px) {
  .app-shell {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .topbar {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
