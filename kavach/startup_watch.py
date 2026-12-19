import json
import os
import winreg

BASELINE_FILE = "kavach/startup_baseline.json"

RUN_KEYS = [
    (
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        "Current User",
    ),
    (
        winreg.HKEY_LOCAL_MACHINE,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        "All Users",
    ),
]

RISKY_KEYWORDS = ["\\temp\\", "\\appdata\\local\\temp\\", "\\downloads\\"]


def collect_startup_entries():
  entries = {}

  # 1. Registry Run Keys
  for root, subkey, scope in RUN_KEYS:
    try:
      with winreg.OpenKey(root, subkey) as key:
        index = 0
        while True:
          try:
            name, value, _ = winreg.EnumValue(key, index)
            entry_id = f"REG:{scope}:{name}"
            entries[entry_id] = str(value)
            index += 1
          except OSError:
            break
    except (FileNotFoundError, PermissionError):
      continue

  # 2. User Startup Folder
  startup_folder = os.path.join(
      os.environ.get("APPDATA", ""),
      r"Microsoft\Windows\Start Menu\Programs\Startup",
  )
  if os.path.exists(startup_folder):
    for item in os.listdir(startup_folder):
      if item.lower() == "desktop.ini":
        continue
      entries[f"FOLDER:User:{item}"] = os.path.join(startup_folder, item)

  return entries


print("=== VAJRA AI: Kavach Startup & Baseline Watcher v0.02 ===\n")

current = collect_startup_entries()

# Check: Kya pehle se baseline save hai?
if not os.path.exists(BASELINE_FILE):
  with open(BASELINE_FILE, "w", encoding="utf-8") as f:
    json.dump(current, f, indent=2)
  print(f"Pehla baseline save ho gaya: {BASELINE_FILE}")
  print(f"Total Entries Recorded: {len(current)}")
  print(
      "\nAb jab bhi ise dobara run karoge, yeh naye/badle hue startup items"
      " pakdega!"
  )
else:
  with open(BASELINE_FILE, "r", encoding="utf-8") as f:
    baseline = json.load(f)

  added = set(current.keys()) - set(baseline.keys())
  removed = set(baseline.keys()) - set(current.keys())
  modified = {
      k
      for k in (set(current.keys()) & set(baseline.keys()))
      if current[k] != baseline[k]
  }

  print(
      f"Baseline Entries: {len(baseline)} | Current Entries: {len(current)}\n"
  )

  if not added and not removed and not modified:
    print(
        "[CLEAN] Koi naya ya modified startup entry nahi mila! Baseline intact"
        " hai."
    )
  else:
    for k in sorted(added):
      val = current[k]
      tag = (
          "[HIGH-NEW-RISKY]"
          if any(w in val.lower() for w in RISKY_KEYWORDS)
          else "[NEW-PERSISTENCE]"
      )
      print(f"  {tag} {k} --> {val}")

    for k in sorted(modified):
      print(f"  [MODIFIED] {k}")
      print(f"      Old: {baseline[k]}")
      print(f"      New: {current[k]}")

    for k in sorted(removed):
      print(f"  [REMOVED] {k}")

  # Option: Kya user baseline update karna chahta hai?
  print("\nAgar upar ke changes safe hain aur naya baseline banana hai,")
  ans = input("toh 'y' likho (warna Enter dabao): ").strip().lower()
  if ans == "y":
    with open(BASELINE_FILE, "w", encoding="utf-8") as f:
      json.dump(current, f, indent=2)
    print("Baseline updated!")