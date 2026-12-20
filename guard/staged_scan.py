import re
import subprocess
import sys

VERSION = "v0.1"

SECRET_RULES = [
    ("OpenAI / Generic API Key", r"\bsk-[A-Za-z0-9_-]{16,}\b", re.IGNORECASE),
    ("GitHub Token", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b", 0),
    ("AWS Access Key", r"\bAKIA[0-9A-Z]{16}\b", 0),
    ("Private Key Header", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", 0),
    ("Hardcoded Password", r"\b(?:password|passwd|pwd|secret)\s*[:=]\s*['\"](?!\[REDACTED)[^\s'\"]{6,}['\"]", re.IGNORECASE),
]


def get_staged_added_lines():
  res = subprocess.run(
      ["git", "diff", "--cached", "--unified=0"],
      capture_output=True,
      text=True,
      encoding="utf-8",
      errors="ignore",
  )
  if res.returncode != 0:
    return None, (res.stderr or "git diff failed").strip()

  current_file = "unknown"
  added = []
  for line in res.stdout.splitlines():
    if line.startswith("+++ b/"):
      current_file = line[6:]
    elif line.startswith("+") and not line.startswith("+++"):
      added.append((current_file, line[1:]))
  return added, None


def scan_lines(lines):
  findings = []
  for fname, content in lines:
    # Skip scanner self-definitions
    if fname.endswith("staged_scan.py") or fname.endswith("prompt_shield.py") or fname.endswith("redact.py"):
      continue
    for label, pattern, flags in SECRET_RULES:
      if re.search(pattern, content, flags):
        preview = content.strip()
        if len(preview) > 70:
          preview = preview[:67] + "..."
        findings.append((fname, label, preview))
  return findings


def run_self_test():
  print(f"=== VAJRA GUARD STAGED SCANNER {VERSION}: Self-Test ===\n")
  fake_lines = [
      ("app.py", "print('hello world')"),
      ("config.py", "api_key = 'sk-test1234567890abcdef123456'"),
      ("auth.py", "password = 'SuperSecretPassword123'"),
  ]
  findings = scan_lines(fake_lines)
  for fname, label, preview in findings:
    print(f"  [BLOCK] {fname} -> {label} | {preview}")
  print(f"\nDetected {len(findings)} / 2 simulated secret(s).")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print(f"=== VAJRA GUARD: Git Staged Secret Scanner {VERSION} ===\n")
  lines, err = get_staged_added_lines()
  if err:
    print(f"[ERROR] {err}")
    sys.exit(1)

  if not lines:
    print("[CLEAN] Koi staged changes nahi hain.")
    return

  findings = scan_lines(lines)
  if findings:
    print(f"[BLOCK] {len(findings)} potential secret(s) detected in staged changes!\n")
    for fname, label, preview in findings:
      print(f"  * {fname}: {label} -> {preview}")
    print("\nCommit se pehle inhein hatao ya redact (Option 27) karo.")
    sys.exit(1)

  print(f"[PASS] {len(lines)} staged line(s) scanned. Koi secret leak nahi mila.")


if __name__ == "__main__":
  main()