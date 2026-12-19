import hashlib
import json
import os

WATCH_FOLDER = "kavach/protected_files"
BASELINE_FILE = "kavach/fim_baseline.json"


def calculate_sha256(filepath):
  """File ka unique SHA-256 digital fingerprint nikalta hai."""
  sha256 = hashlib.sha256()
  try:
    with open(filepath, "rb") as f:
      # File ko chhote tukdon (chunks) mein padhte hain taaki RAM heavy na ho
      for chunk in iter(lambda: f.read(4096), b""):
        sha256.update(chunk)
    return sha256.hexdigest()
  except (PermissionError, FileNotFoundError, OSError):
    return None


def scan_folder(folder_path):
  """Folder ki sabhi files aur unke hashes ka dictionary banata hai."""
  hashes = {}
  for root, _, files in os.walk(folder_path):
    for name in files:
      full_path = os.path.join(root, name)
      file_hash = calculate_sha256(full_path)
      if file_hash:
        hashes[full_path] = file_hash
  return hashes


print("=== VAJRA AI: Kavach File Integrity Monitor (FIM) v0.01 ===\n")

if not os.path.exists(WATCH_FOLDER):
  os.makedirs(WATCH_FOLDER)
  print(f"Test folder ban gaya: {WATCH_FOLDER}")
  print("Iske andar 1-2 test files daal kar dobara run karo.")
  raise SystemExit

current_hashes = scan_folder(WATCH_FOLDER)

if not os.path.exists(BASELINE_FILE):
  with open(BASELINE_FILE, "w", encoding="utf-8") as f:
    json.dump(current_hashes, f, indent=2)
  print(f"Baseline save ho gaya: {BASELINE_FILE}")
  print(f"Total Files Locked (SHA-256): {len(current_hashes)}")
  for path, h in current_hashes.items():
    print(f"  [LOCKED] {path} -> {h[:16]}...")
  print(
      "\nAb kisi file ko edit/delete karke dobara run karo aur magic dekho!"
  )
else:
  with open(BASELINE_FILE, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  added = set(current_hashes.keys()) - set(baseline.keys())
  deleted = set(baseline.keys()) - set(current_hashes.keys())
  modified = {
      path
      for path in (set(current_hashes.keys()) & set(baseline.keys()))
      if current_hashes[path] != baseline[path]
  }

  print(
      f"Baseline Files: {len(baseline)} | Current Files:"
      f" {len(current_hashes)}\n"
  )

  if not added and not deleted and not modified:
    print("[CLEAN] Sabhi files safe hain! Ek bhi byte change nahi hua.")
  else:
    for path in sorted(modified):
      print(f"  [TAMPER-MODIFIED] {path}")
      print(f"      Old Hash: {baseline[path][:24]}...")
      print(f"      New Hash: {current_hashes[path][:24]}...")

    for path in sorted(deleted):
      print(f"  [ALERT-DELETED]   {path}")

    for path in sorted(added):
      print(f"  [ALERT-NEW-FILE]  {path}")

  ans = input(
      "\nAgar changes safe hain aur baseline update karna hai toh 'y' likho"
      " (warna Enter dabao): "
  ).strip().lower()
  if ans == "y":
    with open(BASELINE_FILE, "w", encoding="utf-8") as f:
      json.dump(current_hashes, f, indent=2)
    print("FIM Baseline updated!")