# Jing Grid · Product commission (original benchmark)
**Category:** Visual Coding / Medium difficulty / Client-side only

This is an original, simulated product commission. It does not represent a real customer's identity, interview, or existing commercial project.

I'd like a quiet, uncluttered English-language Sudoku game that I can open during a break. Let's call it Jing Grid. It should feel like a carefully typeset paper puzzle: warm white, forest-green text, crisp boxes, and a subtle green selection state. Please avoid sign-ins, advertising, leaderboards, or external data.

## Round 1 · Core experience
- Follow the attached desktop layout reference in input/layout-reference.svg. Place a prominent 9×9 board on the left and the puzzle status, tools, and number keypad on the right. Small screens should naturally stack the panels. Each 3×3 box boundary must be visibly stronger than an ordinary cell line.
- Offer three fixed puzzles called Easy, Medium, and Hard, each with exactly one solution. Default to Medium. Blank cells accept digits 1–9; the original givens must remain immutable, including in erase and note modes. Support the on-screen number keypad, physical keyboard, mouse, and touch.
- In ordinary input mode, visibly highlight digits that repeat in their row, column, or box; do not prevent the entry. Empty editable cells can hold multiple candidate notes.
- Start the timer when the puzzle loads, and display both the number of filled editable cells and percentage progress. Restart restores the initial puzzle for the current difficulty. Undo restores the preceding move, including notes, erasing, and hints.
- A hint enters the correct answer in the selected blank cell or replaces an incorrect entry. Selecting a correct cell, a given cell, or no cell should give guidance without using a hint. Allow at most three hints per puzzle.
- Display a clear success message only when all 81 cells are filled and satisfy Sudoku rules. Freeze the timer after completion, and keep restart available. A filled but invalid board must never count as a win.

## Round 2 · Interaction polish
Please add arrow-key navigation, Delete/Backspace to erase, 1–9 to enter a digit, N to toggle notes, and Ctrl/Cmd+Z to undo. Show a clear note-mode state. Visually distinguish givens, player answers, candidates, conflicts, and answers supplied by hints. Keep time and progress current, boundaries crisp, touch targets generous, and keyboard focus visible. Do not use a framework, network service, external package, or remote font.

See rubric.md for objective acceptance criteria. The original visual reference is a 1440×900 desktop composition. Responsive and accessibility adjustments are welcome; pixel-perfect replication is not required.
