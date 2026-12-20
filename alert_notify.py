from datetime import datetime
import os
import re
import subprocess

HEALTH_FILE = "reports/health_report.txt"
ALERT_LOG = "reports/alerts.log"
SCORE_THRESHOLD = 70


def show_windows_notification(title, message):
  # Non-blocking balloon notification (Task Scheduler ko hang nahi karega)
  safe_title = title.replace("'", "''")
  safe_msg = message.replace("'", "''")
  ps_script = (
      "Add-Type -AssemblyName System.Windows.Forms; "
      "Add-Type -AssemblyName System.Drawing; "
      "$n = New-Object System.Windows.Forms.NotifyIcon; "
      "$n.Icon = [System.Drawing.SystemIcons]::Warning; "
      "$n.BalloonTipTitle = '" + safe_title + "'; "
      "$n.BalloonTipText = '" + safe_msg + "'; "
      "$n.Visible = $true; "
      "$n.ShowBalloonTip(5000); "
      "Start-Sleep -Seconds 6; "
      "$n.Dispose()"
  )
  try:
    subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
        capture_output=True,
        timeout=12,
    )
  except Exception:
    pass


def log_alert(now, score, grade, reasons):
  os.makedirs("reports", exist_ok=True)
  line = f"[{now}] ALERT | Score: {score}/100 [{grade}] | Reasons: {', '.join(reasons)}\n"
  with open(ALERT_LOG, "a", encoding="utf-8") as f:
    f.write(line)


def main():
  print("=== VAJRA AI: Alert Notifier v0.1 ===\n")
  if not os.path.exists(HEALTH_FILE):
    print("[ERROR] health_report.txt nahi mili. Pehle Option 10 ya 21 chalao.")
    return

  with open(HEALTH_FILE, "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

  score_match = re.search(
      r"OVERALL HEALTH SCORE\s*:\s*(\d+)\s*/\s*100\s*\[([A-Z]+)\]", text
  )
  if not score_match:
    print("[ERROR] Health report se score parse nahi ho paya.")
    return

  score = int(score_match.group(1))
  grade = score_match.group(2)
  reasons = []

  if score < SCORE_THRESHOLD:
    reasons.append(f"Low Score ({score}/100 < {SCORE_THRESHOLD})")
  if "FIM" in text and "ALERT ->" in text:
    reasons.append("FIM tamper alert")
  if "Chakravyuh" in text and "Trap touched/modified" in text:
    reasons.append("Canary trap triggered")
  if "REAL-TIME PROTECTION OFF" in text:
    reasons.append("Defender RTP OFF")
  if "SOME PROFILES OFF" in text:
    reasons.append("Firewall profile OFF")

  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  if not reasons:
    print(f"[OK] System healthy ({score}/100 [{grade}]). Koi alert trigger nahi hua.")
    return

  print(f"[ALERT] Triggered! Reasons: {', '.join(reasons)}")
  log_alert(now, score, grade, reasons)
  print(f"Logged to: {ALERT_LOG}")

  msg = f"Score {score}/100 [{grade}] - " + "; ".join(reasons)
  show_windows_notification("Vajra AI Security Alert", msg)


if __name__ == "__main__":
  main()