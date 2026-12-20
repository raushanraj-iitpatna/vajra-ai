import json
import os
import py_compile
import subprocess
import sys

VERSION = "v0.7"

REQUIRED_FILES = [
    "vajra.py",
    "run_all.py",
    "health_report.py",
    "score_tracker.py",
    "alert_notify.py",
    "dashboard_gen.py",
    "export_report.py",
    "guard/prompt_shield.py",
    "guard/redact.py",
    "guard/staged_scan.py",
    "guard/install_hook.py",
    "recon/smb_audit.py",
    "recon/process_audit.py",
    "recon/dns_audit.py",
    "recon/firewall_rules_audit.py",
    "kavach/defender_check.py",
    "kavach/hosts_audit.py",
    "kavach/sched_audit.py",
    "kavach/services_audit.py",
    "identity/admin_audit.py",
    "sanjeevani/auto_remediate.py",
]

SELF_TESTS = [
    ("Vajra Guard Prompt Shield", [sys.executable, "guard/prompt_shield.py", "--test"]),
    ("Vajra Guard Data Redactor", [sys.executable, "guard/redact.py", "--test"]),
    ("Vajra Guard Staged Scanner", [sys.executable, "guard/staged_scan.py", "--test"]),
    ("Recon Process Auditor", [sys.executable, "recon/process_audit.py", "--test"]),
    ("Kavach Hosts Auditor", [sys.executable, "kavach/hosts_audit.py", "--test"]),
    ("Recon DNS Auditor", [sys.executable, "recon/dns_audit.py", "--test"]),
    ("Kavach Scheduled Task Auditor", [sys.executable, "kavach/sched_audit.py", "--test"]),
    ("Identity Local Admins Auditor", [sys.executable, "identity/admin_audit.py", "--test"]),
    ("Recon Firewall Rules Auditor", [sys.executable, "recon/firewall_rules_audit.py", "--test"]),
    ("Kavach Services Auditor", [sys.executable, "kavach/services_audit.py", "--test"]),
]

OPTIONAL_JSON_FILES = [
    "reports/score_history.json",
    "reports/vajra_snapshot.json",
]


def main():
  print("=" * 56)
  print(f"   VAJRA AI — DAY 67 SMOKE TEST SUITE ({VERSION})")
  print("=" * 56)

  passed = 0
  failed = 0

  # 1. File existence + Syntax check
  print("\n--- 1. Core Files & Syntax Check ---")
  for path in REQUIRED_FILES:
    if not os.path.exists(path):
      print(f"  [FAIL] Missing file: {path}")
      failed += 1
      continue
    try:
      py_compile.compile(path, doraise=True)
      print(f"  [PASS] {path}")
      passed += 1
    except py_compile.PyCompileError as e:
      print(f"  [FAIL] Syntax error in {path}: {e}")
      failed += 1

  # 2. Functional Self-Tests
  print("\n--- 2. Built-in Module Self-Tests ---")
  for label, cmd in SELF_TESTS:
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if res.returncode == 0 and res.stdout.strip():
      print(f"  [PASS] {label}")
      passed += 1
    else:
      print(f"  [FAIL] {label} (exit={res.returncode})")
      failed += 1

  # 3. JSON Artifacts Integrity (if present)
  print("\n--- 3. Report JSON Integrity ---")
  for jpath in OPTIONAL_JSON_FILES:
    if not os.path.exists(jpath):
      print(f"  [SKIP] {jpath} (not generated yet)")
      continue
    try:
      with open(jpath, "r", encoding="utf-8") as f:
        json.load(f)
      print(f"  [PASS] Valid JSON: {jpath}")
      passed += 1
    except Exception as e:
      print(f"  [FAIL] Invalid JSON in {jpath}: {e}")
      failed += 1

  print("\n" + "=" * 56)
  print(f"   SUMMARY: {passed} PASSED | {failed} FAILED")
  print("=" * 56)
  if failed > 0:
    sys.exit(1)


if __name__ == "__main__":
  main()