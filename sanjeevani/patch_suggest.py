import os
import re

SCAN_EXTENSIONS = (".py", ".txt", ".env", ".js", ".json")
SKIP_FOLDERS = {"__pycache__", ".git", "reports", "traps"}

# Har vulnerability rule ke saath uska safe remediation / patch suggestion
PATCH_RULES = [
    (
        "HIGH",
        "HARDCODED_AWS_KEY",
        r"\bAKIA[0-9A-Z]{16}\b",
        "Key ko turant rotate/revoke karo aur code mein os.environ.get('AWS_ACCESS_KEY_ID') use karo.",
    ),
    (
        "HIGH",
        "HARDCODED_API_KEY",
        r"\bsk-[A-Za-z0-9]{16,}\b",
        "API key ko .env file mein move karo aur code mein os.environ.get('API_KEY') use karo.",
    ),
    (
        "HIGH",
        "HARDCODED_PASSWORD",
        r"(password|passwd|secret)\s*=\s*['\"][^'\"]{4,}['\"]",
        "Replace with: password = os.environ.get('APP_PASSWORD')  (hardcoded text hata do).",
    ),
    (
        "MEDIUM",
        "DANGEROUS_EVAL",
        r"\beval\s*\(",
        "Replace eval(...) with ast.literal_eval(...) ya safe parser (user input par eval mat chalao).",
    ),
    (
        "MEDIUM",
        "DANGEROUS_EXEC",
        r"\bexec\s*\(",
        "exec() hata kar normal Python function ya dictionary lookup use karo.",
    ),
    (
        "MEDIUM",
        "SHELL_TRUE_RISK",
        r"shell\s*=\s*True",
        "Replace with list args & shell=False: subprocess.run(['cmd', 'arg'], shell=False).",
    ),
]


def analyze_and_suggest(target_folder):
  suggestions = []
  files_scanned = 0

  for root, dirs, files in os.walk(target_folder):
    dirs[:] = [d for d in dirs if d not in SKIP_FOLDERS]
    for name in files:
      if not name.lower().endswith(SCAN_EXTENSIONS):
        continue
      full_path = os.path.join(root, name)
      # Scanner aur patcher rule files ko skip karo
      if name in ("code_scan.py", "patch_suggest.py", "prompt_shield.py"):
        continue

      files_scanned += 1
      try:
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
          for line_no, line in enumerate(f, start=1):
            for severity, label, pattern, fix in PATCH_RULES:
              if re.search(pattern, line, re.IGNORECASE):
                suggestions.append(
                    (severity, label, full_path, line_no, line.strip(), fix)
                )
      except (PermissionError, OSError):
        continue

  return files_scanned, suggestions


print("=== VAJRA AI: Sanjeevani Patch Suggestor v0.01 ===\n")
target = input("Folder to scan for fixes (Enter dabao '.' ke liye): ").strip() or "."

if not os.path.exists(target):
  print(f"Error: Folder '{target}' nahi mila!")
  raise SystemExit

scanned_count, fixes = analyze_and_suggest(target)
priority = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
fixes.sort(key=lambda x: (priority.get(x[0], 9), x[2], x[3]))

print(f"\nFiles Scanned: {scanned_count}")
print(f"Patch Suggestions Generated: {len(fixes)}\n")

if not fixes:
  print("[CLEAN] Koi security fix ki zaroorat nahi mili!")
else:
  for idx, (sev, label, path, line_no, snippet, fix) in enumerate(fixes, start=1):
    print(f"{idx}. [{sev}] {label} -> {path}:{line_no}")
    print(f"   Current Code : {snippet[:90]}")
    print(f"   Safe Patch   : {fix}\n")