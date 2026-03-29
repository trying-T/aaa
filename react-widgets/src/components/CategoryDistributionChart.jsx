function CategoryDistributionChart({ items }) {
  const total = items.reduce((sum, item) => sum + item.count, 0) || 1

  return (
    <article className="widget-card">
      <div className="widget-head">
        <div>
          <small>Category Balance</small>
          <h3>分类分布</h3>
        </div>
      </div>

      <div className="distribution-list">
        {items.length ? (
          items.map((item) => {
            const width = `${(item.count / total) * 100}%`
            return (
              <div key={item.name} className="distribution-item">
                <div className="distribution-item__row">
                  <strong>{item.name}</strong>
                  <small>{item.count} 条</small>
                </div>
                <div className="distribution-item__track">
                  <div className="distribution-item__fill" style={{ width }} />
                </div>
              </div>
            )
          })
        ) : (
          <div className="legend-row">
            <small>还没有分类数据</small>
            <small>创建任务后会自动出现</small>
          </div>
        )}
      </div>
    </article>
  )
}

export default CategoryDistributionChart
