import EntityManagement from "../components/EntityManagement";
export default function Assignments() {
  return <EntityManagement config={{
    title: "Employee Assignments", singular: "Assignment", endpoint: "/assignments/",
    description: "Map employees to the processes they are trained and authorized to handle.",
    searchFields: ["employee_id", "process_id", "assigned_from", "assigned_until"],
    lookups: [{ key: "employees", endpoint: "/employees/" }, { key: "processes", endpoint: "/processes/" }, { key: "brands", endpoint: "/brands/" }],
    fields: [
      { name: "employee_id", label: "Employee", type: "select", immutableOnEdit: true, lookup: "employees", required: true, optionLabel: (e) => `${e.employee_code} — ${e.first_name} ${e.last_name}` },
      { name: "process_id", label: "Process", type: "select", immutableOnEdit: true, lookup: "processes", required: true, optionLabel: (p) => `${p.name} (${p.code})` },
      { name: "assigned_from", label: "Assigned from", type: "date", required: true },
      { name: "assigned_until", label: "Assigned until", type: "date" },
    ],
    columns: [
      { label: "Employee", render: (r,l) => { const e=l.employees?.find(x=>x.id===r.employee_id); return e ? `${e.employee_code} — ${e.first_name} ${e.last_name}` : `Employee #${r.employee_id}`; } },
      { label: "Process", render: (r,l) => l.processes?.find(x=>x.id===r.process_id)?.name || `Process #${r.process_id}` },
      { label: "Brand", render: (r,l) => { const p=l.processes?.find(x=>x.id===r.process_id); return l.brands?.find(x=>x.id===p?.brand_id)?.name || "—"; } },
      { label: "Start date", key: "assigned_from" }, { label: "End date", key: "assigned_until" },
      { label: "Status", render: (r) => r.is_active ? "Active" : "Inactive" },
    ],
  }} />;
}
