# Changelog

Related: [RESEARCH.md](RESEARCH.md), [LEARNINGS.md](LEARNINGS.md), [TESTS.md](TESTS.md).

## 0.2.6 (2026-12-28)
- SKILL.md step 3 says which host to prefer and to render in the background (L-002 `pc-before-mac`, seen again).

## 0.2.5 (2026-12-22)
- `--help` names the model behind `vector --engine unlimited-svg` and its licence in one line. It carried a note about how the command was made, which every reader of the help paid for.

## 0.2.4 (2026-12-22)
- The skill's description is quoted. It held a colon and a space without quotes, which is not valid YAML, so agents with a strict parser (Copilot CLI, OpenCode, OpenClaw, pi) dropped the skill without a message. The words are the same (L-008).

## 0.2.3 (2026-12-22)
- `render`: when a seed runs out of time, the seeds queued behind it are reported as unfinished at once. 0.2.2 kept waiting for each of them, up to 12 hours.

## 0.2.2 (2026-12-21)
- `render`: a render that failed is reported at once with ComfyUI's reason, and the other seeds are kept; it used to end as "timed out" after the whole wait. A refused graph names the node and the missing file.
- `render`: a busy server no longer ends the run. An unanswered request is asked again, no graph is queued twice, and `--timeout` counts from the start of a render and not from its place in the queue. This is in the new `scripts/comfy_queue.py`, which other plugins share (L-007).

## 0.2.1 (2026-12-17)
- `vector --engine unlimited-svg`: clear exit 2 when no local weights folder is given; `LW_USVG_MODEL`/`LW_USVG_PYTHON` env defaults. vtracer output size depends on the installed wheel (14 KB vs 46 KB on the same logo).

## 0.2.0 (2026-12-17)
- `lw.py vector`: logo.svg from the picked PNG with vtracer (default) or baidu/Unlimited-SVG on a GPU (`--engine unlimited-svg`), from a harvestwright model harvest (L-006).
- Rule: a favicon's colors match the color scheme of the page that shows it (owner request, L-005).

## 0.1.0 (2026-12-05)
- First release: lw.py find, prompt, render, sheet, install, check; SKILL.md workflow from the logo rollout across m4bwav repos.
