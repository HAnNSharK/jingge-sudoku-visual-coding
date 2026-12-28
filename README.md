# Jing Grid · Sudoku / Visual Coding

An original, English-language, responsive 9×9 Sudoku benchmark and playable reference implementation. It uses only HTML, CSS, and JavaScript with no runtime packages, framework, or external network access. All three fixed puzzles have been independently verified to have exactly one solution. Difficulty is a project-defined clue-density classification, not a calibrated human-solving difficulty rating.

## Run locally

Extract the package, open a terminal in its root directory, and run with Python 3:

    python -m http.server 8000

Open http://localhost:8000/solution/ in your browser. If the port is busy, choose another port. Puzzle JSON is loaded with local fetch, so use the HTTP server rather than opening index.html using file://.

## Play

- Medium is selected by default. Select Easy, Medium, or Hard to load a new fixed puzzle.
- Select a cell and enter a number using the onscreen keypad or keyboard; red highlights identify conflicts.
- Givens are dark green, player entries are green, and hint-provided values are gold-brown.
- Toggle Notes to enter multiple small candidates; enter the same number again to remove that candidate. Notes do not increase filled count.
- Undo restores entries, candidates, erase actions, and the hint budget. Three hints are available per puzzle.
- A valid full grid completes the puzzle and stops the timer. Restart restores the same puzzle. Refreshing or selecting a difficulty resets progress by design; no persistent accounts or network features are included.
- Keyboard: arrows navigate; 1–9 input; N toggles notes; Delete/Backspace erases; Ctrl/Cmd+Z undoes. The mobile interface supports touch.

## Deliverable structure

- brief.md — original synthetic product commission and one iterative refinement round.
- input/layout-reference.svg — original desktop design input, not a browser screenshot.
- input/puzzles.json — fixed puzzle data. The two generator scripts reproduce the JSON and reference SVG.
- solution/index.html, style.css, app.js — playable reference implementation.
- rubric.md — 20 independently observable binary scoring criteria.
- SOURCES-LICENSE.md — provenance and limited usage authorization.
- tests/verify.py — real Chromium browser acceptance runner; Python Playwright and Chromium are QA-only dependencies.
- tests/verify_puzzles.py and tests/verify_logic.mjs — independent puzzle verification and actual production JavaScript DOM-event simulation.
- evidence/ — machine-readable test results and openly documented verification limitations.
- MANIFEST.sha256 — SHA-256 per deliverable file (excluding the manifest itself).

## Generate and verify

Rebuild inputs from deterministic source:

    python input/generate_puzzles.py
    python input/generate_reference.py

Run the independent algorithm and production-logic tests without a browser:

    python tests/verify_puzzles.py
    node tests/verify_logic.mjs

The second command executes the actual app.js in an isolated DOM event harness. It does not prove browser paint, touch interaction, or visual accessibility.

For full browser QA, install Playwright for Python and the official Chromium browser (QA-only, not required to play), then run:

    python -m playwright install chromium
    python tests/verify.py

Set CHROMIUM_BIN to use another compatible Chromium executable. Browser QA uses a temporary local HTTP server and anonymous, nonpersistent browser contexts and writes actual screenshots and results to evidence/. See evidence/QA-NOTES.md for the current test record and limitations.

## Online preview and verified browser results

Play the deployed project: https://hannshark.github.io/jingge-sudoku-visual-coding/solution/ . A real Chromium run passed 41/41 assertions on desktop, narrow viewports and emulated touch. See evidence/test-results.json and the six actual screenshots; QA-NOTES.md distinguishes automated and physical-device limits. Reproduce with the included tests or the repository browser quality gate.
