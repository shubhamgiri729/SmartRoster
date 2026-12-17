import EntityManagement from "../components/EntityManagement";
export default function Processes() {
  return <EntityManagement config={{
    title: "Process Management", singular: "Process", endpoint: "/processes/", statusEndpoint: "status",
    description: "Define the processes performed for each brand.",
    searchFields: ["name", "code", "description"],
    lookups: [{ key: "brands", endpoint: "/brands/" }],
    fields: [
      { name: "brand_id", label: "Brand", type: "select", lookup: "brands", required: true, optionLabel: (b) => `${b.name} (${b.code})` },
      { name: "name", label: "Process name", required: true },
      { name: "code", label: "Process code", required: true },
      { name: "description", label: "Description", type: "textarea" },
    ],
    columns: [
      { label: "Process", key: "name" }, { label: "Code", key: "code" },
      { label: "Brand", render: (r, l) => l.brands?.find((b) => b.id === r.brand_id)?.name || `Brand #${r.brand_id}` },
      { label: "Status", render: (r) => r.is_active ? "Active" : "Inactive" },
    ],
  }} />;
}
