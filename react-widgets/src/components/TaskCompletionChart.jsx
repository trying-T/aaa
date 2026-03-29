function TaskCompletionChart({ trend, rate }) {
  const maxValue = Math.max(...trend.map((item) => item.count), 1)

  return (
    <article className="widget-card">
      <div className="widget-head">
        <div>
          <small>Completion Trend</small>
          <h3>近 7 天完成走势</h3>
        </div>
        <strong>{rate}%</strong>
      </div>

      <div className="trend-chart">
        {trend.map((item) => (
          <div key={item.date} className="trend-bar">
            <strong>{item.count}</strong>
            <div className="trend-bar__shape" style={{ height: `${Math.max((item.count / maxValue) * 120, 12)}px` }} />
            <small>{item.date.slice(5)}</small>
          </div>
        ))}
      </div>
    </article>
  )
}

export default TaskCompletionChart
