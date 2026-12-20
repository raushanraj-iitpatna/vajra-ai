import subprocess
import sys


def run_script(script_path):
  print(f"\n>>> Running: {script_path}\n")
  subprocess.run([sys.executable, script_path])


def check_firewall():
  print("\n>>> Checking Windows Firewall Status...\n")
  result = subprocess.run(
      ["netsh", "advfirewall", "show", "allprofiles", "state"],
      capture_output=True,
      text=True,
  )
  print(result.stdout or result.stderr)


def show_menu():
  print("\n" + "=" * 50)
  print("        VAJRA AI v0.4.0 — UNIFIED CONSOLE")
  print("=" * 50)
  print("  1.  Live Network Monitor   (NetPulse v0.05)")
  print("  2.  Log Risk Analyzer      (analyzer.py)")
  print("  3.  Layer 3 AI Brief       (ai_brief.py)")
  print("  4.  Open Listening Ports   (listen_scan.py)")
  print("  5.  Port Risk Auditor      (port_audit.py)")
  print("  6.  Windows Firewall Check (netsh status)")
  print("  7.  Startup & Persistence  (kavach/startup_watch.py)")
  print("  8.  File Integrity Monitor (kavach/fim.py)")
  print("  9.  Chakravyuh Canary Trap (chakravyuh/canary_trap.py)")
  print("  10. Unified Health Report  (health_report.py)")
  print("  11. Vajra Guard (AI/DLP)   (guard/prompt_shield.py)")
  print("  12. Code & Secret Scanner  (astra/code_scan.py)")
  print("  13. Sanjeevani Patch Guide (sanjeevani/patch_suggest.py)")
  print("  14. Benchmark Eval (40x)   (eval/benchmark.py)")
  print("  15. Identity Password Audit(identity/password_audit.py)")
  print("  16. Cloud & Config Audit   (cloud/env_audit.py)")
  print("  17. ML Anomaly Detector    (netpulse/ml_anomaly.py)")
  print("  18. Hybrid Verdict (L1+L2) (netpulse/hybrid_verdict.py)")
  print("  19. Layer 3 Auto-Analyst   (netpulse/ai_analyst.py)")
  print("  20. Web Header Audit       (astra/web_audit.py)")
  print("  21. One-Click Full Scan    (run_all.py)")
  print("  22. HTML Security Dashboard(dashboard_gen.py)")
  print("  23. Safe Auto-Patcher      (sanjeevani/auto_remediate.py)")
  print("  24. Defender & UAC Audit   (kavach/defender_check.py)")
  print("  25. Port 445 (SMB) Audit   (recon/smb_audit.py)")
  print("  26. Export JSON/CSV Report (export_report.py)")
  print("  27. Data Redactor / Masker (guard/redact.py)")
  print("  28. Process & Path Audit   (recon/process_audit.py)")
  print("  29. Hosts File Audit       (kavach/hosts_audit.py)")
  print("  30. DNS & Cache Audit      (recon/dns_audit.py)")
  print("  31. Scheduled Task Audit   (kavach/sched_audit.py)")
  print("  32. Local Admins Audit     (identity/admin_audit.py)")
  print("  33. Firewall Rules Audit   (recon/firewall_rules_audit.py)")
  print("  34. Windows Services Audit (kavach/services_audit.py)")
  print("  0.  Exit")
  print("=" * 50)


while True:
  show_menu()
  choice = input("Select option (0-34): ").strip()

  if choice == "1":
    run_script("netpulse/netpulse.py")
  elif choice == "2":
    run_script("netpulse/analyzer.py")
  elif choice == "3":
    run_script("netpulse/ai_brief.py")
  elif choice == "4":
    run_script("recon/listen_scan.py")
  elif choice == "5":
    run_script("recon/port_audit.py")
  elif choice == "6":
    check_firewall()
  elif choice == "7":
    run_script("kavach/startup_watch.py")
  elif choice == "8":
    run_script("kavach/fim.py")
  elif choice == "9":
    run_script("chakravyuh/canary_trap.py")
  elif choice == "10":
    run_script("health_report.py")
  elif choice == "11":
    run_script("guard/prompt_shield.py")
  elif choice == "12":
    run_script("astra/code_scan.py")
  elif choice == "13":
    run_script("sanjeevani/patch_suggest.py")
  elif choice == "14":
    run_script("eval/benchmark.py")
  elif choice == "15":
    run_script("identity/password_audit.py")
  elif choice == "16":
    run_script("cloud/env_audit.py")
  elif choice == "17":
    run_script("netpulse/ml_anomaly.py")
  elif choice == "18":
    run_script("netpulse/hybrid_verdict.py")
  elif choice == "19":
    run_script("netpulse/ai_analyst.py")
  elif choice == "20":
    run_script("astra/web_audit.py")
  elif choice == "21":
    run_script("run_all.py")
  elif choice == "22":
    run_script("dashboard_gen.py")
  elif choice == "23":
    run_script("sanjeevani/auto_remediate.py")
  elif choice == "24":
    run_script("kavach/defender_check.py")
  elif choice == "25":
    run_script("recon/smb_audit.py")
  elif choice == "26":
    run_script("export_report.py")
  elif choice == "27":
    run_script("guard/redact.py")
  elif choice == "28":
    run_script("recon/process_audit.py")
  elif choice == "29":
    run_script("kavach/hosts_audit.py")
  elif choice == "30":
    run_script("recon/dns_audit.py")
  elif choice == "31":
    run_script("kavach/sched_audit.py")
  elif choice == "32":
    run_script("identity/admin_audit.py")
  elif choice == "33":
    run_script("recon/firewall_rules_audit.py")
  elif choice == "34":
    run_script("kavach/services_audit.py")
  elif choice == "0":
    print("\nVajra AI closed. Stay sharp!")
    break
  else:
    print("\nInvalid option! Please enter a number from 0 to 34.")