import os
import re
import sys

VERSION = "v0.1"

REDACT_RULES = [
    ("PRIVATE_KEY", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", 0),
    ("API_KEY", r"\bsk-[A-Za-z0-9_-]{16,}\b", re.IGNORECASE),
    ("GITHUB_TOKEN", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b", 0),
    ("AWS_KEY", r"\bAKIA[0-9A-Z]{16}\b", 0),
    ("BEARER_TOKEN", r"\bBearer\s+[A-Za-z0-9\-._~+/]+=*\b", re.IGNORECASE),
    ("PASSWORD_ASSIGN", r"(\b(?:password|passwd|pwd|secret)\s*[:=]\s*['\"]?)([^\s'\"]{4,})", re.IGNORECASE),
    ("AADHAAR", r"\b\d{4}\s\d{4}\s\d{4}\b", 0),
    ("PAN", r"\b[A-Z]{5}\d{4}[A-Z]\b", 0),
    ("INDIAN_PHONE", r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b", 0),
    ("EMAIL", r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}\b", re.IGNORECASE),
]


def redact_text(text):
  counts = {}
  sanitized = text

  for label, pattern, flags in REDACT_RULES:
    if label == "PASSWORD_ASSIGN":
      sanitized, n = re.subn(
          pattern, r"\1[REDACTED_SECRET]", sanitized, flags=flags
      )
    else:
      sanitized, n = re.subn(
          pattern, f"[REDACTED_{label}]", sanitized, flags=flags
      )
    if n > 0:
      counts[label] = n

  return sanitized, counts


def redact_file(file_path):
  if not os.path.exists(file_path):
    print(f"[ERROR] File nahi mili: {file_path}")
    return

  with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
    raw = f.read()

  sanitized, counts = redact_text(raw)
  base, ext = os.path.splitext(file_path)
  out_path = f"{base}.redacted{ext or '.txt'}"

  with open(out_path, "w", encoding="utf-8") as f:
    f.write(sanitized)

  print(f"\n[OK] Clean copy saved : {out_path}")
  if counts:
    print("Masked items:")
    for label, n in counts.items():
      print(f"  * {label}: {n}")
  else:
    print("Masked items: None (Already clean)")


def run_self_test():
  print(f"=== VAJRA GUARD REDACTOR {VERSION}: Self-Test ===\n")
  sample = (
      "User email: test.user@example.com | Phone: +91 9876543210\n"
      "API Key: sk-test1234567890abcdef123456\n"
      "Config: password=SuperSecret123\n"
  )
  cleaned, counts = redact_text(sample)
  print("--- Original ---")
  print(sample.strip())
  print("\n--- Redacted ---")
  print(cleaned.strip())
  print("\n--- Summary ---")
  for label, n in counts.items():
    print(f"  * {label}: {n}")


def main():
  if "--test" in sys.argv:
    run_self_test()
    return

  print("=" * 52)
  print(f"   VAJRA GUARD REDACTOR {VERSION} — SAFE DATA MASKER")
  print("=" * 52)
  print("  1. Redact custom text (single line)")
  print("  2. Redact a file (saves .redacted copy)")
  print("  3. Run built-in self-test")
  print("  0. Back")
  choice = input("\nSelect option (0-3): ").strip()

  if choice == "1":
    text = input("\nEnter text to redact:\n> ").strip()
    if not text:
      print("[INFO] Empty input.")
      return
    cleaned, counts = redact_text(text)
    print("\n--- Redacted Output ---")
    print(cleaned)
    print(f"Total types masked: {len(counts)}")
  elif choice == "2":
    path = input("\nEnter file path (e.g. reports/health_report.txt): ").strip().strip('"')
    redact_file(path)
  elif choice == "3":
    print()
    run_self_test()
  else:
    print("Exiting Redactor.")


if __name__ == "__main__":
  main()