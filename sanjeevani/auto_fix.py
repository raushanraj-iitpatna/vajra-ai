import difflib
import os
import re
import shutil

# Safe auto-fix rules: (pattern, replacement, label)
AUTO_FIX_RULES = [
    (
        r"\beval\s*\(",
        "ast.literal_eval(",
        "EVAL_TO_LITERAL_EVAL",
    ),
    (
        r"shell\s*=\s*True",
        "shell=False",
        "DISABLE_SHELL_TRUE",
    ),
    (
        r"verify\s*=\s*False",
        "verify=True",
        "ENABLE_SSL_VERIFY",
    ),
]


def apply_rules(text):
  updated = text
  applied = []
  for pattern, repl, label in AUTO_FIX_RULES:
    new_text, count = re.subn(pattern, repl, updated)
    if count > 0:
      updated = new_text
      applied.append(f"{label} ({count}x)")
  # Agar ast.literal_eval add hua aur import ast nahi hai, toh upar add karo
  if "ast.literal_eval(" in updated and "import ast" not in updated:
    updated = "import ast\n" + updated
  return updated, applied


print("=== VAJRA AI: Sanjeevani Safe Auto-Fixer v0.02 ===\n")
target = input(
    "File path to check & fix (Enter dabao 'astra/buggy_demo.py' ke liye): "
).strip() or "astra/buggy_demo.py"

if not os.path.isfile(target):
  print(f"[ERROR] File '{target}' nahi mili!")
  raise SystemExit

with open(target, "r", encoding="utf-8", errors="ignore") as f:
  original = f.read()

patched, changes = apply_rules(original)

if not changes:
  print(f"[CLEAN] '{target}' mein koi auto-fixable pattern nahi mila.")
  raise SystemExit

print(f"\nFound {len(changes)} auto-fixable rule(s): {', '.join(changes)}\n")
print("--- DIFF PREVIEW (- Old | + New) ---")
diff = difflib.unified_diff(
    original.splitlines(),
    patched.splitlines(),
    fromfile=f"{target} (original)",
    tofile=f"{target} (patched)",
    lineterm="",
)
for line in diff:
  print(line)

print("-" * 40)
confirm = input("\nKya backup (.bak) bana kar yeh patch apply karein? (y/n): ").strip().lower()
if confirm != "y":
  print("Cancelled. File mein koi change nahi kiya gaya.")
  raise SystemExit

backup_path = target + ".bak"
shutil.copy2(target, backup_path)
with open(target, "w", encoding="utf-8") as f:
  f.write(patched)

print(f"\n[FIXED] Patch apply ho gaya: {target}")
print(f"[BACKUP] Purani file saved hai: {backup_path}")