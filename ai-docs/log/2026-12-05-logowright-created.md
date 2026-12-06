# 2026-12-05 logowright 0.1.0 created

Mark asked for a public logowright plugin during the logo rollout. Kept separate from brandwright: brandwright makes brand kits, logowright makes and installs repo logos, favicons and plugin icons. Bug found in use: recipe written with CRLF on Windows failed artwright LF guard; fixed with newline="
". Also artwright guard now allows .claude-plugin/icon.png.
