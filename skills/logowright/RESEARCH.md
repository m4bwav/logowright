# Research

Related: [CHANGELOG.md](CHANGELOG.md), [LEARNINGS.md](LEARNINGS.md), [TESTS.md](TESTS.md).

## Search plan

Four tracks; every refresh runs at least one query on each, limited to the time since the last check (`<year>` is the current one).

Subject (icon formats, small sizes, vectorizing):

- `https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel` (icon) and `https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest/Reference/icons`
- arXiv, newest first: `http://export.arxiv.org/api/query?search_query=abs:vectorization+AND+abs:SVG&sortBy=submittedDate&sortOrder=descending&max_results=25`

Tooling (what already does this job):

- GitHub releases of `visioncortex/vtracer`; Pillow's release notes at `https://pillow.readthedocs.io/en/stable/releasenotes/index.html`
- `path:SKILL.md favicon` and `path:SKILL.md logo` on GitHub code search; `https://registry.modelcontextprotocol.io/v0/servers?search=logo`

Practice (what people do for a repository's icon):

- `favicon best practice sizes svg dark mode <year>`; `logo legibility 16 pixels <year>`

Testing (does the mark hold at small size):

- `lw.py check` on a repository with a known gap; a sheet at 16, 32 and 48 pixels read by a person who has not seen the large one

## Log

- 2026-12-05: favicon.ico with 16/32/48 frames covers browsers and GitHub; Pillow writes them with save(sizes=...). Z-Image Turbo at 9 steps, cfg 1, res_multistep gives clean flat icons at 1024.

### R-20261219-1 · 2026-12-19 · Lang-SVG: Hierarchical Image Vectorization with Language Priors
- Summary: Vectorizes rasters into SVG with an explicit labelled part tree instead of flat paths, so results are editable. Watch item for logowright's raster-to-SVG step.
- Track: subject
- Sources: https://arxiv.org/abs/2611.15941
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)
