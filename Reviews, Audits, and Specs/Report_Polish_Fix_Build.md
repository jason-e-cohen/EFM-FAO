# Polish fix pass build report (spec 0F)

**Date:** December 10, 2026 | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0F, items 1 to 11 (0F governs; also 0E) | **Sources:** `DECISIONS.md` Dec 8 and Dec 9; `Reviews, Audits, and Specs/Review_Polish_Build.md` (PP-01 to PP-20, section 8 table); `Reviews, Audits, and Specs/Report_Polish_Build.md` | **Base:** polish checkpoint commit `d0a5b3a` (HEAD, clean tree) | **Data:** synthetic only. `~/client_data` was not read or listed. The Yellow Arrows fixture was read only by the tests and the mutation runs, on this Mac, through `YA_FIXTURE_PATH` | **Nothing committed.**

This is a build report for review. It holds no Richmond figure from a client file. It needs human review before anything goes to Richmond.

**Status: built, not reviewed, not committed.** All 0F items are built; final runs in section 3; not verified in section 5.

## 0. Jason's marks on the v3 label sheet

`output/client_labels_review_v3.xlsx` (written Dec 8, 16:57, unchanged since) has no Jason column, and its "review note" column is empty in all 523 rows. **No marks were found**, so none were applied to `dictionary.csv`. Any marks that arrive later go in a short follow-up.

## 1. Items

Every item is built. Section 3 holds the final runs and the changes made after them.

| Item | What was built | Files | Tests |
|---|---|---|---|
| 1 N47 | New sheet **About These Figures** after README: title, label line (without the fixed-plan note, which prints as a paragraph), Key terms (five bullets; the "--" bullet removed, PP-10), Scenarios (the "--" legend only when a scenario has no description), What shapes these figures. The Overview: title, label line, the "--" legend, header in row 4, the table; no page break; rows 2 to 4 repeat; panes frozen at B5. PDF order About, Overview, Charts; the page limit (three) applies to About and the Overview together. The render fits each About paragraph's row to its recalculated text | `sw/workbook.py` (`w_about`, `w_overview`, `SHEETS`, `finish`), `sw/lo.py` (`_render_book`), dictionary OUT-325 to OUT-336, OUT-369 | 35 (About and Overview layout, render order, row height); 10 and 32 (page limit over both sheets, no break); 28 (About text against the dictionary, sheet order); 31 (Key terms on About) |
| 2 PP-13 | One formula sentence per scenario whose class target lies outside `class.supported_range`, naming it (`IF((tgt<lo)+(tgt>hi)>0, sentence&" ", "")` joined with `&`; no TRIM, which section 6 does not allow). Empty otherwise. Checks row unchanged | `sw/workbook.py` (`target_outside_fv`), dictionary OUT-370 | 35 (Python on and off; LibreOffice What-If edit to 96; render row height); mutants N188, E205 |
| 3 PP-17 | Plausible-span sentence in 0F's wording, printed only when `class.plausible_range` is set; the `shapes_range_only` fallback removed | `sw/workbook.py`, dictionary OUT-334 (OUT-335 removed) | 35 (present and absent); mutant N187 |
| 4 PP-14 | `classify`: `timeout` never `caught`; `UNRESOLVED`, `exit_status` (non-zero while any survived, timeout, not applied or count mismatch); timeouts on their own summary line; `combine` and `--standing` (full run plus later reruns of the same mode, in time order); reports record name, mode, finish time, timeouts. N180 redesigned (sub-heading merged over A:B only; the blank-cell test must catch it). Docstring and README: run the modes one after the other | `tests/mutation_check.py`, `tests/mutants_polish_fix.py` | 35 (statuses, exit rule, standing); mutants N190 to N192 |
| 5 PP-01, PP-16 | README and both guides: what a sentinel build writes; every row of the review's section 8 table (section 2 below); tests 34 and 35 in every list; About and the Overview; the data-request command as its README gives it; mutation statuses and `--standing`; small cells; `--config-local` in the Excel check; state lines. Test 7's docstring brought in line with its assertions | `prototypes/scenario_workbook/README.md`, `guides/Guide_Quickstart_and_HowTo.md`, `guides/Methods_Reference.md`, `tests/test_07_guardrails.py` | n/a |
| 6 PP-02 | `check_small_cell_policy`: any `client.small_cell_policy` other than `none` is a ConfigError saying suppression is not built and that material for anyone else needs the default rule applied outside the prototype (methodology section 9). Called in `validate` (so `sw.build`) and in `sw.reproduce.from_fixture` before the fixture is read | `sw/config.py`, `sw/reproduce.py` | 35 (config load, build, reproduce with a missing fixture path); mutants N193, N194 |
| 7 PP-03 | `compare_excel_saved.py --config-local PATH`, passed to both rebuilds; refused (exit 2) inside the repository or when missing; refused when RunLog names a local config and none is given | `tests/compare_excel_saved.py` | 35 (both refusals); mutants N195, N196 |
| 8 Print and labels | One-point band "166" (Python and the Excel band formula); bold runs by cell position (`rich_map`) for Summary, Overview and About in every render path, reproduce included; footnotes copied over every page's columns; R51-09's rest (title whole on its first page, marker on one line, break-even notes at most two lines, labels merged across A:B where B is empty and C holds no left-aligned text); "--" right-aligned from column C with a following text padded; the "--" legend once per sheet; no internal citation in client cells (README sheet, contract title, Ledger note, History row); PP-18 (cap label below the line at the right end, "Chance (%)" axis title, taller chance chart with narrower bar gaps, held note's period); footers "page n of N" on About, Overview and Charts; PP-20 (marker column blank outside its row, members label in the narratives, synthetic `members_label` "synthetic target states", a dangling comment removed) | `sw/workbook.py`, `sw/lo.py`, `sw/narrative.py`, `sw/labels.py`, `config/synthetic.yaml`, dictionary OUT-259, OUT-356 | 35; 10 (clearance beside a short right-aligned "--"); 34 (marker column exempt from the blank-cell rule); mutants N189, N197 to N204, E206 to E212 |
| 9 PP-11 | Every Checks row is `client_safe` Y. Reworded where the text carried config keys, numbers or code (CK-001, 012, 017, 025, 029, 030, 031, 038, 039, 040, 053), definitions added (CK-042, 049, 054 to 056); the four class-range messages moved to `sw/labels.py` with rows CK-057 to CK-060 (`sw/config.py` aliases them); two new plain messages ("not set (no budget entered)", "not run: no reported merit aid for {y}"). Label review v4 written in the final runs (section 3). The final `--since v3` run failed first: `since_labels` read only the v1 and v2 column names, not the "label now", "definition now" and "review note" columns that `--since` itself writes (present since `--since` was added in v0.6.7; the v2-to-v3 run read a v2-layout sheet, so it could not show). It now reads both layouts and skips rows already reported as dropped | `sw/labels.py`, `sw/config.py`, `sw/workbook.py` (`w_checks`), dictionary, `docs/data_dictionary/build_dictionary.py` (`since_labels`) | 28 (rows written by dictionary ID accepted); 35 (every check row client-safe, no config key in a Checks label or message; a v2-layout sheet gives v3, v3 gives v4 with no change and no repeated drop); 18, 23, 33 updated to the new labels; mutants N213, N214 |
| 10 PP-15 | Test 13's docstring and an assertion on the exact texts; contract comment; README test 13 row | `tests/test_13_segment_incentive.py`, `sw/contract.py`, README | 13 |
| 11 Tests | New `tests/test_35_polish_fix.py` (23 tests; 20 without LibreOffice). Changed: 7 (docstring), 10, 13, 18, 23, 28, 31, 32, 33, 34. New mutants N187 to N204 (18) and E205 to E212 (8) in `tests/mutants_polish_fix.py`, retargets N115, N139, N185, E99, N180 redesigned; test 35 added to `EXCEL_TESTS`. 275 Python and 219 Excel mutants, all apply to the final tree | `tests/` | see section 3 |


## 2. The review's section 8 table (PP-16), row by row

| Where (review) | Fixed in |
|---|---|
| README:88 `mutants_polish.py` contents | README mutation section: N176 to N186, E195 to E204, 16 retargets; fix-pass list in `mutants_polish_fix.py` |
| README:159 test 7 superseded claims | README test 7 row rewritten from the assertions; test 7 docstring items 6 and 7 |
| Quickstart 5.2 `.venv` lacks python-docx | Quickstart 5.2: `python build_request.py`, as the data-request README gives it, with its three packages; warns against the `.venv` |
| Quickstart :222 "catches every mutant" | Checklist: both modes in turn on an idle machine, `--standing` prints "unresolved: none", a timeout is not a catch |
| "Tests 0 to 33" (Quickstart :83, Methods :36, 9.1, App. B) | Quickstart folder map "0 to 35"; Methods contents; 9.1 display-rules group lists 34 and 35; App. B row for the About sheet |
| README:187 Overview "at most two pages" | Test 32 row: About and the Overview, at most three pages together |
| README:30, :175, harness help and docstring: test 34 missing | README run notes and test 20 row; harness docstring and `EXCEL_TESTS` (34 and 35) |
| Pre-Phase-5 label quotes (README:179, 182, 199, 204; Methods :251, 270 to 272) | Quoted from `sw/labels.py`: break-even notes, "not used (the goal covers the entering class only)", the swaps and approximate labels, "straight-line estimate", the segment approximation, the pool break-even label |
| Methods :246 NTR omits the need departure | 6.5: mean = Σ w_c μ_c − specialty − D_s, D_s fixed (`ntr_const`) |
| Methods :268 every strip carries P(class < lo) | Yield and pool strips and the class-size table; the tuition what-if carries neither |
| Quickstart :189 prep enforces inputs outside | Output refused inside the repository; inputs not checked |
| Quickstart :158 "no product defaults" | Names `DEFAULTS` and five of its keys |
| PDF order and ASSUMPTION_LABEL coverage | README and Quickstart: About, Overview, Charts, A to G, scenarios in words, H; ASSUMPTION_LABEL on every label line while any scenario sets a shift or lift |
| "Every build so far is synthetic" (Quickstart :3, :46; README:3) | "Every live build"; reproduce builds read the fixture on this Mac and write only to `output/` |
| Methods :381 DECISIONS Nov 21 for reruns | Counts from DECISIONS; reruns in the rerun reports |
| Quickstart :98 `venv` against CLAUDE.md conda | `conda create -p ./.venv python=3.12`, then the locked install |

PP-01 (what a sentinel build writes: only `workbook_sentinel.xlsx`, `workbook_sentinel_charts.json` and, with `--pdf`, `workbook_sentinel_Summary.pdf`) is fixed in the README and Quickstart 4. PP-02 and PP-03 are in both guides and the README.

## 3. Final runs (Dec 10, one at a time, nothing else heavy running)

| Run | Result | Source |
|---|---|---|
| Full suite, `YA_FIXTURE_PATH` set | 472 passed, 3 skipped, 0 failed (553 s). The 3 skips are test 6's Baseline `ntr`, `margin_score` and `margin_gpa`, which the fixture cannot give | pytest run, 09:50 to 09:59 |
| Full suite, `YA_FIXTURE_PATH` unset | 402 passed, 73 skipped, 0 failed (537 s); the skips are the tests that need the fixture | pytest run, after the above |
| Python-mode mutation, full | 275 mutants: 272 caught, 3 survived (N195, N199, N204), **timeouts: 0** (6,759 s, 6 jobs) | `output/mutation/fix_python.log`, `report_fix_full.json` |
| Python-mode reruns | N195, N199, N204: 3 caught. N213, N214 (added after the full run, below): 2 caught. The unmutated suite before the second rerun, on the final tree in Python mode: 378 passed, 98 skipped | `fix_python_rerun.log`, `fix_python_rerun2.log`, `report_rerun_N195-N199-N204_20261210-122054.json`, `report_rerun_N213-N214_20261210-140924.json` |
| Excel-mode mutation, full | 219 mutants: 219 caught, **timeouts: 0** (5,562 s, 6 jobs) | `output/mutation/fix_excel.log`, `report_excel_fix_full.json` |
| `--standing` | Python: full run and 2 reruns, 275 caught, unresolved none (N213 and N214 are not in the full run, so they count only in their rerun: 277 Python mutants in all, all caught). Excel: 219 caught, unresolved none | `mutation_check.py --standing`, `--excel --standing` |
| Standard synthetic build | **Build id `067384196fbb`**; sentinel copy in **`output/synthetic/2027/067384196fbb/`**: `workbook_sentinel.xlsx`, `workbook_sentinel_charts.json`, `workbook_sentinel_Summary.pdf` (40 pages) | `sw.build ... --out output/ --pdf --sentinel` |
| Label review v4 | `output/client_labels_review_v4.xlsx`: 539 client-visible rows; since v3: label 3 (OUT-334, OUT-356, CK-017), definition 2 (OUT-259, CK-017), new row 20 (OUT-369, OUT-370, CK-001, 012, 025, 029, 030, 031, 038, 039, 040, 049, 053 to 060), dropped 1 (OUT-335, the "--" Key terms bullet, PP-10). CK-042 was already in v3 | `build_dictionary.py --review --since output/client_labels_review_v3.xlsx` |

What the survivors showed, and what changed after the full runs:

- **N204** (About prints the "--" legend though every scenario has a description): a test gap. The About test stripped "- " from each line before matching, which also removed the legend's own leading "--". It now looks for the legend text in each line.
- **N195** (the Excel comparison accepts a local config inside the repository): a test gap. The test accepted any "refused" message, and its build is not a sentinel copy, so a later check also refused it. It now requires "outside the repository" and pins the repository root to the prototype (as tests 32 and 33 do), so the check holds in the harness's copy, which has no `.git`.
- **N199** (the marker column prints "--"): an equivalent mutant as written. The marker's source value is "" and never None, so the mutated branch never ran. It is redesigned to the regression PP-20 is about: the marker copied through `copy_cell`, which prints "--" in blank cells.
- **`--since v3` failed** in the final runs (item 9 row, section 1). Fixed in `build_dictionary.py`, with a test-35 round trip and mutants N213 and N214.

After these changes (test 35, `mutants_polish_fix.py`, `build_dictionary.py`; no file under `sw/` changed): test 35 passed with LibreOffice (23 passed, before the round-trip test was added; the round-trip test passed on its own), and the Python-mode unmutated suite passed. **The full suite with LibreOffice was not rerun after these changes.** The two full-suite runs predate all of them; the Excel-mode run came after the N195, N199 and N204 changes and before the `--since` fix.

## 4. Choices 0F does not settle (judgment calls)

Each is a judgment call; the note says what would change it.

| # | Choice | Why | What would change it |
|---|---|---|---|
| 1 | About's label line leaves out the fixed-plan note | About prints the note verbatim as a paragraph under What shapes these figures; twice on one page reads as padding | Jason wants the label line identical on every sheet |
| 2 | About prints the "--" legend under Scenarios only when a scenario has no description | 0F item 8 asks for the legend once per sheet; About shows "--" only there | A later About text that prints "--" elsewhere |
| 3 | The class-target sentence is the last paragraph of What shapes these figures; in Excel its row keeps one line's height when empty | Excel cannot size a row to a formula's result; the render fits it (3 points when empty, its lines otherwise) | A desktop reader who wants it on its own visible row |
| 4 | The Overview's label line, legend and header repeat on every printed page (rows 2 to 4) | Keeps the legend beside the "--" it explains | Jason prefers the legend on the first page only |
| 5 | The growth-to-date marker column is blank outside the marker's row, not "--" | PP-20: it is a pointer, not a figure; the blank-cell test exempts this column only | A reader who takes the blank for missing data |
| 6 | "--" is right-aligned in the print only (the section copies), not in the workbook | Excel cannot change alignment by value without a fourth conditional format; test 7 allows three | A decision to allow a fourth conditional format |
| 7 | A wrapped label merges across A:B only where B is empty and C holds no left-aligned text | Where C holds left-aligned text (Definitions, notes) the empty B keeps the two texts apart; merging there made texts touch (test 10 found it) | A narrower Definitions layout |
| 8 | Chance chart axis title shortened to "Chance (%)" | The longer title ran above the plot (PP-18) | Jason wants the longer wording back with a taller chart |
| 9 | Pool chart: "Class cap" label below the line at its right end | Clear of the scenario lines in the synthetic build | A client build whose lines run near the cap at the right |
| 10 | Synthetic `members_label` changed to "synthetic target states" | The old value repeated "priority segment" in "priority segment (synthetic priority segment)" once the members label printed (PP-20) | None expected; synthetic only |
| 11 | Checks scope for PP-11: every Checks row label and labels.py message is `client_safe`; the short computed messages written inline in `w_checks` ("totals do not add up", "cells with admits above applications" and the like) have no dictionary rows, as before | They carry no config key or code (test 35 scans every Checks label and message cell of the live and reproduce builds); giving each a row is a larger dictionary change | Jason wants every Checks message in the label sheet |
| 12 | Reworded Checks labels keep their old analyst names (except CK-017, CK-025, CK-029, which now name `probe_cell`, `tuition_rounding_usd`, `budget_total`) | Analyst names are for the analyst; test 28 requires each to name something in the code | A rule that analyst names track client labels |
| 13 | The rounding probe's Checks label no longer shows the expression; `compare_excel_saved.py` still reports `ROUND(0.35/0.14, 0)` | Client-safe text has no code or numbers | None expected |
| 14 | The render's row heights stay conservative: some wrapped rows keep a blank line (for example "Incentive aid cost per additional student") | The width estimate errs wide so text is never cut; test 10 uses the same rule | A measured LibreOffice text width |

## 5. What was not verified

- **Desktop Excel** (Mac or Windows) was not run on build `067384196fbb`. The sentinel copy is ready for the check (open, recalculate, Save As a copy, `tests/compare_excel_saved.py`). LibreOffice is the only recalculating engine used in this pass.
- **The full suite with LibreOffice after the last changes** (section 3): only test 35 and the Python-mode suite were rerun.
- **The PDF, visually:** pages 1, 2, 4, 5 and 12 of a scratch build of the same build id were viewed (About, Overview, chance chart, pool chart, a section with "--"). The other 35 pages were checked only by the render tests (test 10, 32, 35).
- **Row heights in the render** are a width estimate (choice 14); some wrapped rows keep a blank line, and no measured text width was used.
- **Jason's marks** on v3: none found (section 0). The v4 sheet has not been reviewed.
- **Client text:** the 20 new Checks and About rows in v4 are drafted by the builder; none is approved yet.
- **Reproduce mode on a client config** and any live build on Richmond data were not run (synthetic only; `~/client_data` not read).
