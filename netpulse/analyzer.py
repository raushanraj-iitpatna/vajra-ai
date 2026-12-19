from collections import Counter
import json

JSON_LOG_FILE = "netpulse/vajra_net.jsonl"

# Har alert tag ka Risk Score (Vajra ke prioritization ke liye)
RISK_POINTS = {
    "[NORMAL]": 0,
    "[CHECK-PORT]": 3,
    "[RISKY-PATH]": 7,
    "[SPOOF-CHECK]": 10,
}

total_events = 0
tag_counts = Counter()
process_counts = Counter()
suspicious_events = []

print("=== VAJRA AI: NetPulse Log Analyzer v0.1 ===\n")

try:
  with open(JSON_LOG_FILE, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if not line:
        continue

      # JSON text line ko Python dictionary mein badlo
      event = json.loads(line)
      total_events += 1

      tag = event.get("tag", "[NORMAL]")
      proc = event.get("process", "Unknown")

      tag_counts[tag] += 1
      process_counts[proc] += 1

      # Jo NORMAL nahi hain unhe alag list mein rakho
      if tag != "[NORMAL]":
        score = RISK_POINTS.get(tag, 1)
        suspicious_events.append((score, event))

except FileNotFoundError:
  print(f"Error: '{JSON_LOG_FILE}' nahi mili. Pehle netpulse.py run karo!")
  raise SystemExit

# Overall report print karo
print(f"Total Logged Connections Analyzed: {total_events}\n")

print("--- Tag Breakdown ---")
for tag, count in tag_counts.most_common():
  print(f"  {tag:14s}: {count}")

print("\n--- Top 5 Active Processes ---")
for proc, count in process_counts.most_common(5):
  print(f"  {proc:28s}: {count} connections")

print("\n--- Flagged Events (Highest Risk First) ---")
if not suspicious_events:
  print("  Great! Koi suspicious ya non-standard event nahi mila.")
else:
  # Score ke hisaab se sabse bade khatre ko upar rakho
  suspicious_events.sort(key=lambda item: item[0], reverse=True)
  for score, ev in suspicious_events:
    print(
        f"  [Risk {score}/10] {ev['tag']} {ev['process']} "
        f"--> {ev['remote_ip']}:{ev['remote_port']} "
        f"| Path: {ev['exe_path']}"
    )  