<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">Categories</div>
        <h1 class="section-title">分类管理</h1>
        <p class="page-subtitle">支持新增、编辑、删除分类，并显示每个分类下当前关联的任务数量。</p>
      </div>
    </header>

    <section class="glass-card category-panel">
      <div class="category-create">
        <el-input v-model="draftName" placeholder="新增分类名称，例如：课程设计" />
        <button class="pill-button primary" @click="handleCreate">新增分类</button>
      </div>

      <div v-if="categories.length" class="category-list">
        <div v-for="item in categories" :key="item.id" class="category-item">
          <div>
            <strong>{{ item.name }}</strong>
            <p class="muted">关联任务 {{ item.task_count }} 条</p>
          </div>
          <div class="action-row">
            <button class="pill-button secondary" @click="startEdit(item)">编辑</button>
            <button class="pill-button secondary danger" @click="handleDelete(item.id)">删除</button>
          </div>
        </div>
      </div>
      <EmptyState v-else title="还没有自定义分类" description="系统会自动创建默认分类，你也可以继续扩展自己的结构。" />
    </section>

    <el-dialog v-model="dialogVisible" title="编辑分类" width="420px">
      <el-input v-model="editName" placeholder="请输入新的分类名称" />
      <template #footer>
        <div class="action-row">
          <button class="pill-button secondary" @click="dialogVisible = false">取消</button>
          <button class="pill-button primary" @click="handleUpdate">保存</button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue"
import { ElMessage, ElMessageBox } from "element-plus"

import { createCategory, deleteCategory, fetchCategories, updateCategory } from "@/api/category"
import EmptyState from "@/components/common/EmptyState.vue"


const categories = ref([])
const draftName = ref("")
const dialogVisible = ref(false)
const editId = ref(null)
const editName = ref("")

const loadCategories = async () => {
  const { data } = await fetchCategories()
  categories.value = data
}

const handleCreate = async () => {
  if (!draftName.value.trim()) {
    ElMessage.warning("请输入分类名称")
    return
  }
  await createCategory({ name: draftName.value.trim() })
  draftName.value = ""
  ElMessage.success("分类已创建")
  loadCategories()
}

const startEdit = (item) => {
  editId.value = item.id
  editName.value = item.name
  dialogVisible.value = true
}

const handleUpdate = async () => {
  await updateCategory(editId.value, { name: editName.value.trim() })
  dialogVisible.value = false
  ElMessage.success("分类已更新")
  loadCategories()
}

const handleDelete = async (id) => {
  await ElMessageBox.confirm("若该分类仍有关联任务，将无法删除。确认继续吗？", "删除分类", {
    type: "warning",
  })
  await deleteCategory(id)
  ElMessage.success("分类已删除")
  loadCategories()
}

onMounted(async () => {
  try {
    await loadCategories()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || "分类列表加载失败")
  }
})
</script>

<style scoped>
.category-panel {
  padding: 24px;
  display: grid;
  gap: 18px;
}

.category-create {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
}

.category-list {
  display: grid;
  gap: 12px;
}

.category-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(18, 75, 108, 0.05);
}

.category-item p {
  margin: 8px 0 0;
}

.danger {
  color: var(--danger);
}
</style>
