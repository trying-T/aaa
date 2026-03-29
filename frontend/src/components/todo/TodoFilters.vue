<template>
  <div class="filters glass-card">
    <el-input v-model="localFilters.keyword" placeholder="搜索标题或描述" clearable />
    <el-select v-model="localFilters.category" placeholder="分类" clearable>
      <el-option label="全部分类" value="" />
      <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
    </el-select>
    <el-select v-model="localFilters.status" placeholder="状态">
      <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
    </el-select>
    <el-select v-model="localFilters.priority" placeholder="优先级" clearable>
      <el-option label="全部优先级" value="" />
      <el-option v-for="item in priorityOptions" :key="item.value" :label="item.label" :value="item.value" />
    </el-select>
    <el-select v-model="localFilters.ordering" placeholder="排序方式">
      <el-option v-for="item in orderingOptions" :key="item.value" :label="item.label" :value="item.value" />
    </el-select>
    <div class="action-row">
      <button class="pill-button primary" @click="$emit('apply', localFilters)">应用筛选</button>
      <button class="pill-button secondary" @click="reset">重置</button>
    </div>
  </div>
</template>

<script setup>
import { reactive, watch } from "vue"

import { orderingOptions, priorityOptions, statusOptions } from "@/utils/constants"


const props = defineProps({
  categories: {
    type: Array,
    default: () => [],
  },
  filters: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(["apply"])

const localFilters = reactive({
  keyword: "",
  category: "",
  status: "",
  priority: "",
  ordering: "deadline",
  ...props.filters,
})

watch(
  () => props.filters,
  (value) => {
    Object.assign(localFilters, value)
  },
  { deep: true },
)

const reset = () => {
  Object.assign(localFilters, {
    keyword: "",
    category: "",
    status: "",
    priority: "",
    ordering: "deadline",
  })
  emit("apply", { ...localFilters })
}
</script>

<style scoped>
.filters {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14px;
  padding: 18px;
}

@media (max-width: 1100px) {
  .filters {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .filters {
    grid-template-columns: 1fr;
  }
}
</style>
