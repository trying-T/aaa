<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">Tasks</div>
        <h1 class="section-title">{{ title }}</h1>
        <p class="page-subtitle">
          支持关键字搜索、分类筛选、状态筛选、优先级筛选和排序，对应 PRD 的任务列表与搜索模块。
        </p>
      </div>
      <RouterLink class="pill-button primary" to="/todos/new">新增任务</RouterLink>
    </header>

    <TodoFilters :categories="categories" :filters="filters" @apply="applyFilters" />

    <section class="list-stack task-list">
      <div class="action-row">
        <span class="chip">共 {{ todos.length }} 条结果</span>
      </div>

      <template v-if="todos.length">
        <TodoCard
          v-for="todo in todos"
          :key="todo.id"
          :todo="todo"
          @complete="handleComplete"
          @restore="handleRestore"
          @remove="handleDelete"
        />
      </template>
      <EmptyState v-else title="没有匹配任务" description="换个筛选条件试试，或者直接新建一条任务。" />
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue"
import { ElMessage, ElMessageBox } from "element-plus"
import { RouterLink, useRoute } from "vue-router"

import { fetchCategories } from "@/api/category"
import { completeTodo, deleteTodo, fetchTodos, restoreTodo } from "@/api/todo"
import EmptyState from "@/components/common/EmptyState.vue"
import TodoCard from "@/components/todo/TodoCard.vue"
import TodoFilters from "@/components/todo/TodoFilters.vue"


const route = useRoute()
const todos = ref([])
const categories = ref([])
const filters = reactive({
  keyword: "",
  category: "",
  status: route.meta.statusPreset || "",
  priority: "",
  ordering: "deadline",
})

const title = computed(() => route.meta.title || "全部任务")

const loadCategories = async () => {
  const { data } = await fetchCategories()
  categories.value = data
}

const loadTodos = async () => {
  const { data } = await fetchTodos(filters)
  todos.value = data
}

const loadPage = async () => {
  try {
    await Promise.all([loadCategories(), loadTodos()])
  } catch {
    ElMessage.error("任务列表加载失败")
  }
}

const applyFilters = (nextFilters) => {
  Object.assign(filters, nextFilters)
  if (route.meta.statusPreset) {
    filters.status = route.meta.statusPreset
  }
  loadTodos()
}

const handleComplete = async (id) => {
  await completeTodo(id)
  ElMessage.success("任务已标记完成")
  loadTodos()
}

const handleRestore = async (id) => {
  await restoreTodo(id)
  ElMessage.success("任务已恢复为未完成")
  loadTodos()
}

const handleDelete = async (id) => {
  await ElMessageBox.confirm("删除后将无法恢复，确认继续吗？", "删除确认", {
    type: "warning",
  })
  await deleteTodo(id)
  ElMessage.success("任务已删除")
  loadTodos()
}

watch(
  () => route.meta.statusPreset,
  (value) => {
    filters.status = value || ""
    loadTodos()
  },
)

onMounted(loadPage)
</script>

<style scoped>
.task-list {
  margin-top: 18px;
}
</style>
