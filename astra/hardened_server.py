from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8000


class HardenedHandler(SimpleHTTPRequestHandler):
  def version_string(self):
    # Real server/Python version chhupata hai (Info Disclosure fix)
    return "Protected"

  def end_headers(self):
    # Saare 6 important HTTP security headers add karta hai
    self.send_header("Content-Security-Policy", "default-src 'self'")
    self.send_header("X-Frame-Options", "DENY")
    self.send_header("X-Content-Type-Options", "nosniff")
    self.send_header(
        "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
    )
    self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
    self.send_header(
        "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
    )
    super().end_headers()


if __name__ == "__main__":
  server = ThreadingHTTPServer((HOST, PORT), HardenedHandler)
  print(f"=== VAJRA HARDENED TEST SERVER RUNNING: http://{HOST}:{PORT} ===")
  print("Band karne ke liye Ctrl+C dabao.\n")
  try:
    server.serve_forever()
  except KeyboardInterrupt:
    print("\nHardened server band ho gaya.")