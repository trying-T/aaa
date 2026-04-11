import { createRouter, createWebHistory } from "vue-router"

import AppShell from "@/components/layout/AppShell.vue"
import { useAuthStore } from "@/stores/auth"
import AIAssistant from "@/views/AIAssistant.vue"
import CategoryManage from "@/views/CategoryManage.vue"
import Dashboard from "@/views/Dashboard.vue"
import Login from "@/views/Login.vue"
import Register from "@/views/Register.vue"
import TodoDetail from "@/views/TodoDetail.vue"
import TodoForm from "@/views/TodoForm.vue"
import TodoList from "@/views/TodoList.vue"


const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/login", name: "login", component: Login, meta: { guestOnly: true } },
    { path: "/register", name: "register", component: Register, meta: { guestOnly: true } },
    {
      path: "/",
      component: AppShell,
      meta: { requiresAuth: true },
      children: [
        { path: "", redirect: "/dashboard" },
        { path: "assistant", name: "assistant", component: AIAssistant },
        { path: "dashboard", name: "dashboard", component: Dashboard },
        { path: "todos", name: "todos", component: TodoList, meta: { title: "全部任务" } },
        {
          path: "todos/completed",
          name: "completed",
          component: TodoList,
          meta: { title: "已完成任务", statusPreset: "completed" },
        },
        {
          path: "todos/overdue",
          name: "overdue",
          component: TodoList,
          meta: { title: "逾期任务", statusPreset: "overdue" },
        },
        { path: "todos/new", name: "todo-create", component: TodoForm },
        { path: "todos/:id", name: "todo-detail", component: TodoDetail },
        { path: "todos/:id/edit", name: "todo-edit", component: TodoForm },
        { path: "categories", name: "categories", component: CategoryManage },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: "login" }
  }

  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return { name: "dashboard" }
  }

  return true
})

export default router
