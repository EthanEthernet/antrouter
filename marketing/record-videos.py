"""Records AntRouter's two marketing videos as MP4 (H.264 + AAC, 1280 x 720) with music:
  marketing/assets/trailer.mp4   about 36 s promotional trailer (marketing/trailer.html)
  marketing/assets/gameplay.mp4  about 73 s of unedited play in the real game
Usage (from the repo folder):  python -I marketing/record-videos.py [trailer] [gameplay]
Two steps per video: Playwright records the page silently (dist/video/<name>-silent.webm), then Chromium plays that
recording beside the game's music, "Carefree" by Kevin MacLeod (Carefree.mp3, CC BY 4.0, incompetech.com), and its
built-in MediaRecorder writes both into one MP4. No extra software needed."""
import os, sys, time, glob, subprocess, tempfile, threading, http.server, functools, socketserver
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'marketing', 'assets'); os.makedirs(OUT, exist_ok=True)
WORK = os.path.join(ROOT, 'dist', 'video'); os.makedirs(WORK, exist_ok=True)   # silent intermediates (dist/ is gitignored)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    def handle_error(self, *a): pass
srv = S(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/'
SIZE = {'width': 1280, 'height': 720}
MUSIC = {'trailer': 0.55, 'gameplay': 0.32}   # music volume per video (0..1); quieter under the long gameplay video
MIME = 'video/mp4;codecs=avc1.640028,mp4a.40.2'   # H.264 High 4.0 + AAC-LC: plays on YouTube, itch.io, phones, editors

def record(b, name, play):
    tmp = tempfile.mkdtemp(prefix='antrouter-video-')
    ctx = b.new_context(viewport=SIZE, record_video_dir=tmp, record_video_size=SIZE)
    # Open in… links would leave the game; keep the recording on AntRouter.
    ctx.route('**/*', lambda r: r.abort() if any(h in r.request.url for h in ['claude.ai', 'chatgpt.com', 'gemini.google.com']) else r.continue_())
    # The video starts with the page; play() returns the moment the content is painted, and everything before it is cut.
    pg = ctx.new_page(); t0 = time.time(); trim = max(0.0, play(pg) - t0); ctx.close()
    src = glob.glob(os.path.join(tmp, '*.webm'))[0]; dst = os.path.join(WORK, name + '-silent.webm')
    # Drop the blank frames before the first paint and re-encode at a high bitrate (Playwright's own ffmpeg, VP8).
    ff = glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'ms-playwright', 'ffmpeg-*', 'ffmpeg-win64.exe'))[0]
    subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{trim:.2f}', '-i', src, '-c:v', 'libvpx', '-b:v', '5M',
                    '-qmin', '2', '-qmax', '16', '-auto-alt-ref', '0', dst], check=True)
    print(name, 'recorded, trimmed', round(trim, 2), 's of lead-in,', os.path.getsize(dst) // 1024, 'KB')

# Plays the silent recording and the music together in the page and records both tracks into one MP4.
MUX_JS = """async ({video, music, vol, mime}) => {
  const v = document.createElement('video'); v.src = video; v.muted = true; v.playsInline = true; document.body.appendChild(v);
  const a = new Audio(music); a.loop = true;
  await Promise.all([new Promise(r => v.addEventListener('canplaythrough', r, {once: true})),
                     new Promise(r => a.addEventListener('canplaythrough', r, {once: true}))]);
  const ac = new AudioContext(), gain = ac.createGain(), dest = ac.createMediaStreamDestination();
  ac.createMediaElementSource(a).connect(gain); gain.connect(dest);
  const vs = v.captureStream();
  const stream = new MediaStream([...vs.getVideoTracks(), ...dest.stream.getAudioTracks()]);
  // A keyframe every second so players can seek anywhere.
  const rec = new MediaRecorder(stream, {mimeType: mime, videoBitsPerSecond: 4500000, audioBitsPerSecond: 160000, videoKeyFrameIntervalDuration: 1000});
  const chunks = []; rec.ondataavailable = e => e.data.size && chunks.push(e.data);
  // Fades follow the video's own clock: 1 s in from the first frame, 2 s out before the last.
  const d = v.duration; gain.gain.value = 0;
  const fade = setInterval(() => { const t = v.currentTime, k = Math.max(0, Math.min(1, t / 1, (d - t) / 2));
    gain.gain.setTargetAtTime(vol * k, ac.currentTime, 0.04) }, 40);
  rec.start(500); await Promise.all([v.play(), a.play()]);
  await new Promise(r => v.addEventListener('ended', r, {once: true}));
  await new Promise(r => setTimeout(r, 700));   // the audio track starts a little late; let the fade-out finish
  rec.stop(); await new Promise(r => rec.addEventListener('stop', r, {once: true})); a.pause(); clearInterval(fade);
  const blob = new Blob(chunks, {type: 'video/mp4'}), link = document.createElement('a');
  link.href = URL.createObjectURL(blob); link.download = 'out.mp4'; document.body.appendChild(link); link.click();
  return {seconds: d, bytes: blob.size}; }"""

def add_music(name):
    b = sync.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(accept_downloads=True); pg.goto(BASE + 'marketing/README.md')   # any same-origin page
    with pg.expect_download(timeout=240000) as dl:
        info = pg.evaluate(MUX_JS, {'video': f'/dist/video/{name}-silent.webm', 'music': '/Carefree.mp3', 'vol': MUSIC[name], 'mime': MIME})
    dst = os.path.join(OUT, name + '.mp4'); dl.value.save_as(dst); b.close()
    tracks, secs = fix_mp4.fix(dst)   # Chrome's fragmented MP4 says it lasts a few seconds; write the real length
    print(name, 'with music,', secs, 's (tracks', tracks, '),', os.path.getsize(dst) // 1024, 'KB')

def trailer(pg):
    pg.goto(BASE + 'marketing/trailer.html?hold'); pg.wait_for_function('window.__held === true', timeout=60000)
    pg.wait_for_timeout(300); start = time.time(); pg.evaluate('window.__go()')
    pg.wait_for_function('window.__done === true', timeout=90000); pg.wait_for_timeout(300)
    return start

def gameplay(pg):
    # Seed a mid-game save before the first paint, so the video opens on the title screen with no reload flash.
    pg.add_init_script('if(!sessionStorage.getItem("seeded")){sessionStorage.setItem("seeded","1");localStorage.clear();const s={prog:{econ:2,xp:300,crumbs:190,owned:["hat"],worn:{hat:true},badges:["first","tri"],fams:["Claude","GPT","Gemini"],routes:9,laps:5,qdone:4,quests:[{id:"rr1",n:0},{id:"g1",n:0},{id:"o1",n:0}]},belly:{Claude:4,GPT:2,Gemini:3}};for(const k in s)localStorage.setItem("antrouter:"+k,JSON.stringify(s[k]))}')
    pg.goto(BASE + 'index.html'); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready.then(()=>1)')
    pg.wait_for_timeout(300); start = time.time(); pg.wait_for_timeout(2500)   # title screen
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
    return start

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fix_mp4
with sync_playwright() as sync:
    which = [w for w in sys.argv[1:] if w in ('trailer', 'gameplay')] or ['trailer', 'gameplay']
    if 'music' not in sys.argv[1:]:   # "music": only re-mix the music onto the existing silent recordings
        b = sync.chromium.launch()
        for name in which: record(b, name, trailer if name == 'trailer' else gameplay)
        b.close()
    for name in which: add_music(name)
