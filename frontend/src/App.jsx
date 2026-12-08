import { useEffect, useState } from "react";
import "./App.css";

const API = `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/employees`;
const LIMIT = 5;

const emptyForm = {
  name: "",
  email: "",
  department: "",
  designation: "",
  salary: "",
};

export default function App() {
  const [employees, setEmployees] = useState([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(emptyForm);
  const [editId, setEditId] = useState(null);
  const [error, setError] = useState("");

  // Load employees whenever page or search changes
  const loadEmployees = async () => {
    try {
      const res = await fetch(`${API}?page=${page}&limit=${LIMIT}&search=${search}`);
      const data = await res.json();
      setEmployees(data.items);
      setPages(data.pages);
    } catch {
      setError("Cannot reach the API. Is uvicorn running?");
    }
  };

  useEffect(() => {
    loadEmployees();
  }, [page, search]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  // Create or update, depending on editId
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const body = {
      ...form,
      department: form.department || null,
      salary: Number(form.salary),
    };

    const url = editId ? `${API}/${editId}` : API;
    const method = editId ? "PUT" : "POST";

    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (!res.ok) {
      const err = await res.json();
      setError(typeof err.detail === "string" ? err.detail : "Invalid data");
      return;
    }

    setForm(emptyForm);
    setEditId(null);
    loadEmployees();
  };

  const handleEdit = (emp) => {
    setEditId(emp.id);
    setForm({
      name: emp.name,
      email: emp.email,
      department: emp.department || "",
      designation: emp.designation,
      salary: emp.salary,
    });
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this employee?")) return;
    await fetch(`${API}/${id}`, { method: "DELETE" });
    loadEmployees();
  };

  return (
    <div className="container">
      <h1>Employee Management</h1>

      {/* Form */}
      <form onSubmit={handleSubmit} className="form">
        <input name="name" placeholder="Name" value={form.name} onChange={handleChange} required />
        <input name="email" type="email" placeholder="Email" value={form.email} onChange={handleChange} required />
        <input name="department" placeholder="Department" value={form.department} onChange={handleChange} />
        <input name="designation" placeholder="Designation" value={form.designation} onChange={handleChange} required />
        <input name="salary" type="number" placeholder="Salary" value={form.salary} onChange={handleChange} required />
        <button type="submit">{editId ? "Update" : "Add"}</button>
        {editId && (
          <button type="button" onClick={() => { setEditId(null); setForm(emptyForm); }}>
            Cancel
          </button>
        )}
      </form>

      {error && <p className="error">{error}</p>}

      {/* Search */}
      <input
        className="search"
        placeholder="Search by name, email or department..."
        value={search}
        onChange={(e) => { setSearch(e.target.value); setPage(1); }}
      />

      {/* Table */}
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Department</th>
            <th>Designation</th>
            <th>Salary</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {employees.length === 0 ? (
            <tr><td colSpan="6">No employees found</td></tr>
          ) : (
            employees.map((emp) => (
              <tr key={emp.id}>
                <td>{emp.name}</td>
                <td>{emp.email}</td>
                <td>{emp.department}</td>
                <td>{emp.designation}</td>
                <td>{emp.salary}</td>
                <td>
                  <button onClick={() => handleEdit(emp)}>Edit</button>
                  <button onClick={() => handleDelete(emp.id)}>Delete</button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>

      {/* Pagination */}
      <div className="pagination">
        <button disabled={page === 1} onClick={() => setPage(page - 1)}>Prev</button>
        <span>Page {page} of {pages}</span>
        <button disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button>
      </div>
    </div>
  );
}