import getpass
import math
import re

COMMON_WEAK = {
    "123456",
    "12345678",
    "123456789",
    "password",
    "password123",
    "qwerty",
    "admin",
    "admin123",
    "welcome",
    "iloveyou",
    "abc123",
    "india123",
}


def calculate_entropy(pwd):
  pool = 0
  if re.search(r"[a-z]", pwd):
    pool += 26
  if re.search(r"[A-Z]", pwd):
    pool += 26
  if re.search(r"\d", pwd):
    pool += 10
  if re.search(r"[^a-zA-Z0-9]", pwd):
    pool += 32

  if pool == 0 or not pwd:
    return 0.0, pool
  return len(pwd) * math.log2(pool), pool


def audit_password(pwd):
  issues = []
  entropy, pool = calculate_entropy(pwd)

  if pwd.lower() in COMMON_WEAK:
    issues.append("Commonly leaked / dictionary password hai.")
  if len(pwd) < 8:
    issues.append("Length 8 se kam hai (kam se kam 12+ characters rakho).")
  elif len(pwd) < 12:
    issues.append("Length theek hai, par critical accounts ke liye 12-16+ better hai.")
  if re.search(r"(.)\1\1", pwd):
    issues.append("Repeated characters mile (jaise 'aaa' ya '111').")
  if re.search(r"1234|2345|3456|abcd|qwer", pwd.lower()):
    issues.append("Sequential / keyboard pattern mila (jaise '1234' ya 'qwer').")
  if not re.search(r"[A-Z]", pwd):
    issues.append("Capital letter (A-Z) missing hai.")
  if not re.search(r"\d", pwd):
    issues.append("Number (0-9) missing hai.")
  if not re.search(r"[^a-zA-Z0-9]", pwd):
    issues.append("Special symbol (!@#$...) missing hai.")

  if pwd.lower() in COMMON_WEAK or entropy < 40:
    rating = "WEAK"
  elif entropy < 60:
    rating = "MODERATE"
  elif entropy < 80:
    rating = "STRONG"
  else:
    rating = "VERY STRONG"

  return rating, entropy, pool, issues


print("=== VAJRA AI: Identity Password Auditor v0.01 ===")
print("Zero-Storage Mode: Password kahin save nahi hoga (hidden input).\n")

while True:
  pwd = getpass.getpass("Test password (exit ke liye 'q' likho): ")
  if pwd.lower() == "q":
    print("\nVajra Identity closed.")
    break
  if not pwd:
    continue

  rating, entropy, pool, issues = audit_password(pwd)
  print("\n--- IDENTITY AUDIT RESULT ---")
  print(f"  Strength Rating : [{rating}]")
  print(f"  Length          : {len(pwd)} chars | Pool Size: {pool}")
  print(f"  Entropy         : {entropy:.1f} bits")

  if issues:
    print("  Improvement Tips:")
    for tip in issues:
      print(f"    * {tip}")
  else:
    print("  Great! Koi obvious weak pattern nahi mila.")
  print("-" * 40 + "\n")