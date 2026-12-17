import { useEffect, useMemo, useState } from "react";
import {
  Search,
  Plus,
  Users,
  Pencil,
  RefreshCw,
  X,
  Layers,
  Power,
} from "lucide-react";

import api from "../api/client";

const initialForm = {
  name: "",
  code: "",
  description: "",
};

function Pods() {
  const [pods, setPods] = useState([]);
  const [employees, setEmployees] = useState([]);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingPod, setEditingPod] = useState(null);
  const [form, setForm] = useState(initialForm);

  // Load pods and employees.
  const loadData = async () => {
    setLoading(true);
    setError("");

    try {
      const [podResponse, employeeResponse] = await Promise.all([
        api.get("/pods/"),
        api.get("/employees/"),
      ]);

      setPods(podResponse.data);
      setEmployees(employeeResponse.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load pod information."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Calculate pod employee count.
  const getEmployeeCount = (podId) => {
    return employees.filter(
      (employee) =>
        Number(employee.pod_id) === Number(podId)
    ).length;
  };

  // Filter pods.
  const filteredPods = useMemo(() => {
    return pods.filter((pod) => {
      const searchText = search.toLowerCase();

      const matchesSearch = [
        pod.name,
        pod.code,
        pod.description,
      ]
        .filter(Boolean)
        .some((value) =>
          value.toLowerCase().includes(searchText)
        );

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "active" && pod.is_active) ||
        (statusFilter === "inactive" && !pod.is_active);

      return matchesSearch && matchesStatus;
    });
  }, [pods, search, statusFilter]);

  const activeCount = pods.filter(
    (pod) => pod.is_active
  ).length;

  const inactiveCount = pods.length - activeCount;

  const totalAssignedEmployees = employees.filter(
    (employee) => employee.pod_id !== null
  ).length;

  // Open create modal.
  const openCreateModal = () => {
    setEditingPod(null);
    setForm(initialForm);
    setError("");
    setModalOpen(true);
  };

  // Open edit modal.
  const openEditModal = (pod) => {
    setEditingPod(pod);

    setForm({
      name: pod.name || "",
      code: pod.code || "",
      description: pod.description || "",
    });

    setError("");
    setModalOpen(true);
  };

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // Create or update pod.
  const handleSubmit = async (event) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setSuccess("");

    const payload = {
      name: form.name.trim(),
      code: form.code.trim().toUpperCase(),
      description: form.description.trim() || null,
    };

    try {
      if (editingPod) {
        await api.patch(
          `/pods/${editingPod.id}`,
          payload
        );

        setSuccess("Pod updated successfully.");
      } else {
        await api.post("/pods/", payload);

        setSuccess("Pod created successfully.");
      }

      setModalOpen(false);
      setForm(initialForm);

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to save pod information."
      );
    } finally {
      setSaving(false);
    }
  };

  // Activate or deactivate pod.
  const togglePodStatus = async (pod) => {
    const action = pod.is_active
      ? "deactivate"
      : "activate";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} the ${pod.name} pod?`
    );

    if (!confirmed) return;

    setError("");
    setSuccess("");

    try {
      // Pod status is updated through the existing PATCH endpoint.
      await api.patch(`/pods/${pod.id}`, {
        is_active: !pod.is_active,
      });

      setSuccess(`Pod ${action}d successfully.`);

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update pod status."
      );
    }
  };

  return (
    <div className="space-y-6">

      {/* Heading */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Pod Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Organise operational teams and manage their employees.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={loadData}
            className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            onClick={openCreateModal}
            className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"
          >
            <Plus size={17} />
            Add Pod
          </button>
        </div>
      </div>

      {/* Feedback */}
      {error && !modalOpen && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {success && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {/* Statistics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">

        <StatCard
          title="Total Pods"
          value={pods.length}
          icon={<Layers size={21} />}
        />

        <StatCard
          title="Active Pods"
          value={activeCount}
          icon={<Power size={21} />}
        />

        <StatCard
          title="Assigned Employees"
          value={totalAssignedEmployees}
          icon={<Users size={21} />}
        />

      </div>

      {/* Filters */}
      <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">

        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">

          <div className="relative">
            <Search
              size={18}
              className="absolute left-3 top-3 text-slate-400"
            />

            <input
              type="text"
              placeholder="Search pod name or code..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-slate-200 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-indigo-500"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-500"
          >
            <option value="all">All Pods</option>
            <option value="active">Active Pods</option>
            <option value="inactive">Inactive Pods</option>
          </select>

        </div>
      </div>

      {/* Pod directory */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

        <div className="border-b border-slate-100 px-5 py-4">
          <h2 className="font-semibold text-slate-800">
            Operational Pod Directory
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            Showing {filteredPods.length} of {pods.length} pods
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading pods...
          </div>
        ) : filteredPods.length === 0 ? (
          <div className="p-10 text-center">
            <Layers
              size={35}
              className="mx-auto mb-3 text-slate-300"
            />

            <p className="font-medium text-slate-700">
              No pods found
            </p>

            <p className="mt-1 text-sm text-slate-500">
              Try changing your search or filters.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[750px] text-left text-sm">

              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-4">Pod</th>
                  <th className="px-5 py-4">Pod Code</th>
                  <th className="px-5 py-4">Employees</th>
                  <th className="px-5 py-4">Status</th>
                  <th className="px-5 py-4 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredPods.map((pod) => (
                  <tr
                    key={pod.id}
                    className="hover:bg-slate-50"
                  >
                    <td className="px-5 py-4">
                      <div className="font-medium text-slate-800">
                        {pod.name}
                      </div>

                      <div className="mt-1 max-w-xs text-xs text-slate-500">
                        {pod.description || "No description"}
                      </div>
                    </td>

                    <td className="px-5 py-4">
                      <span className="rounded-md bg-slate-100 px-2.5 py-1 font-medium text-slate-700">
                        {pod.code}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <div className="flex items-center gap-2 text-slate-700">
                        <Users size={16} className="text-slate-400" />
                        {getEmployeeCount(pod.id)}
                      </div>
                    </td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${
                          pod.is_active
                            ? "bg-green-50 text-green-700"
                            : "bg-red-50 text-red-700"
                        }`}
                      >
                        {pod.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-2">

                        <button
                          onClick={() => openEditModal(pod)}
                          title="Edit pod"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100"
                        >
                          <Pencil size={15} />
                        </button>

                        <button
                          onClick={() => togglePodStatus(pod)}
                          title={
                            pod.is_active
                              ? "Deactivate pod"
                              : "Activate pod"
                          }
                          className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-100"
                        >
                          {pod.is_active
                            ? "Deactivate"
                            : "Activate"}
                        </button>

                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>

            </table>
          </div>
        )}

      </div>

      {/* Create/Edit Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">

          <div className="w-full max-w-xl overflow-hidden rounded-xl bg-white shadow-xl">

            <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
              <div>
                <h2 className="text-lg font-bold text-slate-800">
                  {editingPod ? "Edit Pod" : "Create New Pod"}
                </h2>

                <p className="mt-1 text-xs text-slate-500">
                  Enter the operational pod details.
                </p>
              </div>

              <button
                onClick={() => setModalOpen(false)}
                className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              >
                <X size={20} />
              </button>
            </div>

            <form
              onSubmit={handleSubmit}
              className="space-y-5 p-6"
            >

              {error && (
                <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                  {error}
                </div>
              )}

              <FormField label="Pod Name">
                <input
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  required
                  maxLength={100}
                  placeholder="Example: Operations Pod A"
                  className="form-input"
                />
              </FormField>

              <FormField label="Pod Code">
                <input
                  name="code"
                  value={form.code}
                  onChange={handleChange}
                  required
                  maxLength={30}
                  placeholder="Example: POD-A"
                  className="form-input"
                />
              </FormField>

              <FormField label="Description">
                <textarea
                  name="description"
                  value={form.description}
                  onChange={handleChange}
                  rows={3}
                  placeholder="Describe the responsibilities of this pod..."
                  className="form-input resize-none"
                />
              </FormField>

              <div className="flex justify-end gap-3 border-t border-slate-100 pt-4">

                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="rounded-lg border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-60"
                >
                  {saving
                    ? "Saving..."
                    : editingPod
                      ? "Update Pod"
                      : "Create Pod"}
                </button>

              </div>

            </form>

          </div>
        </div>
      )}

    </div>
  );
}

function StatCard({ title, value, icon }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-500">{title}</p>

        <div className="rounded-lg bg-indigo-50 p-2 text-indigo-600">
          {icon}
        </div>
      </div>

      <p className="mt-3 text-2xl font-bold text-slate-800">
        {value}
      </p>
    </div>
  );
}

function FormField({ label, children }) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium text-slate-700">
        {label}
      </label>

      {children}
    </div>
  );
}

export default Pods;
