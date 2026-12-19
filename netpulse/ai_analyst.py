from collections import Counter
from datetime import datetime
import json
import os
import urllib.error
import urllib.request

JSON_LOG_FILE = "netpulse/vajra_net.jsonl"
HEALTH_REPORT_FILE = "reports/health_report.txt"
VERDICT_FILE = "reports/layer3_verdict.txt"
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3.2"  # Agar koi aur local model ho toh yahan naam badal sakte ho


def load_netpulse_summary():
  if not os.path.exists(JSON_LOG_FILE):
    return None
  events = []
  with open(JSON_LOG_FILE, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if line:
        events.append(json.loads(line))
  proc_counts = Counter(e.get("process", "Unknown") for e in events)
  flagged = [e for e in events if e.get("tag") != "[NORMAL]"]
  return {
      "total": len(events),
      "flagged_count": len(flagged),
      "top_processes": proc_counts.most_common(5),
      "flagged_samples": flagged[:5],
  }


def load_health_report():
  if not os.path.exists(HEALTH_REPORT_FILE):
    return "Health report not found. Run Option 10 first."
  with open(HEALTH_REPORT_FILE, "r", encoding="utf-8") as f:
    return f.read().strip()


def try_ollama(prompt):
  payload = json.dumps({
      "model": OLLAMA_MODEL,
      "prompt": prompt,
      "stream": False,
  }).encode("utf-8")
  req = urllib.request.Request(
      OLLAMA_URL,
      data=payload,
      headers={"Content-Type": "application/json"},
      method="POST",
  )
  try:
    with urllib.request.urlopen(req, timeout=15) as resp:
      data = json.loads(resp.read().decode("utf-8"))
      return data.get("response", "").strip()
  except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
    return None


def offline_verdict(net_summary, health_text):
  lines = ["[MODE: Offline Deterministic Analyst — Ollama not active]"]
  if "CRITICAL" in health_text:
    risk = "HIGH / CRITICAL"
    action = "Turant reports/health_report.txt khol kar canary/FIM/firewall deductions fix karo."
  elif "MODERATE" in health_text:
    risk = "MODERATE"
    action = "Exposed high-risk ports (22/445) review karo; zaroorat na ho toh OpenSSH band karo."
  else:
    risk = "LOW (Healthy Baseline)"
    action = "Regular monitoring aur weekly re-scan jaari rakho."

  lines.append(f"  1. Overall Risk Posture : {risk}")
  if net_summary:
    top_str = ", ".join(f"{p} ({c})" for p, c in net_summary["top_processes"])
    lines.append(
        f"  2. Network Activity     : {net_summary['total']} logged events | "
        f"{net_summary['flagged_count']} rule-flagged | Top: {top_str}"
    )
  else:
    lines.append("  2. Network Activity     : No NetPulse JSONL logs yet.")
  lines.append(f"  3. Recommended Action   : {action}")
  return "\n".join(lines)


print("=== VAJRA AI: Layer 3 Auto-Analyst v0.01 ===\n")

net_summary = load_netpulse_summary()
health_text = load_health_report()

prompt = (
    "Tum Vajra AI ke Layer 3 Cybersecurity Analyst ho. "
    "Neeche diye gaye summary ka short Hinglish verdict do: "
    "(1) Overall Risk, (2) Key Findings, (3) Next Action.\n\n"
    f"NetPulse Summary: {json.dumps(net_summary)}\n\n"
    f"Health Report:\n{health_text}"
)

print("Checking local LLM (Ollama) at 127.0.0.1:11434...")
llm_response = try_ollama(prompt)

now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
if llm_response:
  final_verdict = f"[MODE: Local LLM ({OLLAMA_MODEL})]\n{llm_response}"
else:
  final_verdict = offline_verdict(net_summary, health_text)

output_block = (
    "=" * 52 + "\n"
    f"  VAJRA AI — LAYER 3 VERDICT ({now})\n"
    + "=" * 52 + "\n"
    f"{final_verdict}\n"
    + "=" * 52
)

print("\n" + output_block)

os.makedirs("reports", exist_ok=True)
with open(VERDICT_FILE, "w", encoding="utf-8") as f:
  f.write(output_block + "\n")
print(f"\nSaved to: {VERDICT_FILE}")