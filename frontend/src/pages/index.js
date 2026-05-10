import { useState, useEffect } from "react";
 
export default function Home() {
  const [resumeFile, setResumeFile] = useState(null);
  const [jobText, setJobText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [jobResults, setJobResults] = useState([]);
  const [jobSearch, setJobSearch] = useState("");
  const [jobLocation, setJobLocation] = useState("");
  const [searching, setSearching] = useState(false);
  const [animatedScore, setAnimatedScore] = useState(0);
  const [selectedJobTitle, setSelectedJobTitle] = useState("");
  const [descriptionQuality, setDescriptionQuality] = useState(null);
 
  useEffect(() => {
    if (result) {
      setAnimatedScore(0);
      const target = result.alignment.skill_match_score;
      const step = target / 40;
      let current = 0;
      const timer = setInterval(() => {
        current += step;
        if (current >= target) {
          setAnimatedScore(target);
          clearInterval(timer);
        } else {
          setAnimatedScore(Math.round(current));
        }
      }, 20);
      return () => clearInterval(timer);
    }
  }, [result]);
 
  async function handleSubmit() {
    if (!resumeFile || !jobText.trim()) {
      setError("Please upload your resume and paste the job description.");
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const formData = new FormData();
      formData.append("resume", resumeFile);
      formData.append("job_description", jobText);
      formData.append("job_title", selectedJobTitle);
      const res = await fetch("http://localhost:8000/api/analyze", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Analysis failed.");
      }
      const data = await res.json();
      setResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }
 
  async function searchJobs() {
    if (!jobSearch.trim()) return;
    setSearching(true);
    try {
      const res = await fetch(
        `http://localhost:8000/api/jobs?title=${encodeURIComponent(jobSearch)}&location=${encodeURIComponent(jobLocation)}`
      );
      const data = await res.json();
      setJobResults(data.jobs);
    } catch (e) {
      setError("Failed to fetch jobs.");
    } finally {
      setSearching(false);
    }
  }
 
  const recColor = result ? (
    result.strategy.recommendation === "Apply Immediately" ? "#16a34a" :
    result.strategy.recommendation === "Revise Resume" ? "#d97706" :
    result.strategy.recommendation === "Acquire Skills" ? "#2563eb" : "#dc2626"
  ) : "#2563eb";
 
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
              width: 36,
              height: 36,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 18
            }}>🎯</div>
            <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700, color: "#fff", letterSpacing: -0.5 }}>
              CareerFit
            </h1>
          </div>
          <p style={{ margin: "4px 0 0 46px", fontSize: 13, color: "rgba(255,255,255,0.7)" }}>
            AI Driven Job Application Strategy Tool
          </p>
        </div>
        <button
          onClick={() => window.location.href = "/history"}
          style={{
            background: "rgba(255,255,255,0.15)",
            color: "#fff",
            border: "1px solid rgba(255,255,255,0.3)",
            borderRadius: 8,
            padding: "8px 16px",
            fontSize: 13,
            cursor: "pointer",
            backdropFilter: "blur(10px)"
          }}
        >
          View History →
        </button>
      </div>
 
      <div style={{ maxWidth: 900, margin: "0 auto", padding: "32px 24px" }}>
        {!result ? (
          <div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
              {/* Resume Upload */}
              <div style={{
                background: "#fff",
                borderRadius: 16,
                padding: 24,
                boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
                border: "1px solid #e2e8f0"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 16 }}>
                  <span style={{ fontSize: 16 }}>📄</span>
                  <label style={{ fontSize: 14, fontWeight: 600, color: "#1e293b" }}>
                    Resume (PDF)
                  </label>
                </div>
                <div
                  onClick={() => document.getElementById("resume-input").click()}
                  style={{
                    border: `2px dashed ${resumeFile ? "#16a34a" : "#cbd5e1"}`,
                    borderRadius: 12,
                    padding: "32px 16px",
                    textAlign: "center",
                    cursor: "pointer",
                    background: resumeFile ? "#f0fdf4" : "#f8fafc",
                    transition: "all 0.2s"
                  }}
                >
                  <input
                    id="resume-input"
                    type="file"
                    accept=".pdf"
                    style={{ display: "none" }}
                    onChange={(e) => setResumeFile(e.target.files[0])}
                  />
                  {resumeFile ? (
                    <div>
                      <div style={{ fontSize: 28, marginBottom: 8 }}>✅</div>
                      <p style={{ margin: 0, fontSize: 14, fontWeight: 500, color: "#16a34a" }}>{resumeFile.name}</p>
                      <p style={{ margin: "4px 0 0", fontSize: 12, color: "#94a3b8" }}>Click to change</p>
                    </div>
                  ) : (
                    <div>
                      <div style={{ fontSize: 28, marginBottom: 8 }}>⬆️</div>
                      <p style={{ margin: 0, fontSize: 14, color: "#64748b" }}>Click to upload PDF</p>
                      <p style={{ margin: "4px 0 0", fontSize: 12, color: "#94a3b8" }}>PDF files only</p>
                    </div>
                  )}
                </div>
              </div>
 
              {/* Job Description */}
              <div style={{
                background: "#fff",
                borderRadius: 16,
                padding: 24,
                boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
                border: "1px solid #e2e8f0"
              }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 16 }}>
                  <span style={{ fontSize: 16 }}>🔍</span>
                  <label style={{ fontSize: 14, fontWeight: 600, color: "#1e293b" }}>
                    Job Description
                  </label>
                </div>
 
                {/* Search row */}
                <div style={{ display: "flex", gap: 8, marginBottom: 10 }}>
                  <input
                    type="text"
                    value={jobSearch}
                    onChange={(e) => setJobSearch(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && searchJobs()}
                    placeholder="Search job title..."
                    style={{
                      flex: 1, padding: "8px 12px",
                      border: "1.5px solid #e2e8f0",
                      borderRadius: 8, fontSize: 13,
                      color: "#1e293b", outline: "none",
                      background: "#f8fafc"
                    }}
                  />
                  <input
                    type="text"
                    value={jobLocation}
                    onChange={(e) => setJobLocation(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && searchJobs()}
                    placeholder="Location"
                    style={{
                      width: 110, padding: "8px 12px",
                      border: "1.5px solid #e2e8f0",
                      borderRadius: 8, fontSize: 13,
                      color: "#1e293b", outline: "none",
                      background: "#f8fafc"
                    }}
                  />
                  <button
                    onClick={searchJobs}
                    disabled={searching}
                    style={{
                      background: "linear-gradient(135deg, #000000, #0f9b0f)",
                      color: "#fff", border: "none",
                      borderRadius: 8, padding: "8px 14px",
                      fontSize: 13, cursor: "pointer",
                      opacity: searching ? 0.6 : 1
                    }}
                  >
                    {searching ? "..." : "Search"}
                  </button>
                </div>
 
                {/* Job Results Dropdown */}
                {jobResults.length > 0 && (
                  <div style={{
                    border: "1px solid #e2e8f0",
                    borderRadius: 8,
                    marginBottom: 10,
                    maxHeight: 140,
                    overflowY: "auto"
                  }}>
                    {jobResults.map((job, i) => (
                      <div
                        key={i}
                        onClick={() => {
                          setJobText(job.description);
                          setSelectedJobTitle(job.title);
                          setDescriptionQuality(job.description_quality);
                          setJobSearch("");
                          setJobLocation("");
                          setJobResults([]);
                        }}
                        style={{
                          padding: "10px 12px",
                          cursor: "pointer",
                          borderBottom: i < jobResults.length - 1 ? "1px solid #f1f5f9" : "none"
                        }}
                        onMouseEnter={(e) => e.currentTarget.style.background = "#f0fdf4"}
                        onMouseLeave={(e) => e.currentTarget.style.background = "transparent"}
                      >
                        <div style={{ fontSize: 13, fontWeight: 500, color: "#1e293b" }}>{job.title}</div>
                        <div style={{ fontSize: 11, color: "#94a3b8", marginTop: 2 }}>{job.company} — {job.location}</div>
                      </div>
                    ))}
                  </div>
                )}
 
                {/* Job Description Textarea */}
                <textarea
                  value={jobText}
                  onChange={(e) => {
                    setJobText(e.target.value);
                    // If user manually edits, discard the Adzuna title
                    // so we don't send a stale title to the backend
                    setSelectedJobTitle("");
                    setDescriptionQuality(null);
                  }}
                  placeholder="Search for a job above, or paste a job description directly here..."
                  style={{
                    width: "100%", height: 120,
                    padding: "10px 12px",
                    border: "1.5px solid #e2e8f0",
                    borderRadius: 8, fontSize: 13,
                    color: "#1e293b", resize: "none",
                    outline: "none", boxSizing: "border-box",
                    background: "#f8fafc",
                    fontFamily: "inherit"
                  }}
                />
 
                {/* Thin description warning */}
                {descriptionQuality === "thin" && (
                  <div style={{
                    marginTop: 8,
                    background: "#fffbeb",
                    border: "1px solid #fcd34d",
                    borderRadius: 8,
                    padding: "9px 12px",
                    display: "flex",
                    alignItems: "flex-start",
                    gap: 8,
                  }}>
                    <span style={{ fontSize: 14, flexShrink: 0 }}>⚠️</span>
                    <div>
                      <span style={{ fontSize: 12, fontWeight: 600, color: "#92400e" }}>
                        Short job description detected.{" "}
                      </span>
                      <span style={{ fontSize: 12, color: "#92400e" }}>
                        This listing may not have enough detail for a precise score.
                        You can paste additional details from the employer's site,
                        or proceed and CareerFit will do its best.
                      </span>
                    </div>
                  </div>
                )}
              </div>
            </div>
 
            {/* Error */}
            {error && (
              <div style={{
                background: "#fef2f2", border: "1px solid #fecaca",
                borderRadius: 10, padding: "12px 16px",
                marginTop: 16, color: "#dc2626", fontSize: 14
              }}>
                {error}
              </div>
            )}
 
            {/* Submit */}
            <div style={{ textAlign: "center", marginTop: 24 }}>
              <button
                onClick={handleSubmit}
                disabled={loading}
                style={{
                  background: loading ? "#94a3b8" : "linear-gradient(135deg, #000000, #0f9b0f)",
                  color: "#fff", border: "none",
                  borderRadius: 10, padding: "14px 48px",
                  fontSize: 15, fontWeight: 600,
                  cursor: loading ? "not-allowed" : "pointer",
                  boxShadow: loading ? "none" : "0 4px 15px rgba(15,155,15,0.4)",
                  transition: "all 0.2s"
                }}
              >
                {loading ? "Analyzing your profile..." : "Analyze Application →"}
              </button>
            </div>
          </div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
 
            {/* Confidence warning — shown when backend flagged a thin/un-enriched description */}
            {result.confidence_warning && (
              <div style={{
                background: "#fffbeb",
                border: "1px solid #fcd34d",
                borderRadius: 12,
                padding: "12px 16px",
                display: "flex",
                alignItems: "flex-start",
                gap: 10,
              }}>
                <span style={{ fontSize: 16, flexShrink: 0 }}>⚠️</span>
                <div>
                  <span style={{ fontSize: 13, fontWeight: 600, color: "#92400e" }}>
                    Limited description confidence.{" "}
                  </span>
                  <span style={{ fontSize: 13, color: "#92400e" }}>
                    {result.confidence_warning}
                  </span>
                </div>
              </div>
            )}
 
            {/* Recommendation Banner */}
            <div style={{
              background: "#fff",
              borderRadius: 16,
              padding: 28,
              boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
              border: `2px solid ${recColor}20`,
              borderLeft: `5px solid ${recColor}`
            }}>
              <div style={{ fontSize: 12, color: "#94a3b8", marginBottom: 4, textTransform: "uppercase", letterSpacing: 1 }}>
                Recommendation
              </div>
              <div style={{ fontSize: 26, fontWeight: 700, color: recColor, marginBottom: 12 }}>
                {result.strategy.recommendation}
              </div>
              <p style={{ margin: 0, fontSize: 14, color: "#475569", lineHeight: 1.7 }}>
                {result.strategy.explanation}
              </p>
            </div>
 
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
              {/* Scores */}
              <div style={{
                background: "#fff", borderRadius: 16,
                padding: 24, boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
                border: "1px solid #e2e8f0"
              }}>
                <h3 style={{ margin: "0 0 20px", fontSize: 15, fontWeight: 600, color: "#1e293b" }}>
                  Alignment Scores
                </h3>
                <div style={{ textAlign: "center", marginBottom: 20 }}>
                  <div style={{
                    width: 100, height: 100,
                    borderRadius: "50%",
                    background: `conic-gradient(${recColor} ${animatedScore * 3.6}deg, #f1f5f9 0deg)`,
                    display: "flex", alignItems: "center",
                    justifyContent: "center", margin: "0 auto",
                    boxShadow: `0 0 20px ${recColor}30`
                  }}>
                    <div style={{
                      width: 76, height: 76, borderRadius: "50%",
                      background: "#fff", display: "flex",
                      alignItems: "center", justifyContent: "center",
                      flexDirection: "column"
                    }}>
                      <span style={{ fontSize: 22, fontWeight: 700, color: recColor }}>{animatedScore}%</span>
                      <span style={{ fontSize: 10, color: "#94a3b8" }}>match</span>
                    </div>
                  </div>
                </div>
                <div style={{ fontSize: 13, color: "#64748b" }}>
                  Experience: {result.alignment.experience_gap > 0
                    ? <span style={{ color: "#16a34a", fontWeight: 500 }}>+{result.alignment.experience_gap} years over requirement</span>
                    : result.alignment.experience_gap < 0
                    ? <span style={{ color: "#dc2626", fontWeight: 500 }}>{result.alignment.experience_gap} years short</span>
                    : <span style={{ color: "#94a3b8" }}>No requirement specified</span>
                  }
                </div>
              </div>
 
              {/* Action Items */}
              <div style={{
                background: "#fff", borderRadius: 16,
                padding: 24, boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
                border: "1px solid #e2e8f0"
              }}>
                <h3 style={{ margin: "0 0 16px", fontSize: 15, fontWeight: 600, color: "#1e293b" }}>
                  Action Items
                </h3>
                <ol style={{ margin: 0, padding: 0, listStyle: "none" }}>
                  {result.strategy.action_items.map((item, i) => (
                    <li key={i} style={{
                      display: "flex", gap: 10,
                      marginBottom: 10, fontSize: 13, color: "#475569",
                      lineHeight: 1.5
                    }}>
                      <span style={{
                        minWidth: 22, height: 22,
                        background: `${recColor}15`,
                        color: recColor,
                        borderRadius: "50%",
                        display: "flex", alignItems: "center",
                        justifyContent: "center",
                        fontSize: 11, fontWeight: 700, flexShrink: 0
                      }}>{i + 1}</span>
                      {item}
                    </li>
                  ))}
                </ol>
              </div>
            </div>
 
            {/* Skills */}
            <div style={{
              background: "#fff", borderRadius: 16,
              padding: 24, boxShadow: "0 2px 12px rgba(0,0,0,0.08)",
              border: "1px solid #e2e8f0"
            }}>
              <h3 style={{ margin: "0 0 16px", fontSize: 15, fontWeight: 600, color: "#1e293b" }}>
                Skills Breakdown
              </h3>
              <div style={{ marginBottom: 12 }}>
                <p style={{ fontSize: 11, color: "#94a3b8", marginBottom: 8, textTransform: "uppercase", letterSpacing: 0.5 }}>Skills you have</p>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {result.parsed_resume.skills.map(s => (
                    <span key={s} style={{
                      background: "#dcfce7", color: "#15803d",
                      fontSize: 12, fontWeight: 500,
                      padding: "3px 10px", borderRadius: 20
                    }}>{s}</span>
                  ))}
                </div>
              </div>
              {result.alignment.missing_required_skills.length > 0 && (
                <div style={{ marginBottom: 12 }}>
                  <p style={{ fontSize: 11, color: "#94a3b8", marginBottom: 8, textTransform: "uppercase", letterSpacing: 0.5 }}>Missing required</p>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                    {result.alignment.missing_required_skills.map(s => (
                      <span key={s} style={{
                        background: "#fee2e2", color: "#b91c1c",
                        fontSize: 12, fontWeight: 500,
                        padding: "3px 10px", borderRadius: 20
                      }}>{s}</span>
                    ))}
                  </div>
                </div>
              )}
              {result.alignment.missing_preferred_skills.length > 0 && (
                <div>
                  <p style={{ fontSize: 11, color: "#94a3b8", marginBottom: 8, textTransform: "uppercase", letterSpacing: 0.5 }}>Missing preferred</p>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                    {result.alignment.missing_preferred_skills.map(s => (
                      <span key={s} style={{
                        background: "#fef9c3", color: "#854d0e",
                        fontSize: 12, fontWeight: 500,
                        padding: "3px 10px", borderRadius: 20
                      }}>{s}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
 
            {/* Bottom buttons */}
            <div style={{ display: "flex", gap: 12 }}>
              <button
                onClick={() => {
                  setResult(null);
                  setResumeFile(null);
                  setJobText("");
                  setAnimatedScore(0);
                  setSelectedJobTitle("");
                  setDescriptionQuality(null);
                }}
                style={{
                  background: "transparent", color: "#64748b",
                  border: "1px solid #e2e8f0", borderRadius: 8,
                  padding: "9px 20px", fontSize: 13, cursor: "pointer"
                }}
              >
                ← Analyze another role
              </button>
              <button
                onClick={() => window.location.href = "/history"}
                style={{
                  background: "transparent", color: "#0f9b0f",
                  border: "1px solid #0f9b0f", borderRadius: 8,
                  padding: "9px 20px", fontSize: 13, cursor: "pointer"
                }}
              >
                View History →
              </button>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}