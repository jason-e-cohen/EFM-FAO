# Polish fix pass build review (spec 0F)

**Date:** December 10, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` sections 0E and 0F (items 1 to 11); `DECISIONS.md` Dec 8 and Dec 9; `Reviews, Audits, and Specs/Review_Polish_Build.md` (PP-01 to PP-20); `Reviews, Audits, and Specs/Report_Polish_Fix_Build.md` | **Build reviewed:** working tree on the polish checkpoint `d0a5b3a` with the uncommitted fix-pass changes; synthetic build `067384196fbb` (held `08a9a0344956`)

**Data:** synthetic only. The Yellow Arrows fixture was read only on this Mac, through `YA_FIXTURE_PATH`, by the test suite's run with the fixture. This review quotes no figure from it. Nothing under `~/client_data` was opened or listed. Every figure below comes from the synthetic world (seed 101).

**What was written:** nothing was fixed or committed. This review is the only file written in the repository. My two suite runs rewrote the git-ignored outputs under `output/phase4/`, as any run does.

**Scratch files:** builds, edited copies, page images and check scripts are in `/private/tmp/claude-502/s/483612989103/scratchpad/`. Among them:
- `tools/scan_xlsx.py`, `tools/compare_names.py`, `tools/build_all.sh`, `tools/whatif_target.py`, `tools/cmp_local.sh`
- `harness/`: the forced-timeout copy
- `dictcopy/`: the `--since` round trip
- `main_pdf/`, `hold_pdf/`, `ckpt_pdf/`: page images

**Mutation:** I read the mutation reports and logs and did not rerun the full harness. I ran one forced-timeout mutant in a scratch copy of the tree.

**Guides:** a subagent read the README and both guides against the code. I confirmed its two count findings myself; its other findings are marked as its own.

## 1. Verdict

The fix pass does what 0F asks, with one print item missed (PF-01) and one Checks message missed (PF-02). No computed figure changed. The report's counts reproduce.

**Suite**

| Run | Result | Time |
|---|---|---|
| With `YA_FIXTURE_PATH` | 473 passed, 3 skipped, 0 failed | 538 s |
| Without it | 403 passed, 73 skipped, 0 failed | 533 s |

Each count is the report's figure plus one: test 35's `--since` round-trip test, added at 14:01. So the full suite with LibreOffice now passes on the final tree, which the report says was not rerun.

**Build id:** `067384196fbb` again from the same inputs. The checkpoint tree (`git archive d0a5b3a`) gives `c5ba63146164` again.

**Figures**
- In the main and held builds, every named range matches the checkpoint build on seed 101: 136 names, 4,253 cells each.
- The synthetic reproduce build matches too (2,949 cells).
- The one difference in each build is the input `in_seg_members`, "synthetic priority segment" changed to "synthetic target states" (choice 10).

**Mutation**
- Python: 275 mutants, of which 272 were caught in the full run. N195, N199 and N204 were caught on a rerun, and N213 and N214 on a second rerun.
- Excel: 219 of 219 caught.
- No report records a timeout. Every catch names a failing test.
- `--standing` exits 0 in both modes. It cannot see N213 and N214 (PF-04).

**Findings:** no Critical, High or Medium finding. Ten Low findings and four nits, most of them print layout or documentation.

**Recommendation:** accept the fix pass with PF-01 and PF-02 fixed. Both are small:
- PF-01: let the break-even rule apply to column B, and add a guard.
- PF-02: reword one message.

The rest can go with the next pass. Anything sent to Richmond from this build needs Jason's read of the PDF first. Client-facing work needs human review.

## 2. Findings

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| PF-01 | **PP-08(a) is not fixed.** "below the smallest multiple in the table" still wraps to four lines in the first figure column of the pool break-even table: main PDF p. 22 ("Smaller class" row) and held p. 20. The two-line rule applies only for `c > 2` (`sw/lo.py:389`). This note sits in column B, so it falls through to the general cap. In `Summary_render_sections.xlsx` sheet S11, B8 (width 11.3) gets a row height of 48 (four lines), while F4 to F7 get 24. The report lists the item as done | Low | high | Shown (PDF, render workbook, code) |
| PF-02 | **PP-11 is incomplete; choice 11's claim is wrong for one message.** The CK-053 message `CONTINUING_NEGATIVE` (`sw/workbook.py:72`, used at 4733 to 4738) reads "warning: continuing revenue is negative ($...): continuing.awards_usd exceeds continuing.paying_count x tuition". It carries two config keys into a client-visible Checks cell. It is a live Excel formula: under `ntr_goal_basis: all_jd` it fires whenever continuing revenue goes negative, including after a What-If tuition edit. Test 35 scans only messages that fire in the builds as built, where this one does not. `config/richmond.yaml` names `all_jd` as a value for the local config (line 5) | Low | high | Shown (code); not rendered firing |
| PF-03 | **PP-08(b) is partly fixed.** On the pool what-if's first page (p. 18), A:B hold "F. What if top-score applications / grow more" on two lines, and column C holds "or less than in the base year?" on the first line. The title therefore reads out of order. The continued page (p. 19) shows only "F. What if top-score applications grow more". The page header carries the whole title on both pages. Same in held | Low | high | Shown |
| PF-04 | **`--standing` ignores mutants that are not in the full run.** `combine` updates only IDs already in the full report (`tests/mutation_check.py:1435`). So N213 and N214 never enter the standing, and a new mutant that was never run would not block "unresolved: none". README:96 says "Cite the counts `--standing` prints", which gives 275. README:17 and Methods:390 cite 277. README:98 and the test 20 row (README:189) list "N187 to N204, E205 to E212" without N213 and N214 | Low | high | Shown (code; `--standing` run read-only) |
| PF-05 | **Orphaned section headings.** On the Overview, "D. Priority segment: synthetic target states" ends p. 2 and its rows start on p. 3. This is new: the checkpoint's p. 2 had the heading and one row, and the label line and legend now take that space. On Definitions, "E. Incentive" ends main p. 35 and held p. 33 with its rows on the next page (not compared with the checkpoint) | Low | high | Shown |
| PF-06 | No test or mutant guards the break-even two-line rule (`is_breakeven_note`, `two_line_pt`) or the title-whole trim in `fit_heading_to_ab`. That is why PF-01 and PF-03 pass the suite. `test_24` tests the break-even values, not their print | Low | high | Shown (grep of `tests/`) |
| PF-07 | "not used (the goal covers the entering class only)" on the "Whole JD program figures" row starts under the fourth scenario and runs past the table's right edge (main p. 8, held p. 8). The checkpoint PDF p. 8 has the same layout, so this predates the pass | Low | high | Shown |
| PF-08 | README:17 says "desktop Excel not run". `output/excel_check/067384196fbb.json` (14:32) records a desktop Excel for Mac 16 copy of this build with 0 mismatches, 0 cells still at the sentinel and 0 formula differences (`rounding_probe` null, as expected for a live build). The line was true when written and is now stale | Low | high | Shown |
| PF-09 | Smaller documentation slips (subagent's findings unless marked; not each re-checked):<br>- "about seven minutes" for the LibreOffice tests (README:31, Quickstart:111); my two runs took about nine (538 s, 533 s; shown).<br>- The ASSUMPTION_LABEL text in the guides says it is on every label line while a shift or lift is set; the code puts it on the yield what-if and its break-evens only, never on Definitions, Notes or the reproduce class-table notice.<br>- "Scenarios in words" is named two ways (Quickstart:304 and Methods:321 against Quickstart:128).<br>- Stale docstrings at `tests/test_07_guardrails.py:321` and `sw/build.py:6-7`.<br>- Quickstart:16 lacks backticks on `c5ba63146164`.<br>- Quickstart:130 (step 3) opens `workbook.xlsx`, which exists only after the optional second build.<br>- Test 32's function is still named `...fits_two_pages`.<br>- README:31's list of LibreOffice tests omits test 23 | Low | medium | Subagent's, two counts confirmed (PF-04) |
| PF-10 | Choice 14's conservative row heights leave visible gaps. The largest are the blank band between the label line and the table on p. 17, and between the growth-to-date row and the table header on p. 18. They also show as tall single-line rows in A, B and D. Text is never cut | Low | high | Shown |
| PF-11 (nit) | The Definitions text OUT-028 says the band is "printed from its lowest to its highest score; a band, not a single score". Notes says "Score bands: band, not a score" (`labels.BAND_NOT_SCORE_LABEL`). PP-04 now prints a one-point band as a single score ("166"). Not visible in the synthetic build, which has no one-point band | Nit | high | Shown (text) |
| PF-12 (nit) | In `sw.reproduce.from_fixture`, a null or empty `client.small_cell_policy` passes the early check (`sw/config.py:127`, `if v is None: return`). The fixture is then read, and the policy is refused afterwards by `validate`'s required-key check. The refusal still happens. The build path refuses before any data are read | Nit | high | Shown (run) |
| PF-13 (nit) | The narrative's members format prints "" for an empty `members_label` in Python but " ()" in the Excel formula (`sw/narrative.py`). No config sets it empty today | Nit | medium | Suspected (code read; not run) |
| PF-14 (nit) | The target sentence keeps a trailing space after its last sentence (`sentence & " "`, no TRIM, as section 6 requires). It is invisible in print | Nit | high | Shown |

## 3. 0F items

| Item | State | Evidence |
|---|---|---|
| 1 N47: About These Figures; Overview | Done | Sheet order README, About These Figures, Overview, Charts.<br><br>**About:** title; one label line without the fixed-plan note (choice 1); Key terms (5 bullets, no "--" bullet); Scenarios; What shapes these figures. No legend, since every synthetic scenario has a description. Print title row 2, fit to page. One PDF page (p. 1), within the three-page limit.<br><br>**Overview:** title, one label line, the legend in row 3, the header in row 4. `freeze_panes` B5, print titles `$2:$4`, no row break. Two PDF pages (pp. 2 and 3), with the label, legend and header repeated on p. 3.<br><br>PDF order: About p. 1, Overview pp. 2 and 3, Charts pp. 4 to 6 |
| 2 PP-13: target-outside-range sentence | Done | LibreOffice copy of a fresh main build, What-If edits:<br>- Targets 96 (Smaller class) and 99 (Out-of-state incentive): the About row (row 23) names three scenarios, because "Larger pool, softer yield" inherits 99 from its parent. The text equals a Python build with the same targets.<br>- Targets 96 and 141: names three scenarios. 141 is above the cap, so the build refuses it; only the What-If path can reach it.<br>- At 100 and 140, and back at 120: the row is empty.<br>- Main build as built: empty |
| 3 PP-17: plausible-span sentence | Done | Present on About in the main build: "If the admit plan is not adjusted, classes from 120 to 150 are plausible; the acceptable range is 132 to 140 and the ceiling 140."<br><br>Absent in a build whose synthetic local config sets `class.plausible_range: null` |
| 4 PP-14: harness statuses | Done (see PF-04) | In a scratch copy, N187 was redefined to sleep 3,000 s on import, with a `--timeout` of 60:<br>- Status `timeout`, `caught_by` empty.<br>- The summary prints "timeouts (not caught...): 1 (N187)". Exit status 1.<br>- `--standing` in that copy: "271 caught, 3 survived, 1 timeout; unresolved: N187 (timeout), N195, N199, N204 (survived)", exit 1.<br><br>On the real reports (read-only): Python 275 caught, Excel 219 caught, unresolved none, exit 0 in both |
| 5 PP-01, PP-16: docs | Mostly done | Subagent: 21 of 23 section 8 rows fixed. ASSUMPTION_LABEL is partly fixed; the remaining slips are under PF-04, PF-08 and PF-09 |
| 6 PP-02: small-cell refusal | Done (PF-12) | Synthetic local configs over `config/synthetic.yaml`, through `config.load` (build path):<br>- `default` and `"suppress<10"`: ConfigError with the 0F text.<br>- `None` and `NONE`: load (YAML strings; compared case-blind with `none`).<br>- `null`, `~` and empty: "missing required config values".<br><br>`reproduce.from_fixture` with a missing fixture path: `default` and `"suppress<10"` give a ConfigError before the fixture is touched; null passes to the fixture read (PF-12) |
| 7 PP-03: `--config-local` in the Excel check | Done | Synthetic local yaml in scratch (`ntr_target: 4500000`, `class.plausible_range: null`), sentinel build `283602402d41`, LibreOffice recalculation, then:<br>- With the flag: 0 mismatches on every sheet, exit 0.<br>- Without it: refused (RunLog names a local config), exit 2.<br>- With `config/synthetic.yaml` (inside the repository): refused, exit 2.<br>- With a missing file: exit 2.<br>- With a different local value: build id differs, exit 2 |
| 8 Print and labels (PP-04 to PP-10, PP-12, PP-18 to PP-20) | Done but PF-01, PF-03 | See section 6 |
| 9 PP-11: Checks text; label review v4 | Done but PF-02 | Desktop Excel copy's Checks sheet: 59 labels and 21 messages as built, none with snake_case or code.<br><br>`--since` round trip in a scratch copy of the dictionary folder:<br>- v3 to v4: 539 rows, label 3, definition 2, new row 20, dropped 1. Cell for cell equal to the builder's v4.<br>- v4 to v5: all 0. v5 to v6: all 0. No dropped row repeats.<br><br>Jason's `client_labels_review_v3_JEC.xlsx` and `v4_JEC.xlsx` equal v3 and v4 (no marks). The `v2_JEC` marks were applied in an earlier pass |
| 10 PP-15: validity text | Done | Test 13 asserts the exact texts; the contract comment and README row match |
| 11 Tests | Done (PF-06) | Test 35 collects 24 tests (22 functions, two of them run for two builds), one more than the report's 23: the round trip. Changes to tests 7, 10, 13, 18, 23, 28, 31 to 34 match the spec. Test 10's relaxed clearance (a short right-aligned "--" neighbour) and test 34's marker-column exemption are narrow |

## 4. Figures and the 255-character scan

| Build (seed 101) | Checkpoint id | Fix id | Names | Cells | Differing |
|---|---|---|---|---|---|
| Main | `c5ba63146164` | `067384196fbb` | 136 | 4,253 | 1 (`in_seg_members`, text) |
| Held | `35359868d857` | `08a9a0344956` | 136 | 4,253 | 1 (same) |
| Synthetic reproduce | `4609ab07be65` | `14c545927a46` | 136 | 2,949 | 1 (same) |

The comparison reads each name's cached values: exact for text, 1e-12 relative for numbers. No name was added, removed or moved. The rendered PDF agrees: B on p. 8 and the Overview table match the checkpoint figure for figure.

**Scanner.** My scanner reads the raw XML: sheet formulas, conditional formats, validations, defined names and chart references.

| File | Formulas | Longest quoted piece | Over 255 | Unquoted What-If | `Levers!` |
|---|---|---|---|---|---|
| Main (fix) | 67,326 | 255 (pool strip working-values note, split by the builder's splitter) | 0 | 0 | 0 |
| Held (fix) | 63,753 | 255 | 0 | 0 | 0 |
| Reproduce (fix) | 44,506 | 255 | 0 | 0 | 0 |
| Main sentinel (`output/synthetic/2027/067384196fbb/`) | 67,326 | 255 | 0 | 0 | 0 |
| Main (checkpoint) | 67,323 | 255 | 0 | 0 | 0 |
| Control (300-character literal, unquoted What-If) | 2 | 300 | 1 | 1 | 0 |

The fixture reproduce build was not scanned in this review.

## 5. File times, late changes, mutation

**File times (shown).**
- The last `sw/` change is `sw/contract.py` at 09:33:10 (`lo.py` 09:31:52; `workbook.py` and `config.py` 09:21).
- The builder's suite runs started at 09:50.
- The full mutation runs ran from about 10:10 to 12:06:49 (Python) and from about 12:21 to 13:59:34 (Excel). The reruns ended at 12:20:54 and 14:09:24.
- No file under `sw/` changed after the full runs.

**Late changes.** These came after the Excel full run:
- `tests/test_35_polish_fix.py` (14:01:28)
- `tests/mutants_polish_fix.py` (14:01:48)
- `docs/data_dictionary/build_dictionary.py` (14:01:20) and `Data_Dictionary.md` (14:01:49)

Earlier, `tests/compare_excel_saved.py` changed at 12:07:49 (the N195 fix).

What they do matches the report:
- `--since` reads its own sheet's columns ("revised label", "label now", the note column) and skips "(dropped)" rows. It always writes the next version number. My round trip confirms there are no repeated drops.
- N199 is retargeted. N213 and N214 are new, and caught on the 14:09 rerun.

Every catch credited to test 35 in the full runs (Python 15, Excel 4) and in the reruns (3, then 2) names a test that exists in the final test 35. The catches were made against the earlier test 35, but `sw/` is unchanged.

**Mutation logs (shown).**

| Run | Baseline | Result | Timeouts |
|---|---|---|---|
| Python full (`report.json` = `report_fix_full.json`), 12:06:49 | 377 passed, 98 skipped (475) | 272 caught, 3 survived (N195, N199, N204) | none |
| Rerun N195, N199, N204, 12:20:54 | | 3 caught | none |
| Rerun N213, N214, 14:09:24 | 378 passed, 98 skipped (476) | 2 caught | none |
| Excel full (`report_excel.json` = `report_excel_fix_full.json`), 13:59:34 | 269 passed, 3 skipped (272) | 219 caught | none |

Counting no timeout as caught, the result is 277 of 277 Python mutants (275 in `--standing`, PF-04) and 219 of 219 Excel mutants.

Some catches are weak, though valid:
- N185 is caught by `test_28::test_names_exist`, a name-existence check.
- E207 is caught only with the fixture (`test_06_reproduce`).

N180 is now caught by test 34's blank-cell test, as 0F asked.

## 6. PDF pages

I read all 40 pages of `output/synthetic/2027/067384196fbb/workbook_sentinel_Summary.pdf` and all 38 pages of the held PDF from my suite run (build `08a9a0344956`), as images.

| Item | State | Pages |
|---|---|---|
| PP-04 one-point band | Not visible in the synthetic build (no one-point band); covered by test 35 (Python) and E207 (Excel, fixture) | n/a |
| PP-05 bold runs without an Overview | Not checked by eye (no reproduce PDF rendered); test 35 `test_bold_runs_by_position` covers the reproduce build | n/a |
| PP-06 strip headers | Fixed: fully bold | 15, 16, 19, 21 |
| PP-07 footnotes on later column groups | Fixed: full text on each group | 20, 21, 26 to 28 |
| PP-08 (a) break-even wrap | **Not fixed (PF-01)** | 22; held 20 |
| PP-08 (b) pool title | **Partly (PF-03)** | 18, 19; the trim title on p. 23 splits at a sentence boundary, acceptable |
| PP-08 (c) marker rows | Fixed: one line. Tall blank rows remain elsewhere (PF-10) | 18, 20 |
| PP-09 "--" alignment | Fixed: right-aligned, texts padded ("-- valid", "-- current", Built from row) | 7, 9, 12, 32 |
| PP-10 legend once | Fixed: About has none (all scenarios described); Overview once, repeated with the header rows | 1 to 3 |
| PP-12 internal citations | Fixed in client cells. My citation scan of the sentinel workbook finds only RunLog B14's list of uncommitted `.md` paths (a log) | n/a |
| PP-18 chart cosmetics | Fixed: cap label below the line at the right (p. 5); "Chance (%)" (choice 8); taller chance chart. The "under 5%" labels are still close but legible | 4 to 6 |
| PP-19 footers | Fixed: "page n of 40" (held "of 38") on every page | all |
| PP-20 nits | Fixed: marker column blank outside its row; narratives read "priority segment (synthetic target states)"; held note ends with a period | 19, 21, 30, 31; held 6 |

The page order is About p. 1, Overview pp. 2 and 3, Charts pp. 4 to 6, then:

| Pages | Content |
|---|---|
| 7 | A |
| 8 | B |
| 9 and 10 | C |
| 11 | D |
| 12 | E |
| 13 to 28 | F |
| 29 | G |
| 30 and 31 | Scenarios in words |
| 32 | H |
| 33 to 39 | Definitions |
| 40 | Notes |

The held PDF follows the same order. Its held columns collapse to "median and percentile figures", and its footers read "page n of 38". It shows the same PF-01, PF-05 and PF-07.

## 7. Builder's choices (report section 4)

| # | Choice | Assessment |
|---|---|---|
| 1 | About's label line without the fixed-plan note | Accept. The note prints whole as a paragraph on the same page; Jason can ask for identical lines |
| 2 | "--" legend on About only when a scenario lacks a description | Accept. It matches 0F item 8 (once per sheet, where "--" appears) |
| 3 | Target sentence as the last paragraph; row keeps one line's height in Excel | Accept. In the render the row collapses to 3 points when empty and fits its lines when filled. In desktop Excel an empty line shows under What shapes these figures, which is harmless |
| 4 | Overview rows 2 to 4 repeat on every page | Accept. It keeps the legend beside the "--" on p. 3. It contributes to PF-05's orphaned heading |
| 5 | Marker column blank outside its row | Accept. Test 34's exemption is limited to that column |
| 6 | "--" right-aligned in the print only | Accept. Test 7's three-format limit is a recorded rule. Workbook readers see left-aligned "--" in text rows, as before |
| 7 | A:B merge only where B is empty and C has no left-aligned text | Accept. Test 10 found the touching texts that the narrower rule avoids |
| 8 | "Chance (%)" axis title | Accept. The longer title ran above the plot |
| 9 | Pool chart cap label below the line at the right | Accept for synthetic. Recheck on the Richmond render, where lines may run near the cap at the right |
| 10 | Synthetic `members_label` "synthetic target states" | Accept. It is the only input difference from the checkpoint |
| 11 | Inline computed Checks messages have no dictionary rows | Accept the scope, not the claim. `CONTINUING_NEGATIVE` carries config keys (PF-02). The other inline messages I read are plain |
| 12 | Reworded Checks labels keep their analyst names | Accept. Analyst names are not client text; test 28 ties them to code |
| 13 | Rounding probe label without its expression | Accept. `compare_excel_saved.py` still reports the expression for reproduce builds |
| 14 | Conservative row heights | Accept for now: nothing is cut. The gaps on pp. 17 and 18 (PF-10) are the most visible cost. A measured text width would fix them |

## 8. What was not verified

- **Fixture reproduce build:** not scanned for 255-character pieces, and its PDF not rendered or read. PP-04 and PP-05 in reproduce mode rest on tests 35 and 6.
- **The full mutation harness:** not rerun. Its figures come from the reports and logs listed in section 5.
- **Desktop Excel:** not run by me. The 0-difference result is Jason's run, read from `output/excel_check/067384196fbb.json`.
- **What-If data validation:** whether the What-If sheet's validation stops a typed class target above the cap. My 141 edit was written by openpyxl, which bypasses validation.
- **PF-05's Definitions heading:** not compared with the checkpoint PDF.
- **PF-13:** not run.
- **Subagent findings (PF-09):** not each re-checked, apart from the counts in PF-04.
- **Choice 9 in a client build:** not checked on any client build.

**Load during the runs:** my 60 s forced-timeout run overlapped the last minutes of the suite run with the fixture. It ran test_00 only, with no LibreOffice. No other heavy job ran during either suite run.
