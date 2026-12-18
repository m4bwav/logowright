# Changelog

## 0.2.1 (2026-12-17)
- `vector --engine unlimited-svg`: clear exit 2 when no local weights folder is given; `LW_USVG_MODEL`/`LW_USVG_PYTHON` env defaults. vtracer output size depends on the installed wheel (14 KB vs 46 KB on the same logo).

## 0.2.0 (2026-12-17)
- `lw.py vector`: logo.svg from the picked PNG with vtracer (default) or baidu/Unlimited-SVG on a GPU (`--engine unlimited-svg`), from a harvestwright model harvest (L-006).
- Rule: a favicon's colors match the color scheme of the page that shows it (owner request, L-005).

## 0.1.0 (2026-12-05)
- First release: lw.py find, prompt, render, sheet, install, check; SKILL.md workflow from the logo rollout across m4bwav repos.
