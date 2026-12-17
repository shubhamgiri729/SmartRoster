import { NavLink } from "react-router-dom";
import { LayoutDashboard, Users, Network, Building2, GitBranch, ClipboardList, CalendarDays, CalendarCheck, Clock, AlertTriangle, Settings, X, CalendarRange, SlidersHorizontal } from "lucide-react";

const navigation = [
  { title: "OVERVIEW", items: [{ name: "Dashboard", path: "/", icon: LayoutDashboard }] },
  { title: "ORGANIZATION", items: [
    { name: "Employees", path: "/employees", icon: Users },
    { name: "Pods", path: "/pods", icon: Network },
    { name: "Brands", path: "/brands", icon: Building2 },
    { name: "Processes", path: "/processes", icon: GitBranch },
    { name: "Assignments", path: "/assignments", icon: ClipboardList },
  ]},
  { title: "SCHEDULING", items: [
    { name: "Operating Rules", path: "/operating-rules", icon: SlidersHorizontal },
    { name: "Roster Management", path: "/rosters", icon: CalendarDays },
    { name: "Roster Calendar", path: "/calendar", icon: CalendarRange },
    { name: "Availability", path: "/availability", icon: Clock },
    { name: "Weekly Offs", path: "/weekly-offs", icon: CalendarCheck },
    { name: "Public Holidays", path: "/holidays", icon: CalendarDays },
    { name: "Conflicts", path: "/conflicts", icon: AlertTriangle },
  ]},
];

export default function Sidebar({ open, onClose }) {
 return <>
  {open&&<button aria-label="Close navigation" onClick={onClose} className="fixed inset-0 z-40 bg-black/40 lg:hidden"/>}
  <aside className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform duration-300 lg:translate-x-0 ${open?"translate-x-0":"-translate-x-full"}`}>
   <div className="flex h-20 items-center justify-between border-b border-slate-100 px-6"><div className="flex items-center gap-3"><div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white"><CalendarCheck size={22}/></div><div><h1 className="text-lg font-bold tracking-tight text-slate-900">SmartRoster</h1><p className="text-xs text-slate-500">Workforce Management</p></div></div><button onClick={onClose} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 lg:hidden"><X size={20}/></button></div>
   <nav className="flex-1 space-y-7 overflow-y-auto px-4 py-6">{navigation.map(section=><div key={section.title}><p className="mb-3 px-3 text-[11px] font-bold tracking-widest text-slate-400">{section.title}</p><div className="space-y-1">{section.items.map(item=>{const Icon=item.icon;return <NavLink key={item.path} to={item.path} end={item.path==="/"} onClick={onClose} className={({isActive})=>`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${isActive?"bg-indigo-50 text-indigo-700":"text-slate-600 hover:bg-slate-50 hover:text-slate-900"}`}><Icon size={18}/>{item.name}</NavLink>;})}</div></div>)}</nav>
   <div className="border-t border-slate-100 p-4"><div className="flex items-center gap-3 rounded-xl bg-slate-50 p-3"><div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-100 text-sm font-bold text-indigo-700">A</div><div className="min-w-0"><p className="text-sm font-semibold text-slate-800">Administrator</p><p className="text-xs text-slate-500">Roster Management</p></div><Settings size={17} className="ml-auto text-slate-400"/></div></div>
  </aside>
 </>;
}
