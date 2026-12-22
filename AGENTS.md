# logowright

Agent plugin that makes and manages logos, favicons and plugin icons. Read README.md. The skill lives in skills/logowright/SKILL.md and is an evergreen unit. The CLI is skills/logowright/scripts/lw.py: stdlib, plus Pillow for sheet, install and check.

- Run `python -m unittest discover -s tests` after any change; it must pass.
- Keep lw.py cross-platform; Pillow is the only third-party import, loaded lazily.
- `skills/logowright/scripts/comfy_queue.py` and `tests/test_comfy_queue.py` are the same files in brandwright, fractalwright, musicwright, polywright and sfxwright. Change them in all six, and never write a second loop around `/prompt` and `/history`.
- Handoff state: ai-docs/HANDOFF.md; dated events: ai-docs/log/.
