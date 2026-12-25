# Motion graphics

The website only needs the finished files in `static/motion/` and `static/video/`. You need this
folder only to change the animations.

| Source | Made with | Finished file |
|---|---|---|
| `hero.jsx` | react-three-fiber (MIT) | `static/motion/hero.js` (not used now: `static/js/liquid.js` draws the background) |
| `party.js` | pixelfx (MIT) | `static/motion/party.js` |
| `tutorials.js` | pixelfx (MIT) and `static/js/dots.js` | `static/video/tutorial-*.mp4` (pictures: `make_tutorials.cjs`, video: `join_tutorials.py`) |
| `how_it_works.py` | Manim (MIT) | `static/video/how-it-works.mp4` |

To rebuild the two scripts, run this in a copy of this folder outside OneDrive:

```
npm install react react-dom three @react-three/fiber esbuild github:patch-gg/pixelfx
npx esbuild hero.jsx party.js --bundle --minify --format=iife --define:process.env.NODE_ENV='"production"' --outdir=out
```

To rebuild the clip: `manim -qh how_it_works.py HowItWorks`

To rebuild the four tutorial videos, with Chrome installed (change the scenes in `tutorials.js`):

```
npm install puppeteer-core
npx esbuild tutorials.js --bundle --format=iife --outfile=out/tutorials.js
node make_tutorials.cjs out/tutorials.js <project>/static/js/dots.js pictures
pip install av
python join_tutorials.py pictures <project>/static/video
```
