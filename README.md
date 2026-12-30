<p align="center"><img src=".github/images/logo.png" width="160" alt=""></p>

# logowright

An agent plugin that gives every repo or project a logo, a favicon and, for plugins, an icon. It looks for art you already have before drawing anything new. It renders candidates on your own ComfyUI, shows each one at 32 px so you pick one that still reads small, then writes the files and a recipe so the result can be made again.

Works with any agent that loads skills: Claude Code, Copilot, Codex, Cursor, Gemini CLI.

## What it writes

| File | What |
|---|---|
| `.github/images/logo.png` | 512x512, square, no text |
| `.github/images/favicon.ico` | 16, 32 and 48 px |
| `.claude-plugin/icon.png` | the logo, for plugin repos (an existing icon is kept) |
| `.github/images/images.recipe.json` | prompt, seed and model, or the art it was exported from |

## The CLI

`skills/logowright/scripts/lw.py` uses the standard library, plus Pillow for images (`pip install pillow`).

```
python lw.py find owner/repo            # existing logo/icon art? exit 0 = yes, export it
python lw.py prompt --subject "a vintage microphone with sound waves" --colors "teal and orange"
python lw.py render --name sfx --subject "..." --colors "..." --host http://127.0.0.1:8188 --out cands
python lw.py sheet cands/*.png --out sheet.png
python lw.py install cands/sfx_22.png --repo . --prompt "..." --seed 22
python lw.py vector cands/sfx_22.png --repo .   # optional logo.svg (vtracer; --engine unlimited-svg on a GPU)
python lw.py check --repo .
```

`render` needs a ComfyUI server with Z-Image Turbo (`z_image_turbo_bf16.safetensors`, `qwen_3_4b.safetensors`, `ae.safetensors`). Any other way of making a square image works too: hand it to `install`.

## Install

Claude Code:

```
/plugin marketplace add m4bwav/logowright
/plugin install logowright@logowright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/logowright`.

Other agents: copy `skills/logowright` into your agent's skills folder.

## Not for

Full brand kits (colors, type, voice): use brandwright. Banners and social previews are a separate job.

## License

MIT
