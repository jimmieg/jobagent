import { useState, useEffect } from "react";

export default function History() {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchHistory() {
      try {
        const res = await fetch("http://localhost:8000/api/analyses");
        if (!res.ok) throw new Error("Failed to load history.");
        const data = await res.json();
        setAnalyses(data);
      } catch (e) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    }
    fetchHistory();
  }, []);

  const recColor = (rec) => {
    if (rec === "Apply Immediately") return { bg: "#dcfce7", color: "#15803d" };
    if (rec === "Revise Resume") return { bg: "#fef9c3", color: "#854d0e" };
    if (rec === "Acquire Skills") return { bg: "#dbeafe", color: "#1d4ed8" };
    return { bg: "#fee2e2", color: "#b91c1c" };
  };

  const scoreColor = (score) => {
    if (score >= 85) return "#16a34a";
    if (score >= 60) return "#d97706";
    if (score >= 40) return "#2563eb";
    return "#dc2626";
  };

  return (
    <main className="min-h-screen" style={{ background: "#f1f5f9" }}>
      {/* Header */}
      <div style={{
        background: "linear-gradient(135deg, #000000 0%, #0f9b0f 100%)",
        padding: "24px 32px",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        boxShadow: "0 4px 20px rgba(15,155,15,0.3)"
      }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div style={{
              background: "rgba(255,255,255,0.2)",
              borderRadius: 10,
              width: 36, height: 36,
              display: "flex", alignItems: "center",
              justifyContent: "center", fontSize: 18
            }}>📋</div>
            <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700, color: "#fff", letterSpacing: -0.5 }}>
              Analysis History
            </h1>
          </div>
          <p style={{ margin: "4px 0 0 46px", fontSize: 13, color: "rgba(255,255,255,0.7)" }}>
            Past Resume Analyses
          </p>
        </div>
        <button
          onClick={() => window.location.href = "/"}
          style={{
            background: "rgba(255,255,255,0.15)",
            color: "#fff",
            border: "1px solid rgba(255,255,255,0.3)",
            borderRadius: 8, padding: "8px 16px",
            fontSize: 13, cursor: "pointer",
            backdropFilter: "blur(10px)"
          }}
        >
          ← New Analysis
        </button>
      </div>

      <div style={{ maxWidth: 900, margin: "0 auto", padding: "32px 24px" }}>
        {loading && (
          <div style={{ textAlign: "center", color: "#94a3b8", padding: 48, fontSize: 14 }}>
            Loading history...
          </div>
        )}

        {error && (
          <div style={{
            background: "#fef2f2", border: "1px solid #fecaca",
            borderRadius: 10, padding: "12px 16px", color: "#dc2626", fontSize: 14
          }}>
            {error}
          </div>
        )}

        {!loading && !error && analyses.length === 0 && (
          <div style={{ textAlign: "center", color: "#94a3b8", padding: 48, fontSize: 14 }}>
            No analyses yet. Upload a resume to get started.
          </div>
        )}

        {!loading && analyses.length > 0 && (
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {analyses.map((a) => {
              const colors = recColor(a.recommendation);
              const sc = scoreColor(a.skill_match_score);
              return (
                <div
                  key={a.id}
                  style={{
                    background: "#fff",
                    borderRadius: 16,
                    padding: "20px 24px",
                    boxShadow: "0 2px 12px rgba(0,0,0,0.06)",
                    border: "1px solid #e2e8f0",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 16
                  }}
                >
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{
                      fontSize: 15, fontWeight: 600,
                      color: "#1e293b", marginBottom: 4,
                      overflow: "hidden", textOverflow: "ellipsis",
                      whiteSpace: "nowrap"
                    }}>
                      {a.job_title}
                    </div>
                    <div style={{ fontSize: 12, color: "#94a3b8" }}>
                      {new Date(a.created_at).toLocaleDateString("en-US", {
                        month: "short", day: "numeric", year: "numeric",
                        hour: "2-digit", minute: "2-digit"
                      })}
                    </div>
                  </div>

                  <div style={{ display: "flex", alignItems: "center", gap: 16, flexShrink: 0 }}>
                    {/* Score circle */}
                    <div style={{
                      width: 52, height: 52, borderRadius: "50%",
                      background: `conic-gradient(${sc} ${a.skill_match_score * 3.6}deg, #f1f5f9 0deg)`,
                      display: "flex", alignItems: "center", justifyContent: "center"
                    }}>
                      <div style={{
                        width: 40, height: 40, borderRadius: "50%",
                        background: "#fff", display: "flex",
                        alignItems: "center", justifyContent: "center",
                        flexDirection: "column"
                      }}>
                        <span style={{ fontSize: 11, fontWeight: 700, color: sc }}>{a.skill_match_score}%</span>
                      </div>
                    </div>

                    {/* Recommendation badge */}
                    <span style={{
                      background: colors.bg, color: colors.color,
                      fontSize: 12, fontWeight: 600,
                      padding: "5px 12px", borderRadius: 20,
                      whiteSpace: "nowrap"
                    }}>
                      {a.recommendation}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </main>
  );
}