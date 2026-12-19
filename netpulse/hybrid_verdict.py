from collections import Counter
import json
import os
from sklearn.ensemble import IsolationForest

JSON_LOG_FILE = "netpulse/vajra_net.jsonl"
COMMON_PORTS = {80, 443, 53}
RISKY_KEYWORDS = ("\\temp\\", "\\appdata\\local\\temp\\", "\\downloads\\")

# Known tuned safe exceptions (false positives kam karne ke liye)
SAFE_EXCEPTIONS = [
    ("chrome.exe", "google\\chrome\\application\\chrome.exe", 5228),
]


def is_known_safe(event):
  proc = str(event.get("process", "")).lower()
  path = str(event.get("exe_path", "")).lower()
  port = event.get("remote_port")
  for safe_proc, safe_path, safe_port in SAFE_EXCEPTIONS:
    if proc == safe_proc and safe_path in path and port == safe_port:
      return True
  return False


def load_events(path):
  events = []
  with open(path, "r", encoding="utf-8") as f:
    for line in f:
      line = line.strip()
      if line:
        events.append(json.loads(line))
  return events


def extract_features(events):
  proc_counts = Counter(e.get("process", "Unknown") for e in events)
  features = []
  for e in events:
    port = int(e.get("remote_port", 0))
    ip = str(e.get("remote_ip", ""))
    path = str(e.get("exe_path", "")).lower()
    proc = e.get("process", "Unknown")
    features.append([
        port,
        1 if port in COMMON_PORTS else 0,
        1 if ":" in ip else 0,
        1 if any(k in path for k in RISKY_KEYWORDS) else 0,
        proc_counts[proc],
    ])
  return features


print("=== VAJRA AI: Hybrid Layer 1 + Layer 2 Verdict v0.01 ===\n")

if not os.path.exists(JSON_LOG_FILE):
  print(f"Error: '{JSON_LOG_FILE}' nahi mili. Pehle Option 1 (NetPulse) run karo!")
  raise SystemExit

events = load_events(JSON_LOG_FILE)
if len(events) < 5:
  print("Kam se kam 5 logged connections chahiye. Pehle Option 1 chalao.")
  raise SystemExit

X = extract_features(events)
model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
preds = model.fit_predict(X)
scores = model.decision_function(X)

counts = Counter()
highlights = []

for e, pred, score in zip(events, preds, scores):
  tag = e.get("tag", "[NORMAL]")
  tuned = is_known_safe(e)
  rule_flag = (tag != "[NORMAL]") and (not tuned)
  ml_flag = pred == -1

  if rule_flag and ml_flag:
    verdict = "[CONFIRMED-HIGH]"
    highlights.append((verdict, score, e))
  elif rule_flag:
    verdict = "[RULE-WATCH]"
    highlights.append((verdict, score, e))
  elif ml_flag and not tuned:
    verdict = "[ML-WATCH]"
    highlights.append((verdict, score, e))
  else:
    verdict = "[SAFE]"

  counts[verdict] += 1

print(f"Total Connections Analyzed : {len(events)}")
print(f"  [SAFE]           : {counts['[SAFE]']}")
print(f"  [ML-WATCH]       : {counts['[ML-WATCH]']}")
print(f"  [RULE-WATCH]     : {counts['[RULE-WATCH]']}")
print(f"  [CONFIRMED-HIGH] : {counts['[CONFIRMED-HIGH]']}\n")

if not highlights:
  print("[CLEAN] Koi high-confidence threat ya watch event nahi mila!")
else:
  priority = {"[CONFIRMED-HIGH]": 1, "[RULE-WATCH]": 2, "[ML-WATCH]": 3}
  highlights.sort(key=lambda x: (priority.get(x[0], 9), x[1]))
  print("--- Prioritized Hybrid Findings ---")
  for verdict, score, e in highlights:
    print(
        f"  {verdict:16s} (ML={score:.3f}) {e.get('process')} "
        f"--> {e.get('remote_ip')}:{e.get('remote_port')} | Tag: {e.get('tag')}"
    )