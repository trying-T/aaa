import CategoryDistributionChart from "./CategoryDistributionChart"
import SummaryCard from "./SummaryCard"
import TaskCompletionChart from "./TaskCompletionChart"


function DashboardPanel({ overview }) {
  const cards = [
    { title: "全部任务", value: overview.total_count, caption: "当前系统中的总任务量" },
    { title: "已完成", value: overview.completed_count, caption: "已经被你推进到终点" },
    { title: "待处理", value: overview.pending_count, caption: "还在执行队列里的事项" },
    { title: "逾期任务", value: overview.overdue_count, caption: "优先拉回节奏的风险项" },
  ]

  return (
    <section className="widget-root">
      <div className="widget-grid">
        {cards.map((card) => (
          <SummaryCard key={card.title} {...card} />
        ))}
      </div>

      <div className="widget-grid" style={{ gridTemplateColumns: "1.4fr 1fr" }}>
        <TaskCompletionChart trend={overview.completion_trend || []} rate={overview.completion_rate || 0} />
        <CategoryDistributionChart items={overview.category_breakdown || []} />
      </div>
    </section>
  )
}

export default DashboardPanel
