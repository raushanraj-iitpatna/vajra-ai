from datetime import datetime
import subprocess
import sys
import time

PIPELINE = [
    ("1/6 Unified Health Report", "health_report.py"),
    ("2/6 Hybrid Verdict (L1+L2)", "netpulse/hybrid_verdict.py"),
    ("3/6 Layer 3 Auto-Analyst", "netpulse/ai_analyst.py"),
    ("4/6 Benchmark Eval (40x)", "eval/benchmark.py"),
    ("5/6 Score History Tracker", "score_tracker.py"),
    ("6/6 Alert Notifier", "alert_notify.py"),
]

print("=" * 56)
print("   VAJRA AI v0.2.8 — ONE-CLICK FULL SCAN PIPELINE")
print(f"   Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 56)

start_total = time.time()
failed = []

for label, script in PIPELINE:
  print(f"\n>>> [{label}] Running {script}...\n")
  t0 = time.time()
  res = subprocess.run([sys.executable, script])
  elapsed = time.time() - t0
  if res.returncode == 0:
    print(f"\n[OK] {label} finished in {elapsed:.1f}s")
  else:
    print(f"\n[FAIL] {label} exited with code {res.returncode}")
    failed.append(script)

total_time = time.time() - start_total
print("\n" + "=" * 56)
print(f"   PIPELINE COMPLETE in {total_time:.1f}s")
if not failed:
  print("   Status: ALL 6 STAGES PASSED")
else:
  print(f"   Status: {len(failed)} stage(s) failed -> {', '.join(failed)}")
print(
    "   Reports updated: reports/health_report.txt, reports/layer3_verdict.txt,"
    " reports/score_history.json"
)
print("=" * 56)