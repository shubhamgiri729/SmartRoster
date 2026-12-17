import { useCallback, useEffect, useState } from "react";
import {
  CalendarDays,
  RefreshCw,
  WandSparkles,
  Eye,
  X,
  AlertTriangle,
  CheckCircle2,
  Pencil,
  RotateCcw,
} from "lucide-react";
import api from "../api/client";

const monthNames = [
  "January", "February", "March", "April",
  "May", "June", "July", "August",
  "September", "October", "November", "December",
];

const statuses = [
  "working",
  "weekly_off",
  "leave",
  "comp_off",
  "holiday",
  "unavailable",
];

export default function Rosters() {
  const now = new Date();

  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth() + 1);

  const [rosters, setRosters] = useState([]);
  const [selected, setSelected] = useState(null);
  const [entries, setEntries] = useState([]);
  const [detail, setDetail] = useState(null);

  const [employees, setEmployees] = useState([]);
  const [processes, setProcesses] = useState([]);

  const [validation, setValidation] = useState(null);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [edit, setEdit] = useState(null);

  const [editForm, setEditForm] = useState({
    status: "working",
    process_id: "",
    shift_start: "",
    shift_end: "",
    notes: "",
  });

  // Load roster, employee and process data.
  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [r, e, p] = await Promise.all([
        api.get("/rosters/"),
        api.get("/employees/"),
        api.get("/processes/"),
      ]);

      setRosters(r.data);
      setEmployees(e.data);
      setProcesses(p.data);
    } catch (err) {
      setError(err.message || "Unable to load roster data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  // Load the selected roster and its validation results.
  const choose = async (roster) => {
    setSelected(roster);
    setError("");

    try {
      const [d, en, v] = await Promise.all([
        api.get(`/rosters/${roster.id}`),
        api.get(`/rosters/${roster.id}/entries`),
        api.get(`/rosters/${roster.id}/validate`),
      ]);

      setDetail(d.data);
      setEntries(en.data);
      setValidation(v.data);
    } catch (err) {
      setError(err.message || "Unable to load roster details.");
    }
  };

  // Generate a completely new monthly roster.
  const generate = async () => {
    if (
      !window.confirm(
        `Generate roster for ${monthNames[month - 1]} ${year}?`
      )
    ) {
      return;
    }

    setBusy(true);
    setError("");
    setNotice("");

    try {
      const res = await api.post(
        "/rosters/generate",
        null,
        {
          params: { year, month },
        }
      );

      await load();

      const roster = {
        id: res.data.roster_id,
        year: res.data.year,
        month: res.data.month,
        status: res.data.status,
      };

      await choose(roster);

      setNotice(
        `${res.data.message || "Roster generated successfully."} ` +
        `${res.data.entries_created ?? 0} entries created; ` +
        `${res.data.conflicts?.length ?? 0} generation conflicts.`
      );
    } catch (err) {
      setError(err.message || "Roster generation failed.");
    } finally {
      setBusy(false);
    }
  };

  // Regenerate an existing draft roster.
  const regenerate = async () => {
    if (!selected || selected.status !== "draft") {
      return;
    }

    const confirmed = window.confirm(
      `Regenerate the ${monthNames[selected.month - 1]} ${selected.year} roster?\n\n` +
      "The existing draft entries will be replaced with newly generated entries. " +
      "Any manual changes to the current draft will be lost."
    );

    if (!confirmed) {
      return;
    }

    setBusy(true);
    setError("");
    setNotice("");

    try {
      const res = await api.post(
        `/rosters/${selected.id}/regenerate`
      );

      // Refresh the roster list and selected roster details.
      await load();

      await choose({
        ...selected,
        status: res.data.status || selected.status,
      });

      const entriesCreated =
        res.data.entries_created ??
        res.data.summary?.total_entries ??
        0;

      const conflictCount =
        res.data.conflicts?.length ??
        res.data.validation?.total_conflicts ??
        0;

      setNotice(
        `${res.data.message || "Roster regenerated successfully."} ` +
        `${entriesCreated} entries created; ` +
        `${conflictCount} conflicts reported.`
      );
    } catch (err) {
      setError(err.message || "Roster regeneration failed.");
    } finally {
      setBusy(false);
    }
  };

  // Open the manual entry editor.
  const openEdit = (entry) => {
    setEdit(entry);

    setEditForm({
      status: entry.status,
      process_id: entry.process_id
        ? String(entry.process_id)
        : "",
      shift_start: entry.shift_start || "",
      shift_end: entry.shift_end || "",
      notes: entry.notes || "",
    });
  };

  // Save manual changes and revalidate the roster.
  const saveEdit = async (e) => {
    e.preventDefault();

    setBusy(true);
    setError("");
    setNotice("");

    try {
      const payload = {
        status: editForm.status,
        process_id: editForm.process_id
          ? Number(editForm.process_id)
          : null,
        shift_start: editForm.shift_start || null,
        shift_end: editForm.shift_end || null,
        notes: editForm.notes || null,
      };

      await api.patch(
        `/rosters/${selected.id}/entries/${edit.id}`,
        payload
      );

      setEdit(null);

      await choose(selected);

      setNotice(
        "Roster entry updated and roster revalidated."
      );
    } catch (err) {
      setError(err.message || "Unable to update roster entry.");
    } finally {
      setBusy(false);
    }
  };

  const employee = (id) =>
    employees.find((e) => e.id === id);

  const process = (id) =>
    processes.find((p) => p.id === id);

  const working = entries.filter(
    (e) => e.status === "working"
  ).length;

  const conflicts = validation?.conflicts || [];

  return (
    <div className="space-y-6">

      {/* Page heading */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Roster Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Generate monthly rosters, inspect entries,
            regenerate drafts and revalidate manual changes.
          </p>
        </div>

        <button
          onClick={load}
          disabled={loading || busy}
          className="flex items-center gap-2 rounded-lg border bg-white px-4 py-2.5 text-sm disabled:opacity-60"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Notifications */}
      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
          {notice}
        </div>
      )}

      {/* Generate monthly roster */}
      <section className="rounded-xl border bg-white p-5">
        <div className="mb-4 flex items-center gap-2">
          <WandSparkles className="text-indigo-600" />

          <h2 className="font-semibold">
            Generate monthly roster
          </h2>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-end">

          <label className="text-sm font-medium">
            Month

            <select
              className="form-input mt-1"
              value={month}
              onChange={(e) =>
                setMonth(Number(e.target.value))
              }
            >
              {monthNames.map((m, i) => (
                <option key={m} value={i + 1}>
                  {m}
                </option>
              ))}
            </select>
          </label>

          <label className="text-sm font-medium">
            Year

            <input
              type="number"
              min="2020"
              max="2100"
              className="form-input mt-1"
              value={year}
              onChange={(e) =>
                setYear(Number(e.target.value))
              }
            />
          </label>

          <button
            disabled={busy}
            onClick={generate}
            className="flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white disabled:opacity-60"
          >
            <CalendarDays size={17} />

            {busy ? "Processing..." : "Generate roster"}
          </button>
        </div>

        <p className="mt-3 text-xs text-slate-500">
          Only one roster is maintained per month.
          If a draft already exists, select it below to
          regenerate it instead of creating another roster.
        </p>
      </section>

      {/* Generated rosters */}
      <section className="overflow-hidden rounded-xl border bg-white">

        <div className="border-b px-5 py-4">
          <h2 className="font-semibold">
            Generated rosters
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            {rosters.length} roster(s) found
          </p>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-slate-500">
            Loading...
          </div>
        ) : rosters.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">
            No rosters generated yet.
          </div>
        ) : (
          <div className="divide-y">
            {rosters.map((r) => (
              <div
                key={r.id}
                className={`flex flex-col justify-between gap-3 p-4 sm:flex-row sm:items-center ${
                  selected?.id === r.id
                    ? "bg-indigo-50/60"
                    : ""
                }`}
              >
                <div>
                  <p className="font-medium text-slate-800">
                    {monthNames[r.month - 1]} {r.year}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    Roster #{r.id} · {r.status}
                  </p>
                </div>

                <button
                  onClick={() => choose(r)}
                  className="flex items-center gap-2 self-start rounded-lg border border-indigo-200 px-3 py-2 text-sm text-indigo-700 hover:bg-indigo-50"
                >
                  <Eye size={15} />
                  View roster
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Selected roster details */}
      {selected && (
        <section className="space-y-4">

          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">

            <div>
              <h2 className="text-xl font-bold text-slate-800">
                {monthNames[selected.month - 1]}{" "}
                {selected.year} details
              </h2>

              <p className="text-sm text-slate-500">
                Review generated assignments and edit entries manually.
              </p>

              <p className="mt-1 text-xs text-slate-500">
                Roster #{selected.id} · Status: {selected.status}
              </p>
            </div>

            <div className="flex flex-wrap gap-2">

              {/* Regenerate button only for draft rosters */}
              {selected.status === "draft" && (
                <button
                  onClick={regenerate}
                  disabled={busy}
                  className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-60"
                >
                  <RotateCcw size={16} />

                  {busy ? "Processing..." : "Regenerate roster"}
                </button>
              )}

              <button
                onClick={() => choose(selected)}
                disabled={busy}
                className="rounded-lg border bg-white px-3 py-2 text-sm disabled:opacity-60"
              >
                Refresh details
              </button>
            </div>
          </div>

          {/* Summary cards */}
          <div className="grid gap-3 sm:grid-cols-4">

            {[
              {
                t: "Total entries",
                v: detail?.total_entries ?? entries.length,
              },
              {
                t: "Working entries",
                v: detail?.working_entries ?? working,
              },
              {
                t: "Non-working entries",
                v: detail?.non_working_entries ?? 0,
              },
              {
                t: "Validation conflicts",
                v: validation?.total_conflicts ?? conflicts.length,
              },
            ].map((x) => (
              <div
                key={x.t}
                className="rounded-xl border bg-white p-4"
              >
                <p className="text-xs text-slate-500">
                  {x.t}
                </p>

                <p className="mt-1 text-2xl font-bold">
                  {x.v}
                </p>
              </div>
            ))}
          </div>

          {/* Validation result */}
          <div
            className={`rounded-xl border p-4 ${
              validation?.is_valid
                ? "border-emerald-200 bg-emerald-50"
                : "border-amber-200 bg-amber-50"
            }`}
          >
            <div className="flex items-center gap-2 font-semibold">

              {validation?.is_valid ? (
                <CheckCircle2 size={18} />
              ) : (
                <AlertTriangle size={18} />
              )}

              {validation?.is_valid
                ? "Roster validation passed"
                : "Roster requires attention"}
            </div>

            <p className="mt-1 text-sm">
              {validation?.message ||
                `${conflicts.length} conflict(s) detected. Review the conflicts.`}
            </p>
          </div>

          {/* Roster entries */}
          <div className="overflow-hidden rounded-xl border bg-white">

            <div className="border-b px-5 py-4">
              <h3 className="font-semibold">
                Roster entries
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Showing {entries.length} employee-day entries
              </p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full min-w-[900px] text-left text-sm">

                <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                  <tr>
                    {[
                      "Date",
                      "Employee",
                      "Process",
                      "Status",
                      "Shift",
                      "Notes",
                      "Edit",
                    ].map((x) => (
                      <th key={x} className="px-4 py-3">
                        {x}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody className="divide-y">
                  {entries.map((en) => (
                    <tr key={en.id}>

                      <td className="whitespace-nowrap px-4 py-3">
                        {en.work_date}
                      </td>

                      <td className="px-4 py-3">
                        {employee(en.employee_id)
                          ? `${employee(en.employee_id).first_name} ${employee(en.employee_id).last_name}`
                          : `#${en.employee_id}`}
                      </td>

                      <td className="px-4 py-3">
                        {process(en.process_id)?.name || "—"}
                      </td>

                      <td className="px-4 py-3 capitalize">
                        {en.status.replaceAll("_", " ")}
                      </td>

                      <td className="px-4 py-3">
                        {en.shift_start && en.shift_end
                          ? `${en.shift_start}–${en.shift_end}`
                          : "—"}
                      </td>

                      <td className="max-w-xs truncate px-4 py-3">
                        {en.notes || "—"}
                      </td>

                      <td className="px-4 py-3">
                        <button
                          onClick={() => openEdit(en)}
                          className="rounded-lg border p-2"
                          title="Edit entry"
                        >
                          <Pencil size={14} />
                        </button>
                      </td>

                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}

      {/* Manual edit modal */}
      {edit && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">

          <form
            onSubmit={saveEdit}
            className="w-full max-w-xl space-y-4 rounded-xl bg-white p-6 shadow-xl"
          >

            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold">
                  Edit roster entry
                </h2>

                <p className="text-xs text-slate-500">
                  {edit.work_date} · Employee #{edit.employee_id}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setEdit(null)}
              >
                <X />
              </button>
            </div>

            <label className="block text-sm font-medium">
              Status

              <select
                className="form-input mt-1"
                value={editForm.status}
                onChange={(e) =>
                  setEditForm({
                    ...editForm,
                    status: e.target.value,
                  })
                }
              >
                {statuses.map((s) => (
                  <option key={s} value={s}>
                    {s.replaceAll("_", " ")}
                  </option>
                ))}
              </select>
            </label>

            <label className="block text-sm font-medium">
              Process

              <select
                className="form-input mt-1"
                value={editForm.process_id}
                onChange={(e) =>
                  setEditForm({
                    ...editForm,
                    process_id: e.target.value,
                  })
                }
              >
                <option value="">No process</option>

                {processes.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} ({p.code})
                  </option>
                ))}
              </select>
            </label>

            <div className="grid gap-3 sm:grid-cols-2">

              <label className="text-sm font-medium">
                Shift start

                <input
                  type="time"
                  className="form-input mt-1"
                  value={editForm.shift_start}
                  onChange={(e) =>
                    setEditForm({
                      ...editForm,
                      shift_start: e.target.value,
                    })
                  }
                />
              </label>

              <label className="text-sm font-medium">
                Shift end

                <input
                  type="time"
                  className="form-input mt-1"
                  value={editForm.shift_end}
                  onChange={(e) =>
                    setEditForm({
                      ...editForm,
                      shift_end: e.target.value,
                    })
                  }
                />
              </label>
            </div>

            <label className="block text-sm font-medium">
              Notes

              <textarea
                rows="2"
                className="form-input mt-1"
                value={editForm.notes}
                onChange={(e) =>
                  setEditForm({
                    ...editForm,
                    notes: e.target.value,
                  })
                }
              />
            </label>

            <div className="flex justify-end gap-2">

              <button
                type="button"
                onClick={() => setEdit(null)}
                className="rounded-lg border px-4 py-2 text-sm"
              >
                Cancel
              </button>

              <button
                disabled={busy}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm text-white disabled:opacity-60"
              >
                Save and revalidate
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
