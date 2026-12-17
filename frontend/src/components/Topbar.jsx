import { Menu, Bell, Search } from "lucide-react";
import { useLocation } from "react-router-dom";

const pageTitles = {
  "/": "Dashboard",
  "/employees": "Employee Management",
  "/pods": "Pod Management",
  "/brands": "Brand Management",
  "/processes": "Process Management",
  "/assignments": "Employee Assignments",
  "/operating-rules": "Operating Rules",
  "/rosters": "Roster Management",
  "/calendar": "Roster Calendar",
  "/availability": "Employee Availability",
  "/weekly-offs": "Weekly Off Management",
  "/holidays": "Public Holidays",
  "/conflicts": "Conflict Management",
};

export default function Topbar({ onMenuClick }) {
  const location = useLocation();

  const title =
    pageTitles[location.pathname] || "Smart Roster Management";

  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/95 px-4 backdrop-blur sm:px-7">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
        >
          <Menu size={22} />
        </button>

        <div>
          <h2 className="text-lg font-bold text-slate-900">
            {title}
          </h2>
          <p className="hidden text-xs text-slate-500 sm:block">
            Manage your workforce and monthly schedules
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 sm:gap-4">
        <button
          aria-label="Search"
          className="rounded-xl p-2.5 text-slate-500 hover:bg-slate-100"
        >
          <Search size={19} />
        </button>

        <button
          aria-label="Notifications"
          className="relative rounded-xl p-2.5 text-slate-500 hover:bg-slate-100"
        >
          <Bell size={19} />
        </button>

        <div className="hidden h-9 w-9 items-center justify-center rounded-full bg-indigo-100 text-sm font-bold text-indigo-700 sm:flex">
          A
        </div>
      </div>
    </header>
  );
}