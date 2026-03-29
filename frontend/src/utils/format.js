export const formatDateTime = (value) => {
  if (!value) return "未设置"
  return new Intl.DateTimeFormat("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value))
}

export const getPriorityLabel = (value) => {
  const map = {
    high: "高优先级",
    medium: "中优先级",
    low: "低优先级",
  }
  return map[value] || value
}

export const getStatusVariant = (todo) => {
  if (todo.status === "completed") return "completed"
  if (todo.is_overdue) return "overdue"
  return "pending"
}
