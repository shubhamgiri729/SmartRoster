import { useCallback, useEffect, useMemo, useState } from "react";
import { Plus, Pencil, RefreshCw, Search, Trash2, X, Power } from "lucide-react";
import api from "../api/client";

const pretty = (value) => {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (Array.isArray(value)) return value.map((v) => DAY_NAMES[v] ?? v).join(", ");
  return String(value);
};

const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function Field({ field, value, onChange, options = [], disabled = false }) {
  const common = {
    id: field.name,
    name: field.name,
    disabled,
    className: "form-input",
    required: field.required,
    value: value ?? "",
    onChange: (e) => onChange(field.name, e.target.value),
  };

  if (field.type === "textarea") {
    return <textarea {...common} rows={3} placeholder={field.placeholder || ""} />;
  }
  if (field.type === "select") {
    return (
      <select {...common}>
        <option value="">Select {field.label.toLowerCase()}</option>
        {(field.options ? field.options.map((label, index) => ({value:index,label})) : options).map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    );
  }
  if (field.type === "days") {
    const selected = Array.isArray(value) ? value : [];
    return (
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {DAY_NAMES.map((day, index) => (
          <label key={day} className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm">
            <input
              type="checkbox"
              checked={selected.includes(index)}
              onChange={(e) => onChange(field.name, e.target.checked ? [...selected, index].sort() : selected.filter((d) => d !== index))}
            />
            {day}
          </label>
        ))}
      </div>
    );
  }
  if (field.type === "checkbox") {
    return (
      <label className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2.5 text-sm">
        <input type="checkbox" checked={Boolean(value)} onChange={(e) => onChange(field.name, e.target.checked)} />
        {field.checkboxLabel || field.label}
      </label>
    );
  }
  return <input {...common} type={field.type === "json" ? "text" : field.type === "nullableDate" ? "date" : field.type || "text"} min={field.min} max={field.max} step={field.step} placeholder={field.placeholder || ""} />;
}

export default function EntityManagement({ config }) {
  const [rows, setRows] = useState([]);
  const [lookups, setLookups] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [modal, setModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({});

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const requests = [api.get(config.endpoint), ...(config.lookups || []).map((item) => api.get(item.endpoint))];
      const responses = await Promise.all(requests);
      setRows(Array.isArray(responses[0].data) ? responses[0].data : []);
      const next = {};
      (config.lookups || []).forEach((item, index) => { next[item.key] = responses[index + 1].data || []; });
      setLookups(next);
    } catch (e) {
      setError(e.message || `Unable to load ${config.title.toLowerCase()}.`);
    } finally {
      setLoading(false);
    }
  }, [config]);

  useEffect(() => { load(); }, [load]);

  const filtered = useMemo(() => rows.filter((row) => {
    const text = config.searchFields.map((key) => pretty(row[key])).join(" ").toLowerCase();
    const matchesText = text.includes(search.toLowerCase());
    const matchesStatus = filter === "all" || (filter === "active" && row.is_active !== false) || (filter === "inactive" && row.is_active === false);
    return matchesText && matchesStatus;
  }), [rows, search, filter, config]);

  const optionsFor = (field) => {
    if (!field.lookup) return [];
    return (lookups[field.lookup] || []).map((item) => ({ value: item.id, label: field.optionLabel ? field.optionLabel(item) : (item.name || item.employee_code || `#${item.id}`) }));
  };

  const openCreate = () => {
    setEditing(null);
    const initial = {};
    config.fields.forEach((f) => { initial[f.name] = f.defaultValue ?? (f.type === "checkbox" ? false : f.type === "days" ? [] : ""); });
    setForm(initial);
    setError("");
    setModal(true);
  };

  const openEdit = (row) => {
    setEditing(row);
    const next = {};
    config.fields.forEach((f) => { next[f.name] = row[f.name] ?? (f.type === "checkbox" ? false : f.type === "days" ? [] : "");
      if (f.type === "json" && row[f.name] && typeof row[f.name] === "object") next[f.name] = JSON.stringify(row[f.name]); });
    setForm(next);
    setError("");
    setModal(true);
  };

  const change = (name, value) => setForm((old) => ({ ...old, [name]: value }));

  const submit = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      const payload = {};
      config.fields.forEach((field) => {
        let value = form[field.name];
        if (field.type === "number" && value !== "") value = Number(value);
        if (field.type === "select" && value !== "") value = Number(value);
        if ((field.type === "nullableDate" || field.type === "date") && value === "" && !field.required) value = null;
        if (field.type === "json" && typeof value === "string") value = value.trim() ? JSON.parse(value) : null;
        payload[field.name] = value;
      });
      if (editing) {
        await api.patch(`${config.endpoint}${editing.id}`, payload);
        setSuccess(`${config.singular} updated successfully.`);
      } else {
        await api.post(config.endpoint, payload);
        setSuccess(`${config.singular} created successfully.`);
      }
      setModal(false);
      await load();
    } catch (e) {
      setError(e.message || "Unable to save changes. Check the values and try again.");
    } finally {
      setSaving(false);
    }
  };

  const toggleStatus = async (row) => {
    const next = row.is_active === false;
    if (!window.confirm(`${next ? "Activate" : "Deactivate"} ${config.singular.toLowerCase()}?`)) return;
    setError(""); setSuccess("");
    try {
      if (config.statusEndpoint) {
        await api.patch(`${config.endpoint}${row.id}/${config.statusEndpoint}`, null, { params: { is_active: next } });
      } else {
        await api.patch(`${config.endpoint}${row.id}`, { is_active: next });
      }
      setSuccess(`${config.singular} ${next ? "activated" : "deactivated"}.`);
      await load();
    } catch (e) { setError(e.message || "Status update failed."); }
  };

  const remove = async (row) => {
    if (!window.confirm(`Remove this ${config.singular.toLowerCase()} record?`)) return;
    try {
      await api.delete(`${config.endpoint}${row.id}`);
      setSuccess(`${config.singular} removed.`);
      await load();
    } catch (e) { setError(e.message || "Unable to remove this record."); }
  };

  const displayValue = (row, column) => {
    if (column.render) return column.render(row, lookups);
    return pretty(row[column.key]);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">{config.title}</h1>
          <p className="mt-1 text-sm text-slate-500">{config.description}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={load} className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"><RefreshCw size={16}/> Refresh</button>
          <button onClick={openCreate} className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"><Plus size={17}/> {config.addLabel || `Add ${config.singular}`}</button>
        </div>
      </div>

      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {success && <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">{success}</div>}

      <div className={`grid grid-cols-1 gap-3 ${config.hasStatus === false ? "sm:grid-cols-2" : "sm:grid-cols-3"}`}>
        <div className="rounded-xl border border-slate-200 bg-white p-4"><p className="text-xs text-slate-500">Total records</p><p className="mt-1 text-2xl font-bold text-slate-800">{rows.length}</p></div>
        {config.hasStatus !== false && <div className="rounded-xl border border-slate-200 bg-white p-4"><p className="text-xs text-slate-500">Active</p><p className="mt-1 text-2xl font-bold text-emerald-600">{rows.filter((r) => r.is_active !== false).length}</p></div>}
        <div className="rounded-xl border border-slate-200 bg-white p-4"><p className="text-xs text-slate-500">Currently displayed</p><p className="mt-1 text-2xl font-bold text-indigo-600">{filtered.length}</p></div>
      </div>

      <div className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row">
        <div className="relative flex-1"><Search size={17} className="absolute left-3 top-3 text-slate-400"/><input className="w-full rounded-lg border border-slate-200 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-indigo-500" placeholder={`Search ${config.title.toLowerCase()}...`} value={search} onChange={(e) => setSearch(e.target.value)}/></div>
        {config.hasStatus !== false && <select className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm" value={filter} onChange={(e) => setFilter(e.target.value)}><option value="all">All statuses</option><option value="active">Active</option><option value="inactive">Inactive</option></select>}
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="border-b border-slate-100 px-5 py-4"><h2 className="font-semibold text-slate-800">{config.tableTitle || `${config.singular} Directory`}</h2><p className="mt-1 text-xs text-slate-500">Showing {filtered.length} of {rows.length} records</p></div>
        {loading ? <div className="p-10 text-center text-sm text-slate-500">Loading...</div> : filtered.length === 0 ? <div className="p-10 text-center text-sm text-slate-500">No records found. Add a record or change your search filters.</div> :
          <div className="overflow-x-auto"><table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500"><tr>{config.columns.map((c) => <th key={c.label} className="px-5 py-4">{c.label}</th>)}<th className="px-5 py-4 text-right">Actions</th></tr></thead>
            <tbody className="divide-y divide-slate-100">{filtered.map((row) => <tr key={row.id} className="hover:bg-slate-50">
              {config.columns.map((c) => <td key={c.label} className="px-5 py-4 text-slate-700">{displayValue(row, c)}</td>)}
              <td className="px-5 py-4"><div className="flex justify-end gap-2">
                {config.editable !== false && <button onClick={() => openEdit(row)} title="Edit" className="rounded-lg border border-slate-200 p-2 hover:bg-slate-100"><Pencil size={15}/></button>}
                {config.deletable ? <button onClick={() => remove(row)} title="Delete" className="rounded-lg border border-red-200 p-2 text-red-600 hover:bg-red-50"><Trash2 size={15}/></button> : config.hasStatus !== false ? <button onClick={() => toggleStatus(row)} title="Toggle active status" className="rounded-lg border border-slate-200 p-2 hover:bg-slate-100"><Power size={15}/></button> : null}
              </div></td>
            </tr>)}</tbody>
          </table></div>}
      </div>

      {modal && <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
        <div className="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-xl bg-white shadow-xl">
          <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4"><div><h2 className="text-lg font-bold text-slate-800">{editing ? `Edit ${config.singular}` : `Add ${config.singular}`}</h2><p className="mt-1 text-xs text-slate-500">Fields marked required must be completed.</p></div><button onClick={() => setModal(false)} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><X size={20}/></button></div>
          <form onSubmit={submit} className="space-y-4 p-6">
            {error && <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              {config.fields.map((field) => <div key={field.name} className={field.type === "textarea" || field.type === "days" ? "sm:col-span-2" : ""}>
                <label htmlFor={field.name} className="mb-1.5 block text-sm font-medium text-slate-700">{field.label}{field.required ? " *" : ""}</label>
                <Field field={field} value={form[field.name]} onChange={change} options={optionsFor(field)} disabled={Boolean(editing && field.immutableOnEdit)}/>
                {field.help && <p className="mt-1 text-xs text-slate-500">{field.help}</p>}
              </div>)}
            </div>
            <div className="flex justify-end gap-2 border-t border-slate-100 pt-4"><button type="button" onClick={() => setModal(false)} className="rounded-lg border border-slate-200 px-4 py-2 text-sm">Cancel</button><button disabled={saving} className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-medium text-white disabled:opacity-60">{saving ? "Saving..." : editing ? "Save changes" : "Create record"}</button></div>
          </form>
        </div>
      </div>}
    </div>
  );
}
