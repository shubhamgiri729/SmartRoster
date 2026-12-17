import EntityManagement from "../components/EntityManagement";
export default function Holidays() {
  return <EntityManagement config={{
    title: "Public Holidays", singular: "Holiday", endpoint: "/holidays/", statusEndpoint: "status",
    description: "Maintain the public holiday calendar used by the roster scheduling rules.",
    searchFields: ["name", "holiday_date", "description"],
    fields: [
      { name: "name", label: "Holiday name", required: true },
      { name: "holiday_date", label: "Holiday date", type: "date", required: true },
      { name: "description", label: "Description", type: "textarea" },
    ],
    columns: [
      { label: "Holiday", key: "name" }, { label: "Date", key: "holiday_date" },
      { label: "Description", key: "description" },
      { label: "Status", render: (r) => r.is_active ? "Active" : "Inactive" },
    ],
  }} />;
}
