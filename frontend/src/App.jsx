import { useEffect, useState } from "react";
import { askQuestion, getTraces, getTrace, getEvalReport } from "./api";
import "./index.css";

const STEP_ICONS = {
  planner: "🧭",
  retriever: "🔎",
  grader: "⚖️",
  rewriter: "✍️",
  answerer: "💡",
  verifier: "✅",
};

export default function App() {
  const [tab, setTab] = useState("ask");
  const [question, setQuestion] = useState("How does Reciprocal Rank Fusion work?");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [traces, setTraces] = useState([]);
  const [selectedTrace, setSelectedTrace] = useState(null);
  const [evalReport, setEvalReport] = useState(null);

  const handleAsk = async () => {
    setLoading(true);
    setResult(null);
    try {
      const data = await askQuestion(question);
      setResult(data);
    } catch (e) {
      setResult({ error: e?.response?.data?.detail || e.message });
    } finally {
      setLoading(false);
    }
  };

  const loadTraces = async () => {
    try {
      const data = await getTraces(50);
      setTraces(data.traces || []);
    } catch {
      setTraces([]);
    }
  };

  const loadEval = async () => {
    try {
      const data = await getEvalReport();
      setEvalReport(data);
    } catch {
      setEvalReport(null);
    }
  };

  useEffect(() => {
    if (tab === "traces") loadTraces();
    if (tab === "eval") loadEval();
  }, [tab]);

  const openTrace = async (id) => {
    const t = await getTrace(id);
    setSelectedTrace(t);
  };

  return (
    <div className="app">
      <div className="bg-orb orb1" />
      <div className="bg-orb orb2" />

      <header className="topbar">
        <div>
          <h1>Agentic RAG</h1>
          <p className="subtitle">Hybrid Retrieval + LangGraph Reasoning + Trace Observability</p>
        </div>
        <div className="pills">
          <span className="pill">BM25</span>
          <span className="pill">Chroma</span>
          <span className="pill">RRF</span>
          <span className="pill">Reranker</span>
          <span className="pill">LangGraph</span>
        </div>
      </header>

      <nav className="tabs">
        {["ask", "traces", "eval"].map((t) => (
          <button key={t} className={`tab ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>
            {t === "ask" ? "Ask" : t === "traces" ? "Trace Timeline" : "Eval Dashboard"}
          </button>
        ))}
      </nav>

      {tab === "ask" && (
        <section className="glass-card">
          <textarea
            className="input"
            rows={3}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <div className="row">
            <button className="btn-primary" onClick={handleAsk} disabled={loading}>
              {loading ? "Reasoning..." : "Ask"}
            </button>
          </div>

          {result && !result.error && (
            <>
              <div className="answer-box">
                <div className="metric-row">
                  <span className="badge">verified: {String(result.verified)}</span>
                  <span className="badge">latency: {result.latency_ms} ms</span>
                  <span className="badge">trace: {result.trace_id.slice(0, 8)}</span>
                </div>
                <p className="answer-text">{result.answer}</p>
                <div className="citations">
                  {result.citations.map((c) => (
                    <span key={c} className="cite-chip">[{c}]</span>
                  ))}
                </div>
              </div>

              <h3 className="section-title">Execution Trace</h3>
              <div className="timeline">
                {result.trace.map((e, i) => (
                  <div key={i} className="timeline-item">
                    <div className="dot">{STEP_ICONS[e.step] || "•"}</div>
                    <div className="timeline-content">
                      <div className="timeline-head">
                        <strong>{e.step}</strong>
                        {e.latency_ms != null && <span className="lat">{e.latency_ms} ms</span>}
                      </div>
                      <pre className="timeline-body">
                        {JSON.stringify({ ...e, step: undefined, latency_ms: undefined }, null, 2)}
                      </pre>
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
          {result?.error && <pre className="error">{JSON.stringify(result, null, 2)}</pre>}
        </section>
      )}

      {tab === "traces" && (
        <section className="glass-card">
          <div className="row">
            <button className="btn-ghost" onClick={loadTraces}>Refresh</button>
          </div>
          <div className="trace-list">
            {traces.map((t) => (
              <div key={t.trace_id} className="trace-row" onClick={() => openTrace(t.trace_id)}>
                <div>
                  <strong>{t.question.slice(0, 70)}</strong>
                  <div className="muted">{t.trace_id.slice(0, 8)} · {t.latency_ms} ms · verified: {String(t.verified)}</div>
                </div>
                <span className="chev">›</span>
              </div>
            ))}
            {traces.length === 0 && <p className="muted">No traces yet. Ask a question first.</p>}
          </div>

          {selectedTrace && (
            <div className="trace-detail">
              <h3>Trace {selectedTrace.trace_id.slice(0, 8)}</h3>
              <p className="muted">{selectedTrace.question}</p>
              <div className="timeline">
                {selectedTrace.events.map((e, i) => (
                  <div key={i} className="timeline-item">
                    <div className="dot">{STEP_ICONS[e.step] || "•"}</div>
                    <div className="timeline-content">
                      <div className="timeline-head">
                        <strong>{e.step}</strong>
                        {e.latency_ms != null && <span className="lat">{e.latency_ms} ms</span>}
                      </div>
                      <pre className="timeline-body">
                        {JSON.stringify({ ...e, step: undefined, latency_ms: undefined }, null, 2)}
                      </pre>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {tab === "eval" && (
        <section className="glass-card">
          <div className="row">
            <button className="btn-ghost" onClick={loadEval}>Refresh</button>
          </div>
          {!evalReport && <p className="muted">Run `uv run python scripts/eval_rag.py` first.</p>}
          {evalReport && (
            <div className="eval-grid">
              {[
                ["Recall@5", evalReport.summary.recall_at_5],
                ["Faithfulness", evalReport.summary.faithfulness],
                ["Answer Relevancy", evalReport.summary.answer_relevancy],
                ["Citation Validity", evalReport.summary.citation_validity],
                ["Avg Latency (ms)", evalReport.summary.avg_latency_ms],
              ].map(([label, val]) => (
                <div key={label} className="eval-card">
                  <div className="eval-label">{label}</div>
                  <div className="eval-value">{typeof val === "number" ? val.toFixed(3) : val}</div>
                  {label !== "Avg Latency (ms)" && (
                    <div className="bar-bg">
                      <div className="bar-fill" style={{ width: `${Math.min(100, val * 100)}%` }} />
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}