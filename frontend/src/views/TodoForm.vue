<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">Task Form</div>
        <h1 class="section-title">{{ isEdit ? "编辑任务" : "新增任务" }}</h1>
        <p class="page-subtitle">标题、描述、分类、优先级、截止时间和备注都可以在这里统一维护。</p>
      </div>
    </header>

    <section class="glass-card form-panel">
      <el-form class="form-shell" :model="form" label-position="top">
        <el-form-item label="任务标题">
          <el-input v-model="form.title" placeholder="例如：完成系统架构图" />
        </el-form-item>

        <el-form-item label="任务描述">
          <el-input v-model="form.description" type="textarea" :rows="4" placeholder="补充这个任务要做什么、做到什么程度" />
        </el-form-item>

        <div class="form-grid">
          <el-form-item label="分类">
            <el-select v-model="form.category" placeholder="请选择分类" clearable>
              <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>

          <el-form-item label="优先级">
            <el-select v-model="form.priority" placeholder="请选择优先级">
              <el-option label="高优先级" value="high" />
              <el-option label="中优先级" value="medium" />
              <el-option label="低优先级" value="low" />
            </el-select>
          </el-form-item>
        </div>

        <el-form-item label="截止时间">
          <el-date-picker
            v-model="form.deadline"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="可选，不设置则不参与到期提醒"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="记录细节、依赖项或补充说明" />
        </el-form-item>

        <div class="action-row">
          <button class="pill-button primary" :disabled="submitting" @click.prevent="handleSubmit">
            {{ submitting ? "提交中..." : isEdit ? "保存修改" : "创建任务" }}
          </button>
          <RouterLink class="pill-button secondary" to="/todos">返回列表</RouterLink>
        </div>
      </el-form>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue"
import { ElMessage } from "element-plus"
import { RouterLink, useRoute, useRouter } from "vue-router"

import { fetchCategories } from "@/api/category"
import { createTodo, fetchTodoDetail, updateTodo } from "@/api/todo"


const route = useRoute()
const router = useRouter()
const submitting = ref(false)
const categories = ref([])
const isEdit = computed(() => Boolean(route.params.id))

const form = reactive({
  title: "",
  description: "",
  category: "",
  priority: "medium",
  deadline: "",
  remark: "",
  status: "pending",
})

const loadCategories = async () => {
  const { data } = await fetchCategories()
  categories.value = data
}

const loadDetail = async () => {
  if (!isEdit.value) return
  const { data } = await fetchTodoDetail(route.params.id)
  Object.assign(form, {
    title: data.title,
    description: data.description,
    category: data.category,
    priority: data.priority,
    deadline: data.deadline ? data.deadline.slice(0, 19) : "",
    remark: data.remark,
    status: data.status,
  })
}

const handleSubmit = async () => {
  if (!form.title.trim()) {
    ElMessage.warning("请先填写任务标题")
    return
  }

  submitting.value = true
  const payload = {
    ...form,
    category: form.category || null,
    deadline: form.deadline || null,
  }

  try {
    if (isEdit.value) {
      await updateTodo(route.params.id, payload)
      ElMessage.success("任务已更新")
      router.push(`/todos/${route.params.id}`)
    } else {
      await createTodo(payload)
      ElMessage.success("任务已创建")
      router.push("/todos")
    }
  } catch {
    ElMessage.error("保存失败，请检查输入后重试")
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try {
    await Promise.all([loadCategories(), loadDetail()])
  } catch {
    ElMessage.error("任务数据加载失败")
  }
})
</script>

<style scoped>
.form-panel {
  padding: 24px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
