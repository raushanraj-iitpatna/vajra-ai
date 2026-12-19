from datetime import datetime
import hashlib
import json
import os

TRAP_FOLDER = "chakravyuh/traps"
STATE_FILE = "chakravyuh/canary_state.json"

# Tempting fake files (Canary Files) aur unke andar ka dummy honey-token
CANARY_FILES = {
    "passwords_backup.txt": (
        "# Backup Credentials\n"
        "admin_portal_user = admin\n"
        "admin_portal_token = VAJRA_HONEY_TOKEN_FAKE_7F92X\n"
    ),
    "aws_prod_keys.env": (
        "AWS_ACCESS_KEY_ID=AKIAVAJRAFAKEKEY0001\n"
        "AWS_SECRET_ACCESS_KEY=VAJRA_DECOY_SECRET_DO_NOT_USE\n"
    ),
}


def get_sha256(path):
  sha = hashlib.sha256()
  with open(path, "rb") as f:
    for chunk in iter(lambda: f.read(4096), b""):
      sha.update(chunk)
  return sha.hexdigest()


def snapshot_canary(path):
  st = os.stat(path)
  return {
      "sha256": get_sha256(path),
      "mtime": st.st_mtime,
      "size": st.st_size,
  }


def deploy_traps():
  os.makedirs(TRAP_FOLDER, exist_ok=True)
  state = {}

  for filename, content in CANARY_FILES.items():
    full_path = os.path.join(TRAP_FOLDER, filename)
    with open(full_path, "w", encoding="utf-8") as f:
      f.write(content)
    state[filename] = snapshot_canary(full_path)

  with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(state, f, indent=2)

  print("=== CHAKRAVYUH TRAPS DEPLOYED ===")
  for filename in CANARY_FILES:
    print(f"  [ARMED] {os.path.join(TRAP_FOLDER, filename)}")
  print(f"\nState saved to: {STATE_FILE}")
  print(
      "Ab kisi canary file ko edit/delete karke dobara run karo aur high-precision"
      " alert dekho!"
  )


def check_traps():
  with open(STATE_FILE, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  print(f"=== VAJRA CHAKRAVYUH CHECK | {now} ===\n")

  triggered = 0

  for filename, old in baseline.items():
    full_path = os.path.join(TRAP_FOLDER, filename)

    if not os.path.exists(full_path):
      print(f"  [CRITICAL-TRAP-DELETED] {full_path}")
      triggered += 1
      continue

    curr = snapshot_canary(full_path)
    if curr["sha256"] != old["sha256"] or curr["size"] != old["size"]:
      print(f"  [CRITICAL-TRAP-MODIFIED] {full_path}")
      print(f"      Old SHA256: {old['sha256'][:24]}...")
      print(f"      New SHA256: {curr['sha256'][:24]}...")
      triggered += 1
    elif curr["mtime"] != old["mtime"]:
      print(f"  [ALERT-TRAP-TOUCHED] {full_path} (timestamp changed)")
      triggered += 1
    else:
      print(f"  [INTACT] {full_path}")

  print("\n--- CHAKRAVYUH SUMMARY ---")
  if triggered == 0:
    print("Sabhi traps safe hain. Koi intruder activity nahi mili.")
  else:
    print(
        f"ALERT! {triggered} canary trap(s) trigger hue! High-confidence"
        " investigation zaroori hai."
    )


print("=== VAJRA AI: Chakravyuh Canary Trap v0.01 ===\n")

if not os.path.exists(STATE_FILE):
  deploy_traps()
else:
  check_traps()