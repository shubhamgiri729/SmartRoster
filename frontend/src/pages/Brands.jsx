import EntityManagement from "../components/EntityManagement";
export default function Brands() {
  return <EntityManagement config={{
    title: "Brand Management", singular: "Brand", endpoint: "/brands/", statusEndpoint: "status",
    description: "Create and maintain the brands supported by your operational teams.",
    searchFields: ["name", "code", "description"],
    fields: [
      { name: "name", label: "Brand name", required: true },
      { name: "code", label: "Brand code", required: true },
      { name: "description", label: "Description", type: "textarea" },
    ],
    columns: [
      { label: "Brand", key: "name" }, { label: "Code", key: "code" },
      { label: "Description", key: "description" },
      { label: "Status", render: (r) => r.is_active ? "Active" : "Inactive" },
    ],
  }} />;
}
