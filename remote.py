"""Phone remote for TV Home. Run: python remote.py"""
import secrets
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

import pyautogui

pyautogui.PAUSE = 0  # no delay between mouse moves
pyautogui.FAILSAFE = False  # let the pointer reach screen corners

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
.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
button{height:80px;border:0;border-radius:16px;background:#2f2a58;color:#fff;font-size:1.2rem;touch-action:manipulation}
button:active{background:#6b5fc0}
#pad{height:220px;margin-bottom:12px;border-radius:16px;background:#1d2344;color:#aaa6c8;display:flex;align-items:center;justify-content:center;touch-action:none;user-select:none}
</style>
<div id="pad">Slide to move, tap to click</div>
<div class="keys">
<button data-k="home">Home</button><button data-k="up">&#9650;</button><button data-k="back">Back</button>
<button data-k="left">&#9664;</button><button data-k="ok">OK</button><button data-k="right">&#9654;</button>
<button data-k="close">Close</button><button data-k="down">&#9660;</button><button data-k="play">Play</button>
<button data-k="quieter">Vol -</button><button data-k="mute">Mute</button><button data-k="louder">Vol +</button>
<button data-k="scrollup">Scroll up</button><button data-k="click">Click</button><button data-k="scrolldown">Scroll down</button>
</div>
<script>
document.querySelectorAll("button").forEach(b =>
  b.onclick = () => send(b.dataset.k));

function send(action) {
  return fetch(location.pathname + "/" + action, {method: "POST"});
}

const pad = document.getElementById("pad");
let x, y, dx = 0, dy = 0, travelled = 0, busy = false;
pad.onpointerdown = e => { x = e.clientX; y = e.clientY; travelled = 0; pad.setPointerCapture(e.pointerId); };
pad.onpointermove = e => {
  if (!pad.hasPointerCapture(e.pointerId)) return;
  dx += e.clientX - x; dy += e.clientY - y;
  travelled += Math.abs(e.clientX - x) + Math.abs(e.clientY - y);
  x = e.clientX; y = e.clientY;
  flush();
};
pad.onpointerup = () => { if (travelled < 8) send("click"); };

async function flush() {
  if (busy) return;  // one request at a time keeps the pointer smooth
  busy = true;
  while (dx || dy) {
    const move = `move/${Math.round(dx * 2)}/${Math.round(dy * 2)}`;
    dx = dy = 0;
    await send(move).catch(() => {});
  }
  busy = false;
}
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
        parts = rest.split("/")
        if rest in KEYS:
            pyautogui.hotkey(*KEYS[rest])
        elif rest == "click":
            pyautogui.click()
        elif rest in ("scrollup", "scrolldown"):
            pyautogui.scroll(400 if rest == "scrollup" else -400)
        elif len(parts) == 3 and parts[0] == "move":
            try:
                pyautogui.moveRel(int(parts[1]), int(parts[2]))
            except ValueError:
                self.send_error(400)
                return
        else:
            self.send_error(404)
            return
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
