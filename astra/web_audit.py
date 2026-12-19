import urllib.error
import urllib.parse
import urllib.request

SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "HIGH",
        "XSS aur unauthorized script injection se bachata hai.",
    ),
    "X-Frame-Options": (
        "MEDIUM",
        "Clickjacking (iframe attack) rokta hai.",
    ),
    "X-Content-Type-Options": (
        "MEDIUM",
        "MIME-sniffing rokta hai (value 'nosniff' honi chahiye).",
    ),
    "Strict-Transport-Security": (
        "MEDIUM",
        "Browser ko sirf HTTPS use karne ke liye force karta hai.",
    ),
    "Referrer-Policy": (
        "LOW",
        "Cross-site requests mein URL leak control karta hai.",
    ),
    "Permissions-Policy": (
        "LOW",
        "Camera, mic, location jaise browser features restrict karta hai.",
    ),
}

LEAK_HEADERS = ("Server", "X-Powered-By")

print("=== VAJRA AI: Astra Web Security Header Auditor v0.01 ===\n")
raw_url = input("Target URL (Enter dabao 'http://127.0.0.1:8000' ke liye): ").strip()
url = raw_url or "http://127.0.0.1:8000"

if not url.startswith(("http://", "https://")):
  url = "http://" + url

parsed = urllib.parse.urlparse(url)
host = (parsed.hostname or "").lower()

if host not in ("127.0.0.1", "localhost"):
  print(f"\n[ETHICS CHECK] Target '{host}' localhost nahi hai.")
  confirm = input(
      "Kya tumhare paas is target ko scan karne ki written permission hai? (yes/no): "
  ).strip().lower()
  if confirm != "yes":
    print("Scan cancelled (IT Act 2000 compliance).")
    raise SystemExit

print(f"\n>>> Checking headers on: {url}\n")

try:
  req = urllib.request.Request(url, headers={"User-Agent": "Vajra-Astra/0.2"})
  with urllib.request.urlopen(req, timeout=8) as resp:
    status = resp.status
    headers = {k.lower(): v for k, v in resp.info().items()}
except urllib.error.HTTPError as e:
  status = e.code
  headers = {k.lower(): v for k, v in e.headers.items()}
except (urllib.error.URLError, TimeoutError, OSError) as e:
  print(f"[ERROR] Target se connect nahi ho paya: {e}")
  print("Tip: Local test ke liye doosre terminal mein chalao:")
  print("     python -m http.server 8000")
  raise SystemExit

print(f"HTTP Status: {status}\n")

missing = 0
print("--- Security Header Check ---")
for header_name, (sev, desc) in SECURITY_HEADERS.items():
  val = headers.get(header_name.lower())
  if val:
    print(f"  [PRESENT] {header_name}: {val}")
  else:
    print(f"  [MISSING-{sev}] {header_name} -> {desc}")
    missing += 1

print("\n--- Information Disclosure Check ---")
leaks = 0
for leak_name in LEAK_HEADERS:
  val = headers.get(leak_name.lower())
  if val:
    print(f"  [LEAK-INFO] {leak_name}: {val} (production mein hide karna better hai)")
    leaks += 1

if leaks == 0:
  print("  [CLEAN] Server/X-Powered-By header expose nahi ho raha.")

score = max(0, 100 - (missing * 15) - (leaks * 5))
print(f"\n--- SUMMARY ---")
print(f"Missing Headers : {missing} / {len(SECURITY_HEADERS)}")
print(f"Info Leaks      : {leaks}")
print(f"Header Score    : {score} / 100")