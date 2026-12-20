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


def get_windows_services():
  ps_cmd = (
      "Get-CimInstance Win32_Service | "
      "Where-Object { $_.PathName -ne $null -and $_.PathName -notmatch 'C:\\\\Windows\\\\' } | "
      "Select-Object Name, DisplayName, State, StartMode, PathName | "
      "ConvertTo-Json -Compress"
  )
  try:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        timeout=25,
    )
    if res.returncode != 0:
      return [], (res.stderr or "Windows services read nahi ho payin.").strip()
    out = res.stdout.strip()
    if not out:
      return [], None
    data = json.loads(out)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def is_unquoted_path_with_spaces(path_name):
  p = path_name.strip()
  if not p or p.startswith('"'):
    return False
  lower_p = p.lower()
  exe_idx = lower_p.find(".exe")
  if exe_idx == -1:
    return False
  exe_part = p[: exe_idx + 4]
  return " " in exe_part


def audit_services(services):
  flagged = []
  for svc in services:
    name = str(svc.get("Name", "Unknown"))
    display = str(svc.get("DisplayName", name))
    state = str(svc.get("State", "Unknown"))
    start_mode = str(svc.get("StartMode", "Unknown"))
    path_name = str(svc.get("PathName", "") or "")
    low_path = path_name.lower()

    reasons = []
    for kw in RISKY_PATH_KEYWORDS:
      if kw in low_path:
        reasons.append(f"Risky execution path ({kw.strip(chr(92))})")
        break

    if is_unquoted_path_with_spaces(path_name):
      reasons.append("Unquoted service path with spaces")

    if reasons:
      flagged.append({
          "name": name,
          "display": display,
          "state": state,
          "start_mode": start_mode,
          "path": path_name.strip(),
          "reasons": reasons,
      })
  return flagged


def run_self_test():
  print(f"=== VAJRA KAVACH SERVICES AUDITOR {VERSION}: Self-Test ===\n")
  sample_services = [
      {
          "Name": "SafeSvc",
          "DisplayName": "Safe Quoted Service",
          "State": "Running",
          "StartMode": "Auto",
          "PathName": r'"C:\Program Files\Safe App\safe.exe" --run',
      },
      {
          "Name": "TempSvc",
          "DisplayName": "Temp Dropper Service",
          "State": "Running",
          "StartMode": "Auto",
          "PathName": r"C:\Users\Test\AppData\Local\Temp\dropper.exe",
      },
      {
          "Name": "UnquotedSvc",
          "DisplayName": "Unquoted Path Service",
          "State": "Stopped",
          "StartMode": "Manual",
          "PathName": r"C:\Program Files\My App\service.exe -k",
      },
  ]
  flagged = audit_services(sample_services)
  for item in flagged:
    print(f"  [FLAG] {item['name']} ({item['state']}) -> {', '.join(item['reasons'])}")
  print(f"\nDetected {len(flagged)} / 2 simulated risky service(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Non-Windows Services Auditor {VERSION} ===\n")
  services, err = get_windows_services()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  print(f"Non-Windows binary services scanned: {len(services)}\n")
  flagged = audit_services(services)

  if not flagged:
    print("[CLEAN] Koi bhi non-Windows service risky path ya unquoted path use nahi kar rahi.")
    return

  print(f"[REVIEW] {len(flagged)} service(s) flagged for manual check:\n")
  for item in flagged:
    print(f"  * {item['display']} ({item['name']})")
    print(f"    State   : {item['state']} | StartMode: {item['start_mode']}")
    print(f"    Path    : {item['path']}")
    print(f"    Reasons : {', '.join(item['reasons'])}\n")

  print("Note: Unquoted paths ko registry mein verify karke quotes add kiye ja sakte hain;")
  print("      unknown third-party services ko manually inspect karo.")


if __name__ == "__main__":
  main()