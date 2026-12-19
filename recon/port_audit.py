import psutil

# Mini Vulnerability / Risk Knowledge Base (Vajra Astra v0.01)
PORT_RISK_DB = {
    22: {
        "level": "HIGH",
        "service": "SSH (Remote Shell)",
        "advice": (
            "Agar remote login ki zaroorat nahi hai toh OpenSSH Server band"
            " karo, ya firewall se restrict karo."
        ),
    },
    445: {
        "level": "HIGH",
        "service": "SMB (File Sharing)",
        "advice": (
            "Ransomware/lateral movement ke liye common target. Public Wi-Fi"
            " par hamesha blocked rehna chahiye."
        ),
    },
    3389: {
        "level": "HIGH",
        "service": "RDP (Remote Desktop)",
        "advice": (
            "Zaroorat na ho toh disable karo; warna strong password + VPN/NLA"
            " use karo."
        ),
    },
    139: {
        "level": "MEDIUM",
        "service": "NetBIOS Session",
        "advice": (
            "Purana Windows sharing protocol; trusted home/VM network ke bahar"
            " expose nahi hona chahiye."
        ),
    },
    135: {
        "level": "MEDIUM",
        "service": "Windows RPC",
        "advice": (
            "Normal Windows service hai, par untrusted network par firewall se"
            " protected rehni chahiye."
        ),
    },
}

print("=== VAJRA AI: Recon-CLI Port Risk Auditor v0.01 ===\n")

connections = psutil.net_connections(kind="inet")
findings = []
seen = set()

for conn in connections:
  if conn.status == "LISTEN":
    local_ip = conn.laddr.ip
    port = conn.laddr.port
    pid = conn.pid

    # Sirf exposed/network ports audit karo (127.0.0.1 / ::1 already local-only hain)
    if local_ip in ("127.0.0.1", "::1"):
      continue

    # Duplicate IPv4/IPv6 entries ko combine karke clean dikhao
    key = (port, pid)
    if key in seen:
      continue
    seen.add(key)

    try:
      proc_name = psutil.Process(pid).name() if pid else "System/Unknown"
    except (psutil.NoSuchProcess, psutil.AccessDenied):
      proc_name = "Protected/System"

    if port in PORT_RISK_DB:
      info = PORT_RISK_DB[port]
      findings.append((
          info["level"],
          port,
          proc_name,
          info["service"],
          info["advice"],
      ))

# High risk ko sabse upar sort karo
priority = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
findings.sort(key=lambda x: (priority.get(x[0], 9), x[1]))

if not findings:
  print("Koi known high/medium risk exposed port nahi mila!")
else:
  for level, port, proc, service, advice in findings:
    print(f"[{level}] Port {port} | {proc} ({service})")
    print(f"    -> Advice: {advice}\n")

print(f"Total Risky Exposed Ports Found: {len(findings)}")