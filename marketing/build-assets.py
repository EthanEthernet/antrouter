"""Builds AntRouter's marketing images: store art from marketing/studio.html and real gameplay screenshots.
Usage (from the repo folder):  python -I marketing/build-assets.py
Writes marketing/assets/. Needs Python Playwright with Chromium."""
import os, json, threading, http.server, functools, socketserver
from urllib.parse import quote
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

# name: (studio layout, css width, css height, scale)  -> output is width*scale x height*scale
ART = {
    'itch-cover-630x500': ('cover', 630, 500, 1), 'itch-cover-1260x1000': ('cover', 630, 500, 2),
    'hero-1920x1080': ('hero', 1920, 1080, 1), 'poster-2400x3600': ('poster', 1200, 1800, 2),
    'cws-small-tile-440x280': ('tile', 440, 280, 1), 'cws-marquee-1400x560': ('marquee', 1400, 560, 1),
}
# A save that shows the game mid-way: Lv3, some crumbs, gear and a scene on, ants in the belly, learned trails.
SAVE = {'prog': {'econ': 2, 'xp': 410, 'crumbs': 132, 'owned': ['bow', 'hat', 'bandana', 'night'], 'worn': {'bandana': True, 'night': True},
                 'badges': ['first', 'reroute', 'good', 'tri'], 'fams': ['Claude', 'GPT', 'Gemini'], 'routes': 14, 'qdone': 6, 'laps': 9,
                 'quests': [{'id': 'r5', 'n': 2}, {'id': 'c1', 'n': 0}, {'id': 's1', 'n': 0}]},
        'belly': {'Claude': 7, 'GPT': 4, 'Gemini': 5},
        'bias': {'code:medium': {'opus': 0.11, 'sonnet': -0.04}, 'fact:easy': {'gflash': 0.08}, 'creative:medium': {'sonnet': 0.03}}}
TOP = dict(SAVE, prog=dict(SAVE['prog'], xp=640, crumbs=96, owned=['bow', 'hat', 'bandana', 'night', 'shades', 'desert', 'campus', 'grad'],
                           worn={'campus': True, 'grad': True, 'bandana': True}))

def seed(pg, save, theme='light'):
    pg.goto(BASE + 'index.html')
    pg.evaluate('([s,t])=>{localStorage.clear();for(const k in s)localStorage.setItem("antrouter:"+k,JSON.stringify(s[k]));localStorage.setItem("antrouter:theme",JSON.stringify(t))}', [save, theme])
    pg.reload(); pg.wait_for_timeout(500)

def start(pg):
    pg.click('#launchStart'); pg.wait_for_timeout(900)

def route(pg, text):
    pg.fill('#prompt', text); pg.click('#go'); pg.wait_for_timeout(5200)

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (layout, w, h, scale) in ART.items():
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=scale)
        pg.goto(BASE + 'marketing/studio.html?a=' + layout); pg.wait_for_selector('body[data-ready]'); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('art', name)

    # Real gameplay screenshots, 1280 x 800 (itch.io and Chrome Web Store both accept this size).
    def shot(name, fn, vw=(1280, 800), save=SAVE, theme='light'):
        pg = b.new_page(viewport={'width': vw[0], 'height': vw[1]}, reduced_motion='reduce')
        seed(pg, save, theme); fn(pg); pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('shot', name)

    shot('screen-1-title', lambda pg: None, theme='dark')
    def pick(pg):
        start(pg); route(pg, 'Fix this off-by-one bug in my Python loop'); pg.mouse.move(5, 5)
    shot('screen-2-pick', pick)
    def adapter(pg):
        start(pg); pg.click('#plat button:has-text("Claude")')
        route(pg, 'CRITICAL: You MUST list the main points of this article for my study notes.\n\n' +
              'Social media has changed how teenagers sleep. Phones stay on the nightstand, notifications arrive after midnight, and the feed never ends. '
              'Surveys of high-school students keep finding that heavy evening phone use goes with shorter and later sleep, and that the students who keep '
              'phones out of the bedroom report more rest. Schools are starting to notice the effect on first-period attendance.')
        pg.click('details.adapt summary'); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelector('details.adapt').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    shot('screen-3-adapter', adapter, theme='dark')
    def trails(pg):
        start(pg); route(pg, "What's the capital of Australia?"); pg.click('#tab-trails'); pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0, document.querySelector('.tabbar').getBoundingClientRect().top + scrollY - 20)"); pg.wait_for_timeout(300)
    shot('screen-4-trails', trails)
    def shop(pg):
        start(pg); pg.click('#tab-shop'); pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0, document.querySelector('.tabbar').getBoundingClientRect().top + scrollY - 20)"); pg.wait_for_timeout(300)
    shot('screen-5-shop', shop, save=TOP, theme='dark')
    def recap(pg):
        start(pg); route(pg, 'Write a short poem about finals week at UCI'); pg.click('#good'); pg.wait_for_timeout(1800)
        route(pg, 'Summarize this 20-page article into key points'); pg.click('#endBtn'); pg.wait_for_timeout(700)
    shot('screen-6-recap', recap)
    def popup(pg):
        # The whole popup at a glance: app picker, a prompt ready to route, and Mandu.
        pg.goto(BASE + 'index.html?popup'); pg.wait_for_timeout(600)
        pg.fill('#prompt', 'Compare fixed vs floating exchange rates for an emerging market, step by step'); pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(300)
    shot('popup-780x580', popup, vw=(780, 580))

    # Chrome Web Store screenshots: real screens on the brand background with one caption each.
    CWS = [('cws-screen-1', 'screen-2-pick', 'Mandu picks the best model and says why', 1000),
           ('cws-screen-2', 'popup-780x580', 'One click away in your Chrome toolbar', 860),
           ('cws-screen-3', 'screen-3-adapter', 'Suggestions that fit the model, with their sources', 1000),
           ('cws-screen-4', 'screen-5-shop', 'Level up, unlock tools, dress Mandu up', 1000)]
    for name, src, cap, iw in CWS:
        pg = b.new_page(viewport={'width': 1280, 'height': 800})
        pg.goto(BASE + f'marketing/studio.html?a=shot&img={quote("assets/" + src + ".png")}&cap={quote(cap)}&iw={iw}')
        pg.wait_for_selector('body[data-ready]'); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, name + '.png')); pg.close(); print('cws', name)
    b.close()
print('Done:', OUT)
