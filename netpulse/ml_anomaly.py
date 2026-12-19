from collections import Counter
import json
import os
from sklearn.ensemble import IsolationForest

JSON_LOG_FILE = "netpulse/vajra_net.jsonl"
COMMON_PORTS = {80, 443, 53}
RISKY_KEYWORDS = ("\\temp\\", "\\appdata\\local\\temp\\", "\\downloads\\")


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

    is_common = 1 if port in COMMON_PORTS else 0
    is_ipv6 = 1 if ":" in ip else 0
    is_risky_path = 1 if any(k in path for k in RISKY_KEYWORDS) else 0
    freq = proc_counts[proc]

    features.append([port, is_common, is_ipv6, is_risky_path, freq])

  return features


print("=== VAJRA AI: NetPulse ML Anomaly Detector v0.01 (Isolation Forest) ===\n")

if not os.path.exists(JSON_LOG_FILE):
  print(f"Error: '{JSON_LOG_FILE}' nahi mili. Pehle Option 1 (NetPulse) run karo!")
  raise SystemExit

events = load_events(JSON_LOG_FILE)
print(f"Loaded Logged Connections: {len(events)}")

if len(events) < 5:
  print("ML training ke liye kam se kam 5 logged connections chahiye.")
  print("Pehle Option 1 (NetPulse) ko 20-30 second chalao aur phir retry karo.")
  raise SystemExit

X = extract_features(events)

# Lightweight Isolation Forest model (offline CPU par fast chalta hai)
model = IsolationForest(
    n_estimators=100,
    contamination=0.1,
    random_state=42,
)
predictions = model.fit_predict(X)
scores = model.decision_function(X)  # Jitna kam (negative) score, utna zyada unusual

anomalies = []
for event, pred, score in zip(events, predictions, scores):
  if pred == -1:
    anomalies.append((score, event))

# Sabse unusual event ko upar rakho
anomalies.sort(key=lambda item: item[0])

print(f"Normal Events  : {len(events) - len(anomalies)}")
print(f"ML Outliers    : {len(anomalies)}\n")

if not anomalies:
  print("[CLEAN] ML model ko koi ajeeb outlier nahi mila.")
else:
  print("--- Top ML-Flagged Outliers (Most Unusual First) ---")
  for score, e in anomalies:
    print(
        f"  [ML-OUTLIER score={score:.3f}] {e.get('process')} "
        f"--> {e.get('remote_ip')}:{e.get('remote_port')} "
        f"| Tag: {e.get('tag')} | Path: {e.get('exe_path')}"
    )