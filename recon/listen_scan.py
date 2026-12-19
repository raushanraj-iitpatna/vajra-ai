import psutil

print("=== VAJRA AI: Recon-CLI v0.01 (Open LISTENING Ports) ===\n")

connections = psutil.net_connections(kind="inet")

local_only = 0
exposed = 0

for conn in connections:
  # Sirf wahi ports dekho jo LISTEN state mein hain
  if conn.status == "LISTEN":
    local_ip = conn.laddr.ip
    local_port = conn.laddr.port
    pid = conn.pid

    # PID se program ka naam nikalo
    try:
      proc_name = psutil.Process(pid).name() if pid else "System/Unknown"
    except (psutil.NoSuchProcess, psutil.AccessDenied):
      proc_name = "Protected/System"

    # Check karo: Sirf apne laptop ke liye khula hai ya poore network ke liye?
    if local_ip in ("127.0.0.1", "::1"):
      exposure = "[LOCAL-ONLY]"
      local_only += 1
    elif local_ip in ("0.0.0.0", "::"):
      exposure = "[EXPOSED-ALL]"
      exposed += 1
    else:
      exposure = "[NETWORK-IP]"
      exposed += 1

    print(
        f"{exposure:14s} Port: {local_port:<6} | PID: {str(pid):<6} |"
        f" {proc_name} ({local_ip})"
    )

print("\n--- SUMMARY ---")
print(f"Local-Only Ports (Safe)        : {local_only}")
print(f"Exposed/Network Ports (Check!) : {exposed}")