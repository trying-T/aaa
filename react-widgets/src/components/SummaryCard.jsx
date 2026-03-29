function SummaryCard({ title, value, caption }) {
  return (
    <article className="widget-card">
      <div className="widget-head">
        <div>
          <small>{title}</small>
          <div className="widget-number">{value}</div>
        </div>
      </div>
      <p>{caption}</p>
    </article>
  )
}

export default SummaryCard
