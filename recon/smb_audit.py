import subprocess


def run_ps(command):
  try:
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        timeout=15,
    )
    return (result.stdout or result.stderr).strip()
  except Exception as e:
    return f"[ERROR] {e}"


print("=== VAJRA AI: Port 445 (SMB) Audit & Hardening Helper v0.1 ===\n")

# 1. Check Port 445 listening status
print("--- 1. Port 445 Listening Check ---")
net_out = run_ps("netstat -ano -p TCP | findstr ':445 '")
if net_out and "LISTENING" in net_out:
  print(net_out)
else:
  print("[CLEAN] Port 445 currently LISTENING state mein nahi hai.")

# 2. Check SMB Server Service (LanmanServer)
print("\n--- 2. LanmanServer (SMB Service) Status ---")
svc_out = run_ps(
    "Get-Service -Name LanmanServer -ErrorAction SilentlyContinue | "
    "Select-Object Name, Status, StartType | Format-List"
)
print(svc_out or "[INFO] LanmanServer service info nahi mili.")

# 3. Check SMBv1 Protocol (High-risk legacy protocol)
print("\n--- 3. SMBv1 Protocol Check ---")
smb1_out = run_ps(
    "(Get-SmbServerConfiguration -ErrorAction SilentlyContinue).EnableSMB1Protocol"
)
if smb1_out.lower() == "false":
  print("[OK] SMBv1 DISABLED (Safe)")
elif smb1_out.lower() == "true":
  print("[RISK] SMBv1 ENABLED — Isse disable karne ki salah hai!")
else:
  print(f"[INFO] SMBv1 status read nahi ho paya (Admin shell chahiye ho sakta hai): {smb1_out}")

# 4. Check Public Firewall Inbound Rule for SMB
print("\n--- 4. Windows Firewall SMB Inbound Rules ---")
fw_out = run_ps(
    "Get-NetFirewallRule -DisplayGroup 'File and Printer Sharing' "
    "-ErrorAction SilentlyContinue | "
    "Where-Object { $_.Enabled -eq 'True' -and $_.Direction -eq 'Inbound' } | "
    "Select-Object DisplayName, Profile, Action | Format-Table -AutoSize"
)
if fw_out:
  print(fw_out)
else:
  print("[OK] Koi active inbound File and Printer Sharing rule nahi mila.")

print("\n--- Safe Hardening Recommendations ---")
print("  * Agar tum LAN file sharing use nahi karte, toh 'File and Printer Sharing' inbound rules Public profile par OFF rakho.")
print("  * SMBv1 agar True ho, toh Administrator PowerShell mein disable karo:")
print("    Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force")
print("\n=== Audit Complete ===")