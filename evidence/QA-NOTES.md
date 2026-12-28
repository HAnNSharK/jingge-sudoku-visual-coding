# Test record and limitations

- Independent bitmask backtracking confirmed exactly one solution for each of the three puzzles and agreement with the supplied solutions. Deterministic regeneration and valid reference SVG XML also passed. See puzzle-results.json and puzzle-log.txt.
- Production JavaScript: 36/36 behavior assertions passed. The actual solution/app.js was executed to verify completion of all three difficulties, notes, undo, given locking, row/column/box conflicts, hint budget, restart, arrow navigation, and frozen completion time. See logic-results.json and logic-log.txt. This is an independent Node DOM event simulation, not actual Chromium paint; it does not prove touch or visible focus.
- JavaScript syntax check passed: node --check solution/app.js.
- The authoring executor could not run the automated browser suite: its /usr/bin/chromium wrapper lacked the underlying binary, the Playwright browser download returned HTTP 403, and the cloud browser could not connect to its isolated local HTTP server. tests/verify.py is a complete browser runner with desktop and mobile screenshot capture, ready for an accessible Chromium environment.
- input/layout-reference.svg is original design input, not an actual page screenshot. No design rendering has been passed off as a browser screenshot or unexecuted browser check as passing.
