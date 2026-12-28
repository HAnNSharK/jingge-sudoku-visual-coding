# Test record and verification

- Independent bitmask backtracking: all three supplied puzzles have exactly one solution; deterministic regeneration and SVG validity passed.
- Production JavaScript: 36/36 Node DOM event-simulation assertions passed, including all three difficulty completions. This is supplemental logic verification, not browser rendering.
- **Actual Chromium + Playwright automated suite: 41/41 passed**, including givens, conflicts, notes, undo, hints, restart, failure to win with conflicts, valid completion, timer freeze, six viewport widths (320, 390, 760, 768, 1024, 1440 CSS pixels), keyboard and emulated touch entry and undo; no uncaught JavaScript errors or external network requests.
- Executed December 28, 2026 using the repository's GitHub-hosted standard Ubuntu runner. Source commit: 5109408bb2babceed29ff635282db64add9da144. Run: https://github.com/HAnNSharK/jingge-sudoku-visual-coding/actions/runs/52282318647 .
- The six PNGs in evidence/ are unchanged screenshots captured by that browser run (full page, desktop and 390px mobile); test-results.json contains its actual structured findings. The browser artifact archive checksum is SHA-256 510f649e9aa7fd859fac1ede74995ef58f7787cf99b4682b4bce93935df3e847.
- Mobile checks use browser viewport and touch emulation, not a physical phone. input/layout-reference.svg is original design input, not an actual page screenshot.
- The initial authoring environment lacked a working Chromium binary; that limitation was resolved for verification by running the same script on the GitHub-hosted runner.
