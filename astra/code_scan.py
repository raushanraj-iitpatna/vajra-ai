import os
import re

SCAN_EXTENSIONS = (".py", ".txt", ".env", ".js", ".json")
SKIP_FOLDERS = {"__pycache__", ".git", "reports"}

# Line-by-line SAST rules (Severity, Label, Regex Pattern)
RULES = [
    ("HIGH", "HARDCODED_AWS_KEY", r"\bAKIA[0-9A-Z]{16}\b"),
    ("HIGH", "HARDCODED_API_KEY", r"\bsk-[A-Za-z0-9]{16,}\b"),
    (
        "HIGH",
        "HARDCODED_PASSWORD",
        r"(password|passwd|secret)\s*=\s*['\"][^'\"]{4,}['\"]",
    ),
    ("MEDIUM", "DANGEROUS_EVAL", r"\beval\s*\("),
    ("MEDIUM", "DANGEROUS_EXEC", r"\bexec\s*\("),
    ("MEDIUM", "SHELL_TRUE_RISK", r"shell\s*=\s*True"),
]


def scan_file(filepath):
  findings = []
  try:
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
      for line_no, line in enumerate(f, start=1):
        for severity, label, pattern in RULES:
          if re.search(pattern, line, re.IGNORECASE):
            findings.append((severity, label, filepath, line_no, line.strip()))
  except (PermissionError, OSError):
    pass
  return findings


def scan_folder(target_folder):
  all_findings = []
  files_scanned = 0

  for root, dirs, files in os.walk(target_folder):
    dirs[:] = [d for d in dirs if d not in SKIP_FOLDERS]
    for name in files:
      if name.lower().endswith(SCAN_EXTENSIONS):
        full_path = os.path.join(root, name)
        # Scanner ko khud ki rule file skip karne do (false positives kam karne ke liye)
        if os.path.abspath(full_path) == os.path.abspath(__file__):
          continue
        files_scanned += 1
        all_findings.extend(scan_file(full_path))

  return files_scanned, all_findings


print("=== VAJRA AI: Astra Code & Secret Scanner v0.01 ===\n")
target = input("Folder to scan (Enter dabao '.' ke liye): ").strip() or "."

if not os.path.exists(target):
  print(f"Error: Folder '{target}' nahi mila!")
  raise SystemExit

scanned_count, results = scan_folder(target)

priority = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
results.sort(key=lambda x: (priority.get(x[0], 9), x[2], x[3]))

print(f"\nFiles Scanned: {scanned_count}")
print(f"Total Findings: {len(results)}\n")

if not results:
  print("[CLEAN] Koi hardcoded secret ya risky pattern nahi mila!")
else:
  for sev, label, path, line_no, snippet in results:
    print(f"  [{sev}] {label} | {path}:{line_no}")
    print(f"      -> {snippet[:100]}")