# 2026-12-05 logowright 0.1.0 created

Made as a public plugin during a logo rollout across repositories. Kept separate from brandwright: brandwright makes brand kits, logowright makes and installs repo logos, favicons and plugin icons. Bug found in use: recipe written with CRLF on Windows failed artwright LF guard; fixed with newline="
". Also artwright guard now allows .claude-plugin/icon.png.
