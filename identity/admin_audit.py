import json
import subprocess
import sys

VERSION = "v0.1"


def get_local_admins():
  ps_cmd = (
      "Get-LocalGroupMember -Group 'Administrators' | "
      "Select-Object Name, ObjectClass, PrincipalSource | "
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
      return [], (res.stderr or "Local Administrators group read nahi ho paya.").strip()
    data = json.loads(res.stdout)
    if isinstance(data, dict):
      data = [data]
    return data, None
  except Exception as e:
    return [], str(e)


def get_current_user():
  res = subprocess.run(["whoami"], capture_output=True, text=True, timeout=10)
  return res.stdout.strip() if res.returncode == 0 else ""


def audit_admins(members, current_user=""):
  flagged = []
  cur_low = current_user.lower()
  cur_short = cur_low.split("\\")[-1] if "\\" in cur_low else cur_low

  for m in members:
    name = str(m.get("Name", "Unknown"))
    obj_class = str(m.get("ObjectClass", "Unknown"))
    source = str(m.get("PrincipalSource", "Unknown"))
    name_low = name.lower()
    short_name = name_low.split("\\")[-1] if "\\" in name_low else name_low

    if short_name == "administrator":
      status = "DEFAULT_BUILTIN"
    elif cur_short and short_name == cur_short:
      status = "CURRENT_USER"
    else:
      status = "REVIEW_EXTRA_ADMIN"
      flagged.append((name, obj_class, source))

    m["status"] = status
  return flagged


def run_self_test():
  print(f"=== VAJRA IDENTITY ADMIN AUDITOR {VERSION}: Self-Test ===\n")
  fake_members = [
      {"Name": r"PC\Administrator", "ObjectClass": "User", "PrincipalSource": "Local"},
      {"Name": r"PC\Raushan", "ObjectClass": "User", "PrincipalSource": "Local"},
      {"Name": r"PC\support_temp", "ObjectClass": "User", "PrincipalSource": "Local"},
  ]
  flagged = audit_admins(fake_members, r"PC\Raushan")
  for m in fake_members:
    print(f"  [{m['status']}] {m['Name']} ({m['ObjectClass']})")
  print(f"\nDetected {len(flagged)} / 1 simulated extra admin account(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA AI: Local Administrators Group Auditor {VERSION} ===\n")
  current_user = get_current_user()
  members, err = get_local_admins()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  print(f"Current User  : {current_user or 'Unknown'}")
  print(f"Total Members : {len(members)}\n")

  flagged = audit_admins(members, current_user)
  for m in members:
    print(f"  * {m['Name']} [{m['status']}] ({m['ObjectClass']}, {m['PrincipalSource']})")

  print()
  if not flagged:
    print("[CLEAN] Sirf default Administrator aur tumhara current account hi local admin hai.")
  else:
    print(f"[REVIEW] {len(flagged)} extra admin member(s) mile:")
    for name, obj_class, source in flagged:
      print(f"  - {name} ({obj_class}, {source})")
    print("\nNote: Verify karo ki yeh account tumne khud banaya tha ya nahi.")


if __name__ == "__main__":
  main()