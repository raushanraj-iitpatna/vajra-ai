from datetime import datetime
import os
import re
import subprocess
import sys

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


def run_test_alert():
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  print("=== VAJRA AI: Alert Test Mode ===\n")
  reasons = ["[TEST] Simulated low score (55/100)", "[TEST] Canary trap drill"]
  log_alert(now, 55, "CRITICAL", reasons)
  print(f"[TEST ALERT LOGGED] Check: {ALERT_LOG}")
  print("Sending Windows desktop notification...")
  show_windows_notification(
      "Vajra AI — TEST ALERT",
      "Yeh sirf ek test notification hai. Alert system sahi kaam kar raha hai!",
  )
  print("[DONE] Ab 'python dashboard_gen.py' chala kar red alert box dekh sakte ho.")
  print("       Test hatane ke liye chalao: python alert_notify.py --clear")


def clear_alerts():
  if os.path.exists(ALERT_LOG):
    os.remove(ALERT_LOG)
    print(f"[CLEAN] '{ALERT_LOG}' delete kar diya gaya.")
  else:
    print("[INFO] Koi alert log nahi mila — already clean.")


def main():
  if "--test" in sys.argv:
    run_test_alert()
    return
  if "--clear" in sys.argv:
    clear_alerts()
    return

  print("=== VAJRA AI: Alert Notifier v0.2 ===\n")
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