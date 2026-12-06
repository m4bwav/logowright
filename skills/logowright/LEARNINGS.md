# Learnings

- L-001 `find-before-draw` (2026-12-05): three repos in the first rollout batch already had icons and got new art queued over them. Always run find first.
- L-002 `pc-before-mac` (2026-12-05): the Mac renders ~4 min per 1024 image; the PC is much faster. Check both queues and use the faster idle host.
- L-003 `recipe-lf-on-windows` (2026-12-05): write_text on Windows wrote the recipe with CRLF, which failed artwright's LF guard (PR 52). lw.py now passes newline="
"; keep it on every text write.
- L-004 `repo-image-guards` (2026-12-05): some repos' checks allow images only under .github/images/; artwright needed .claude-plugin/icon.png allowed in tests/check_skills.py. Read the failing check before re-running.
