# Fay Studios for Solar — landing page

Live: https://solar.faymousaisida.com

Static site (no build step). `index.html` is generated from the Claude Design canvas source by `build.py` (kept in the handoff package): Preact + htm render the page, fonts and images are self-hosted.

- `assets/` — photos, appliance images, share image (`og.jpg`)
- `fonts/` — Space Grotesk + Inter (woff2)
- `vendor/` — htm + Preact standalone build
- `vercel.json` — caching headers

All calls to action open WhatsApp: +234 810 478 7081.

## Updating the site

1. Edit the design on the Claude Design canvas ("Fay Studios for Solar — Landing Page V3"), keep it private while editing.
2. Save the canvas's `project/Main.dc.html` over `source/Main.dc.html`.
3. In `source/`: `npm i htm@3 preact@10 @fontsource/space-grotesk@5 @fontsource/inter@5`, then
   `python3 build.py Main.dc.html <folder with the images> ../ https://solar.faymousaisida.com`
   (new canvas images must be added to the BLOBS map in build.py and to `assets/`).
4. Commit and push to `main`; Vercel deploys automatically.

`source/` and this README are excluded from the deployed site by `.vercelignore`.
