import json
import re
import subprocess
import sys

VERSION = "v0.1"

KNOWN_PUBLIC_DNS = {
    "1.1.1.1", "1.0.0.1",               # Cloudflare
    "8.8.8.8", "8.8.4.4",               # Google
    "9.9.9.9", "149.112.112.112",       # Quad9
    "208.67.222.222", "208.67.220.220", # OpenDNS
}

SUSPICIOUS_TLD_KEYWORDS = (".zip", ".mov", ".tk", ".ml", ".ga", ".cf", ".gq")


def is_private_ipv4(ip):
  return (
      ip.startswith("192.168.")
      or ip.startswith("10.")
      or bool(re.match(r"^172\.(1[6-9]|2\d|3[0-1])\.", ip))
      or ip.startswith("127.")
  )


def get_dns_servers():
  ps_cmd = (
      "Get-DnsClientServerAddress -AddressFamily IPv4 | "
      "Where-Object { $_.ServerAddresses.Count -gt 0 } | "
      "Select-Object InterfaceAlias, ServerAddresses | "
      "ConvertTo-Json -Compress"
  )
  try:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if res.returncode != 0 or not res.stdout.strip():
      return [], (res.stderr or "DNS servers read nahi ho paye.").strip()
    data = json.loads(res.stdout)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def classify_dns_server(ip):
  if ip in KNOWN_PUBLIC_DNS:
    return "TRUSTED_PUBLIC"
  if is_private_ipv4(ip):
    return "LOCAL_GATEWAY_OR_LAN"
  return "REVIEW_CUSTOM"


def get_dns_cache_records():
  try:
    res = subprocess.run(
        ["ipconfig", "/displaydns"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        timeout=15,
    )
    if res.returncode != 0:
      return []
    names = re.findall(r"Record Name\s*\.+\s*:\s*(\S+)", res.stdout)
    seen = set()
    unique = []
    for n in names:
      low = n.lower()
      if low not in seen:
        seen.add(low)
        unique.append(n)
    return unique
  except Exception:
    return []


def check_cache_suspicious(domains):
  flagged = []
  for d in domains:
    low = d.lower()
    if any(low.endswith(tld) for tld in SUSPICIOUS_TLD_KEYWORDS):
      flagged.append((d, "Uncommon/high-abuse TLD"))
  return flagged


def run_self_test():
  print(f"=== VAJRA RECON DNS AUDITOR {VERSION}: Self-Test ===\n")
  test_servers = ["1.1.1.1", "192.168.1.1", "198.51.100.55"]
  for ip in test_servers:
    print(f"  [SERVER] {ip} -> {classify_dns_server(ip)}")

  test_domains = ["github.com", "update-check.tk", "docs.python.org"]
  flagged = check_cache_suspicious(test_domains)
  for d, reason in flagged:
    print(f"  [FLAG] {d} -> {reason}")
  print(f"\nDetected {len(flagged)} / 1 simulated suspicious domain(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: DNS Configuration & Cache Auditor {VERSION} ===\n")

  print("--- 1. Active IPv4 DNS Servers ---")
  adapters, err = get_dns_servers()
  if err:
    print(f"  [ERROR] {err}")
  elif not adapters:
    print("  [INFO] Koi active IPv4 DNS server entry nahi mili.")
  else:
    for item in adapters:
      alias = item.get("InterfaceAlias", "Unknown")
      servers = item.get("ServerAddresses", [])
      if isinstance(servers, str):
        servers = [servers]
      print(f"  * Interface: {alias}")
      for ip in servers:
        status = classify_dns_server(ip)
        print(f"    - {ip} [{status}]")

  print("\n--- 2. Local DNS Cache Summary ---")
  domains = get_dns_cache_records()
  print(f"  Total unique cached domains: {len(domains)}")
  flagged = check_cache_suspicious(domains)
  if not flagged:
    print("  [CLEAN] Koi uncommon/high-abuse TLD domain cache mein nahi mila.")
  else:
    print(f"  [REVIEW] {len(flagged)} domain(s) flagged:")
    for d, reason in flagged:
      print(f"    * {d} ({reason})")

  print("\nNote: REVIEW_CUSTOM DNS ka matlab hamesha threat nahi hota (ISP DNS bhi ho sakta hai) —")
  print("      bas apne router/ISP settings se verify kar lo.")


if __name__ == "__main__":
  main()