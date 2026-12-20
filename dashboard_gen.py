from datetime import datetime
import html
import json
import os
import re
import webbrowser

VERSION = "v0.2.9"
HEALTH_FILE = "reports/health_report.txt"
VERDICT_FILE = "reports/layer3_verdict.txt"
HISTORY_FILE = "reports/score_history.json"
ALERT_LOG = "reports/alerts.log"
OUT_HTML = "reports/vajra_dashboard.html"


def read_file(path, fallback):
  if not os.path.exists(path):
    return fallback
  with open(path, "r", encoding="utf-8", errors="ignore") as f:
    return f.read().strip()


def load_history():
  if not os.path.exists(HISTORY_FILE):
    return []
  try:
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      return data if isinstance(data, list) else []
  except Exception:
    return []


def load_recent_alerts(limit=5):
  if not os.path.exists(ALERT_LOG):
    return []
  try:
    with open(ALERT_LOG, "r", encoding="utf-8", errors="ignore") as f:
      lines = [line.strip() for line in f.readlines() if line.strip()]
    return lines[-limit:]
  except Exception:
    return []


health_text = read_file(
    HEALTH_FILE, "Health report missing. Run Option 10 or 21 first."
)
verdict_text = read_file(
    VERDICT_FILE, "Layer 3 verdict missing. Run Option 19 or 21 first."
)
history = load_history()
recent_alerts = load_recent_alerts(5)

# Health score aur grade extract karo
score_match = re.search(
    r"OVERALL HEALTH SCORE\s*:\s*(\d+)\s*/\s*100\s*\[([A-Z]+)\]", health_text
)
if score_match:
  score = int(score_match.group(1))
  grade = score_match.group(2)
else:
  score = 0
  grade = "UNKNOWN"

if score >= 85:
  badge_color = "#22c55e"
elif score >= 60:
  badge_color = "#f59e0b"
else:
  badge_color = "#ef4444"

# Trend aur History rows build karo
if len(history) >= 2:
  diff = history[-1]["score"] - history[-2]["score"]
  if diff > 0:
    trend_text = f"IMPROVED (+{diff} vs previous scan)"
    trend_color = "#22c55e"
  elif diff < 0:
    trend_text = f"DROPPED ({diff} vs previous scan)"
    trend_color = "#ef4444"
  else:
    trend_text = "STABLE (0 change vs previous scan)"
    trend_color = "#38bdf8"
elif len(history) == 1:
  trend_text = "BASELINE (First recorded scan)"
  trend_color = "#38bdf8"
else:
  trend_text = "No history yet (run Option 21 first)"
  trend_color = "#94a3b8"

history_rows = ""
if history:
  for item in reversed(history[-5:]):
    ts = html.escape(str(item.get("timestamp", "-")))
    sc = int(item.get("score", 0))
    gr = html.escape(str(item.get("grade", "UNKNOWN")))
    if sc >= 85:
      c = "#22c55e"
    elif sc >= 60:
      c = "#f59e0b"
    else:
      c = "#ef4444"
    history_rows += (
        f"<tr>"
        f"<td>{ts}</td>"
        f"<td style='color:{c}; font-weight:700;'>{sc} / 100</td>"
        f"<td><span class='pill' style='color:{c}; background:{c}22;'>{gr}</span></td>"
        f"</tr>"
    )
else:
  history_rows = (
      "<tr><td colspan='3' style='color:#94a3b8;'>"
      "No scan history found. Run Option 21 (run_all.py) once."
      "</td></tr>"
  )

# Alert History HTML
if recent_alerts:
  alerts_html = "<ul class='alert-list'>" + "".join(
      f"<li>{html.escape(line)}</li>" for line in reversed(recent_alerts)
  ) + "</ul>"
else:
  alerts_html = (
      "<div class='ok-box'>[CLEAN] No security alerts logged in "
      "<code>reports/alerts.log</code>.</div>"
  )

now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Vajra AI {html.escape(VERSION)} — Security Dashboard</title>
  <style>
    body {{
      font-family: 'Segoe UI', system-ui, sans-serif;
      background: #0b1120;
      color: #e2e8f0;
      margin: 0;
      padding: 28px;
    }}
    .container {{ max-width: 980px; margin: 0 auto; }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #1e293b;
      padding-bottom: 16px;
      margin-bottom: 24px;
    }}
    .title {{ font-size: 26px; font-weight: 700; color: #38bdf8; margin: 0; }}
    .meta {{ color: #94a3b8; font-size: 13px; }}
    .score-card {{
      background: #111827;
      border: 1px solid #1f2937;
      border-left: 6px solid {badge_color};
      border-radius: 10px;
      padding: 20px 24px;
      margin-bottom: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .score-num {{ font-size: 42px; font-weight: 800; color: {badge_color}; }}
    .trend {{ font-size: 13px; font-weight: 600; color: {trend_color}; margin-top: 6px; }}
    .grade {{
      background: {badge_color}22;
      color: {badge_color};
      padding: 6px 14px;
      border-radius: 999px;
      font-weight: 700;
      letter-spacing: 0.5px;
    }}
    .card {{
      background: #111827;
      border: 1px solid #1f2937;
      border-radius: 10px;
      padding: 18px 22px;
      margin-bottom: 20px;
    }}
    h2 {{ font-size: 16px; color: #38bdf8; margin-top: 0; }}
    pre {{
      background: #020617;
      padding: 14px;
      border-radius: 8px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 13px;
      line-height: 1.5;
      color: #cbd5e1;
      border: 1px solid #1e293b;
    }}
    .engines {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 10px;
    }}
    .eng {{
      background: #0f172a;
      border: 1px solid #1e293b;
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 13px;
    }}
    .eng span {{ color: #22c55e; font-weight: 700; float: right; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid #1e293b;
    }}
    th {{ color: #94a3b8; font-weight: 600; }}
    .pill {{
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
    }}
    .alert-list {{
      list-style: none;
      padding: 0;
      margin: 0;
    }}
    .alert-list li {{
      background: #ef444418;
      border: 1px solid #ef444444;
      color: #fecaca;
      padding: 10px 12px;
      border-radius: 8px;
      font-size: 13px;
      margin-bottom: 8px;
      word-break: break-word;
    }}
    .ok-box {{
      background: #22c55e14;
      border: 1px solid #22c55e44;
      color: #bbf7d0;
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 13px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1 class="title">VAJRA AI {html.escape(VERSION)} — Security Dashboard</h1>
        <div class="meta">Local Endpoint &amp; AI Orchestration Snapshot (7 Checks + Trend + Alerts)</div>
      </div>
      <div class="meta">Generated: {html.escape(now)}</div>
    </div>

    <div class="score-card">
      <div>
        <div class="meta">OVERALL HEALTH SCORE</div>
        <div class="score-num">{score} / 100</div>
        <div class="trend">{html.escape(trend_text)}</div>
      </div>
      <div class="grade">{html.escape(grade)}</div>
    </div>

    <div class="card">
      <h2>8 Core Engines Status</h2>
      <div class="engines">
        <div class="eng">NetPulse (L1/L2)<span>ACTIVE</span></div>
        <div class="eng">Recon (Ports/SMB)<span>ACTIVE</span></div>
        <div class="eng">Kavach (FIM/Boot)<span>ACTIVE</span></div>
        <div class="eng">Chakravyuh (Traps)<span>ACTIVE</span></div>
        <div class="eng">Vajra Guard (DLP)<span>ACTIVE</span></div>
        <div class="eng">Astra (SAST/Web)<span>ACTIVE</span></div>
        <div class="eng">Sanjeevani (Patch)<span>ACTIVE</span></div>
        <div class="eng">Identity &amp; Cloud<span>ACTIVE</span></div>
      </div>
    </div>

    <div class="card">
      <h2>Recent Security Alerts (Last 5)</h2>
      {alerts_html}
    </div>

    <div class="card">
      <h2>Recent Score History (Last 5 Scans)</h2>
      <table>
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Score</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {history_rows}
        </tbody>
      </table>
    </div>

    <div class="card">
      <h2>Layer 3 Auto-Analyst Verdict</h2>
      <pre>{html.escape(verdict_text)}</pre>
    </div>

    <div class="card">
      <h2>Unified Health Report</h2>
      <pre>{html.escape(health_text)}</pre>
    </div>
  </div>
</body>
</html>
"""

os.makedirs("reports", exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
  f.write(html_content)

abs_path = os.path.abspath(OUT_HTML)
print(f"=== VAJRA AI {VERSION}: Dashboard Generated ===")
print(f"File: {abs_path}")

ans = input("Browser mein abhi kholna hai? (y/n): ").strip().lower()
if ans == "y":
  webbrowser.open(f"file:///{abs_path.replace(os.sep, '/')}")