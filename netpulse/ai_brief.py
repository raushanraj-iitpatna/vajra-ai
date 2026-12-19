from collections import Counter
import json

JSON_LOG_FILE = "netpulse/vajra_net.jsonl"
PROMPT_FILE = "netpulse/vajra_ai_prompt.txt"

# Day 9 Tuning: Known safe exceptions (False Positives kam karne ke liye)
SAFE_EXCEPTIONS = [
    ("chrome.exe", "google\\chrome\\application\\chrome.exe", 5228),
]


def is_known_safe(event):
  proc = event.get("process", "").lower()
  path = event.get("exe_path", "").lower()
  port = event.get("remote_port")

  for safe_proc, safe_path, safe_port in SAFE_EXCEPTIONS:
    if proc == safe_proc and safe_path in path and port == safe_port:
      return True
  return False


total = 0
tuned_safe = 0
process_counts = Counter()
flagged = []

try:
  with open(JSON_LOG_FILE, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line:
        continue
      ev = json.loads(line)
      total += 1
      process_counts[ev.get("process", "Unknown")] += 1

      if ev.get("tag") != "[NORMAL]":
        if is_known_safe(ev):
          tuned_safe += 1
        else:
          flagged.append(ev)
except FileNotFoundError:
  print(f"Error: '{JSON_LOG_FILE}' nahi mili.")
  raise SystemExit

# Clean Layer 3 AI Prompt banana
prompt_lines = [
    "Tum ek cybersecurity analyst ho (Vajra AI Layer 3).",
    (
        "Neeche mere Windows laptop ke NetPulse scan ka summary hai. Ise simple"
        " Hindi/English mein analyze karke verdict do:"
    ),
    "",
    f"- Total Logged Connections: {total}",
    f"- Known Safe Exceptions Filtered (Tuned): {tuned_safe}",
    f"- Unresolved Flagged Events: {len(flagged)}",
    "- Top Processes: " + ", ".join(
        f"{p} ({c})" for p, c in process_counts.most_common(5)
    ),
    "",
    "Flagged Events:",
]

if not flagged:
  prompt_lines.append("  None (sabhi connections normal ya tuned safe hain).")
else:
  for ev in flagged:
    prompt_lines.append(
        f"  - {ev['tag']} {ev['process']} ->"
        f" {ev['remote_ip']}:{ev['remote_port']} | Path: {ev['exe_path']}"
    )

prompt_lines.append("")
prompt_lines.append(
    "Batao: (1) Overall risk level, (2) Kya koi action lena chahiye? (3) Agla"
    " security check kya hona chahiye?"
)

prompt_text = "\n".join(prompt_lines)

with open(PROMPT_FILE, "w", encoding="utf-8") as out:
  out.write(prompt_text)

print("=== VAJRA AI: Layer 3 Brief Ready ===")
print(prompt_text)
print(f"\nSaved to: {PROMPT_FILE}")