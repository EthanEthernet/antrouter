# AntRouter marketing materials

Store art, screenshots, videos and copy for the itch.io page and the Chrome Web Store. All text is in [COPY.md](COPY.md).

| File (in `assets/`) | Size | Use |
| --- | --- | --- |
| `itch-cover-630x500.png`, `itch-cover-1260x1000.png` | 630 x 500, 2x | itch.io cover image |
| `screen-1-title.png` to `screen-6-recap.png` | 1280 x 800 | itch.io screenshots (real game, live build) |
| `gameplay.mp4` | 1280 x 720, 72 s, music | itch.io gameplay video (unedited play) |
| `trailer.mp4` | 1280 x 720, 35 s, music | Promotional video; Chrome Web Store promo video |
| `poster-2400x3600.png` | 2400 x 3600 | Poster (24 x 36 in at 100 dpi, 16 x 24 in at 150 dpi) |
| `hero-1920x1080.png` | 1920 x 1080 | Hero image: website header, banners, video thumbnail |
| `cws-screen-1.png` to `cws-screen-4.png` | 1280 x 800 | Chrome Web Store screenshots, captioned |
| `cws-small-tile-440x280.png` | 440 x 280 | Chrome Web Store small promo tile |
| `cws-marquee-1400x560.png` | 1400 x 560 | Chrome Web Store marquee |
| `popup-780x580.png` | 780 x 580 | The extension popup on its own |

Mandu in every image is drawn by the game's own renderer (`src/mandu.js`), and every screenshot and gameplay shot is the real game.

## Rebuild

From the repo folder, with Python Playwright and Chromium installed:

```
python -I marketing/build-assets.py     # images: studio.html compositions and game screenshots
python -I marketing/record-videos.py    # trailer.mp4 and gameplay.mp4 (H.264 + AAC, with music)
python -I marketing/package-itch.py     # dist/antrouter-itch-html5.zip for the itch.io HTML5 upload
```

Both videos carry "Carefree" by Kevin MacLeod (`Carefree.mp3`, CC BY 4.0, credit incompetech.com). `record-videos.py` records the page silently, mixes the music in with Chromium's built-in MediaRecorder, and `fix_mp4.py` rewrites Chrome's fragmented MP4 as a standard one (real duration, seekable). `python -I marketing/record-videos.py music` re-mixes without re-recording.
