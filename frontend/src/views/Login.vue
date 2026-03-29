<template>
  <div class="auth-page page-shell">
    <section class="auth-card glass-card">
      <div>
        <div class="eyebrow">Sign In</div>
        <h1 class="section-title">把今天的重点任务先收拢到一个地方。</h1>
        <p class="page-subtitle">
          登录后你可以直接查看仪表盘、逾期提醒和分类结构，按照 PRD 的核心路径进入系统。
        </p>
      </div>

      <el-form class="auth-form" :model="form" @submit.prevent="handleSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" placeholder="请输入密码" show-password />
        </el-form-item>
        <button class="pill-button primary" :disabled="submitting" @click.prevent="handleSubmit">
          {{ submitting ? "登录中..." : "登录系统" }}
        </button>
      </el-form>

      <p class="muted">
        还没有账号？
        <RouterLink class="auth-link" to="/register">立即注册</RouterLink>
      </p>
    </section>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink, useRouter } from "vue-router"

import { login } from "@/api/auth"
import { useAuthStore } from "@/stores/auth"


const router = useRouter()
const authStore = useAuthStore()
const submitting = ref(false)
const form = reactive({
  username: "",
  password: "",
})

const handleSubmit = async () => {
  if (!form.username || !form.password) {
    ElMessage.warning("请输入用户名和密码")
    return
  }

  submitting.value = true
  try {
    const { data } = await login(form)
    authStore.setSession(data)
    ElMessage.success("欢迎回来")
    router.push("/dashboard")
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || "登录失败")
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.auth-page {
  display: grid;
  place-items: center;
}

.auth-card {
  width: min(720px, 100%);
  padding: 34px;
  display: grid;
  gap: 24px;
}

.auth-form {
  display: grid;
  gap: 8px;
}

.auth-link {
  color: var(--accent);
  font-weight: 800;
}
</style>
