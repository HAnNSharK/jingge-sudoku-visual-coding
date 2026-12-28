# Evaluation rubric · 20 points
Award one point per independently observable passing item, zero otherwise. Inputs are brief.md, the original reference SVG, and fixed puzzle JSON under input/. Run the reference implementation with the local HTTP server. Evaluate in an actual browser at a minimum of 1440×900 and 390×844. Exact pixel matching is not required; inspect the visual hierarchy and observable interaction. Do not treat the reference implementation's win flag as a substitute for checking correct Sudoku rules.

| ID | Category | Award 1 point only if all conditions are met |
|---|---|---|
| V1 | Visual | The warm paper background, forest-green text, and muted green controls and selections form a cohesive palette matching the reference hierarchy. |
| V2 | Visual | Desktop displays the board on the left and status, tools, and keypad on the right. Brand, introduction, difficulty selection, board, status, and tools are distinct and unobstructed. |
| V3 | Visual | Exactly 81 equal-sized cells form a 9×9 grid, with visibly stronger 3×3 box dividers. Overall board width and height differ by no more than 2 CSS pixels. |
| V4 | Visual | Givens, user entries, and candidates differ in size/color. Selection, related cells, conflicts, and hint-provided answers have visibly distinct or clearly accessible states. |
| V5 | Visual | At 390×844, the page stacks vertically without horizontal overflow. Keypad button width and height are both at least 44 CSS px. Every control is reachable by scrolling. |
| V6 | Visual | Keyboard focus is visible; note mode, remaining hints, and the disabled undo state are clearly indicated. |
| F1 | Function | Three selectable difficulty levels load the supplied unique-solution grids with 42, 34, and 27 given digits. Medium is selected by default. |
| F2 | Function | A selected blank cell accepts 1–9 from the on-screen keypad and physical keyboard, and the filled count increases. |
| F3 | Function | Ordinary input, erase, and note mode cannot change givens or add a move to undo history. |
| F4 | Function | Duplicate digits within a row, column, or box visibly highlight the relevant conflicting cells. Correcting or undoing the conflict removes the highlight. |
| F5 | Function | Note mode supports multiple distinct candidates in one empty cell; entering the same digit again removes that note. Notes do not count as filled cells. |
| F6 | Function | Undo restores earlier state after entering a digit, editing notes, erasing, and accepting a hint. |
| F7 | Function | A hint enters the correct solution digit, removes notes, and spends one hint for a blank or incorrect editable cell. Given/correct/unselected cells do not spend hints. There are at most three hints, and undo restores the hint budget. |
| F8 | Function | Time advances during play. Restart restores the original puzzle, 00:00 time, empty undo history, three hints, and an unfinished state. |
| F9 | Function | A full grid with a conflict does not trigger victory. A correct full grid does, freezes the timer, and allows restart. |
| F10 | Function | Arrow keys navigate without exceeding board boundaries, Delete/Backspace erases, N toggles notes, and Ctrl/Cmd+Z undoes a move. |
| F11 | Function | A touch user can select a cell, enter a digit via the on-screen keypad, and undo. |
| Q1 | Quantitative | An independent solver counts exactly one solution per puzzle, matching the JSON solution. The supplied generator reproduces the same puzzle data from its fixed seed. |
| Q2 | Quantitative | A full browser game runs without uncaught JavaScript errors or external resource requests. No framework, CDN, or remote font is used. |
| Q3 | Quantitative | The documented python -m http.server 8000 command starts the implementation. Source records, reproducible QA, and accurately labeled test evidence are included. |

## Test notes
- Each puzzle array uses row-major order, nine digits per row. Zero denotes an empty cell. Do not expose solution data to a player as UI.
- For F4, construct separate row, column, and box conflicts, including a same-box example that is not in the same row or column. Check conflict CSS state and paint.
- For F9, use the supplied solution to fill the board but intentionally enter a different digit in one empty cell. Confirm no victory; correct it and confirm completion.
- This rubric is task-specific; it makes no claim of independent commercial certification.
