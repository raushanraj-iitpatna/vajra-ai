import os
import sys

VERSION = "v0.1"
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"

HIGH_VALUE_DOMAINS = [
    "google.com",
    "github.com",
    "microsoft.com",
    "windowsupdate.com",
    "defender",
    "virustotal.com",
    "bank",
]


def parse_hosts_lines(lines):
  entries = []
  for idx, raw in enumerate(lines, start=1):
    line = raw.strip()
    if not line or line.startswith("#"):
      continue
    # Inline comment hatao
    code_part = line.split("#", 1)[0].strip()
    parts = code_part.split()
    if len(parts) < 2:
      continue
    ip = parts[0]
    for domain in parts[1:]:
      entries.append((idx, ip, domain))
  return entries


def analyze_entries(entries):
  flagged = []
  for line_no, ip, domain in entries:
    d_low = domain.lower()
    is_local_name = d_low in ("localhost", "localhost.localdomain", "broadcasthost")
    if is_local_name and ip in ("127.0.0.1", "::1"):
      continue

    if any(hv in d_low for hv in HIGH_VALUE_DOMAINS):
      reason = f"High-value/security domain redirected to {ip}"
      flagged.append((line_no, ip, domain, reason))
    elif ip in ("0.0.0.0", "127.0.0.1", "::1"):
      reason = f"Domain sinkholed/blocked locally ({ip})"
      flagged.append((line_no, ip, domain, reason))
    else:
      reason = f"Custom external IP mapping ({ip})"
      flagged.append((line_no, ip, domain, reason))
  return flagged


def run_self_test():
  print(f"=== VAJRA KAVACH HOSTS AUDITOR {VERSION}: Self-Test ===\n")
  sample_lines = [
      "# Default comment line",
      "127.0.0.1 localhost",
      "::1 localhost",
      "198.51.100.10 login.microsoft.com",
      "0.0.0.0 telemetry.example.local",
  ]
  entries = parse_hosts_lines(sample_lines)
  flagged = analyze_entries(entries)
  for line_no, ip, domain, reason in flagged:
    print(f"  [FLAG] Line {line_no}: {ip} -> {domain} | {reason}")
  print(f"\nDetected {len(flagged)} / 2 simulated custom/suspicious mapping(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Windows Hosts File Auditor {VERSION} ===\n")
  if not os.path.exists(HOSTS_PATH):
    print(f"[ERROR] Hosts file nahi mili: {HOSTS_PATH}")
    sys.exit(1)

  try:
    with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
      lines = f.readlines()
  except Exception as e:
    print(f"[ERROR] Hosts file read nahi ho payi: {e}")
    sys.exit(1)

  entries = parse_hosts_lines(lines)
  print(f"File           : {HOSTS_PATH}")
  print(f"Active entries : {len(entries)}\n")

  flagged = analyze_entries(entries)
  if not flagged:
    print("[CLEAN] Koi custom redirect ya suspicious hosts mapping nahi mili.")
    return

  print(f"[REVIEW] {len(flagged)} custom hosts mapping(s) found:\n")
  for line_no, ip, domain, reason in flagged:
    print(f"  * Line {line_no}: {ip} -> {domain}")
    print(f"    Reason : {reason}\n")

  print("Note: Local dev projects (e.g. Docker/Laragon) bhi entries add karte hain —")
  print("      unknown domains ko manually verify karo.")


if __name__ == "__main__":
  main()