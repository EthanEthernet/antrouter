"""Records AntRouter's two marketing videos as WebM (VP8, 1280 x 720, silent):
  marketing/assets/trailer.webm   about 40 s promotional trailer (marketing/trailer.html)
  marketing/assets/gameplay.webm  about 75 s of unedited play in the real game
Usage (from the repo folder):  python -I marketing/record-videos.py
To add music, lay "Carefree" by Kevin MacLeod (Carefree.mp3, CC BY 4.0, credit incompetech.com) under it in any editor."""
import os, glob, subprocess, tempfile, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'marketing', 'assets'); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    def handle_error(self, *a): pass
srv = S(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
SIZE = {'width': 1280, 'height': 720}
TRIM = 0.6   # seconds of blank lead-in before the first paint

def record(b, name, play):
    tmp = tempfile.mkdtemp(prefix='antrouter-video-')
    ctx = b.new_context(viewport=SIZE, record_video_dir=tmp, record_video_size=SIZE)
    # Open in… links would leave the game; keep the recording on AntRouter.
    ctx.route('**/*', lambda r: r.abort() if any(h in r.request.url for h in ['claude.ai', 'chatgpt.com', 'gemini.google.com']) else r.continue_())
    pg = ctx.new_page(); play(pg); ctx.close()
    src = glob.glob(os.path.join(tmp, '*.webm'))[0]; dst = os.path.join(OUT, name + '.webm')
    # Drop the blank frames before the first paint and re-encode at a steady bitrate (Playwright's own ffmpeg, VP8).
    ff = glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'ms-playwright', 'ffmpeg-*', 'ffmpeg-win64.exe'))[0]
    subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(TRIM), '-i', src, '-c:v', 'libvpx', '-b:v', '1600k',
                    '-qmin', '4', '-qmax', '30', '-auto-alt-ref', '0', dst], check=True)
    print(name, os.path.getsize(dst) // 1024, 'KB')

def trailer(pg):
    pg.goto(BASE + 'marketing/trailer.html'); pg.wait_for_function('window.__done === true', timeout=90000); pg.wait_for_timeout(300)

def gameplay(pg):
    # Seed a mid-game save before the first paint, so the video opens on the title screen with no reload flash.
    pg.add_init_script('if(!sessionStorage.getItem("seeded")){sessionStorage.setItem("seeded","1");localStorage.clear();const s={prog:{econ:2,xp:300,crumbs:190,owned:["hat"],worn:{hat:true},badges:["first","tri"],fams:["Claude","GPT","Gemini"],routes:9,laps:5,qdone:4,quests:[{id:"rr1",n:0},{id:"g1",n:0},{id:"o1",n:0}]},belly:{Claude:4,GPT:2,Gemini:3}};for(const k in s)localStorage.setItem("antrouter:"+k,JSON.stringify(s[k]))}')
    pg.goto(BASE + 'index.html'); pg.wait_for_timeout(2500)                 # title screen
    pg.click('#launchStart'); pg.wait_for_timeout(1200)
    def ask(text, extra=1800):
        pg.click('#prompt'); pg.keyboard.press('Control+a'); pg.keyboard.type(text, delay=45); pg.wait_for_timeout(400)
        pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(5200 + extra)
    ask('Fix this off-by-one bug in my Python loop')                         # a pick, its reason and confidence
    pg.click('#good'); pg.wait_for_timeout(2600)                             # agree: Good route
    ask("What's the capital of Australia?")
    pg.click('#result .chip[data-id="haiku"]'); pg.wait_for_timeout(3200)  # disagree: reroute
    pg.click('#tab-trails'); pg.wait_for_timeout(3000)                       # what Mandu learned
    pg.click('#plat button:has-text("Claude")'); pg.wait_for_timeout(800)   # route inside one app
    ask('CRITICAL: You MUST explain why my Python loop never ends. Think step by step.', 600)
    pg.click('details.adapt summary'); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('details.adapt').scrollIntoView({block:'center',behavior:'smooth'})"); pg.wait_for_timeout(3800)
    pg.click('#useAdapted'); pg.wait_for_timeout(2400)                       # take the suggestion
    pg.click('#tab-shop'); pg.wait_for_timeout(800)
    pg.evaluate("window.scrollTo({top:document.querySelector('.tabbar').getBoundingClientRect().top+scrollY-20,behavior:'smooth'})"); pg.wait_for_timeout(1400)
    pg.click('[data-buy="night"]'); pg.wait_for_timeout(3600)               # buy a scene
    pg.click('#tab-progress'); pg.wait_for_timeout(3000)
    pg.click('#zot'); pg.wait_for_timeout(3600)
    pg.evaluate('window.scrollTo({top:0,behavior:"smooth"})'); pg.wait_for_timeout(800)
    pg.click('#endBtn'); pg.wait_for_timeout(4500)                           # session recap

with sync_playwright() as p:
    b = p.chromium.launch()
    import sys
    which = sys.argv[1:] or ['trailer', 'gameplay']   # e.g. python -I marketing/record-videos.py trailer
    if 'trailer' in which: record(b, 'trailer', trailer)
    if 'gameplay' in which: record(b, 'gameplay', gameplay)
    b.close()
