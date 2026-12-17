import { useEffect, useMemo, useState } from "react";
import {
  Search,
  Plus,
  Users,
  Pencil,
  RefreshCw,
  X,
  UserRound,
  Mail,
  Phone,
  BriefcaseBusiness,
} from "lucide-react";

import api from "../api/client";

const initialForm = {
  employee_code: "",
  first_name: "",
  last_name: "",
  email: "",
  phone: "",
  pod_id: "",
  is_pod_lead: false,
};

function Employees() {
  const [employees, setEmployees] = useState([]);
  const [pods, setPods] = useState([]);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [search, setSearch] = useState("");
  const [podFilter, setPodFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingEmployee, setEditingEmployee] = useState(null);
  const [form, setForm] = useState(initialForm);

  // Load employees and pods.
  const loadData = async () => {
    setLoading(true);
    setError("");

    try {
      const [employeeResponse, podResponse] = await Promise.all([
        api.get("/employees/"),
        api.get("/pods/"),
      ]);

      setEmployees(employeeResponse.data);
      setPods(podResponse.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load employee information."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Filter employees on the frontend.
  const filteredEmployees = useMemo(() => {
    return employees.filter((employee) => {
      const searchText = search.toLowerCase();

      const matchesSearch = [
        employee.first_name,
        employee.last_name,
        employee.employee_code,
        employee.email,
      ]
        .filter(Boolean)
        .some((value) =>
          value.toLowerCase().includes(searchText)
        );

      const matchesPod =
        !podFilter ||
        String(employee.pod_id) === String(podFilter);

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "active" && employee.is_active) ||
        (statusFilter === "inactive" && !employee.is_active);

      return matchesSearch && matchesPod && matchesStatus;
    });
  }, [employees, search, podFilter, statusFilter]);

  const activeCount = employees.filter(
    (employee) => employee.is_active
  ).length;

  const inactiveCount = employees.length - activeCount;

  const getPodName = (podId) => {
    const pod = pods.find(
      (item) => String(item.id) === String(podId)
    );

    return pod?.name || "Unassigned";
  };

  // Open modal for creating an employee.
  const openCreateModal = () => {
    setEditingEmployee(null);
    setForm(initialForm);
    setError("");
    setSuccess("");
    setModalOpen(true);
  };

  // Open modal for editing an employee.
  const openEditModal = (employee) => {
    setEditingEmployee(employee);

    setForm({
      employee_code: employee.employee_code || "",
      first_name: employee.first_name || "",
      last_name: employee.last_name || "",
      email: employee.email || "",
      phone: employee.phone || "",
      pod_id: employee.pod_id
        ? String(employee.pod_id)
        : "",
      is_pod_lead: Boolean(employee.is_pod_lead),
    });

    setError("");
    setSuccess("");
    setModalOpen(true);
  };

  const handleChange = (event) => {
    const { name, value, type, checked } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  // Create or update employee.
  const handleSubmit = async (event) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setSuccess("");

    const payload = {
      ...form,
      pod_id: Number(form.pod_id),
    };

    try {
      if (editingEmployee) {
        await api.patch(
          `/employees/${editingEmployee.id}`,
          payload
        );

        setSuccess("Employee updated successfully.");
      } else {
        await api.post("/employees/", payload);

        setSuccess("Employee created successfully.");
      }

      setModalOpen(false);
      setForm(initialForm);

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to save employee information."
      );
    } finally {
      setSaving(false);
    }
  };

  // Activate or deactivate an employee.
  const toggleEmployeeStatus = async (employee) => {
    const action = employee.is_active
      ? "deactivate"
      : "activate";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} ${employee.first_name} ${employee.last_name}?`
    );

    if (!confirmed) return;

    setError("");
    setSuccess("");

    try {
      await api.patch(
        `/employees/${employee.id}/status`,
        null,
        {
          params: {
            is_active: !employee.is_active,
          },
        }
      );

      setSuccess(
        `Employee ${action}d successfully.`
      );

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update employee status."
      );
    }
  };

  return (
    <div className="space-y-6">

      {/* Page heading */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Employee Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage employees, their pods and employment status.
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
            Add Employee
          </button>
        </div>
      </div>

      {/* Feedback messages */}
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
          title="Total Employees"
          value={employees.length}
          icon={<Users size={21} />}
        />

        <StatCard
          title="Active Employees"
          value={activeCount}
          icon={<UserRound size={21} />}
        />

        <StatCard
          title="Inactive Employees"
          value={inactiveCount}
          icon={<BriefcaseBusiness size={21} />}
        />

      </div>

      {/* Filters */}
      <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">

        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">

          <div className="relative">
            <Search
              size={18}
              className="absolute left-3 top-3 text-slate-400"
            />

            <input
              type="text"
              placeholder="Search name, code or email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-slate-200 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-indigo-500"
            />
          </div>

          <select
            value={podFilter}
            onChange={(e) => setPodFilter(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-500"
          >
            <option value="">All Pods</option>

            {pods.map((pod) => (
              <option key={pod.id} value={pod.id}>
                {pod.name}
              </option>
            ))}
          </select>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-500"
          >
            <option value="all">All Employees</option>
            <option value="active">Active Only</option>
            <option value="inactive">Inactive Only</option>
          </select>

        </div>
      </div>

      {/* Employee table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

        <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
          <div>
            <h2 className="font-semibold text-slate-800">
              Employee Directory
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              Showing {filteredEmployees.length} of {employees.length} employees
            </p>
          </div>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading employees...
          </div>
        ) : filteredEmployees.length === 0 ? (
          <div className="p-10 text-center">
            <Users
              size={35}
              className="mx-auto mb-3 text-slate-300"
            />

            <p className="font-medium text-slate-700">
              No employees found
            </p>

            <p className="mt-1 text-sm text-slate-500">
              Try changing your search or filters.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[850px] text-left text-sm">

              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-4">Employee</th>
                  <th className="px-5 py-4">Employee Code</th>
                  <th className="px-5 py-4">Pod</th>
                  <th className="px-5 py-4">Role</th>
                  <th className="px-5 py-4">Status</th>
                  <th className="px-5 py-4 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">

                {filteredEmployees.map((employee) => (
                  <tr
                    key={employee.id}
                    className="hover:bg-slate-50"
                  >
                    <td className="px-5 py-4">
                      <div className="font-medium text-slate-800">
                        {employee.first_name} {employee.last_name}
                      </div>

                      <div className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                        <Mail size={12} />
                        {employee.email}
                      </div>

                      {employee.phone && (
                        <div className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                          <Phone size={12} />
                          {employee.phone}
                        </div>
                      )}
                    </td>

                    <td className="px-5 py-4 font-medium text-slate-700">
                      {employee.employee_code}
                    </td>

                    <td className="px-5 py-4 text-slate-600">
                      {getPodName(employee.pod_id)}
                    </td>

                    <td className="px-5 py-4">
                      {employee.is_pod_lead ? (
                        <span className="rounded-full bg-purple-50 px-3 py-1 text-xs font-medium text-purple-700">
                          Pod Lead
                        </span>
                      ) : (
                        <span className="text-slate-500">
                          Employee
                        </span>
                      )}
                    </td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${
                          employee.is_active
                            ? "bg-green-50 text-green-700"
                            : "bg-red-50 text-red-700"
                        }`}
                      >
                        {employee.is_active
                          ? "Active"
                          : "Inactive"}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <div className="flex justify-end gap-2">

                        <button
                          onClick={() =>
                            openEditModal(employee)
                          }
                          title="Edit employee"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100"
                        >
                          <Pencil size={15} />
                        </button>

                        <button
                          onClick={() =>
                            toggleEmployeeStatus(employee)
                          }
                          title={
                            employee.is_active
                              ? "Deactivate"
                              : "Activate"
                          }
                          className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-100"
                        >
                          {employee.is_active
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

      {/* Add/Edit Employee Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">

          <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl bg-white shadow-xl">

            <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">

              <div>
                <h2 className="text-lg font-bold text-slate-800">
                  {editingEmployee
                    ? "Edit Employee"
                    : "Add New Employee"}
                </h2>

                <p className="mt-1 text-xs text-slate-500">
                  Enter employee information below.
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

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

                <FormField label="Employee Code">
                  <input
                    name="employee_code"
                    value={form.employee_code}
                    onChange={handleChange}
                    required
                    className="form-input"
                    placeholder="EMP031"
                  />
                </FormField>

                <FormField label="First Name">
                  <input
                    name="first_name"
                    value={form.first_name}
                    onChange={handleChange}
                    required
                    className="form-input"
                    placeholder="First name"
                  />
                </FormField>

                <FormField label="Last Name">
                  <input
                    name="last_name"
                    value={form.last_name}
                    onChange={handleChange}
                    required
                    className="form-input"
                    placeholder="Last name"
                  />
                </FormField>

                <FormField label="Email Address">
                  <input
                    type="email"
                    name="email"
                    value={form.email}
                    onChange={handleChange}
                    required
                    className="form-input"
                    placeholder="employee@example.com"
                  />
                </FormField>

                <FormField label="Phone Number">
                  <input
                    name="phone"
                    value={form.phone}
                    onChange={handleChange}
                    className="form-input"
                    placeholder="Phone number"
                  />
                </FormField>

                <FormField label="Operational Pod">
                  <select
                    name="pod_id"
                    value={form.pod_id}
                    onChange={handleChange}
                    required
                    className="form-input"
                  >
                    <option value="">Select a pod</option>

                    {pods.map((pod) => (
                      <option
                        key={pod.id}
                        value={pod.id}
                      >
                        {pod.name}
                      </option>
                    ))}
                  </select>
                </FormField>

              </div>

              <label className="flex items-center gap-3 rounded-lg border border-slate-200 p-4">
                <input
                  type="checkbox"
                  name="is_pod_lead"
                  checked={form.is_pod_lead}
                  onChange={handleChange}
                  className="h-4 w-4 accent-indigo-600"
                />

                <div>
                  <p className="text-sm font-medium text-slate-800">
                    Pod Lead
                  </p>

                  <p className="text-xs text-slate-500">
                    Mark this employee as the lead of their pod.
                  </p>
                </div>
              </label>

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
                    : editingEmployee
                      ? "Update Employee"
                      : "Create Employee"}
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

export default Employees;
