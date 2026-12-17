import { BrowserRouter, Routes, Route } from "react-router-dom";
import AppLayout from "./layouts/AppLayout";
import Dashboard from "./pages/Dashboard";
import PlaceholderPage from "./pages/PlaceholderPage";
import Employees from "./pages/Employees";
import Pods from "./pages/Pods";
import Brands from "./pages/Brands";
import Processes from "./pages/Processes";
import Assignments from "./pages/Assignments";
import OperatingRules from "./pages/OperatingRules";
import WeeklyOffs from "./pages/WeeklyOffs";
import Availability from "./pages/Availability";
import Holidays from "./pages/Holidays";
import Rosters from "./pages/Rosters";
import RosterCalendar from "./pages/RosterCalendar";
import Conflicts from "./pages/Conflicts";

function App() {
  return <BrowserRouter><Routes><Route element={<AppLayout />}>
    <Route index element={<Dashboard />} />
    <Route path="employees" element={<Employees />} />
    <Route path="pods" element={<Pods />} />
    <Route path="brands" element={<Brands />} />
    <Route path="processes" element={<Processes />} />
    <Route path="assignments" element={<Assignments />} />
    <Route path="operating-rules" element={<OperatingRules />} />
    <Route path="rosters" element={<Rosters />} />
    <Route path="calendar" element={<RosterCalendar />} />
    <Route path="availability" element={<Availability />} />
    <Route path="weekly-offs" element={<WeeklyOffs />} />
    <Route path="holidays" element={<Holidays />} />
    <Route path="conflicts" element={<Conflicts />} />
    <Route path="*" element={<PlaceholderPage title="Page Not Found" />} />
  </Route></Routes></BrowserRouter>;
}
export default App;
