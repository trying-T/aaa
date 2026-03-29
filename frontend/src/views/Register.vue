<template>
  <div class="auth-page page-shell">
    <section class="auth-card glass-card">
      <div>
        <div class="eyebrow">Create Account</div>
        <h1 class="section-title">给你的任务系统建一个干净的起点。</h1>
        <p class="page-subtitle">注册成功后会自动创建默认分类，并直接进入仪表盘开始使用。</p>
      </div>

      <el-form class="auth-form" :model="form" @submit.prevent="handleSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="至少 1 个字符" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" placeholder="不少于 6 位" show-password />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="form.confirm_password" placeholder="再次输入密码" show-password />
        </el-form-item>
        <button class="pill-button primary" :disabled="submitting" @click.prevent="handleSubmit">
          {{ submitting ? "注册中..." : "创建账号" }}
        </button>
      </el-form>

      <p class="muted">
        已经有账号？
        <RouterLink class="auth-link" to="/login">返回登录</RouterLink>
      </p>
    </section>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink, useRouter } from "vue-router"

import { register } from "@/api/auth"
import { useAuthStore } from "@/stores/auth"


const router = useRouter()
const authStore = useAuthStore()
const submitting = ref(false)
const form = reactive({
  username: "",
  password: "",
  confirm_password: "",
})

const handleSubmit = async () => {
  if (!form.username || !form.password || !form.confirm_password) {
    ElMessage.warning("请完整填写注册信息")
    return
  }

  submitting.value = true
  try {
    const { data } = await register(form)
    authStore.setSession(data)
    ElMessage.success("注册成功")
    router.push("/dashboard")
  } catch (error) {
    const payload = error.response?.data
    ElMessage.error(payload?.confirm_password?.[0] || payload?.username?.[0] || payload?.detail || "注册失败")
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
