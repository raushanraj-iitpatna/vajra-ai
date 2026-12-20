import json
import subprocess
import sys

VERSION = "v0.1"

RISKY_PATH_KEYWORDS = [
    "\\appdata\\local\\temp\\",
    "\\windows\\temp\\",
    "\\downloads\\",
    "\\users\\public\\",
    "\\recycle.bin\\",
]


def get_running_processes():
  ps_cmd = (
      "Get-CimInstance Win32_Process | "
      "Where-Object { $_.ExecutablePath -ne $null } | "
      "Select-Object Name, ProcessId, ExecutablePath | "
      "ConvertTo-Json -Compress"
  )
  try:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if res.returncode != 0 or not res.stdout.strip():
      return [], (res.stderr or "Process list read nahi ho payi.").strip()
    data = json.loads(res.stdout)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def audit_processes(procs):
  flagged = []
  for p in procs:
    path = str(p.get("ExecutablePath") or "")
    lower_path = path.lower()
    for kw in RISKY_PATH_KEYWORDS:
      if kw in lower_path:
        flagged.append({
            "name": p.get("Name", "unknown"),
            "pid": p.get("ProcessId", "?"),
            "path": path,
            "reason": f"Running from risky path ({kw.strip(chr(92))})",
        })
        break
  return flagged


def run_self_test():
  print(f"=== VAJRA RECON PROCESS AUDITOR {VERSION}: Self-Test ===\n")
  fake_procs = [
      {"Name": "explorer.exe", "ProcessId": 1001, "ExecutablePath": r"C:\Windows\explorer.exe"},
      {"Name": "dropper.exe", "ProcessId": 4242, "ExecutablePath": r"C:\Users\Test\Downloads\dropper.exe"},
      {"Name": "temp_run.exe", "ProcessId": 5151, "ExecutablePath": r"C:\Users\Test\AppData\Local\Temp\temp_run.exe"},
  ]
  flagged = audit_processes(fake_procs)
  for item in flagged:
    print(f"  [FLAG] {item['name']} (PID {item['pid']}) -> {item['reason']}")
  print(f"\nDetected {len(flagged)} / 2 simulated risky process(es).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Running Process & Path Auditor {VERSION} ===\n")
  procs, err = get_running_processes()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  print(f"Total processes with readable paths scanned: {len(procs)}\n")
  flagged = audit_processes(procs)

  if not flagged:
    print("[CLEAN] Koi bhi process high-risk Temp/Downloads/Public path se run nahi ho raha.")
    return

  print(f"[REVIEW] {len(flagged)} process(es) flagged for manual check:\n")
  for item in flagged:
    print(f"  * {item['name']} (PID {item['pid']})")
    print(f"    Path   : {item['path']}")
    print(f"    Reason : {item['reason']}\n")

  print("Note: Legitimate installers/updaters kabhi-kabhi Temp se chal sakte hain —")
  print("      hamesha publisher/file location manually verify karo.")


if __name__ == "__main__":
  main()