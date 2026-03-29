export const priorityOptions = [
  { label: "高优先级", value: "high" },
  { label: "中优先级", value: "medium" },
  { label: "低优先级", value: "low" },
]

export const statusOptions = [
  { label: "全部状态", value: "" },
  { label: "未完成", value: "pending" },
  { label: "已完成", value: "completed" },
  { label: "已逾期", value: "overdue" },
  { label: "即将到期", value: "upcoming" },
]

export const orderingOptions = [
  { label: "截止时间升序", value: "deadline" },
  { label: "截止时间降序", value: "-deadline" },
  { label: "创建时间最新", value: "-create_time" },
  { label: "按优先级", value: "priority" },
]
