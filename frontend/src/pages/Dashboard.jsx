import { useEffect, useState } from "react";
import {
  Users,
  Network,
  Building2,
  GitBranch,
  CalendarDays,
  AlertTriangle,
  ArrowUpRight,
  RefreshCw,
  Activity,
} from "lucide-react";

import api from "../api/client";

function StatCard({ title, value, description, icon: Icon, color }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-slate-500">
            {title}
          </p>

          <h3 className="mt-3 text-3xl font-bold tracking-tight text-slate-900">
            {value}
          </h3>
        </div>

        <div className={`rounded-xl p-3 ${color}`}>
          <Icon size={21} />
        </div>
      </div>

      <p className="mt-4 text-xs text-slate-500">
        {description}
      </p>
    </div>
  );
}

function getList(response) {
  const data = response.data;

  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.items)) return data.items;
  if (Array.isArray(data?.data)) return data.data;

  return [];
}

function formatMonth(year, month) {
  return new Date(year, month - 1).toLocaleDateString("en-IN", {
    month: "long",
    year: "numeric",
  });
}

export default function Dashboard() {
  const [stats, setStats] = useState({
    employees: 0,
    pods: 0,
    brands: 0,
    processes: 0,
    rosters: 0,
  });

  const [recentRosters, setRecentRosters] = useState([]);
  const [validation, setValidation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = async () => {
    setLoading(true);
    setError("");

    try {
      const endpoints = [
        api.get("/employees/"),
        api.get("/pods/"),
        api.get("/brands/"),
        api.get("/processes/"),
        api.get("/rosters/"),
      ];

      const results = await Promise.allSettled(endpoints);

      const [employeesResult, podsResult, brandsResult,
        processesResult, rostersResult] = results;

      const employees = employeesResult.status === "fulfilled"
        ? getList(employeesResult.value)
        : [];

      const pods = podsResult.status === "fulfilled"
        ? getList(podsResult.value)
        : [];

      const brands = brandsResult.status === "fulfilled"
        ? getList(brandsResult.value)
        : [];

      const processes = processesResult.status === "fulfilled"
        ? getList(processesResult.value)
        : [];

      const rosters = rostersResult.status === "fulfilled"
        ? getList(rostersResult.value)
        : [];

      setStats({
        employees: employees.length,
        pods: pods.length,
        brands: brands.length,
        processes: processes.length,
        rosters: rosters.length,
      });

      const sortedRosters = [...rosters].sort((a, b) => {
        const dateA = new Date(a.year, a.month - 1);
        const dateB = new Date(b.year, b.month - 1);
        return dateB - dateA;
      });

      setRecentRosters(sortedRosters.slice(0, 5));

      const latestRoster = sortedRosters[0];

      if (latestRoster?.id) {
        try {
          const validationResponse = await api.get(
            `/rosters/${latestRoster.id}/validate`
          );

          setValidation(validationResponse.data);
        } catch {
          setValidation(null);
        }
      } else {
        setValidation(null);
      }

      const failedRequests = results.filter(
        (result) => result.status === "rejected"
      );

      if (failedRequests.length > 0) {
        setError(
          "Some dashboard information could not be loaded. Check the relevant backend API endpoints."
        );
      }
    } catch {
      setError(
        "Unable to load dashboard information. Check whether the backend server is running."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const cards = [
    {
      title: "Total Employees",
      value: stats.employees,
      description: "Employees registered in the system",
      icon: Users,
      color: "bg-blue-50 text-blue-600",
    },
    {
      title: "Total Pods",
      value: stats.pods,
      description: "Operational pods",
      icon: Network,
      color: "bg-violet-50 text-violet-600",
    },
    {
      title: "Total Brands",
      value: stats.brands,
      description: "Brands configured",
      icon: Building2,
      color: "bg-amber-50 text-amber-600",
    },
    {
      title: "Total Processes",
      value: stats.processes,
      description: "Processes configured",
      icon: GitBranch,
      color: "bg-emerald-50 text-emerald-600",
    },
    {
      title: "Generated Rosters",
      value: stats.rosters,
      description: "Monthly rosters created",
      icon: CalendarDays,
      color: "bg-indigo-50 text-indigo-600",
    },
  ];

  return (
    <div className="space-y-7">
      {/* Welcome section */}
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-indigo-600">
            WORKFORCE OVERVIEW
          </p>

          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Welcome to SmartRoster
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Monitor employees, operational processes and monthly schedules.
          </p>
        </div>

        <button
          onClick={loadDashboard}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw
            size={16}
            className={loading ? "animate-spin" : ""}
          />
          Refresh Data
        </button>
      </section>

      {error && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          {error}
        </div>
      )}

      {/* Statistics */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-800">
            Organization Statistics
          </h2>

          <span className="text-xs text-slate-400">
            Live backend data
          </span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {cards.map((card) => (
            <StatCard
              key={card.title}
              {...card}
              value={loading ? "..." : card.value}
            />
          ))}
        </div>
      </section>

      {/* Roster and validation overview */}
      <section className="grid gap-5 xl:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm xl:col-span-2">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="font-bold text-slate-900">
                Recent Rosters
              </h2>
              <p className="mt-1 text-xs text-slate-500">
                Recently generated monthly schedules
              </p>
            </div>

            <CalendarDays className="text-slate-400" size={21} />
          </div>

          {loading ? (
            <p className="py-8 text-center text-sm text-slate-400">
              Loading rosters...
            </p>
          ) : recentRosters.length === 0 ? (
            <div className="rounded-xl bg-slate-50 px-4 py-10 text-center">
              <CalendarDays
                className="mx-auto mb-3 text-slate-400"
                size={30}
              />

              <p className="font-semibold text-slate-700">
                No rosters generated yet
              </p>

              <p className="mt-1 text-sm text-slate-500">
                Generate your first monthly roster to see it here.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {recentRosters.map((roster) => (
                <div
                  key={roster.id}
                  className="flex items-center justify-between gap-3 py-4"
                >
                  <div className="flex items-center gap-3">
                    <div className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
                      <CalendarDays size={19} />
                    </div>

                    <div>
                      <p className="text-sm font-semibold text-slate-800">
                        {formatMonth(roster.year, roster.month)}
                      </p>

                      <p className="text-xs text-slate-500">
                        Roster #{roster.id}
                      </p>
                    </div>
                  </div>

                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-600">
                    {roster.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Validation summary */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-5 flex items-center gap-3">
            <div className="rounded-xl bg-amber-50 p-2.5 text-amber-600">
              <AlertTriangle size={20} />
            </div>

            <div>
              <h2 className="font-bold text-slate-900">
                Conflict Overview
              </h2>

              <p className="text-xs text-slate-500">
                Latest roster validation
              </p>
            </div>
          </div>

          {loading ? (
            <p className="py-8 text-center text-sm text-slate-400">
              Checking validation...
            </p>
          ) : !validation ? (
            <p className="rounded-xl bg-slate-50 p-5 text-center text-sm text-slate-500">
              Generate a roster to view its validation summary.
            </p>
          ) : (
            <>
              <div className="rounded-xl bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Total conflicts
                </p>

                <p className="mt-1 text-3xl font-bold text-slate-900">
                  {validation.total_conflicts}
                </p>
              </div>

              <div className="mt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-600">
                    Errors
                  </span>

                  <span className="font-bold text-red-600">
                    {validation.error_count}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-600">
                    Warnings
                  </span>

                  <span className="font-bold text-amber-600">
                    {validation.warning_count}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-600">
                    Validation status
                  </span>

                  <span
                    className={`rounded-full px-2.5 py-1 text-xs font-bold ${
                      validation.is_valid
                        ? "bg-emerald-100 text-emerald-700"
                        : "bg-red-100 text-red-700"
                    }`}
                  >
                    {validation.is_valid ? "Valid" : "Needs Review"}
                  </span>
                </div>
              </div>
            </>
          )}
        </div>
      </section>

      {/* System status */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-emerald-50 p-2.5 text-emerald-600">
            <Activity size={21} />
          </div>

          <div className="flex-1">
            <h2 className="font-bold text-slate-900">
              SmartRoster Management System
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              Workforce planning and roster management platform
            </p>
          </div>

          <ArrowUpRight className="text-slate-400" size={19} />
        </div>
      </section>
    </div>
  );
}