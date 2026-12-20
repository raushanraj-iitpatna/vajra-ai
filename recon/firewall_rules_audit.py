import json
import subprocess
import sys

VERSION = "v0.2"

HIGH_RISK_PORTS = {
    "21": "FTP",
    "22": "SSH",
    "23": "Telnet",
    "135": "RPC",
    "139": "NetBIOS",
    "445": "SMB",
    "3389": "RDP",
    "4444": "Common Backdoor/Metasploit",
    "5900": "VNC",
}


def get_inbound_allow_rules():
  ps_cmd = (
      "$rules = Get-NetFirewallRule -Direction Inbound -Action Allow -Enabled True; "
      "$ports = @{}; "
      "Get-NetFirewallPortFilter | ForEach-Object { $ports[$_.InstanceID] = $_ }; "
      "$rules | ForEach-Object { "
      "  $pf = $ports[$_.Name]; "
      "  if (-not $pf) { $pf = $ports[$_.InstanceID] }; "
      "  [PSCustomObject]@{ "
      "    DisplayName = $_.DisplayName; "
      "    Profile = \"$($_.Profile)\"; "
      "    Protocol = if ($pf) { \"$($pf.Protocol)\" } else { \"Unknown\" }; "
      "    LocalPort = if ($pf) { \"$($pf.LocalPort)\" } else { \"Any\" } "
      "  } "
      "} | ConvertTo-Json -Compress"
  )
  try:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if res.returncode != 0:
      return [], (res.stderr or "Firewall rules read nahi ho paye.").strip()
    out = res.stdout.strip()
    if not out:
      return [], None
    data = json.loads(out)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def audit_rules(rules):
  flagged = []
  for r in rules:
    name = str(r.get("DisplayName", "Unknown"))
    profile = str(r.get("Profile", ""))
    proto = str(r.get("Protocol", ""))
    port = str(r.get("LocalPort", ""))

    reasons = []
    port_tokens = [p.strip() for p in port.split(",") if p.strip()]
    for p in port_tokens:
      if p in HIGH_RISK_PORTS:
        reasons.append(f"High-risk port {p} ({HIGH_RISK_PORTS[p]})")
        break

    prof_low = profile.lower()
    if ("any" in prof_low or "public" in prof_low) and port_tokens and ("Any" in port_tokens):
      reasons.append(f"Allows ANY port on {profile} profile")

    if reasons:
      flagged.append({
          "name": name,
          "profile": profile,
          "protocol": proto,
          "port": port,
          "reasons": reasons,
      })
  return flagged


def run_self_test():
  print(f"=== VAJRA RECON FIREWALL RULES AUDITOR {VERSION}: Self-Test ===\n")
  fake_rules = [
      {
          "DisplayName": "Private Dev Server",
          "Profile": "Private",
          "Protocol": "TCP",
          "LocalPort": "8000",
      },
      {
          "DisplayName": "Remote Desktop (TCP-In)",
          "Profile": "Public",
          "Protocol": "TCP",
          "LocalPort": "3389",
      },
      {
          "DisplayName": "Open All Rule",
          "Profile": "Any",
          "Protocol": "TCP",
          "LocalPort": "Any",
      },
  ]
  flagged = audit_rules(fake_rules)
  for item in flagged:
    print(f"  [FLAG] {item['name']} ({item['profile']}, port={item['port']}) -> {', '.join(item['reasons'])}")
  print(f"\nDetected {len(flagged)} / 2 simulated risky rule(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Firewall Inbound Allow Auditor {VERSION} ===\n")
  rules, err = get_inbound_allow_rules()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  print(f"Enabled Inbound Allow rules scanned: {len(rules)}\n")
  flagged = audit_rules(rules)

  if not flagged:
    print("[CLEAN] Koi overly permissive ya high-risk inbound allow rule nahi mili.")
    return

  print(f"[REVIEW] {len(flagged)} rule(s) flagged for manual check:\n")
  for item in flagged[:25]:
    print(f"  * {item['name']}")
    print(f"    Profile : {item['profile']} | Proto: {item['protocol']} | Port: {item['port']}")
    print(f"    Reasons : {', '.join(item['reasons'])}\n")

  if len(flagged) > 25:
    print(f"  ... and {len(flagged) - 25} more rule(s).")

  print("Note: Kuch Windows built-in rules (e.g. mDNS/Discovery) 'Any' port use karti hain —")
  print("      sirf unknown third-party ya Public profile high-risk port rules ko verify karo.")


if __name__ == "__main__":
  main()