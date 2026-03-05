import { useState } from "react";
import { login } from "./api";

export default function Login({ onLogin }) {
  const [role, setRole] = useState("student");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async () => {
    setError("");
    try {
      const res = await login(email, password, role);
      onLogin(res.data.user, res.data.role);
    } catch {
      setError("Invalid email or password.");
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <h1 style={styles.title}>🎓 UniGrieve</h1>
        <p style={styles.sub}>University Grievance Management System</p>

        <div style={styles.tabRow}>
          {["student", "authority"].map(r => (
            <button key={r} onClick={() => setRole(r)}
              style={{ ...styles.tab, ...(role === r ? styles.tabActive : {}) }}>
              {r === "student" ? "👤 Student" : "🏛️ Authority"}
            </button>
          ))}
        </div>

        <input style={styles.input} type="email" placeholder="Email"
          value={email} onChange={e => setEmail(e.target.value)} />

        <input style={styles.input} type="password" placeholder="Password"
          value={password} onChange={e => setPassword(e.target.value)}
          onKeyDown={e => e.key === "Enter" && handleSubmit()} />

        {error && <p style={styles.error}>{error}</p>}

        <button style={styles.btn} onClick={handleSubmit}>Sign In →</button>

        <p style={styles.hint}>
          {role === "student"
            ? "Demo: arjun@uni.edu / student123"
            : "Demo: transport@uni.edu / auth123"}
        </p>
      </div>
    </div>
  );
}

const styles = {
  page: { minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#f0f4ff" },
  card: { background: "#fff", padding: 32, borderRadius: 16, width: 380, boxShadow: "0 8px 32px #0001" },
  title: { textAlign: "center", margin: "0 0 4px", fontSize: 28 },
  sub: { textAlign: "center", color: "#94a3b8", fontSize: 13, marginBottom: 24 },
  tabRow: { display: "flex", background: "#f8fafc", borderRadius: 8, padding: 4, marginBottom: 20, gap: 4 },
  tab: { flex: 1, padding: "8px 0", border: "none", background: "transparent", borderRadius: 6, cursor: "pointer", fontWeight: 600, color: "#64748b" },
  tabActive: { background: "#fff", color: "#1e293b", boxShadow: "0 1px 4px #0001" },
  input: { width: "100%", padding: "10px 12px", border: "1.5px solid #e2e8f0", borderRadius: 8, fontSize: 14, marginBottom: 12, boxSizing: "border-box" },
  error: { color: "#dc2626", fontSize: 13, marginBottom: 8 },
  btn: { width: "100%", background: "#1e293b", color: "#fff", border: "none", borderRadius: 8, padding: 12, fontSize: 15, fontWeight: 700, cursor: "pointer" },
  hint: { textAlign: "center", fontSize: 12, color: "#94a3b8", marginTop: 12 },
};
