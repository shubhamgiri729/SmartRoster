import EntityManagement from "../components/EntityManagement";
const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
export default function WeeklyOffs() {
  return <EntityManagement config={{
    title: "Weekly Off Management", singular: "Weekly Off", endpoint: "/weekly-offs/",
    description: "Configure each employee's recurring weekly day off. Multiple off days per employee are supported.",
    searchFields: ["employee_id", "day_of_week"], hasStatus: false, deletable: true, editable: false,
    lookups: [{ key: "employees", endpoint: "/employees/" }],
    fields: [
      { name: "employee_id", label: "Employee", type: "select", lookup: "employees", required: true, optionLabel: (e) => `${e.employee_code} — ${e.first_name} ${e.last_name}` },
      { name: "day_of_week", label: "Weekly off day", type: "select", required: true, defaultValue: 6, options: days },
    ],
    columns: [
      { label: "Employee", render: (r,l) => { const e=l.employees?.find(x=>x.id===r.employee_id); return e ? `${e.employee_code} — ${e.first_name} ${e.last_name}` : `Employee #${r.employee_id}`; } },
      { label: "Day of week", render: (r) => days[r.day_of_week] || "—" },
    ],
  }} />;
}
