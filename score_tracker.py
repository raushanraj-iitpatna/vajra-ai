from datetime import datetime
import json
import os
import re

HEALTH_FILE = "reports/health_report.txt"
HISTORY_FILE = "reports/score_history.json"
MAX_ENTRIES = 30  # Sirf last 30 scans rakhenge


def extract_score():
  if not os.path.exists(HEALTH_FILE):
    return None, "UNKNOWN"
  with open(HEALTH_FILE, "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()
  match = re.search(
      r"OVERALL HEALTH SCORE\s*:\s*(\d+)\s*/\s*100\s*\[([A-Z]+)\]", text
  )
  if not match:
    return None, "UNKNOWN"
  return int(match.group(1)), match.group(2)


def load_history():
  if not os.path.exists(HISTORY_FILE):
    return []
  try:
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      return data if isinstance(data, list) else []
  except Exception:
    return []


def main():
  print("=== VAJRA AI: Score History & Trend Tracker v0.1 ===\n")
  score, grade = extract_score()
  if score is None:
    print("[ERROR] health_report.txt nahi mili ya score parse nahi hua.")
    return

  history = load_history()
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  prev_score = history[-1]["score"] if history else None
  if prev_score is None:
    trend = "BASELINE (First recorded scan)"
  elif score > prev_score:
    trend = f"IMPROVED (+{score - prev_score} vs last scan)"
  elif score < prev_score:
    trend = f"DROPPED ({score - prev_score} vs last scan)"
  else:
    trend = "STABLE (0 change vs last scan)"

  entry = {"timestamp": now, "score": score, "grade": grade}
  history.append(entry)
  history = history[-MAX_ENTRIES:]

  os.makedirs("reports", exist_ok=True)
  with open(HISTORY_FILE, "w", encoding="utf-8") as f:
    json.dump(history, f, indent=2)

  print(f"Latest Score : {score} / 100 [{grade}]")
  print(f"Trend        : {trend}")
  print(f"History File : {HISTORY_FILE} ({len(history)} scan(s) saved)\n")

  print("--- Last 5 Scans ---")
  for item in history[-5:]:
    print(f"  {item['timestamp']}  ->  {item['score']:>3}/100  [{item['grade']}]")


if __name__ == "__main__":
  main()