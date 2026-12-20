import csv
from datetime import datetime
import json
import os
import re

VERSION = "v0.3.0"
HEALTH_FILE = "reports/health_report.txt"
VERDICT_FILE = "reports/layer3_verdict.txt"
HISTORY_FILE = "reports/score_history.json"
ALERT_LOG = "reports/alerts.log"

OUT_JSON = "reports/vajra_snapshot.json"
OUT_CSV = "reports/vajra_history.csv"


def read_text(path):
  if not os.path.exists(path):
    return ""
  with open(path, "r", encoding="utf-8", errors="ignore") as f:
    return f.read().strip()


def load_json_list(path):
  if not os.path.exists(path):
    return []
  try:
    with open(path, "r", encoding="utf-8") as f:
      data = json.load(f)
      return data if isinstance(data, list) else []
  except Exception:
    return []


def load_alerts():
  if not os.path.exists(ALERT_LOG):
    return []
  with open(ALERT_LOG, "r", encoding="utf-8", errors="ignore") as f:
    return [line.strip() for line in f.readlines() if line.strip()]


def parse_checks(health_text):
  checks = {}
  for name in [
      "Firewall",
      "Ports",
      "Startup",
      "FIM",
      "Chakravyuh",
      "Defender",
      "UAC",
  ]:
    match = re.search(rf"^\s*{name}\s*:\s*(.+)$", health_text, re.MULTILINE)
    checks[name] = match.group(1).strip() if match else "UNKNOWN"
  return checks


def main():
  print(f"=== VAJRA AI {VERSION}: JSON & CSV Report Exporter ===\n")
  os.makedirs("reports", exist_ok=True)

  health_text = read_text(HEALTH_FILE)
  verdict_text = read_text(VERDICT_FILE)
  history = load_json_list(HISTORY_FILE)
  alerts = load_alerts()

  score_match = re.search(
      r"OVERALL HEALTH SCORE\s*:\s*(\d+)\s*/\s*100\s*\[([A-Z]+)\]", health_text
  )
  score = int(score_match.group(1)) if score_match else None
  grade = score_match.group(2) if score_match else "UNKNOWN"

  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  # 1. Structured JSON Snapshot
  snapshot = {
      "tool": "Vajra AI",
      "version": VERSION,
      "exported_at": now,
      "overall_score": score,
      "grade": grade,
      "checks": parse_checks(health_text),
      "total_scans_recorded": len(history),
      "total_alerts_logged": len(alerts),
      "recent_alerts": alerts[-5:],
      "layer3_verdict_raw": verdict_text,
  }

  with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(snapshot, f, indent=2)

  # 2. CSV Score History (Excel-ready)
  with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Timestamp", "Score", "Grade"])
    for item in history:
      writer.writerow([
          item.get("timestamp", ""),
          item.get("score", ""),
          item.get("grade", ""),
      ])

  print(f"[OK] JSON Snapshot saved : {OUT_JSON}")
  print(f"[OK] CSV History saved   : {OUT_CSV} ({len(history)} row(s))")
  print("\nExport complete! Dono files Excel/VS Code/APIs mein ready hain.")


if __name__ == "__main__":
  main()