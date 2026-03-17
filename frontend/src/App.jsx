import { useMemo, useState } from "react";

const LEAD_COLUMNS = [
  "Company Name",
  "Website",
  "Contact Name",
  "Title",
  "Role Type",
  "Email1",
  "Email2",
  "Email3",
  "Source URL"
];

function toCsv(rows) {
  if (!rows.length) {
    return "";
  }

  const escapeCell = (value) => {
    const safe = String(value ?? "").replaceAll('"', '""');
    return `"${safe}"`;
  };

  const header = LEAD_COLUMNS.map(escapeCell).join(",");
  const body = rows
    .map((row) => LEAD_COLUMNS.map((column) => escapeCell(row[column])).join(","))
    .join("\n");

  return `${header}\n${body}`;
}

const API_BASE =
  import.meta.env.VITE_API_BASE?.replace(/\/$/, "") ||
  "https://mep-lead-engine.onrender.com";

export default function App() {
  const [maxDomains, setMaxDomains] = useState(20);
  const [delaySeconds, setDelaySeconds] = useState(1);
  const [isRunning, setIsRunning] = useState(false);
  const [leads, setLeads] = useState([]);
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  const csvData = useMemo(() => toCsv(leads), [leads]);

  async function runEngine() {
    setIsRunning(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/api/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          max_domains: Number(maxDomains),
          delay_seconds: Number(delaySeconds)
        })
      });

      if (!response.ok) {
        throw new Error("Lead generation request failed");
      }

      const data = await response.json();
      setLeads(data.leads || []);
      setSummary({
        domainCount: data.domain_count || 0,
        leadCount: data.lead_count || 0,
        csvPath: data.csv_path || ""
      });
    } catch (runError) {
      setError(runError.message || "Something went wrong");
    } finally {
      setIsRunning(false);
    }
  }

  function downloadCsv() {
    if (!csvData) {
      return;
    }

    const blob = new Blob([csvData], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "mep_leads.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <main className="app-shell">
      <section className="panel hero">
        <p className="kicker">Lead Automation</p>
        <h1>MEP Lead Engine Dashboard</h1>
        <p className="subtext">
          Run your scraping + qualification + contact extraction pipeline from one interface.
        </p>
      </section>

      <section className="panel controls">
        <div className="field-grid">
          <label>
            Max domains
            <input
              type="number"
              min="1"
              max="200"
              value={maxDomains}
              onChange={(event) => setMaxDomains(event.target.value)}
            />
          </label>

          <label>
            Delay (seconds)
            <input
              type="number"
              min="0"
              max="10"
              step="0.5"
              value={delaySeconds}
              onChange={(event) => setDelaySeconds(event.target.value)}
            />
          </label>
        </div>

        <div className="actions">
          <button type="button" className="primary" onClick={runEngine} disabled={isRunning}>
            {isRunning ? "Running..." : "Run Lead Generation"}
          </button>

          <button type="button" className="ghost" onClick={downloadCsv} disabled={!leads.length}>
            Download CSV
          </button>
        </div>

        {error ? <p className="error">{error}</p> : null}
      </section>

      {summary ? (
        <section className="panel stats">
          <div>
            <h3>Domains Processed</h3>
            <p>{summary.domainCount}</p>
          </div>
          <div>
            <h3>Leads Found</h3>
            <p>{summary.leadCount}</p>
          </div>
          <div>
            <h3>Backend CSV</h3>
            <p>{summary.csvPath || "-"}</p>
          </div>
        </section>
      ) : null}

      <section className="panel table-wrap">
        <table>
          <thead>
            <tr>
              {LEAD_COLUMNS.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {leads.length ? (
              leads.map((lead, index) => (
                <tr key={`${lead["Website"]}-${index}`}>
                  {LEAD_COLUMNS.map((column) => (
                    <td key={column}>{lead[column]}</td>
                  ))}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={LEAD_COLUMNS.length} className="empty">
                  No leads yet. Run the engine to fetch results.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </main>
  );
}
