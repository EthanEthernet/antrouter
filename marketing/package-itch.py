"""Zips the playable website for an itch.io HTML5 upload: dist/antrouter-itch-html5.zip (index.html at the root).
Unlike tools/package-extension.ps1 it keeps extension.html and its demo video, which the game's header links to.
Usage (from the repo folder):  python -I marketing/package-itch.py"""
import os, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FILES = ['index.html', 'extension.html', 'manifest.json', 'RULEBOOK.md', 'Carefree.mp3', 'media/extension-demo.mp4', 'media/extension-demo-poster.jpg']
DIRS = ['css', 'src', 'icons']
out = os.path.join(ROOT, 'dist', 'antrouter-itch-html5.zip'); os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in FILES: z.write(os.path.join(ROOT, f), f)
    for d in DIRS:
        for folder, _, names in os.walk(os.path.join(ROOT, d)):
            for n in names:
                full = os.path.join(folder, n); z.write(full, os.path.relpath(full, ROOT).replace(os.sep, '/'))
print(out, os.path.getsize(out) // 1024, 'KB,', len(zipfile.ZipFile(out).namelist()), 'files')
