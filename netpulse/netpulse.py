from datetime import datetime
import json
import time
import psutil

COMMON_PORTS = {80, 443, 53}
TEXT_LOG_FILE = "netpulse/vajra_net.log"
JSON_LOG_FILE = "netpulse/vajra_net.jsonl"
CHECK_INTERVAL = 5

RISKY_PATH_KEYWORDS = ["\\temp\\", "\\appdata\\local\\temp\\", "\\downloads\\"]

CRITICAL_NAMES = {
    "svchost.exe": "c:\\windows\\system32\\svchost.exe",
    "chrome.exe": "google\\chrome\\application\\chrome.exe",
}

seen_connections = set()
stats = {
    "[NORMAL]": 0,
    "[CHECK-PORT]": 0,
    "[RISKY-PATH]": 0,
    "[SPOOF-CHECK]": 0,
}


def get_process_info(pid):
  if not pid:
    return "Unknown", "Unknown"
  try:
    proc = psutil.Process(pid)
    name = proc.name()
    try:
      exe_path = proc.exe()
    except (psutil.AccessDenied, psutil.NoSuchProcess):
      exe_path = "ProtectedPath"
    return name, exe_path
  except (psutil.NoSuchProcess, psutil.AccessDenied):
    return "Protected/Closed", "ProtectedPath"


def evaluate_risk(name, exe_path, remote_port):
  name_lower = name.lower()
  path_lower = exe_path.lower()

  if name_lower in CRITICAL_NAMES and path_lower != "protectedpath":
    if CRITICAL_NAMES[name_lower] not in path_lower:
      return "[SPOOF-CHECK]"

  if any(keyword in path_lower for keyword in RISKY_PATH_KEYWORDS):
    return "[RISKY-PATH]"

  if remote_port not in COMMON_PORTS:
    return "[CHECK-PORT]"

  return "[NORMAL]"


print("=== VAJRA AI: NetPulse v0.05 (AI-Ready JSON Logger) ===")
print("Monitoring shuru... (Band karne aur Summary dekhne ke liye Ctrl + C dabayein)\n")

try:
  while True:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    connections = psutil.net_connections(kind="inet")

    for conn in connections:
      if conn.status == "ESTABLISHED" and conn.raddr:
        pid = conn.pid
        remote_ip = conn.raddr.ip
        remote_port = conn.raddr.port
        conn_id = (pid, remote_ip, remote_port)

        if conn_id not in seen_connections:
          seen_connections.add(conn_id)
          name, exe_path = get_process_info(pid)
          tag = evaluate_risk(name, exe_path, remote_port)
          stats[tag] += 1

          # 1. Human-readable log line
          text_line = (
              f"[{now}] {tag} [PID: {pid}] {name} -->"
              f" {remote_ip}:{remote_port} | Path: {exe_path}"
          )
          print(text_line)

          with open(TEXT_LOG_FILE, "a", encoding="utf-8") as tlog:
            tlog.write(text_line + "\n")

          # 2. Machine/AI-readable JSON record
          event = {
              "timestamp": now,
              "tag": tag,
              "pid": pid,
              "process": name,
              "remote_ip": remote_ip,
              "remote_port": remote_port,
              "exe_path": exe_path,
          }
          with open(JSON_LOG_FILE, "a", encoding="utf-8") as jlog:
            jlog.write(json.dumps(event) + "\n")

    time.sleep(CHECK_INTERVAL)

except KeyboardInterrupt:
  print("\n\n=== NetPulse safely stopped by user. ===")

finally:
  total = sum(stats.values())
  print("\n--- VAJRA AI SESSION SUMMARY ---")
  print(f"Total Unique Connections: {total}")
  for tag, count in stats.items():
    print(f"  {tag:14s}: {count}")
  print(f"Text Log : {TEXT_LOG_FILE}")
  print(f"JSON Log : {JSON_LOG_FILE}")