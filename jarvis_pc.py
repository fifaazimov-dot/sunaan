from http.server import BaseHTTPRequestHandler, HTTPServer
import json, os, subprocess, webbrowser
from urllib.parse import quote

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def copy_to_clipboard(text):
    subprocess.run(["clip"], input=text.encode("utf-16"), check=True)

def send_windows_keys(keys, delay_ms=1800):
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        f"Start-Sleep -Milliseconds {delay_ms}; "
        f"[System.Windows.Forms.SendKeys]::SendWait('{keys}')"
    )
    subprocess.Popen(["powershell", "-NoProfile", "-Command", ps])

class JarvisBridge(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _headers(self, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self):
        self._headers()

    def do_GET(self):
        if self.path == "/ping":
            self._headers()
            self.wfile.write(b'{"ok": true}')
        elif self.path in ("/", "/index.html"):
            index_path = os.path.join(BASE_DIR, "index.html")
            if os.path.exists(index_path):
                with open(index_path, "rb") as f:
                    body = f.read()
                self._headers(200, "text/html; charset=utf-8")
                self.wfile.write(body)
            else:
                self._headers(404)
                self.wfile.write(b'{"error": "index.html topilmadi"}')

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")

        if self.path == "/telegram":
            text = data.get("text", "")
            contact = data.get("contact")
            copy_to_clipboard(text)

            if contact and contact.startswith("@"):
                clean_user = contact.lstrip("@")
                os.startfile(f"tg://resolve?domain={clean_user}")
                send_windows_keys("^v{ENTER}", delay_ms=2000)
            else:
                os.startfile(f"tg://msg?text={quote(text)}")

            self._headers()
            self.wfile.write(b'{"ok": true}')

        elif self.path == "/sms":
            phone = data.get("phone", "")
            text = data.get("text", "")
            copy_to_clipboard(text)
            uri = f"sms:{phone}?body={quote(text)}" if phone else f"sms:?body={quote(text)}"
            os.startfile(uri)
            self._headers()
            self.wfile.write(b'{"ok": true}')

if __name__ == "__main__":
    print("J.A.R.V.I.S. PC tizimi ishga tushdi: http://127.0.0.1:5050")
    webbrowser.open("http://127.0.0.1:5050")
    HTTPServer(("127.0.0.1", 5050), JarvisBridge).serve_forever()