import json
import subprocess
import sys

VERSION = "v0.1"

RISKY_PATH_KEYWORDS = (
    "\\temp\\",
    "\\downloads\\",
    "\\users\\public\\",
    "\\appdata\\local\\temp\\",
    "\\recycle.bin\\",
)

SUSPICIOUS_CMD_KEYWORDS = (
    "-enc ",
    "-encodedcommand",
    "downloadstring",
    "iex(",
    "invoke-expression",
    "mshta",
    "wscript",
    "cscript",
    "-windowstyle hidden",
    "-ep bypass",
    "-executionpolicy bypass",
)


def get_scheduled_tasks():
  ps_cmd = (
      "Get-ScheduledTask | "
      "Where-Object { $_.TaskPath -notlike '\\Microsoft\\*' -and $_.State -ne 'Disabled' } | "
      "ForEach-Object { "
      "  $act = ($_.Actions | ForEach-Object { \"$($_.Execute) $($_.Arguments)\" }) -join ' | '; "
      "  [PSCustomObject]@{ TaskName=$_.TaskName; TaskPath=$_.TaskPath; State=\"$($_.State)\"; Action=$act } "
      "} | ConvertTo-Json -Compress"
  )
  try:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        timeout=25,
    )
    if res.returncode != 0:
      return [], (res.stderr or "Scheduled tasks read nahi ho paye.").strip()
    out = res.stdout.strip()
    if not out:
      return [], None
    data = json.loads(out)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def audit_tasks(tasks):
  flagged = []
  for t in tasks:
    name = str(t.get("TaskName", "Unknown"))
    path = str(t.get("TaskPath", "\\"))
    action = str(t.get("Action", "") or "")
    low_action = action.lower()

    reasons = []
    for kw in RISKY_PATH_KEYWORDS:
      if kw in low_action:
        reasons.append(f"Risky execution path ({kw.strip(chr(92))})")
        break

    for kw in SUSPICIOUS_CMD_KEYWORDS:
      if kw in low_action:
        reasons.append(f"Suspicious command flag/tool ({kw.strip()})")
        break

    if reasons:
      flagged.append({
          "name": name,
          "path": path,
          "action": action.strip(),
          "reasons": reasons,
      })
  return flagged


def run_self_test():
  print(f"=== VAJRA KAVACH SCHEDULED TASK AUDITOR {VERSION}: Self-Test ===\n")
  sample_tasks = [
      {
          "TaskName": "VajraAI_DailyScan",
          "TaskPath": "\\",
          "State": "Ready",
          "Action": r"C:\vajra-ai\run_vajra_auto.bat",
      },
      {
          "TaskName": "TempUpdater",
          "TaskPath": "\\",
          "State": "Ready",
          "Action": r"C:\Users\Test\AppData\Local\Temp\update.exe",
      },
      {
          "TaskName": "HiddenPS",
          "TaskPath": "\\",
          "State": "Ready",
          "Action": "powershell.exe -WindowStyle Hidden -enc SQBFAFgA",
      },
  ]
  flagged = audit_tasks(sample_tasks)
  for item in flagged:
    print(f"  [FLAG] {item['path']}{item['name']} -> {', '.join(item['reasons'])}")
  print(f"\nDetected {len(flagged)} / 2 simulated suspicious task(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Scheduled Task Persistence Auditor {VERSION} ===\n")
  tasks, err = get_scheduled_tasks()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  print(f"Active non-Microsoft tasks scanned: {len(tasks)}\n")
  flagged = audit_tasks(tasks)

  if not flagged:
    print("[CLEAN] Koi bhi active non-Microsoft scheduled task risky path ya suspicious flags use nahi kar raha.")
    return

  print(f"[REVIEW] {len(flagged)} task(s) flagged for manual check:\n")
  for item in flagged:
    print(f"  * {item['path']}{item['name']}")
    print(f"    Action  : {item['action']}")
    print(f"    Reasons : {', '.join(item['reasons'])}\n")

  print("Note: Kuch legitimate updaters/automation tools bhi PowerShell ya Temp use kar sakte hain —")
  print("      hamesha Task Scheduler GUI mein publisher/action manually verify karo.")


if __name__ == "__main__":
  main()