import EntityManagement from "../components/EntityManagement";
export default function OperatingRules() {
  return <EntityManagement config={{
    title: "Operating Rules", singular: "Operating Rule", endpoint: "/operating-rules/",
    description: "Set operating days, public-holiday behaviour and minimum daily process coverage.",
    searchFields: ["process_id", "minimum_staff", "effective_from", "effective_until"],
    lookups: [{ key: "processes", endpoint: "/processes/" }],
    fields: [
      { name: "process_id", label: "Process", type: "select", lookup: "processes", required: true, optionLabel: (p) => `${p.name} (${p.code})` },
      { name: "operating_days", label: "Operating days", type: "days", required: true, defaultValue: [0,1,2,3,4,5], help: "Monday = 0 and Sunday = 6." },
      { name: "exclude_public_holidays", label: "Exclude public holidays", type: "checkbox", defaultValue: true },
      { name: "minimum_staff", label: "Minimum staff", type: "number", min: 1, required: true, defaultValue: 1 },
      { name: "minimum_staff_by_weekday", label: "Staffing overrides (JSON)", type: "json", placeholder: '{"0": 2, "5": 1}', help: 'Optional JSON object. Example: {"0": 2, "5": 1}. Keys are weekday numbers 0–6.' },
      { name: "effective_from", label: "Effective from", type: "date", required: true },
      { name: "effective_until", label: "Effective until", type: "date" },
    ],
    columns: [
      { label: "Process", render: (r,l) => l.processes?.find(p=>p.id===r.process_id)?.name || `Process #${r.process_id}` },
      { label: "Operating days", render: (r) => (r.operating_days || []).map(d => ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][d]).join(", ") },
      { label: "Min. staff", key: "minimum_staff" },
      { label: "Holiday exclusion", render: (r) => r.exclude_public_holidays ? "Yes" : "No" },
      { label: "Effective period", render: (r) => `${r.effective_from} – ${r.effective_until || "Ongoing"}` },
      { label: "Status", render: (r) => r.is_active ? "Active" : "Inactive" },
    ],
  }} />;
}
