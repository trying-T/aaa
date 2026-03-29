import React from "react"
import { createRoot } from "react-dom/client"

import DashboardPanel from "./components/DashboardPanel"
import "./index.css"


const roots = new WeakMap()

export function mountStatisticsWidget(element, props) {
  let root = roots.get(element)
  if (!root) {
    root = createRoot(element)
    roots.set(element, root)
  }
  root.render(<DashboardPanel {...props} />)
}

export function unmountStatisticsWidget(element) {
  const root = roots.get(element)
  if (root) {
    root.unmount()
    roots.delete(element)
  }
}
