import os
import re

SKIP_FOLDERS = {"__pycache__", ".git", "reports", "traps"}
SENSITIVE_FILENAMES = (".env", ".pem", ".key", "credentials.json")
REQUIRED_GITIGNORE = [".env", ".log", ".jsonl", "baseline.json"]

CONFIG_RISKS = [
    ("HIGH", "SSL_VERIFY_DISABLED", r"verify\s*=\s*False"),
    ("MEDIUM", "DEBUG_MODE_ENABLED", r"\bDEBUG\s*=\s*True\b"),
    ("MEDIUM", "WILDCARD_BIND_ALL", r"['\"]0\.0\.0\.0['\"]"),
]


def check_gitignore(target_folder):
  findings = []
  gitignore_path = os.path.join(target_folder, ".gitignore")
  if not os.path.exists(gitignore_path):
    findings.append((
        "MEDIUM",
        "MISSING_GITIGNORE",
        target_folder,
        "Project root mein .gitignore file nahi hai (GitHub upload se pehle"
        " banao).",
    ))
    return findings

  with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
    content = f.read().lower()

  missing = [item for item in REQUIRED_GITIGNORE if item not in content]
  if missing:
    findings.append((
        "MEDIUM",
        "INCOMPLETE_GITIGNORE",
        gitignore_path,
        f"Yeh entries .gitignore mein missing hain: {', '.join(missing)}",
    ))
  return findings


def scan_posture(target_folder):
  findings = check_gitignore(target_folder)
  files_checked = 0

  for root, dirs, files in os.walk(target_folder):
    dirs[:] = [d for d in dirs if d not in SKIP_FOLDERS]
    for name in files:
      full_path = os.path.join(root, name)
      lower_name = name.lower()

      # 1. Sensitive file presence check
      if lower_name.endswith(SENSITIVE_FILENAMES) or lower_name == ".env":
        findings.append((
            "HIGH",
            "SENSITIVE_FILE_FOUND",
            full_path,
            "Verify karo ki yeh file public repo ya cloud sync mein share na"
            " ho.",
        ))

      # 2. Insecure config flag check in code/config files
      if lower_name.endswith((".py", ".env", ".yaml", ".yml", ".json", ".ini")):
        if name in ("env_audit.py", "code_scan.py", "patch_suggest.py"):
          continue
        files_checked += 1
        try:
          with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            for line_no, line in enumerate(f, start=1):
              for sev, label, pattern in CONFIG_RISKS:
                if re.search(pattern, line):
                  findings.append((
                      sev,
                      label,
                      f"{full_path}:{line_no}",
                      f"Risky config pattern mila: {line.strip()[:80]}",
                  ))
        except (PermissionError, OSError):
          continue

  return files_checked, findings


print("=== VAJRA AI: Cloud & Config Posture Audit v0.01 ===\n")
target = input("Folder to audit (Enter dabao '.' ke liye): ").strip() or "."

if not os.path.exists(target):
  print(f"Error: Folder '{target}' nahi mila!")
  raise SystemExit

checked, results = scan_posture(target)
priority = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
results.sort(key=lambda x: (priority.get(x[0], 9), x[2]))

print(f"\nConfig/Code Files Checked : {checked}")
print(f"Posture Findings          : {len(results)}\n")

if not results:
  print("[CLEAN] Koi config misconfiguration ya exposed sensitive file nahi mili!")
else:
  for sev, label, loc, msg in results:
    print(f"  [{sev}] {label} | {loc}")
    print(f"      -> {msg}")