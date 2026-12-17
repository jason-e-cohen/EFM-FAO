# Final polish follow-up build review (spec 0G)

**Date:** December 12, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` sections 0E to 0G; `DECISIONS.md` Dec 9 and both Dec 10 entries; `CLAUDE.md` (amended label rule); `Reviews, Audits, and Specs/Review_Polish_Fix_Build.md` (PF-01 to PF-14); `Reviews, Audits, and Specs/Report_Polish_Final_Build.md`; `Reviews, Audits, and Specs/PDF_Notes_Dec02.md`, "Jason's notes on build 067384196fbb" (JL-1 to JL-7) | **Build reviewed:** working tree on `537a210` with the uncommitted 0G changes; synthetic build `611d9baad791` (held `68cd91e021c5`, synthetic reproduce `a820f5401015`)

**Data:** synthetic only. The Yellow Arrows fixture was read only on this Mac, through `YA_FIXTURE_PATH`, by my suite run with the fixture. This review quotes no figure from it. Nothing under `~/client_data` was opened or listed. Every figure below comes from the synthetic world (seed 101).

**What was written:** nothing was fixed or committed. This review is the only file written in the repository. My two suite runs rewrote the git-ignored outputs under `output/phase1/` to `output/phase4/`, as any run does. `build_dictionary.py --check` was run in the tree (read-only; it reported "current").

**Scratch files** (`/private/tmp/claude-502/s/914917925252/scratchpad/`):
- `base/` (`git archive 537a210`), `cur/` (copy of the working tree), `out_base/`, `out_cur/`: builds on seed 101
- `tools/`: `scan_xlsx.py`, `compare_names.py`, `moved.py`, `axis_push.py`, `pdf2png`, `pdftext` (the first two copied from the Dec 10 reviewer's scratch, read before use)
- `axis/`: the What-If edits for CK-062, with the rendered PDF of one edit
- `img/main/`, `img/held/`, `img/base/`, `img/edit/`: page images
- `suite_nofix.log`, `suite_fix.log`

**Mutation:** I read the reports and logs and ran `--standing` in both modes. I did not rerun the harness.

## 1. Verdict

The pass does what 0G asks, with one chart defect that affects accuracy (FP-01) and a side effect of JL-7 that leaves 14 of 43 pages without a section title (FP-02). No computed figure changed. The report's suite, mutation and `--standing` figures reproduce.

**Suite (one at a time, nothing else heavy running)**

| Run | Result | Time |
|---|---|---|
| Without `YA_FIXTURE_PATH` (12:43 to 12:52) | 426 passed, 73 skipped, 0 failed; every skip is a fixture skip | 544 s |
| With it (12:52 to 13:01) | 496 passed, 3 skipped, 0 failed; the 3 skips are test 6's Baseline `ntr`, `margin_score`, `margin_gpa` ("not derivable from the file") | 535 s |

Both equal the report's counts (section 2).

**Build id:** `611d9baad791` again from the same inputs, on Dec 12 (default date) and with `--prepared 2027-01-05` and `--prepared 2026-12-31`. `537a210` (`git archive`) gives `067384196fbb` again.

**Figures:** in the main, held and synthetic reproduce builds, every named range matches the `537a210` build on seed 101: 136 names, 4,253 cells (2,949 reproduce), 0 differing cells (section 4).

**Mutation:** Python 296 of 296 caught, Excel 222 of 222 caught, 0 timeouts, every catch names a failing test. `--standing`: unresolved none in both modes, exit 0 (section 5).

**Findings:** no Critical or High finding. One Medium, five Low, five nits.

**Recommendation:** accept the pass after FP-01 and FP-02 are fixed. Both are small:
- **FP-01:** pick a number format that shows the chosen step, or keep steps the format can print, and add a test that every gridline label prints its exact value.
- **FP-02:** give pages that continue a section down the page the section title, with "(continued)".

FP-03 to FP-06 can wait for Jason's read of the PDF. The desktop Excel check on `611d9baad791` is still to run (section 8). Anything sent to Richmond from this build needs Jason's read of the PDF first, and client-facing work needs human review.

## 2. Findings

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| FP-01 | **Chart gridline labels misstate their values.** The merit chart ("Where do merit dollars go?") has a step of $250,000 (`chart9.xml`: `majorUnit` 250000) and the format `"$"#,##0.0,,"M"`. Its labels read $0.0M, $0.3M, $0.5M, $0.8M, $1.0M, $1.3M, $1.5M, $1.8M, but the gridlines mark 0.25, 0.75, 1.25 and 1.75 million (main p. 9, held p. 9). The cause is general: `nice_axis` (`sw/workbook.py:4443`) can choose a step of 2.5 times a power of ten, while each chart's format is fixed (`fitted_axis` calls at 4311, 4326, 4391, 4409, 4428). So the class charts (`#,##0`) and the revenue chart (one decimal in millions) would mislabel too on data that picks a 2.5 step. Test 36 checks the bounds, the step and the interval count, not whether the format can print the step | Medium | high | Shown (PDF, chart XML, code) |
| FP-02 | **Pages that continue a section down the page have no section title.** JL-7 and 0G item 14 put the date line in the page header in place of the section title (`sw/lo.py`, `_section_copy`: `oddHeader` is `header` when given). In `067384196fbb` that header was the only title on these pages (base p. 20: "F. What if top-score applications grow more or less than in the base year?"). Now they show the statement and the table only: main pp. 13 (C), 19 (yield what-if), 23 and 24 (pool what-if), 29 to 31 (class table), 34 (Scenario Descriptions), 37 to 42 (Definitions); held pp. 13, 19, 22, 27 to 29, 32, 34, 36 to 41. On the pool what-if this contradicts 0G item 3 (PF-03: the title "on continued pages, or ... '(continued)' after"). Choice 11's claim holds only for pages continued across, where A:B repeat (pp. 21, 22, 26 to 28). Tests 10 and 36 check the A:B title, not the down-continued pages | Low | high | Shown (PDF, code) |
| FP-03 | **After a What-If edit, nothing on the Charts sheet says a chart is cut off.** CK-062 fires and asks for a rebuild (section 3, item 12(d)). The Charts sheet has no live cell; its only "axis" text is the static note OUT-381. In my rendered PDF after a Baseline pool multiplier of 1.6 (`axis/pool_up/`, p. 4), the whiskers of four scenarios run past the top of the class chart (200) and the revenue chart ($5.0M) and stop at the frame, with no end cap, under the note "The vertical axis starts near the lowest value shown". 0G item 12(d) asks only for the Checks row, so this is within the spec. A reader who never opens Checks would not know | Low | high | Shown (LibreOffice recalculation, render) |
| FP-04 | **Cap labels collide on three charts.** Class chart: "Class cap" overprints the last scenario's dot (main p. 4, held p. 4). Pool what-if: "Class cap" runs into the legend entry "Growth to date" and reads "Class cap·····Growth to date" (main p. 6, held p. 6). Yield chart: the label touches the legend's line samples (main p. 8, held p. 8). The report (choice 10) names pp. 4 and 8 only | Low | high | Shown |
| FP-05 | **Paired charts are only just above the size floor.** Where two charts share a page, each plot area measures about 104 pt high in the PDF (class, revenue, pool chance, tuition, smaller-class and merit charts; measured from page images, within about 3 pt). That is just above test 36's 100 pt minimum. About 170 pt is blank under the second chart on pp. 4, 7 and 9. The class chart's plot in `067384196fbb` was about 75 pt, so JL-1(c) is met in direction. Charts alone on a page are about 270 pt. Test 36 computes the height from the chart layout and print scale, not from the PDF as 0G item 12(e) words it | Low | medium | Shown (images); the test's method from code |
| FP-06 | **The smaller-class chart's axis is fitted to all five scenarios, while the chart shows one.** Choice 7 fits every scenario's class-table revenue, so the chart keeps its axis when Inputs picks another scenario. For Baseline the line spans $2.15M to $3.62M on a $1.00M to $4.00M axis: 38% of the axis lies empty below the line, 51% in all (main p. 9). Test 36's 35% limit is measured over all scenarios' values. A judgment call: fitting the chosen scenario would show more of the slope, at the cost of a CK-062 flag whenever the choice changes | Low | high | Shown |
| FP-07 (nit) | Tuition chart: the x axis has no major unit (`chart7.xml`). LibreOffice labels it 5.0 to 6.4 in steps of 0.2, while the points sit at 5.0, 5.5, 6.0 and 6.5; the last point has no label (main p. 7). Not checked in Excel | Nit | high | Shown in LibreOffice |
| FP-08 (nit) | The Summary's row-2 date line wraps mid-phrase: "Prepared December 11, 2026 \| Applications to date as / of November 15, 2026" (main p. 10, held p. 10). The page header prints it on one line | Nit | high | Shown |
| FP-09 (nit) | About These Figures: "built in at a combined variation of 0.118" (OUT-379) gives leadership a bare number with no unit or meaning. It meets 0G item 13's "one plain sentence with the combined figure" | Nit | medium | Shown (text); the readability judgment is mine |
| FP-10 (nit) | On the pool what-if and class-table pages, the statement starts at column C, not at the left margin. On the first pages A:B hold the title. On pages continued down the page (pp. 23, 24, 29 to 31) A:B are empty and the statement still starts at C | Nit | high | Shown |
| FP-11 (nit) | Same as before this pass: "not used (the goal covers the entering class only)" under the tuition what-if wraps to three lines in one column (main p. 16; `067384196fbb` p. 13 the same). PF-07's merge covers section B's row only | Nit | high | Shown |

## 3. 0G items

### PF items (items 2 to 10)

| Item | State | Evidence |
|---|---|---|
| 2 PF-02 | Done | `labels.CONTINUING_NEGATIVE` is the 0G text. My scan of the built Checks sheet found no config key or code name (one column header, `cell_id`, F3, which predates this pass). Test 35's scan of every message constant passed in both runs |
| 3 PF-01, PF-03, PF-06 | PF-01 done; PF-03 done across pages, not down (FP-02) | Break-even notes on p. 25 wrap to two lines in every column, B included. Pool what-if title whole in A:B on pp. 21, 22; absent on pp. 23, 24. Guards: N220, N221 |
| 4 PF-04 | Done | `--standing` prints "defined mutants: 296" and "222"; the code drops results for mutants no longer defined and counts a defined mutant with no result as unresolved (`tests/mutation_check.py:1445` to 1462) |
| 5 PF-05 | Done | Definitions: p. 38 ends early and "D. Priority segment" opens p. 39 with its rows (held pp. 37, 38). No heading ends a page in either PDF |
| 6 PF-07 | Done for section B (FP-11) | p. 11: the text spans Baseline to Larger pool and stays inside the table |
| 7 PF-08, PF-09 | Done (spot-checked) | README test 36 row; mutant ranges through N233 and E215 (README:99); "Scenarios in words" now only in test 36's negative assertion; README:18 state line. Not every guide line re-read |
| 8 PF-11 to PF-13 | Done | OUT-028, OUT-195 and Notes text (p. 43: "a band of scores, or a single score where the band is one point wide"). PF-12 code read (`check_small_cell_policy(..., missing_ok=False)` before `load_fixture`). PF-13 code read; test 36's LibreOffice test passed |
| 9 What-If class target | Confirmed | Test 36 (`test_what_if_class_target_flagged`) passed in both runs. I did not repeat it by hand |
| 10 PF-10 | Not changed, as allowed | The tall blank rows remain (pp. 11, 20, 21) |

### Item 12: JL-1, readable charts

**Axes in the chart XML** (sentinel `611d9baad791`):

| Chart | Axis | Step | Intervals | Data span | Assessment |
|---|---|---|---|---|---|
| Class (dots) | 80 to 200 | 20 | 6 | 99 to 182, cap 140 | Fitted |
| Revenue (dots) | $2.5M to $5.0M | $0.5M | 5 | $2.68M to $4.57M, goal $4.3M | Fitted |
| Chances | 0 to 100% | 10% | 10 | n/a | Fixed by 0G |
| Pool what-if | 100 to 200 | 20 | 5 | 117 to 187, cap 140 | Fitted |
| Pool chance | 0 to 100% | 20% | 5 | 8% to 97% | Fitted (clipped at 0 and 100%) |
| Smaller class | $1.0M to $4.0M | $0.5M | 6 | all scenarios $1.52M to $3.67M; plotted $2.15M to $3.62M | FP-06 |
| Tuition | $3.50M to $3.75M | $0.05M | 5 | $3.52M to $3.71M | Fitted; x axis FP-07 |
| Yield | 100 to 180 | 10 | 8 | 109.5 to 170.6, cap 140 | Fitted |
| Merit (bars) | $0 to $1.75M | $0.25M | 7 | from zero | Labels wrong (FP-01) |

**What the pages show:**
- **Dots and whiskers:** class and revenue are dot-and-whisker charts, each dot in its scenario's color (Baseline grey, then blue, orange, green, pink). The cap is a dashed line labelled "Class cap"; each target is a dash, labelled once at the right as "Class target"; the revenue goal is a dashed line labelled "Revenue goal for the entering class".
- **Pages:** charts run on pp. 4 to 9 with at most two per page. The chance, pool what-if and yield charts each have a page to themselves.
- **Legends:** at the right, in bar order on the chance chart.
- **Axis note:** printed under every chart whose axis does not start at zero, and only there.
- **Earlier build:** the class and revenue bars in `067384196fbb` (p. 4) ran from zero at about 75 pt; the differences between scenarios are now visible.

**(d) What-If edits (my LibreOffice copies of a fresh build):**

| Edit | CK-062 rows that fire |
|---|---|
| Out-of-state incentive tuition +30% | revenue, smaller class, merit |
| Same at -30% | revenue, smaller class, tuition, yield |
| Baseline pool multiplier 1.6 (inherited by three children) | class, revenue, smaller class, tuition, yield, merit |
| As built | all eight OK |

The message each time: "A plotted value lies outside this chart's value axis; rebuild the workbook to refit the axis." Nothing on the Charts sheet tells a reader (FP-03).

### Item 13: JL-2, the plain-language statement

- **PDF text, all 43 main and 42 held pages:**
  - The statement opens once on every page.
  - The analyst strings ("Response based on client-input", "Year-to-year variation included", "Includes client-input", "Segment share assumed", "Segment counts allocated") appear only in Notes on method (main p. 43, held p. 42).
- **Parts, by page:**

  | Pages | Parts |
  |---|---|
  | About | response and What-If |
  | Overview | all four |
  | Chance chart | segment part (a scenario sets a segment goal) |
  | Sections D, E, H and Scenario Descriptions | segment part |
  | Pages with no chances (E, tuition what-if, break-evens, G) | no chances part |
  | Definitions and Notes | response part only |

- **Workbook scan** (main build):
  - The analyst labels remain on README, Inputs (rows 69 to 74), Response, the Ledgers, Trim, Distribution, RunLog and Summary.
  - On Summary they sit in Notes on method (B583 to B586) and in the working values and contract tables below the print area (A609 onward). None is on About These Figures, the Overview or Charts.
  - `RESPONSE_LABEL` stays in `sw/labels.py`.
- **Variation and response cases:** About gives the combined variation in one sentence (FP-09). Notes on method adds the "Response cases" row with the three slopes (1.00, 0.50, 1.50).

### Item 14: JL-3, JL-4, JL-7, the date line

- **Build id:** absent from every client page; present on README B4 and RunLog B3 only. Neither `611d9baad791` nor `68cd91e021c5` occurs in either PDF's text.
- **Date line:** "Prepared {date} | Applications to date as of November 15, 2026" in row 2 of About, the Overview and the Summary, and in the page header of every PDF page. So it prints twice on main pp. 1, 2 and 10 (choice 4).
- **`--prepared`:**

  | Value | Result |
  |---|---|
  | Default | the build day (Dec 12 in my builds) |
  | `2027-01-05` | "Prepared January 5, 2027" in row 2 and in the header |
  | `2026-12-31` | "Prepared December 31, 2026" |
  | `2027-13-40` | exits with "--prepared must be a date as YYYY-MM-DD, not '2027-13-40'" |

  The build id is `611d9baad791` in every case. RunLog rows 17 and 18 record the date and the line.

### Item 15: JL-5, JL-6

- "Scenario Descriptions" heads p. 33 (held p. 31).
- Baseline's "Changes from parent" row reads "Baseline is the parent scenario from which the others are built."
- About's Scenarios list still gives Baseline's description from the scenario file (choice 5).

### Item 16: label review v5

- My `--since output/client_labels_review_v4.xlsx` run in a scratch copy reproduces `output/client_labels_review_v5.xlsx` cell for cell (554 rows). The counts match the report: label 6, definition 2, new 14, dropped 0.
- The 22 changed rows read plainly and carry no client value.
- OUT-338 (the Summary's executive line) is 297 characters with its placeholder. It is static cell text, not a formula piece, so the 255-character limit does not apply.

## 4. Figures and the 255-character scan

| Build (seed 101) | `537a210` id | 0G id | Names | Cells | Differing |
|---|---|---|---|---|---|
| Main | `067384196fbb` | `611d9baad791` | 136 | 4,253 | 0 |
| Held | `08a9a0344956` | `68cd91e021c5` | 136 | 4,253 | 0 |
| Synthetic reproduce | `14c545927a46` | `a820f5401015` | 136 | 2,949 | 0 |

The comparison reads each name's cached values (exact for text, 1e-12 relative for numbers). No name was added or removed. 53 names (52 in reproduce) moved two rows down on Summary because of the new date line; the interface contract reads names, not addresses. The cached values are Python's. LibreOffice's agreement with them is test 3's, which passed in both of my runs.

**Scanner.** It reads the raw XML of each file: sheet formulas, conditional formats, validations, defined names and chart references. It shares no code with `sw/`.

| File | Formulas | Longest quoted piece | Over 255 | Unquoted What-If | `Levers!` |
|---|---|---|---|---|---|
| Main (0G, my build) | 67,419 | 255 (the statement, split) | 0 | 0 | 0 |
| Held (0G) | 63,846 | 255 | 0 | 0 | 0 |
| Synthetic reproduce (0G) | 44,506 | 255 | 0 | 0 | 0 |
| Sentinel `output/synthetic/2027/611d9baad791/` | 67,419 | 255 | 0 | 0 | 0 |
| Main (`537a210`) | 67,326 | 255 | 0 | 0 | 0 |

The fixture reproduce build was not scanned.

## 5. Mutation

**Reports** (`output/mutation/report.json`, `report_excel.json`; logs `final_python.log`, `final_excel.log`):

| Run | Finished | Baseline | Result | Timeouts | Longest mutant |
|---|---|---|---|---|---|
| Python, 6 jobs, fixture set | 17:05:45 | 398 passed, 101 skipped | 296 caught | none (`timeouts: []`) | 498 s |
| Excel, 6 jobs, fixture set | 18:54:11 | 293 passed, 3 skipped | 222 caught | none | 629 s |

The time limit is 900 s per suite run. Every mutant's `collected` equals the baseline's, so there is no count mismatch, and every `caught` names a failing test. Counting no timeout as caught, the result is 296 of 296 and 222 of 222.

**`--standing`** (run Dec 12, read-only):

| Mode | Output | Exit |
|---|---|---|
| Python | "296 caught; defined mutants: 296; unresolved: none" | 0 |
| Excel | "222 caught; defined mutants: 222; unresolved: none" | 0 |

**File times.** The last changes under `sw/` and `tests/` are `sw/build.py`, `tests/test_07_guardrails.py` and `tests/test_32_pd1.py` (Dec 11, 14:12:56), before the builder's suite runs (14:13) and mutation runs (14:36). `docs/data_dictionary/Data_Dictionary.md` changed at 21:49, from the label review run; `dictionary.csv` is from 13:59, and `--check` reports the render current. Today's build id equals the sentinel's, so code, data and dictionary are unchanged since.

**Weak catches** (valid, noted):
- N230 (the statement drops its chances part) and N231 (the date line drops the applications date) are credited to `test_28::test_names_exist`. The harness stops at the first failure, so whether test 36 would also catch them is not recorded.
- No mutant targets FP-01 (format against step); no test would catch it.

## 6. PDF pages

I read every page of `output/synthetic/2027/611d9baad791/workbook_sentinel_Summary.pdf` (43 pages) and of the held PDF from my first suite run (`output/phase4/Summary_render_hold.pdf`, 12:48, build `68cd91e021c5`, 42 pages) as images, and extracted the text of both.

| Pages (main) | Content | Notes |
|---|---|---|
| 1 | About These Figures | Date twice (header, row 2); statement; key terms; scenarios; What shapes these figures |
| 2, 3 | Overview | Statement and legend repeated on p. 3 |
| 4 to 9 | Charts | FP-01, FP-04 to FP-07 |
| 10 | A | FP-08 |
| 11 | B | |
| 12, 13 | C | p. 13 untitled (FP-02) |
| 14 | D | |
| 15 | E | |
| 16 to 31 | F | Untitled continuations on pp. 19, 23, 24, 29 to 31 |
| 32 | G | |
| 33, 34 | Scenario Descriptions | |
| 35 | H | |
| 36 to 42 | Definitions | |
| 43 | Notes on method | |

Footers read "page n of 43" (held "of 42") on every page.

**Held PDF:**
- Held figures collapse to "held until the LSAT basis is confirmed" and "median and percentile figures" columns.
- The chance chart leaves the held medians out and says so in its note.
- Notes ends "This workbook: held".
- It shows FP-01, FP-02 (pp. 13, 19, 22, 27 to 29, 32, 34, 36 to 41) and FP-04 as well.

## 7. Builder's choices (report section 3)

| # | Choice | Assessment |
|---|---|---|
| 1 | Statement parts by page | Accept. Each page prints the parts its figures need. Making the yield what-if's What-If part live is right: the statement speaks of scenarios, not of the table's own shifts |
| 2 | Segment wording "Priority segment ({members}) figures use ..." | Accept. Generic, and reads well with the synthetic members label |
| 3 | CK-053 message without the amount | Accept. The amount is on Summary |
| 4 | One date template; date twice on the first page of About, Overview, Summary | Accept, since 0G asks for both. FP-08 is the only visible cost |
| 5 | Parent text in Scenario Descriptions; on About only without a description | Accept as a reading of JL-6 (it replaced "Baseline: no parent scenario."). Jason may want it on About too: that is a one-line call for him |
| 6 | Notes "Response cases" row | Accept. It keeps the slopes visible once the label line went |
| 7 | Fixed axes, fitted over every scenario | Accept the fixed axes: LibreOffice's automatic line-chart axis starts at zero (not checked by me). The all-scenario fit costs the smaller-class chart readability (FP-06), and fixed bounds clip silently after edits (FP-03) |
| 8 | One series per scenario with #N/A elsewhere | Accept. Dots show in scenario colors in LibreOffice. Desktop Excel not checked |
| 9 | Six chart pages | Accept. Paired charts could be taller (FP-05) |
| 10 | Cap label positions | Partly. Collisions on pp. 4, 6 and 8, not only 4 and 8 (FP-04) |
| 11 | PF-03: whole title in A:B | Accept for pages continued across. Down-continued pages lose the title (FP-02) |
| 12 | PF-05 page model with 6% slack | Accept. It works on Definitions and the Overview; the cost is white space (p. 38) |
| 13 | PF-07 merge to the last headed figure column | Accept (p. 11). The tuition what-if's row is untouched (FP-11) |
| 14 | Item 9: no new condition | Accept. Test 36 and E214 confirm both checks follow What-If |
| 15 | Item 10: no row-height change | Accept, per 0G item 10 |

## 8. What was not verified

- **Desktop Excel:** not run. The fitted axes, the #N/A dot series with custom error bars, the page breaks and the header date line were checked in the XML and in LibreOffice only. The Excel check on `067384196fbb` does not carry over.
- **Fixture reproduce build:** not scanned and not rendered. Reproduce mode rests on test 6 and the fixture runs of the suite.
- **The mutation harness:** not rerun. Its figures come from the reports and logs.
- **Item 9:** not repeated by hand; test 36 covers it and passed twice.
- **FP-05 heights:** measured from page images at 1.4 times scale, not from the PDF's drawing operators.
- **FP-07:** LibreOffice only; Excel picks its own x-axis steps.
- **Guides:** README and both guides spot-checked (section 3, item 7), not read line by line.
- **Other seeds:** the chart findings (FP-01, FP-04, FP-06) are on seed 101 only. FP-01's cause is in the code and would show on any chart whose fit picks a 2.5 step.
- **LibreOffice's automatic axis behaviour** (choice 7's premise) was not tested.
