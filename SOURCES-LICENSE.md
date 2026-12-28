# Provenance and permitted use

This is newly created original synthetic material for the Visual Coding benchmark. It is not an existing customer project, a reproduction of a third-party website, private personal data, or third-party commercial assets. It collects no personal information and makes no remote requests.

| File or material | Provenance |
|---|---|
| brief.md, rubric.md, README.md | Original text independently written for the commission specification, not copied from commercial websites. |
| input/layout-reference.svg | Original SVG layout, grid mark, and text using inline geometry and lettering. Reproducible with generate_reference.py. |
| input/puzzles.json | Original algorithmically generated puzzles: deterministic seeds 1068301, 1068302, and 1068303, subject to solution-count uniqueness validation. Not scraped from a puzzle database. The actual seed for each puzzle is in the JSON. |
| HTML, CSS, and JavaScript under solution/ | Independently generated responsive implementation. No third-party code, icon files, JavaScript/CSS framework, images, external fonts, or paid assets are included. |
| UI text and symbols | Original copy, common numerals, and Unicode symbols. CSS uses the user's existing system fonts as fallbacks; no font files are bundled or redistributed. |
| evidence/ | Actual offline test records and genuine browser screenshots/results for this original implementation; consult QA-NOTES.md for provenance and verification status. It contains no external website, account, or personal data. |
| tests/verify.py | Original test script. Playwright and Chromium are test-environment tools, not bundled with the deliverable and not runtime dependencies. |

**Deliverable use authorization:** The original contents of this delivery (the commission, puzzle data, reference image, finished implementation, and evaluation materials) may be copied, adapted, included in datasets, used for model training, evaluation, and benchmark construction, and shared and processed for those purposes by the commissioning buyer and the evaluation participants authorized by that buyer. A public repository facilitates access to and verification of the delivery; it does not transfer rights to all third parties, or extend this authorization to third-party software, system fonts, trademarks, likenesses, or rights that cannot be waived.
