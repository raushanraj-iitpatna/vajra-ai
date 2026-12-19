from datetime import datetime
import hashlib
import json
import os
import subprocess
import winreg
import psutil

REPORT_FOLDER = "reports"
REPORT_FILE = "reports/health_report.txt"

score = 100
findings = []


def get_sha256(path):
  sha = hashlib.sha256()
  try:
    with open(path, "rb") as f:
      for chunk in iter(lambda: f.read(4096), b""):
        sha.update(chunk)
    return sha.hexdigest()
  except (PermissionError, FileNotFoundError, OSError):
    return None


def check_firewall():
  global score
  res = subprocess.run(
      ["netsh", "advfirewall", "show", "allprofiles", "state"],
      capture_output=True,
      text=True,
  )
  output = (res.stdout or "").lower()
  off_count = output.count("state                                 off")
  if off_count == 0 and "off" not in output.split():
    return "Firewall: ALL PROFILES ON"
  # Simple fallback check line by line
  off_lines = [
      line.strip()
      for line in (res.stdout or "").splitlines()
      if "state" in line.lower() and "off" in line.lower()
  ]
  if off_lines:
    penalty = 15 * len(off_lines)
    score -= penalty
    findings.append(
        f"[-{penalty}] Windows Firewall OFF on {len(off_lines)} profile(s)"
    )
    return f"Firewall: {len(off_lines)} profile(s) OFF"
  return "Firewall: ALL PROFILES ON"


def check_high_risk_ports():
  global score
  risky_ports = {22, 445, 3389}
  found = set()
  for conn in psutil.net_connections(kind="inet"):
    if conn.status == "LISTEN" and conn.laddr.ip not in ("127.0.0.1", "::1"):
      if conn.laddr.port in risky_ports:
        found.add(conn.laddr.port)
  if found:
    penalty = 10 * len(found)
    score -= penalty
    ports_str = ", ".join(str(p) for p in sorted(found))
    findings.append(f"[-{penalty}] High-risk exposed port(s): {ports_str}")
    return f"Ports: Exposed high-risk -> {ports_str}"
  return "Ports: No high-risk exposed ports"


def check_startup_baseline():
  global score
  baseline_file = "kavach/startup_baseline.json"
  if not os.path.exists(baseline_file):
    findings.append("[INFO] Startup baseline missing (run Option 7 first)")
    return "Startup: Baseline missing"

  with open(baseline_file, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  current = {}
  run_keys = [
      (
          winreg.HKEY_CURRENT_USER,
          r"Software\Microsoft\Windows\CurrentVersion\Run",
          "Current User",
      ),
      (
          winreg.HKEY_LOCAL_MACHINE,
          r"Software\Microsoft\Windows\CurrentVersion\Run",
          "All Users",
      ),
  ]
  for root, subkey, scope in run_keys:
    try:
      with winreg.OpenKey(root, subkey) as key:
        idx = 0
        while True:
          try:
            name, value, _ = winreg.EnumValue(key, idx)
            current[f"REG:{scope}:{name}"] = str(value)
            idx += 1
          except OSError:
            break
    except (FileNotFoundError, PermissionError):
      continue

  startup_folder = os.path.join(
      os.environ.get("APPDATA", ""),
      r"Microsoft\Windows\Start Menu\Programs\Startup",
  )
  if os.path.exists(startup_folder):
    for item in os.listdir(startup_folder):
      if item.lower() != "desktop.ini":
        current[f"FOLDER:User:{item}"] = os.path.join(startup_folder, item)

  added = set(current.keys()) - set(baseline.keys())
  modified = {
      k
      for k in (set(current.keys()) & set(baseline.keys()))
      if current[k] != baseline[k]
  }
  changes = len(added) + len(modified)
  if changes > 0:
    score -= 15
    findings.append(
        f"[-15] Startup changed: {len(added)} new, {len(modified)} modified"
    )
    return f"Startup: {changes} change(s) detected"
  return "Startup: CLEAN (matches baseline)"


def check_fim_baseline():
  global score
  baseline_file = "kavach/fim_baseline.json"
  watch_folder = "kavach/protected_files"
  if not os.path.exists(baseline_file):
    findings.append("[INFO] FIM baseline missing (run Option 8 first)")
    return "FIM: Baseline missing"

  with open(baseline_file, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  current = {}
  for root, _, files in os.walk(watch_folder):
    for name in files:
      full_path = os.path.join(root, name)
      h = get_sha256(full_path)
      if h:
        current[full_path] = h

  deleted = set(baseline.keys()) - set(current.keys())
  modified = {
      p
      for p in (set(current.keys()) & set(baseline.keys()))
      if current[p] != baseline[p]
  }
  if deleted or modified:
    score -= 20
    findings.append(
        f"[-20] FIM tamper: {len(modified)} modified, {len(deleted)} deleted"
    )
    return f"FIM: TAMPERED ({len(modified)} mod, {len(deleted)} del)"
  return "FIM: CLEAN (all files intact)"


def check_chakravyuh():
  global score
  state_file = "chakravyuh/canary_state.json"
  trap_folder = "chakravyuh/traps"
  if not os.path.exists(state_file):
    findings.append("[INFO] Chakravyuh traps missing (run Option 9 first)")
    return "Chakravyuh: Traps not deployed"

  with open(state_file, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  triggered = 0
  for filename, old in baseline.items():
    full_path = os.path.join(trap_folder, filename)
    if not os.path.exists(full_path):
      triggered += 1
      continue
    st = os.stat(full_path)
    curr_hash = get_sha256(full_path)
    if curr_hash != old["sha256"] or st.st_size != old["size"]:
      triggered += 1
    elif st.st_mtime != old["mtime"]:
      triggered += 1

  if triggered > 0:
    score -= 30
    findings.append(f"[-30] Chakravyuh: {triggered} canary trap(s) triggered!")
    return f"Chakravyuh: CRITICAL ({triggered} triggered)"
  return "Chakravyuh: ALL TRAPS INTACT"


now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
lines = [
    "=" * 52,
    f"   VAJRA AI — UNIFIED SECURITY HEALTH REPORT",
    f"   Timestamp: {now}",
    "=" * 52,
    "  " + check_firewall(),
    "  " + check_high_risk_ports(),
    "  " + check_startup_baseline(),
    "  " + check_fim_baseline(),
    "  " + check_chakravyuh(),
]

score = max(0, score)
if score >= 85:
  grade = "STRONG"
elif score >= 60:
  grade = "MODERATE"
else:
  grade = "CRITICAL"

lines.append("-" * 52)
lines.append(f"  OVERALL HEALTH SCORE : {score} / 100  [{grade}]")
lines.append("-" * 52)

if findings:
  lines.append("  Findings / Deductions:")
  for item in findings:
    lines.append(f"    * {item}")
else:
  lines.append("  No deductions! System baseline is clean.")

lines.append("=" * 52)

report_text = "\n".join(lines)
print("\n" + report_text)

os.makedirs(REPORT_FOLDER, exist_ok=True)
with open(REPORT_FILE, "w", encoding="utf-8") as f:
  f.write(report_text + "\n")
print(f"\nReport saved to: {REPORT_FILE}")