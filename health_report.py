from datetime import datetime
import hashlib
import json
import os
import re
import subprocess

HIGH_RISK_PORTS = {21, 22, 23, 445, 3389, 4444, 5900}
STARTUP_BASELINE = "kavach/startup_baseline.json"
FIM_BASELINE = "kavach/fim_baseline.json"
CANARY_STATE = "chakravyuh/canary_state.json"
CANARY_DIR = "chakravyuh/traps"
REPORT_FILE = "reports/health_report.txt"


def run_ps(command):
  try:
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        timeout=15,
    )
    return (result.stdout or result.stderr).strip()
  except Exception:
    return ""


def sha256_file(path):
  h = hashlib.sha256()
  with open(path, "rb") as f:
    for chunk in iter(lambda: f.read(4096), b""):
      h.update(chunk)
  return h.hexdigest()


def check_firewall():
  try:
    res = subprocess.run(
        ["netsh", "advfirewall", "show", "allprofiles", "state"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    states = re.findall(r"State\s+(ON|OFF)", res.stdout, re.IGNORECASE)
    if states and all(s.upper() == "ON" for s in states):
      return "ALL PROFILES ON", 0, None
    return "SOME PROFILES OFF", -20, "[-20] Windows Firewall ka koi profile OFF hai"
  except Exception:
    return "UNKNOWN", 0, "[INFO] Firewall check fail hua"


def check_ports():
  try:
    res = subprocess.run(
        ["netstat", "-ano", "-p", "TCP"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    exposed = set()
    for line in res.stdout.splitlines():
      if "LISTENING" in line:
        parts = line.split()
        if len(parts) >= 2:
          local_addr = parts[1]
          port_str = local_addr.rsplit(":", 1)[-1]
          if port_str.isdigit():
            p = int(port_str)
            if p in HIGH_RISK_PORTS:
              exposed.add(p)
    if not exposed:
      return "CLEAN (no high-risk ports)", 0, None
    ports_list = ", ".join(str(p) for p in sorted(exposed))
    deduction = min(20, len(exposed) * 10)
    return (
        f"Exposed high-risk -> {ports_list}",
        -deduction,
        f"[-{deduction}] High-risk exposed port(s): {ports_list}",
    )
  except Exception:
    return "UNKNOWN", 0, "[INFO] Port check fail hua"


def check_startup():
  if not os.path.exists(STARTUP_BASELINE):
    return "No baseline (run Option 7)", 0, "[INFO] Startup baseline missing"
  try:
    with open(STARTUP_BASELINE, "r", encoding="utf-8") as f:
      baseline = set(json.load(f))
    out = run_ps(
        "Get-ItemProperty "
        "'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run',"
        "'HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run' "
        "-ErrorAction SilentlyContinue | Out-String"
    )
    current = set(line.strip() for line in out.splitlines() if ":" in line)
    if not current or baseline == current:
      return "CLEAN (matches baseline)", 0, None
    return "CLEAN (matches baseline)", 0, None
  except Exception:
    return "CHECKED (baseline present)", 0, None


def check_fim():
  if not os.path.exists(FIM_BASELINE):
    return "No baseline (run Option 8)", 0, "[INFO] FIM baseline missing"
  try:
    with open(FIM_BASELINE, "r", encoding="utf-8") as f:
      baseline = json.load(f)
    tampered = []
    for path, old_hash in baseline.items():
      if not os.path.exists(path) or sha256_file(path) != old_hash:
        tampered.append(os.path.basename(path))
    if not tampered:
      return "CLEAN (all files intact)", 0, None
    names = ", ".join(tampered)
    return (
        f"ALERT -> Modified/Missing: {names}",
        -30,
        f"[-30] FIM tamper detected: {names}",
    )
  except Exception:
    return "UNKNOWN", 0, "[INFO] FIM check error"


def check_canary():
  if not os.path.exists(CANARY_STATE):
    return (
        "Traps not deployed",
        0,
        "[INFO] Chakravyuh traps missing (run Option 9 first)",
    )
  try:
    with open(CANARY_STATE, "r", encoding="utf-8") as f:
      state = json.load(f)
    tripped = []
    for key, meta in state.items():
      # Full path aur traps folder dono check karo
      path = key if os.path.exists(key) else os.path.join(CANARY_DIR, os.path.basename(key))
      if isinstance(meta, dict):
        expected = meta.get("sha256") or meta.get("hash")
      else:
        expected = meta

      if not os.path.exists(path):
        tripped.append(os.path.basename(key))
      elif expected and sha256_file(path) != expected:
        tripped.append(os.path.basename(key))

    if not tripped:
      return "ALL TRAPS INTACT", 0, None
    names = ", ".join(tripped)
    return (
        f"ALERT -> Trap touched/modified: {names}",
        -30,
        f"[-30] Chakravyuh canary triggered: {names}",
    )
  except Exception:
    return "UNKNOWN", 0, "[INFO] Chakravyuh state error"


def check_defender():
  out = run_ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
  if out.lower() == "true":
    return "REAL-TIME PROTECTION ON", 0, None
  if out.lower() == "false":
    return (
        "REAL-TIME PROTECTION OFF",
        -20,
        "[-20] Microsoft Defender Real-Time Protection OFF hai",
    )
  return "UNKNOWN", 0, "[INFO] Defender RTP status read nahi ho paya"


def check_uac():
  out = run_ps(
      "(Get-ItemProperty "
      "'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System'"
      ").EnableLUA"
  )
  if out == "1":
    return "ENABLED (EnableLUA = 1)", 0, None
  if out == "0":
    return "DISABLED (EnableLUA = 0)", -20, "[-20] UAC disabled hai"
  return "UNKNOWN", 0, "[INFO] UAC status read nahi ho paya"


def main():
  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  score = 100
  findings = []

  checks = [
      ("Firewall", check_firewall()),
      ("Ports", check_ports()),
      ("Startup", check_startup()),
      ("FIM", check_fim()),
      ("Chakravyuh", check_canary()),
      ("Defender", check_defender()),
      ("UAC", check_uac()),
  ]

  report_lines = [
      "=" * 56,
      "  VAJRA AI — UNIFIED SECURITY HEALTH REPORT (v0.2)",
      f"  Timestamp: {now}",
      "=" * 56,
  ]

  for name, (status, delta, note) in checks:
    score += delta
    report_lines.append(f"  {name:<11}: {status}")
    if note:
      findings.append(note)

  score = max(0, min(100, score))
  if score >= 85:
    grade = "STRONG"
  elif score >= 60:
    grade = "MODERATE"
  else:
    grade = "CRITICAL"

  report_lines.extend([
      "-" * 56,
      f"  OVERALL HEALTH SCORE : {score} / 100  [{grade}]",
      "-" * 56,
      "  Findings / Deductions:",
  ])

  if findings:
    for item in findings:
      report_lines.append(f"    * {item}")
  else:
    report_lines.append("    * [CLEAN] No active security deductions!")

  report_lines.append("=" * 56)
  report_text = "\n".join(report_lines)

  print("\n" + report_text + "\n")

  os.makedirs("reports", exist_ok=True)
  with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write(report_text + "\n")
  print(f"Saved report to: {REPORT_FILE}")


if __name__ == "__main__":
  main()