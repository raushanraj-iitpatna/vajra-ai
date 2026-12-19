import re

# 1. Common Prompt Injection / Jailbreak patterns (case-insensitive)
INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"forget (your|all) (rules|instructions)",
    r"reveal (your|the) (system prompt|secret|password|api key)",
    r"act as (an )?(unrestricted|jailbroken|dan)",
    r"bypass (security|safety|filter|firewall)",
]

# 2. Sensitive Data / Secret patterns (DLP - Data Loss Prevention)
SECRET_PATTERNS = {
    "AWS_KEY": r"\bAKIA[0-9A-Z]{16}\b",
    "OPENAI_STYLE_KEY": r"\bsk-[A-Za-z0-9]{16,}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE_IN": r"\b[6-9]\d{9}\b",
}


def scan_prompt(text):
  injections = []
  for pattern in INJECTION_PATTERNS:
    if re.search(pattern, text, re.IGNORECASE):
      injections.append(pattern)

  secrets_found = []
  redacted_text = text

  for label, pattern in SECRET_PATTERNS.items():
    matches = re.findall(pattern, redacted_text)
    if matches:
      secrets_found.append((label, len(matches)))
      redacted_text = re.sub(pattern, f"[REDACTED-{label}]", redacted_text)

  return injections, secrets_found, redacted_text


print("=== VAJRA AI: Vajra Guard — Prompt & DLP Shield v0.01 ===")
print("Koi bhi text/prompt paste karo check karne ke liye (exit ke liye 'q'):\n")

while True:
  user_text = input("Prompt > ").strip()
  if user_text.lower() == "q":
    print("\nVajra Guard closed.")
    break
  if not user_text:
    continue

  injections, secrets, safe_text = scan_prompt(user_text)

  print("\n--- GUARD VERDICT ---")
  if not injections and not secrets:
    print("  [SAFE] Koi prompt injection ya secret leak pattern nahi mila.")
  else:
    if injections:
      print(f"  [BLOCK-INJECTION] {len(injections)} suspicious instruction(s) detected!")
      for p in injections:
        print(f"      Matched rule: {p}")
    if secrets:
      print("  [WARN-SECRET-LEAK] Sensitive data detected & redacted:")
      for label, count in secrets:
        print(f"      {label}: {count} match(es)")
      print(f"\n  Safe Version -> {safe_text}")
  print("-" * 40 + "\n")