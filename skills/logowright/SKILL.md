---
name: logowright
description: "Make and manage logos, favicons and plugin icons for repos and projects: find existing art first, write a flat-icon prompt, render candidates on a local ComfyUI host, pick from a contact sheet with 32 px copies, install logo.png, favicon.ico, icon.png and a recipe, check a repo. Bundled lw.py. Use on 'make a logo for this repo', 'add a favicon', 'give this plugin an icon', 'does this repo have a logo', 'roll logos out across my repos'. Not for full brand kits (brandwright) or banners."
---

# logowright

One square logo per project, kept in `.github/images/`:

| File | What |
|---|---|
| `logo.png` | 512x512, square, no text, reads at 32 px |
| `favicon.ico` | 16/32/48 from the logo |
| `.claude-plugin/icon.png` | the logo again, for plugin repos |
| `logo.svg` | optional vector copy (`lw.py vector`) |
| `images.recipe.json` | prompt, seed, model, or the art it was exported from |

`lw.py` is at `scripts/lw.py` beside this file. Run it by absolute path.

## Steps

1. **Find existing art first.** `python lw.py find <folder or owner/repo>`. Exit 0 means art exists: export it with `install <file> --exported <path>` and stop. Never draw over a logo someone made. Skip repos another person is changing right now.
2. **Write the prompt** from the README: one object that says what the project does, two colors from its banner if it has one. A favicon's colors must match the color scheme of the site or page that shows it (its accent and background, light and dark); never pick a color the page does not use. `python lw.py prompt --subject "an open book with a small sword" --colors "royal blue and gold"`.
3. **Render four seeds** on an idle ComfyUI host with Z-Image Turbo (`z_image_turbo_bf16`, `qwen_3_4b`, `ae`): `python lw.py render --name <repo> --subject ... --colors ... --host http://HOST:PORT --out <dir>`. Check `/queue` first and use the faster idle host: one with a discrete GPU before a Mac, which needs 4 to 8 minutes per image. Run the render in the background and carry on; the first good candidate is enough.
4. **Pick from a contact sheet.** `python lw.py sheet <dir>/*.png --out sheet.png`, then look at it. Pick the one that still reads at 32 px. Reject anything with letters, a busy background, or a look close to a known brand.
5. **Install.** `python lw.py install <pick> --repo <repo> --prompt "<prompt>" --seed N` (adds `--plugin` when the repo has `.claude-plugin/`; keeps an existing icon.png unless `--force`).
6. **Vector copy (optional).** `python lw.py vector <pick> --repo <repo>` writes `.github/images/logo.svg` with vtracer (instant, closest to the PNG, many paths). For a small, hand-editable SVG use `--engine unlimited-svg --model <weights folder> --python <venv python>`: baidu/Unlimited-SVG (MIT) redraws the logo in about 7-13 shapes and 2 KB, keeps gradients, but takes 25-55 s and ~13 GB of GPU, and may simplify small details (L-006). Look at both at 256 and 32 px before keeping one.
7. **Check.** `python lw.py check --repo <repo>`, then commit and open the PR the repo's usual way.

## Rollouts across many repos

List the repos, run `find` on each, export where art exists, batch the rest into one render queue (all prompts, four seeds each), and keep a done list on disk so the next session resumes. About ten repos a session is a good batch.

## Gotchas

- Z-Image Turbo ignores negative prompts at cfg 1; put "no text, no letters" in the positive prompt.
- Thin lines vanish at 16 px. Ask for thick outlines and one object.
- A non-square source is center-cropped by `install`.
- A favicon in a color the page does not use looks like a different product's tab. Match the page's palette, and when the page's palette changes, change the favicon with it (L-005).

## Maintenance

Evergreen unit: state in `evergreen.json`, [findings](RESEARCH.md), [changes](CHANGELOG.md), [lessons](LEARNINGS.md), [test runs](TESTS.md).
