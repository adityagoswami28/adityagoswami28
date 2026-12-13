# How the profile pictures are made

Every picture in `../assets` is cut from the website's own built pages (`~/projects/itsadityagoswami/built`), so fonts, colors and doodles match the site exactly.

1. `uv run build.py` writes `profile.html`: the site's blocks, trimmed and reworded for GitHub.
2. `source env.sh && node shoot.mjs` screenshots each panel, light and dark, into `../assets/*.png`.
3. Convert to WebP: `cd ../assets && for f in *.png; do ffmpeg -loglevel error -y -i $f -c:v libwebp -quality 88 ${f%.png}.webp; done && rm *.png`

`env.sh` points Chromium at a few libraries the server lacks (downloaded with `apt-get download`, no root). If they are gone, download them again: libatk1.0-0t64 libatk-bridge2.0-0t64 libxcomposite1 libxdamage1 libgbm1 libasound2t64 libatspi2.0-0t64 libxres1.
