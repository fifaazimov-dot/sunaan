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
    HTTPServer(("127.0.0.1", 5050), JarvisBridge).serve_forever() from http.server import BaseHTTPRequestHandler, HTTPServer
import base64
import json
import os
import subprocess
import webbrowser
from urllib.parse import quote

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_powershell(ps_script):
    encoded = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-EncodedCommand", encoded])

def automate_telegram(text, contact=None):
    b64_text = base64.b64encode(text.encode("utf-8")).decode("ascii")
    b64_contact = base64.b64encode((contact or "").encode("utf-8")).decode("ascii")

    ps = f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinFocus {{
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, IntPtr ProcessId);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);

    public static void ForceForeground(IntPtr hWnd) {{
        if (hWnd == IntPtr.Zero) return;
        ShowWindow(hWnd, 9);
        IntPtr fg = GetForegroundWindow();
        uint fgThread = GetWindowThreadProcessId(fg, IntPtr.Zero);
        uint curThread = GetCurrentThreadId();
        if (fgThread != curThread) {{
            AttachThreadInput(curThread, fgThread, true);
            SetForegroundWindow(hWnd);
            AttachThreadInput(curThread, fgThread, false);
        }} else {{
            SetForegroundWindow(hWnd);
        }}
    }}
}}
"@

$msgText = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("{b64_text}"))
$contactName = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("{b64_contact}"))

$tg = Get-Process -Name "Telegram" -ErrorAction SilentlyContinue | Where-Object {{ $_.MainWindowHandle -ne 0 }} | Select-Object -First 1
if (-not $tg) {{
    Start-Process "tg://"
    for ($i = 0; $i -lt 15; $i++) {{
        Start-Sleep -Milliseconds 400
        $tg = Get-Process -Name "Telegram" -ErrorAction SilentlyContinue | Where-Object {{ $_.MainWindowHandle -ne 0 }} | Select-Object -First 1
        if ($tg) {{ break }}
    }}
}}

if ($tg) {{
    [WinFocus]::ForceForeground($tg.MainWindowHandle)
    Start-Sleep -Milliseconds 500
}}

if ($contactName.StartsWith("@")) {{
    $uname = $contactName.Substring(1)
    Start-Process "tg://resolve?domain=$uname"
    Start-Sleep -Milliseconds 1500
    $tg = Get-Process -Name "Telegram" -ErrorAction SilentlyContinue | Where-Object {{ $_.MainWindowHandle -ne 0 }} | Select-Object -First 1
    if ($tg) {{ [WinFocus]::ForceForeground($tg.MainWindowHandle) }}
    Start-Sleep -Milliseconds 400
}} elseif ($contactName.Length -gt 0) {{
    [System.Windows.Forms.SendKeys]::SendWait("{{ESC}}{{ESC}}")
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait("^f")
    Start-Sleep -Milliseconds 350
    Set-Clipboard -Value $contactName
    [System.Windows.Forms.SendKeys]::SendWait("^v")
    Start-Sleep -Milliseconds 1100
    [System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
    Start-Sleep -Milliseconds 500
}}

Set-Clipboard -Value $msgText
Start-Sleep -Milliseconds 250
[System.Windows.Forms.SendKeys]::SendWait("^v")
Start-Sleep -Milliseconds 250
[System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
"""
    run_powershell(ps)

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
            automate_telegram(text, contact)
            self._headers()
            self.wfile.write(b'{"ok": true}')

        elif self.path == "/sms":
            phone = data.get("phone", "")
            text = data.get("text", "")
            uri = f"sms:{phone}?body={quote(text)}" if phone else f"sms:?body={quote(text)}"
            os.startfile(uri)
            self._headers()
            self.wfile.write(b'{"ok": true}')

if __name__ == "__main__":
    print("J.A.R.V.I.S. PC tizimi ishga tushdi: http://127.0.0.1:5050")
    webbrowser.open("http://127.0.0.1:5050")
    HTTPServer(("127.0.0.1", 5050), JarvisBridge).serve_forever()