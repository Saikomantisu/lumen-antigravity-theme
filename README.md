# Lumen

A paired **Dark + Light** UI theme plugin for **Google Antigravity** featuring `8×8` Bayer ordered-dither aurora and starfield/sparkle wallpapers with opaque cards and popovers.

![Lumen dark preview](./preview-dark.jpg)

![Lumen light preview](./preview-light.jpg)

## What's included

- `plugin.json` — Plugin manifest (`lumen`, v1.0.0)
- `themes/lumen.json` — **Dark** mode (`label: "Lumen"`)
  - `background`: `#000000` · `foreground`: `#f0eeff` · `card`: `#120e2a` · `primary`: `#3d8bff`
  - `assets/home-astro.png` (`opacity: 1` on Home, `0.28` across Chat)
- `themes/lumen-light.json` — **Light** mode (`label: "Lumen"`)
  - `background`: `#f4f6fc` · `foreground`: `#141226` · `card`: `#ffffff` · `primary`: `#3b4fe4`
  - `assets/home-astro-light.png` (`opacity: 1` on Home, `0.28` across Chat)
- `scripts/generate_dark.py` — Standalone generator for `assets/home-astro.png`
- `scripts/generate_light.py` — Standalone generator for `assets/home-astro-light.png`

## Regenerate wallpapers

Both scripts use Python 3 stdlib + ImageMagick (`magick`):

```bash
python3 scripts/generate_dark.py
python3 scripts/generate_light.py
```

## Install

1. Clone this repository into your Antigravity plugins directory:

   ```bash
   git clone https://github.com/Saikomantisu/lumen-antigravity-theme.git ~/.gemini/config/plugins/lumen
   ```

2. Open **Customizations → Plugins → Lumen** and click **Apply** under **Themes** (or select **Lumen** under **Settings → Appearance → Preset** in Dark or Light mode).
