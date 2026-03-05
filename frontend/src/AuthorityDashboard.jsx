
import { useState, useEffect } from "react";
import { getComplaints, updateStatus, getStats } from "./api";

export default function AuthorityDashboard({ user, onLogout }) {
  const [complaints, setComplaints] = useState([]);
  const [stats, setStats] = useState({});
  const [filter, setFilter] = useState("All");

  const fetchData = async () => {
    const [cRes, sRes] = await Promise.all([
      getComplaints({ department: user.department }),
      getStats()
    ]);
    setComplaints(cRes.data.reverse());
    setStats(sRes.data);
  };

  useEffect(() => { fetchData(); }, []);

  const handleStatus = async (id, status) => {
    await updateStatus(id, status);
    await fetchData();
  };

  const filtered = filter === "All" ? complaints : complaints.filter(c => c.status === filter);

  return (
    <div style={S.wrap}>
      <div style={S.topbar}>
        <span style={S.logo}>🎓 UniGrieve — Authority</span>
        <div style={S.userRow}>
          <span style={S.dept}>{user.department}</span>
          <span style={S.name}>{user.name}</span>
          <button onClick={onLogout} style={S.logout}>Sign Out</button>
        </div>
      </div>

      <div style={S.content}>
        {/* Global Stats */}
        <p style={S.section}>System Overview</p>
        <div style={S.statsRow}>
          {[["📂", "Total", stats.total], ["⏳", "Pending", stats.pending], ["🔄", "In Progress", stats.in_progress], ["✅", "Resolved", stats.resolved]].map(([icon, label, val]) => (
            <div key={label} style={S.stat}><span>{icon}</span><span style={S.statVal}>{val}</span><span style={S.statLabel}>{label}</span></div>
          ))}
        </div>

        {/* Queue */}
        <div style={S.card}>
          <div style={S.cardTop}>
            <h3 style={S.cardTitle}>📋 {user.department} — Complaint Queue</h3>
            <div style={{ display: "flex", gap: 6 }}>
              {["All", "Pending", "In Progress", "Resolved"].map(f => (
                <button key={f} onClick={() => setFilter(f)}
                  style={{ ...S.filterBtn, ...(filter === f ? S.filterActive : {}) }}>{f}</button>
              ))}
            </div>
          </div>

          {filtered.length === 0 && <p style={S.empty}>No complaints found.</p>}
          {filtered.map(c => (
            <div key={c.id} style={S.row}>
              <div style={S.rowTop}>
                <span style={S.rowId}>{c.id} · {c.student_name}</span>
                <span style={{ fontSize: 12, color: "#64748b" }}>{c.date}</span>
              </div>
              <p style={S.rowText}>{c.text}</p>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ fontSize: 12, fontWeight: 700, color: { Pending: "#f59e0b", "In Progress": "#3b82f6", Resolved: "#10b981" }[c.status] }}>{c.status}</span>
                {c.status !== "Resolved" && (
                  <div style={{ display: "flex", gap: 6 }}>
                    {c.status === "Pending" && (
                      <button onClick={() => handleStatus(c.id, "In Progress")} style={S.actionBtn("#3b82f6")}>Mark In Progress</button>
                    )}
                    <button onClick={() => handleStatus(c.id, "Resolved")} style={S.actionBtn("#10b981")}>✅ Resolve</button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const S = {
  wrap: { fontFamily: "system-ui, sans-serif", minHeight: "100vh", background: "#f8fafc" },
  topbar: { display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0 24px", height: 56, background: "#fff", borderBottom: "1px solid #e2e8f0", flexWrap: "wrap", gap: 8 },
  logo: { fontWeight: 800, fontSize: 18 },
  userRow: { display: "flex", alignItems: "center", gap: 10 },
  dept: { background: "#ede9fe", color: "#7c3aed", borderRadius: 20, padding: "2px 10px", fontSize: 12, fontWeight: 700 },
  name: { fontSize: 13, color: "#475569", fontWeight: 600 },
  logout: { background: "#f1f5f9", border: "none", borderRadius: 6, padding: "6px 12px", cursor: "pointer", fontSize: 12 },
  content: { maxWidth: 900, margin: "0 auto", padding: 24 },
  section: { fontWeight: 700, fontSize: 11, color: "#94a3b8", textTransform: "uppercase", letterSpacing: 1, marginBottom: 10 },
  statsRow: { display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 12, marginBottom: 20 },
  stat: { background: "#fff", borderRadius: 10, padding: 16, display: "flex", flexDirection: "column", alignItems: "center", gap: 4, boxShadow: "0 1px 4px #0001" },
  statVal: { fontSize: 26, fontWeight: 800, color: "#1e293b" },
  statLabel: { fontSize: 12, color: "#64748b" },
  card: { background: "#fff", borderRadius: 12, padding: 20, boxShadow: "0 1px 4px #0001" },
  cardTop: { display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 16 },
  cardTitle: { margin: 0, fontSize: 15, fontWeight: 700 },
  filterBtn: { background: "#f1f5f9", border: "none", borderRadius: 6, padding: "5px 10px", fontSize: 12, fontWeight: 600, cursor: "pointer", color: "#64748b" },
  filterActive: { background: "#1e293b", color: "#fff" },
  empty: { color: "#94a3b8", textAlign: "center", padding: 20 },
  row: { border: "1px solid #f1f5f9", borderRadius: 10, padding: 14, marginBottom: 10, background: "#fafafa" },
  rowTop: { display: "flex", justifyContent: "space-between", marginBottom: 6 },
  rowId: { fontSize: 12, fontFamily: "monospace", color: "#64748b", fontWeight: 700 },
  rowText: { margin: "0 0 10px", fontSize: 14, color: "#334155" },
  actionBtn: col => ({ background: col, color: "#fff", border: "none", borderRadius: 6, padding: "5px 12px", fontSize: 12, fontWeight: 700, cursor: "pointer" }),
};