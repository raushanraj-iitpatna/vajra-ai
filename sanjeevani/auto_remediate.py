import os
import re
import shutil

SKIP_FOLDERS = {"__pycache__", ".git", "reports", "traps"}
SKIP_FILES = {
    "code_scan.py",
    "patch_suggest.py",
    "auto_remediate.py",
    "prompt_shield.py",
    "env_audit.py",
}

# Safe auto-fix rules: (label, regex_pattern, replacement, note)
AUTO_FIX_RULES = [
    (
        "EVAL_TO_LITERAL_EVAL",
        r"\beval\s*\(",
        "ast.literal_eval(",
        "Note: File ke top par 'import ast' zaroor add kar lena.",
    ),
    (
        "SHELL_TRUE_TO_FALSE",
        r"shell\s*=\s*True",
        "shell=False",
        "Note: Agar command string hai toh use list ['cmd', 'arg'] format mein check kar lena.",
    ),
]


def find_candidates(target_file):
  with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

  changes = []
  new_lines = []

  for idx, line in enumerate(lines, start=1):
    updated = line
    line_notes = []
    for label, pattern, replacement, note in AUTO_FIX_RULES:
      if re.search(pattern, updated):
        updated = re.sub(pattern, replacement, updated)
        line_notes.append((label, note))

    if updated != line:
      changes.append((idx, line.rstrip("\n"), updated.rstrip("\n"), line_notes))
    new_lines.append(updated)

  return changes, new_lines


def apply_patch(target_file, new_lines):
  backup_path = target_file + ".bak"
  shutil.copy2(target_file, backup_path)
  with open(target_file, "w", encoding="utf-8") as f:
    f.writelines(new_lines)
  return backup_path


print("=== VAJRA AI: Sanjeevani Safe Auto-Patcher v0.2 ===\n")
default_target = "astra/buggy_demo.py"
target_file = (
    input(f"File to auto-patch (Enter dabao '{default_target}' ke liye): ").strip()
    or default_target
)

if not os.path.isfile(target_file):
  print(f"[ERROR] File '{target_file}' nahi mili!")
  raise SystemExit

base_name = os.path.basename(target_file)
if base_name in SKIP_FILES:
  print(f"[SKIP] '{base_name}' core scanner file hai — isko auto-patch nahi karenge.")
  raise SystemExit

changes, new_lines = find_candidates(target_file)

if not changes:
  print(f"[CLEAN] '{target_file}' mein koi auto-fixable pattern nahi mila.")
  raise SystemExit

print(f"\nFound {len(changes)} safe patch(es) for: {target_file}\n")
for line_no, old, new, notes in changes:
  print(f"  Line {line_no}:")
  print(f"    BEFORE: {old}")
  print(f"    AFTER : {new}")
  for label, note in notes:
    print(f"    [{label}] {note}")
  print()

confirm = input("Backup (.bak) bana kar yeh patch apply karna hai? (y/n): ").strip().lower()
if confirm == "y":
  backup_path = apply_patch(target_file, new_lines)
  print(f"\n[DONE] Patch applied safely!")
  print(f"       Backup saved at: {backup_path}")
  print("       (Rollback ke liye .bak file ko wapas rename kar sakte ho.)")
else:
  print("\n[CANCELLED] Koi file change nahi ki gayi (Dry-Run only).")