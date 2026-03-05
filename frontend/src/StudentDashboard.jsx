import { useState, useEffect, useRef } from "react";
import { getComplaints, submitComplaint, classifyPreview, getStats } from "./api";

export default function StudentDashboard({ user, onLogout }) {
  const [complaints, setComplaints]   = useState([]);
  const [stats, setStats]             = useState({});
  const [text, setText]               = useState("");
  const [preview, setPreview]         = useState(null);
  const [loading, setLoading]         = useState(false);
  const [successMsg, setSuccessMsg]   = useState("");
  const [errorMsg, setErrorMsg]       = useState("");
  const [attachments, setAttachments] = useState([]);
  const fileRef                       = useRef();

  const fetchData = async () => {
    const [cRes, sRes] = await Promise.all([
      getComplaints({ student_id: user.id }),
      getStats()
    ]);
    setComplaints(cRes.data.reverse());
    setStats(sRes.data);
  };

  useEffect(() => { fetchData(); }, []);

  const handleTextChange = async (val) => {
    setText(val);
    if (val.trim().length > 15) {
      try {
        const res = await classifyPreview(val);
        setPreview(res.data);
      } catch { setPreview(null); }
    } else {
      setPreview(null);
    }
  };

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    // Validate: images and videos only, max 3 files, max 10MB each
    const valid = files.filter(f =>
      (f.type.startsWith("image/") || f.type.startsWith("video/")) &&
      f.size <= 10 * 1024 * 1024
    );
    setAttachments(valid);
  };

  const handleSubmit = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setErrorMsg("");
    setSuccessMsg("");

    try {
      // Use FormData to send text + files together
      const formData = new FormData();
      formData.append("text",         text);
      formData.append("student_id",   user.id);
      formData.append("student_name", user.name);
      attachments.forEach(f => formData.append("attachments", f));

      await submitComplaint(formData);
      setText("");
      setPreview(null);
      setAttachments([]);
      setSuccessMsg("✅ Complaint submitted! Check your email for confirmation.");
      setTimeout(() => setSuccessMsg(""), 5000);
      await fetchData();

    } catch (err) {
      if (err.response?.status === 422) {
        setErrorMsg(` Complaint flagged: ${err.response.data.reason}`);
      } else {
        setErrorMsg("Something went wrong. Please try again.");
      }
    }
    setLoading(false);
  };

  const priorityColor = { High: "#ef4444", Medium: "#f59e0b", Low: "#10b981" };
  const emotionIcon   = { Angry: "😡", Frustrated: "😤", Concerned: "😟", Neutral: "😐" };

  return (
    <div style={S.wrap}>
      <div style={S.topbar}>
        <span style={S.logo}>🎓 UniGrieve</span>
        <div style={S.userRow}>
          <span style={S.name}>{user.name} ({user.roll})</span>
          <button onClick={onLogout} style={S.logout}>Sign Out</button>
        </div>
      </div>

      <div style={S.content}>
        {/* Stats */}
        <div style={S.statsRow}>
          {[
            ["📂", "Total",       stats.total],
            ["⏳", "Pending",     stats.pending],
            ["🔄", "In Progress", stats.in_progress],
            ["✅", "Resolved",    stats.resolved],
          ].map(([icon, label, val]) => (
            <div key={label} style={S.stat}>
              <span style={S.statIcon}>{icon}</span>
              <span style={S.statVal}>{val ?? 0}</span>
              <span style={S.statLabel}>{label}</span>
            </div>
          ))}
        </div>

        {/* Submit Complaint */}
        <div style={S.card}>
          <h3 style={S.cardTitle}>✍️ Submit New Grievance</h3>
          <p style={S.cardSub}>Our AI will automatically classify, detect duplicates, and route your complaint.</p>

          <textarea style={S.textarea} rows={4}
            placeholder="Describe your issue in detail... (e.g. 'The hostel room has had no electricity for 2 days and it is affecting my studies badly')"
            value={text} onChange={e => handleTextChange(e.target.value)} />

          {/* AI Preview */}
          {preview && (
            <div style={S.previewBox}>
              <div style={S.previewTitle}>🤖 AI Analysis Preview</div>
              <div style={S.previewGrid}>
                <div style={S.previewItem}>
                  <span style={S.previewLabel}>Department</span>
                  <span style={S.previewVal}>📍 {preview.department}</span>
                </div>
                <div style={S.previewItem}>
                  <span style={S.previewLabel}>Priority</span>
                  <span style={{ ...S.previewVal, color: priorityColor[preview.priority] }}>
                    ● {preview.priority}
                  </span>
                </div>
                <div style={S.previewItem}>
                  <span style={S.previewLabel}>Your Emotion</span>
                  <span style={S.previewVal}>
                    {emotionIcon[preview.sentiment?.emotion_label]} {preview.sentiment?.emotion_label}
                    ({preview.sentiment?.score}%)
                  </span>
                </div>
                <div style={S.previewItem}>
                  <span style={S.previewLabel}>SLA Deadline</span>
                  <span style={S.previewVal}>📅 {preview.sla_due_date}</span>
                </div>
              </div>
              <div style={S.policyBox}>
                📋 <b>Response Policy:</b> {preview.policy}
              </div>
            </div>
          )}

          {/* File Upload */}
          <div style={S.uploadArea} onClick={() => fileRef.current.click()}>
            <input ref={fileRef} type="file" multiple accept="image/*,video/*"
              style={{ display: "none" }} onChange={handleFileChange} />
            <span style={{ fontSize: 24 }}>📎</span>
            <span style={{ fontSize: 13, color: "#64748b" }}>
              {attachments.length > 0
                ? `${attachments.length} file(s) selected`
                : "Attach images or videos (optional, max 10MB each)"}
            </span>
          </div>

          {/* Attachment previews */}
          {attachments.length > 0 && (
            <div style={S.attachPreviews}>
              {attachments.map((f, i) => (
                <div key={i} style={S.attachChip}>
                  {f.type.startsWith("image/") ? "🖼️" : "🎥"} {f.name}
                  <button onClick={() => setAttachments(a => a.filter((_, j) => j !== i))}
                    style={S.removeBtn}>✕</button>
                </div>
              ))}
            </div>
          )}

          {successMsg && <div style={S.successBox}>{successMsg}</div>}
          {errorMsg   && <div style={S.errorBox}>{errorMsg}</div>}

          <button style={{ ...S.btn, opacity: loading ? 0.6 : 1 }}
            onClick={handleSubmit} disabled={loading || !text.trim()}>
            {loading ? "🤖 Analyzing & Routing..." : "Submit Complaint →"}
          </button>
        </div>

        {/* My Complaints */}
        <div style={S.card}>
          <h3 style={S.cardTitle}>📋 My Complaints</h3>
          {complaints.length === 0 && <p style={S.empty}>No complaints filed yet.</p>}
          {complaints.map(c => (
            <div key={c.id} style={{ ...S.row, opacity: c.is_false ? 0.6 : 1 }}>
              <div style={S.rowTop}>
                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  <span style={S.rowId}>{c.id}</span>
                  {c.is_duplicate && <span style={S.dupBadge}>🔁 Duplicate of {c.duplicate_of}</span>}
                  {c.is_false     && <span style={S.flagBadge}>🚩 Flagged</span>}
                </div>
                <span style={{ fontSize: 12, color: "#64748b" }}>{c.date}</span>
              </div>

              <p style={S.rowText}>{c.text}</p>

              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 8 }}>
                <span style={{ ...S.badge, color: priorityColor[c.priority] }}>● {c.priority}</span>
                <span style={S.badge}>📍 {c.department}</span>
                {c.sentiment && (
                  <span style={S.badge}>
                    {emotionIcon[c.sentiment.emotion_label]} {c.sentiment.emotion_label}
                  </span>
                )}
                {c.sla_status && (
                  <span style={{ ...S.badge, color: c.sla_status.color }}>
                    ⏱ {c.sla_status.label}
                  </span>
                )}
              </div>

              {/* Attachments */}
              {c.attachments?.length > 0 && (
                <div style={{ fontSize: 12, color: "#64748b" }}>
                  📎 {c.attachments.length} attachment(s)
                </div>
              )}

              <div style={{ marginTop: 6 }}>
                <span style={{
                  fontSize: 12, fontWeight: 700,
                  color: { Pending: "#f59e0b", "In Progress": "#3b82f6", Resolved: "#10b981", Flagged: "#ef4444" }[c.status]
                }}>{c.status}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const S = {
  wrap:         { fontFamily: "system-ui,sans-serif", minHeight: "100vh", background: "#f8fafc" },
  topbar:       { display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0 24px", height: 56, background: "#fff", borderBottom: "1px solid #e2e8f0" },
  logo:         { fontWeight: 800, fontSize: 18 },
  userRow:      { display: "flex", alignItems: "center", gap: 12 },
  name:         { fontSize: 13, color: "#475569", fontWeight: 600 },
  logout:       { background: "#f1f5f9", border: "none", borderRadius: 6, padding: "6px 12px", cursor: "pointer", fontSize: 12 },
  content:      { maxWidth: 820, margin: "0 auto", padding: 24 },
  statsRow:     { display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 12, marginBottom: 20 },
  stat:         { background: "#fff", borderRadius: 10, padding: 16, display: "flex", flexDirection: "column", alignItems: "center", gap: 4, boxShadow: "0 1px 4px #0001" },
  statIcon:     { fontSize: 22 },
  statVal:      { fontSize: 26, fontWeight: 800, color: "#1e293b" },
  statLabel:    { fontSize: 12, color: "#64748b" },
  card:         { background: "#fff", borderRadius: 12, padding: 20, marginBottom: 20, boxShadow: "0 1px 4px #0001" },
  cardTitle:    { margin: "0 0 4px", fontSize: 15, fontWeight: 700 },
  cardSub:      { margin: "0 0 14px", fontSize: 12, color: "#94a3b8" },
  textarea:     { width: "100%", border: "1.5px solid #e2e8f0", borderRadius: 8, padding: 12, fontSize: 14, resize: "vertical", boxSizing: "border-box", marginBottom: 10, fontFamily: "inherit" },
  previewBox:   { background: "#f0f9ff", border: "1.5px solid #bae6fd", borderRadius: 10, padding: 14, marginBottom: 12 },
  previewTitle: { fontWeight: 700, fontSize: 13, color: "#0369a1", marginBottom: 10 },
  previewGrid:  { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 10 },
  previewItem:  { display: "flex", flexDirection: "column", gap: 2 },
  previewLabel: { fontSize: 11, color: "#64748b", textTransform: "uppercase", fontWeight: 700 },
  previewVal:   { fontSize: 13, fontWeight: 600, color: "#1e293b" },
  policyBox:    { background: "#fff", borderRadius: 8, padding: "8px 12px", fontSize: 12, color: "#475569", border: "1px solid #e0f2fe" },
  uploadArea:   { border: "2px dashed #e2e8f0", borderRadius: 8, padding: "14px 16px", cursor: "pointer", display: "flex", alignItems: "center", gap: 10, marginBottom: 10, background: "#fafafa" },
  attachPreviews: { display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 10 },
  attachChip:   { background: "#f1f5f9", border: "1px solid #e2e8f0", borderRadius: 20, padding: "4px 10px", fontSize: 12, display: "flex", alignItems: "center", gap: 6 },
  removeBtn:    { background: "none", border: "none", cursor: "pointer", color: "#94a3b8", fontSize: 12, padding: 0 },
  successBox:   { background: "#f0fdf4", border: "1px solid #bbf7d0", borderRadius: 8, padding: "10px 14px", fontSize: 13, color: "#166534", marginBottom: 10 },
  errorBox:     { background: "#fef2f2", border: "1px solid #fecaca", borderRadius: 8, padding: "10px 14px", fontSize: 13, color: "#dc2626", marginBottom: 10 },
  btn:          { background: "#1e293b", color: "#fff", border: "none", borderRadius: 8, padding: "11px 20px", fontSize: 14, fontWeight: 700, cursor: "pointer" },
  empty:        { color: "#94a3b8", textAlign: "center", padding: 20 },
  row:          { border: "1px solid #f1f5f9", borderRadius: 10, padding: 14, marginBottom: 10, background: "#fafafa" },
  rowTop:       { display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 6, flexWrap: "wrap", gap: 4 },
  rowId:        { fontSize: 11, fontFamily: "monospace", color: "#94a3b8", fontWeight: 700 },
  dupBadge:     { background: "#fef3c7", color: "#92400e", borderRadius: 20, padding: "1px 8px", fontSize: 11, fontWeight: 700 },
  flagBadge:    { background: "#fef2f2", color: "#dc2626", borderRadius: 20, padding: "1px 8px", fontSize: 11, fontWeight: 700 },
  rowText:      { margin: "0 0 8px", fontSize: 14, color: "#334155" },
  badge:        { fontSize: 11, fontWeight: 700, padding: "3px 10px", borderRadius: 20, background: "#f1f5f9", color: "#475569" },
};