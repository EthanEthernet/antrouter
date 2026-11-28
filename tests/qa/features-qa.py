# Feature QA for AntRouter: the features browser-qa.py doesn't reach.
# Sound effects, music, Calm mode, the Lv4 priority dials, the prompt adapter panel and the theme switch.
# Run:  python tests/qa/features-qa.py [--browser=chromium|firefox|webkit] [--url=https://…/]
# Sound can't be heard in a test, so the effects check counts the notes the page asks Web Audio to play, and the
# music check reads the <audio> element's state.
import sys, os, tempfile, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OPT = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
ENGINE = OPT.get('browser', 'chromium')
if 'url' in OPT:
    BASE = OPT['url'].rstrip('/') + '/'
else:
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class S(socketserver.ThreadingTCPServer):
        daemon_threads = True
        def handle_error(self, *a): pass   # the browser closing a half-sent file (music) is not a failure
    srv = S(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
URL = BASE + 'index.html'
print('Engine:', ENGINE, '| Testing:', URL)
R = []

def rec(name, ok, detail=''):
    st = 'INFO' if ok is None else ('PASS' if ok else 'FAIL')
    detail = str(detail).encode('ascii', 'replace').decode()
    R.append(st); print(st, name, '|', detail, flush=True)

# Count every oscillator the page starts (each synthesized note is one).
COUNT_NOTES = """(()=>{window.__notes=0;const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
  const make=AC.prototype.createOscillator;AC.prototype.createOscillator=function(){window.__notes++;return make.apply(this,arguments)}})();"""

def page(b, prog=None):
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script(COUNT_NOTES)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL)
    if prog is not None:
        pg.evaluate('p=>localStorage.setItem("antrouter:prog",JSON.stringify(p))', prog); pg.reload()
    pg.wait_for_timeout(400)
    return ctx, pg, errs

def start(pg):
    pg.click('#launchStart'); pg.wait_for_timeout(800)

def route(pg, text, wait=4500):
    pg.fill('#prompt', text); pg.click('#go'); pg.wait_for_timeout(wait)

def set_range(pg, sel, v):
    pg.evaluate('([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}', [sel, v])

def safe(name, fn):
    try: fn()
    except Exception as e: rec(name + ' (script error)', False, str(e).splitlines()[0])

with sync_playwright() as p:
    b = getattr(p, ENGINE).launch()

    def sound():
        ctx, pg, errs = page(b); start(pg)
        if not pg.evaluate('!!(window.AudioContext||window.webkitAudioContext)'):
            # Playwright's WebKit build for Windows has no Web Audio (real Safari does). Check the page copes silently.
            route(pg, "What's the capital of Australia?")
            rec('Sound effects', None, 'this engine build has no Web Audio, so sound cannot be tested here')
            rec('No JS errors without Web Audio', not errs, '; '.join(errs[:3])); ctx.close(); return
        route(pg, "What's the capital of Australia?")
        n1 = pg.evaluate('window.__notes')
        rec('Sound effects play after the first click', n1 > 0, f'{n1} notes started')
        pg.click('#settingsBtn'); set_range(pg, '#setSfx', 0); pg.keyboard.press('Escape')
        route(pg, 'Write a haiku about rain')
        n2 = pg.evaluate('window.__notes')
        rec('Effects volume at 0 mutes every effect', n2 == n1, f'{n2 - n1} notes after muting')
        rec('No JS errors (sound)', not errs, '; '.join(errs[:3])); ctx.close()
    safe('Sound', sound)

    def music():
        ctx, pg, errs = page(b)
        pg.click('#launch [data-music]'); pg.wait_for_timeout(300)
        rec('Music button turns music on', 'on' in pg.inner_text('#launch [data-music]'), pg.inner_text('#launch [data-music]'))
        start(pg); pg.wait_for_timeout(1500)
        m = pg.evaluate('(()=>{const a=document.getElementById("bgMusic");return{paused:a.paused,t:a.currentTime,vol:a.volume,err:a.error&&a.error.code}})()')
        rec('Music plays after Start at the default 20% volume', not m['paused'] and m['t'] > 0 and abs(m['vol'] - 0.2) < 0.01 and not m['err'], str(m))
        pg.click('#endBtn'); pg.wait_for_timeout(400)
        rec('Music pauses on the exit screen', pg.evaluate('document.getElementById("bgMusic").paused'))
        pg.click('#exitResume'); pg.wait_for_timeout(600)
        rec('Keep playing resumes the music', not pg.evaluate('document.getElementById("bgMusic").paused'))
        pg.click('#settingsBtn'); set_range(pg, '#setMusic', 50); pg.keyboard.press('Escape'); pg.reload(); pg.wait_for_timeout(400)
        rec('Music volume is remembered after a reload', abs(pg.evaluate('document.getElementById("bgMusic").volume') - 0.5) < 0.01)
        rec('No JS errors (music)', not errs, '; '.join(errs[:3])); ctx.close()
    safe('Music', music)

    def calm():
        ctx, pg, errs = page(b); start(pg)
        pg.click('#settingsBtn'); pg.check('#setCalm'); pg.keyboard.press('Escape')
        rec('Calm mode switches on', pg.evaluate('document.documentElement.classList.contains("calm")'))
        route(pg, "What's the capital of Australia?", 6000)
        rec('Calm mode hides the badge pop-up', 'on' not in (pg.get_attribute('#toast', 'class') or ''), 'toast: ' + pg.inner_text('#toast'))
        # Calm mode still plays the route animation (trail, gulp, a happy moment), then holds still: about 7 s in Chromium.
        settled_at = None
        for i in range(24):
            f1 = pg.inner_html('#screen'); pg.wait_for_timeout(500)
            if pg.inner_html('#screen') == f1: settled_at = 6 + i * 0.5; break
        pg.wait_for_timeout(2000)
        still = settled_at is not None and pg.inner_html('#screen') == f1
        rec('Calm mode: Mandu holds still after the route animation', still, f'settled about {settled_at}s after the route' if settled_at else 'never settled within 18 s')
        pg.click('body', position={'x': 5, 'y': 5}); pg.keyboard.type('zot'); pg.wait_for_timeout(300)
        rec('Calm mode: typing zot does nothing', 'zot' not in pg.inner_text('#status'), pg.inner_text('#status'))
        pg.click('#settingsBtn'); pg.uncheck('#setCalm'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        f1 = pg.inner_html('#screen'); pg.wait_for_timeout(800); f2 = pg.inner_html('#screen')
        rec('Calm mode off: Mandu moves again', f1 != f2)
        rec('No JS errors (calm)', not errs, '; '.join(errs[:3])); ctx.close()
    safe('Calm', calm)

    def dials():
        ctx, pg, errs = page(b); start(pg)
        rec('Dials are hidden before Lv4', pg.is_hidden('#dials')); ctx.close()
        ctx, pg, errs = page(b, {'econ': 2, 'xp': 650}); start(pg)
        rec('Dials show at Lv4 Trailblazer', pg.is_visible('#dials'))
        hard = 'Design the database schema for a ride-share app, handle edge cases'
        route(pg, hard); default = pg.inner_text('#result h3').strip()
        for k, v in (('Q', 0), ('S', 0), ('C', 10)): set_range(pg, '#dial' + k, v)
        route(pg, hard); cheap = pg.inner_text('#result h3').strip()
        rec('Turning the dials to cost only changes the pick', default == 'Claude Opus' and cheap == 'Gemini Flash', f'default dials: {default}; cost only: {cheap}')
        pg.reload(); pg.wait_for_timeout(400); start(pg)
        rec('Dial settings are remembered after a reload', pg.input_value('#dialC') == '10' and pg.input_value('#dialQ') == '0')
        rec('No JS errors (dials)', not errs, '; '.join(errs[:3])); ctx.close()
    safe('Dials', dials)

    def adapter():
        ctx, pg, errs = page(b); start(pg)
        pg.click('#plat button:has-text("Claude")')
        route(pg, 'CRITICAL: You MUST explain why this fails.')
        rec('Adapter panel suggests a tweak for Claude', 'Mandu suggests 1 tweak for Claude' in pg.inner_text('#result'))
        href = lambda: pg.get_attribute('#openLink', 'href')
        rec('Open in sends the original by default', 'CRITICAL' in href(), href()[:70])
        pg.click('details.adapt summary'); pg.click('#useAdapted'); pg.wait_for_timeout(200)
        rec('Use suggested prompt changes what Open in sends', 'You%20must' in href() and 'CRITICAL' not in href(), href()[:70])
        pg.click('#editAdapted'); pg.fill('#adaptEdit', 'My own version'); pg.wait_for_timeout(200)
        rec('An edited prompt is what Open in sends', 'My%20own%20version' in href() and 'edited prompt' in pg.inner_text('.adapt-state'), href()[:70])
        pg.click('#useOriginal'); pg.wait_for_timeout(200)
        rec('Send my original goes back to the original', 'CRITICAL' in href(), href()[:70])
        with ctx.expect_page() as popup: pg.click('#openLink')
        popup.value.close(); pg.click('#tab-trails'); pg.wait_for_timeout(200)
        stats = pg.inner_text('#adapterStats')
        rec('Trails tab counts the choice (1 suggested, 1 sent as the original)', stats.startswith('1 suggested') and '1 sent as the original' in stats, stats)
        pg.click('#tab-route'); pg.click('#settingsBtn'); pg.uncheck('#setAdapt'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        rec('Turning suggestions off hides the panel', pg.locator('details.adapt').count() == 0)
        rec('No JS errors (adapter)', not errs, '; '.join(errs[:3])); ctx.close()
    safe('Adapter', adapter)

    def theme():
        ctx, pg, errs = page(b); start(pg)
        pg.click('[data-theme-choice="dark"]'); pg.reload(); pg.wait_for_timeout(400)
        rec('Dark theme is remembered after a reload', pg.get_attribute('html', 'data-theme') == 'dark')
        pg.click('#launchStart'); pg.wait_for_timeout(600); pg.click('[data-theme-choice="system"]')
        rec('System theme clears the override', pg.get_attribute('html', 'data-theme') is None)
        ctx.close()
    safe('Theme', theme)
    b.close()
print(f"\n{R.count('PASS')} pass, {R.count('FAIL')} fail, {R.count('INFO')} info")
