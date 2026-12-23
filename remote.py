"""Phone remote for TV Home. Run: python remote.py"""
import secrets
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

import pyautogui

PORT = 8000
PIN = str(secrets.randbelow(9000) + 1000)  # new code on every start

KEYS = {
    "up": ["up"], "down": ["down"], "left": ["left"], "right": ["right"],
    "ok": ["enter"], "back": ["alt", "left"], "home": ["alt", "home"],
    "close": ["esc"], "play": ["space"], "louder": ["volumeup"],
    "quieter": ["volumedown"], "mute": ["volumemute"],
}

PAGE = """<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TV Remote</title>
<style>
body{margin:0;padding:20px;background:#10152b;font-family:sans-serif}
div{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
button{height:80px;border:0;border-radius:16px;background:#2f2a58;color:#fff;font-size:1.2rem;touch-action:manipulation}
button:active{background:#6b5fc0}
</style>
<div>
<button data-k="home">Home</button><button data-k="up">&#9650;</button><button data-k="back">Back</button>
<button data-k="left">&#9664;</button><button data-k="ok">OK</button><button data-k="right">&#9654;</button>
<button data-k="close">Close</button><button data-k="down">&#9660;</button><button data-k="play">Play</button>
<button data-k="quieter">Vol -</button><button data-k="mute">Mute</button><button data-k="louder">Vol +</button>
</div>
<script>
document.querySelectorAll("button").forEach(b =>
  b.onclick = () => fetch(location.pathname + "/" + b.dataset.k, {method: "POST"}));
</script>"""


class Remote(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != f"/{PIN}":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.encode())

    def do_POST(self):
        _, _, rest = self.path.partition(f"/{PIN}/")
        if rest not in KEYS:
            self.send_error(404)
            return
        pyautogui.hotkey(*KEYS[rest])
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


def local_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    print(f"On your phone, open: http://{local_ip()}:{PORT}/{PIN}")
    print("Press Ctrl+C to stop.")
    HTTPServer(("0.0.0.0", PORT), Remote).serve_forever()
