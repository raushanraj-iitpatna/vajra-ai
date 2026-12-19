import subprocess


def run_ps(command):
  result = subprocess.run(
      ["powershell", "-NoProfile", "-Command", command],
      capture_output=True,
      text=True,
  )
  return (result.stdout or result.stderr).strip()


print("=== VAJRA AI: Kavach Defender & UAC Audit v0.1 ===\n")

# 1. Microsoft Defender Status
print("--- Microsoft Defender Status ---")
defender_cmd = (
    "Get-MpComputerStatus | "
    "Select-Object AntivirusEnabled, RealTimeProtectionEnabled, "
    "BehaviorMonitorEnabled, AntivirusSignatureAge | "
    "Format-List"
)
defender_out = run_ps(defender_cmd)
if defender_out:
  print(defender_out)
else:
  print("[INFO] Defender status read nahi ho paya (third-party AV ya permission issue).")

# 2. UAC (User Account Control) Status
print("\n--- User Account Control (UAC) ---")
uac_cmd = (
    "(Get-ItemProperty "
    "'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System'"
    ").EnableLUA"
)
uac_val = run_ps(uac_cmd)
if uac_val == "1":
  print("[OK] UAC ENABLED (EnableLUA = 1)")
elif uac_val == "0":
  print("[RISK] UAC DISABLED (EnableLUA = 0) — Enable karne ki salah hai!")
else:
  print(f"[INFO] UAC status check output: {uac_val}")

print("\n=== Audit Complete ===")