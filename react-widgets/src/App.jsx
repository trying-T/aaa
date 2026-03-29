import DashboardPanel from "./components/DashboardPanel"
import { demoOverview } from "./services/mockData"


function App() {
  return <DashboardPanel overview={demoOverview} />
}

export default App
