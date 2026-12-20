import os
import sys

VERSION = "v0.1"
HOOK_PATH = os.path.join(".git", "hooks", "pre-commit")


def get_hook_content():
  py_path = sys.executable.replace("\\", "/")
  return (
      "#!/bin/sh\n"
      "# Vajra AI Pre-Commit Hook — Auto secret scan before every commit\n"
      f'"{py_path}" guard/staged_scan.py\n'
      "status=$?\n"
      "if [ $status -ne 0 ]; then\n"
      '  echo "[VAJRA GUARD] Commit blocked! Fix or redact secrets above."\n'
      "  exit 1\n"
      "fi\n"
      "exit 0\n"
  )


def install_hook():
  if not os.path.isdir(".git"):
    print("[ERROR] Yeh folder Git repository nahi hai (.git folder missing).")
    sys.exit(1)

  os.makedirs(os.path.dirname(HOOK_PATH), exist_ok=True)
  content = get_hook_content()

  with open(HOOK_PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(content)

  try:
    os.chmod(HOOK_PATH, 0o755)
  except Exception:
    pass

  print(f"[OK] Pre-commit hook installed at: {HOOK_PATH}")
  print("Ab har 'git commit' par Vajra Guard staged changes ko automatically scan karega.")


def remove_hook():
  if os.path.exists(HOOK_PATH):
    os.remove(HOOK_PATH)
    print(f"[REMOVED] Deleted hook: {HOOK_PATH}")
  else:
    print("[INFO] Koi pre-commit hook installed nahi mila.")


def check_status():
  if os.path.exists(HOOK_PATH):
    print(f"[ACTIVE] Hook installed at: {HOOK_PATH}")
  else:
    print("[INACTIVE] Pre-commit hook abhi install nahi hua hai.")


def main():
  print(f"=== VAJRA GUARD: Git Pre-Commit Hook Manager {VERSION} ===\n")
  if "--remove" in sys.argv:
    remove_hook()
  elif "--status" in sys.argv:
    check_status()
  else:
    install_hook()


if __name__ == "__main__":
  main()