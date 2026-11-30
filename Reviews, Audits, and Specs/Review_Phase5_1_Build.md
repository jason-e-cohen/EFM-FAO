# Phase 5.1 build review

**Date:** November 30, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` sections 0B and 0C (v0.6.5) | **Build reviewed:** synthetic sentinel `944f1c404a6a` (working tree uncommitted; HEAD 0ac273f, which touches no prototype file) | **Report reviewed:** `Reviews, Audits, and Specs/Report_Phase5_1_Build.md`

**Data:** synthetic only. The Yellow Arrows fixture was read only by the test suite on this Mac, through `YA_FIXTURE_PATH`. No Richmond-supplied file was opened. No figure in this review comes from the fixture or from Richmond.

Nothing was fixed or committed. The only files written are this review and scratch outputs outside the repository (the desktop Excel report, LibreOffice recalculations of edited copies, PDF text and page images). The two suite runs rewrote the git-ignored test outputs under `output/` as a normal run does; the builder's PDFs were copied aside first and are the ones reviewed here.

## 1. Verdict

Phase 5.1 does what spec 0C asks, and the report's counts reproduce (section 3). The two-part s is computed correctly and used everywhere a variance is formed, in Python and in Excel. The approved label review is applied row for row. The Baseline comparison is scenario minus Baseline in every place it appears. Desktop Excel for Mac parity, which the report lists as not run, now passes on the sentinel copy Jason saved.

Two Medium findings concern what happens after a live edit in Excel, not the figures at build: the year-to-year variation label is a live formula only on the Summary header row, and the "exact calculation is current" flag ignores s. Neither changes a figure at build or in the PDF. Recommendation: accept for the `phase5-accepted` tag once Jason has decided on R51-01 and R51-02 (fix now, or carry them to PD-1), and has read the new wording in R51-03.

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| R51-01 | The shock label is static text in 15 notes (Overview, every Summary section, chart notes), so an edit to History or Inputs leaves stale figures beside a live header | Medium | high | Shown |
| R51-02 | "Exact calculation is current" ignores s: after an s edit the static exact segment chance still reads "current", and Checks reads OK | Medium | high | Shown |
| R51-03 | About ten client-visible strings were written after Jason's Nov 23 approval and have not been reviewed by him | Low | high | Shown |
| R51-04 | Inputs: the section header still says "placeholders until calibrated"; three notes cite internal documents | Low | high | Shown |
| R51-05 | The approved median definition says "median score" and is used on the GPA median row | Low | high | Shown |
| R51-06 | Stale "revenue given up" / "price of the target (Baseline minus scenario)" wording in README line 100 and `guides/Methods_Reference.md` | Low | high | Shown |
| R51-07 | The Summary header prints the data source with a code path (synthetic) or the cells file name (client build) | Low | high | Shown (pre-existing) |
| R51-08 | Excel gives an error value in every chance, not a message, if a History cohort's total admits or enrolled is edited to 0 | Low | medium | Suspected (not run) |
| R51-09 | PDF cosmetics outside the P5-2 list | Low | high | Shown |
| R51-10 | The label's three figures do not add up (0.11 + 0.043 is not 0.118); a reader may take that for an error | Low (judgment call) | medium | Suspected |

## 2. Findings

### R51-01. The shock label follows edits only on the Summary header (Medium, high confidence, shown)

Spec 0C: s_base and s are formulas "so they follow edits". The report (section 2, row "O37 in Excel"): "An edit to History moves s_base, s, the label and every figure that depends on them."

In the build, the label is a formula on `in_common_shock_sd`, `in_s_base` and `in_s` in three places only: Summary C3 (header), Summary B566 (Notes on method) and the five narratives (C331 to C339). Everywhere else it is text fixed at build:

- Overview A2 (the first page of the PDF);
- the note of every Summary section: A6, A26, A54, A90, A165, A213, A273, A342, A585, A742;
- the chart notes: Charts A17, H17, A40, A57, H57.

Shown: a copy of the workbook with Inputs C65 (s_year) set to 0.20, recalculated in LibreOffice (`lo.recalc`, forced-recalculation profile). Summary C3 then reads "Year-to-year variation included: 0.2 ... total 0.205"; Summary A6 and Charts A17 still read "0.11 ... plus 0.043 ... total 0.118". `in_s` moved from 0.1183 to 0.2047 and every chance moved with it. The same follows, by construction, for an edit to a History admits or enrolled cell (it moves s_base) and for switching `shock_source` on Inputs to `client` (the static notes keep the label and the "under 5%" sentence; not run).

Why tests pass: test 30's edit test checks the label on Summary row 3 only (`tests/test_30_two_part_s.py`, `hdr = ... cell(3, c)`); test 7 checks that each section carries the label text, which static text satisfies.

Effect: no figure is wrong at build or in the PDF (the PDF is rendered from a build). A client who edits History, s_year or the shock source in Excel sees two different variation figures on the same sheet. `common_shock_sd` and `shock_source` are marked "live" on Inputs.

Options (judgment call; what would change the choice is whether Richmond is expected to edit History or s in the workbook): (a) make each note a formula that reads Summary C3, or `shock_x(period=False)` as the narratives do; (b) keep the notes static and say so ("figures at build; the header row follows edits"), and correct the report's sentence. Option (a) touches the 15 notes and test 30's check; option (b) is text only.

### R51-02. The exact segment probability's status ignores s (Medium, high confidence, shown)

Spec 0C lists "the exact segment probability" among the uses of the total s. In Python it does use it (`risk.segment_exact`, `_s(lc)`). In Excel the exact value is a static copy, and its status row (`sw/workbook.py`, `status()`, P2-06) turns "stale" only when the segment's expected enrollment, its goal or the active segment changes. s is not compared.

Shown, same edited copy as R51-01 (s_year 0.20), scenario "Segment incentive": the normal-form chance of the segment goal moved from 0.4262 to 0.4414; the exact copy stayed at 0.4155 and row 363 still reads "current"; Checks reads the status, so it reads OK too. Before Phase 5.1, s was a single Inputs value that nobody was expected to change; now it moves with any History edit as well. A History edit usually also moves the segment's expected enrollment, which would trip the flag, so the s_year edit is the clean case; a History edit that moves s_base without moving the segment's expected enrollment would show the same thing (suspected, not run).

Fix if wanted: add `ABS(in_s - <s at build>) > 1E-9` to the status condition, with a mutant. The row is in the technical tier (H), which keeps this at Medium rather than High.

### R51-03. Client text written after the Nov 23 approval (Low, high confidence, shown)

The approved review (`output/client_labels_review_v2.xlsx`, 442 rows) matches `dictionary.csv` on label, definition, section, tier and order for every row except IN-041, OUT-177 and OUT-217, which the review itself marks "Phase 5.1 rewords this". Seven client-safe rows were added after the review and are not in it: OUT-294 to OUT-300 (status `drafted`; the illustrative label, the middle-case line, the (mean) and (projected) lines, the chance chart's note, "Whole JD program figures", "not used"). INT-064 and INT-065 (the s_base and s rows) print on Inputs column A but are `client_safe` N with no definition, so the Definitions section does not cover them. Jason has not seen these ten strings or the three reworded ones. Suggest a short look before the tag; no code change unless he edits them.

### R51-04. Inputs text (Low, high confidence, shown)

P5-3 holds as specified: no config key, code name or review ID in Inputs column A or the note column (column M); the grey column B keeps the code names. Two leftovers:

- The section header at Inputs A64 still reads "Risk and response (placeholders until calibrated)", while row 65 is now the calibrated public value.
- Notes cite internal documents a client cannot open: M65 "methodology section 6", M81 "spec section 4", M84 and M85 "spec section 2" (and M9 "methodology section 9", pre-existing).

### R51-05. "Median score" on the GPA row (Low, high confidence, shown)

OUT-020's approved definition reads "How likely the entering class's median score (the middle score of students who have one) is to be at or above the target." The same row serves the GPA median, so the Overview (PDF page 1) defines "Chance the median GPA is 3.83 or higher" as the chance of a median score. This is Jason's approved wording (the Phase 5 text was measure-neutral), so it is his call; a `{measure}` placeholder would fix it.

### R51-06. Stale Baseline-comparison wording outside the build (Low, high confidence, shown)

The build, the dictionary, the contract and the tests are consistent (section 3, item 3). Two documents are not: README line 100 (Overview row) still lists "revenue given up against Baseline", and `guides/Methods_Reference.md` line 278 still has "Price of the target (Baseline ntr_y1 - scenario ntr_y1)". The guides are refreshed at each accepted phase (CLAUDE.md), so the second belongs to that refresh.

### R51-07. Data source on the printed Summary (Low, high confidence, shown; pre-existing)

The Summary header (PDF page 6) prints "data: synthetic (sw/synth_cells.py, seed 101)". For a cells-file build it prints the file's base name (`sw/build.py` line 174), which for Richmond would put a file name on a client page. Same text at HEAD, so not a Phase 5.1 regression; worth settling before PD-2 ("data: Richmond cell history, as supplied" or similar).

### R51-08. A History cohort edited to zero (Low, medium confidence, suspected)

Python refuses a cohort with no admits or no enrolled (`risk.shock_parts`, ConfigError; test 30). Excel computes s_base from the History Total row, where the yield is `""` when admits are 0 and 0 when enrolled is 0, so `in_s_base` would become #VALUE! or #DIV/0! and every chance and likely range would show an error, with no Checks row naming the cause. Not run; edge case.

### R51-09. PDF cosmetics outside the P5-2 list (Low, high confidence, shown)

From `output/phase4/Summary_render.pdf` (builder's run, 12:41):

- Chart 7 (yield): the "Class cap" label sits on top of the scenario lines at the right edge (page 4).
- Chart 3: the legend lists the scenarios in reverse of the bar order (page 3).
- Continued class-table pages (21, 22) keep a blank band the height of the notes under the A:B title.
- Break-evens (page 19): "below the smallest multiple in the table" wraps to four lines in the narrow first figure column.
- The page header of page 13 is cut to "... at the same award ...", dropping "(middle case)". This is the documented fallback for a long title with no question (`sw/lo.py page_title`); the report's "never mid-phrase" is slightly too strong.

### R51-10. The label's figures do not add (Low, judgment call)

"0.11 ... plus 0.043 ...; total 0.118": the parts combine as a square root of a sum of squares, so the "total" is not their sum. The text is fixed by spec 0C. A reader who adds may think it is an error. What would change the choice: if the Overview is read by deans without the methodology, a word such as "combined" in place of "total" would help; otherwise leave it.

## 3. Checks requested

### Item 1. Two-part s

| Check | Result |
|---|---|
| s_base by hand, synthetic History (seed 101) | From the 90 History cell rows (not the Total row): admits 665, 652, 653 and enrolled 141, 138, 138 for 2024 to 2026. s_base^2 = (1/9) x sum (1 - y)/(A y) = (1/9) x sum (1/E - 1/A); s_base = **0.0434819**, s = sqrt(0.11^2 + s_base^2) = **0.1182822**. Equals the build's cached `in_s_base` and `in_s`, the report and test 30. The formula is spec 0C's (equal cohort weights 1/H^2, all cells); cohorts are tied to `cycle.history` by the loader (`sw/cells.py` line 83) |
| Every use of s (Python) | `risk.py`: class (`class_dist`, `class_probs`), median and rho 0.5 (`median`), percentile (`pct`), NTR (`ntr`), exact segment (`segment_exact`) all call `_s(lc)` = `total_s`. `ledger.py` line 565 (segment block) and `strip.py` lines 69 and 116 (yield and pool strips) call `total_s`. The class-size table goes through `risk.class_probs`, `median`, `pct` (`sw/trim.py`). `mc.simulate` takes s as an argument; its callers are tests 2 and 4 only. `pct_band` uses no s (expected counts only). No other reader of `common_shock_sd` outside `shock_parts` and the Inputs row |
| Every use of s (Excel) | Of 61,936 formula cells, 1,052 read `in_s` (all on Summary, where every variance is formed). `in_common_shock_sd` is read by 8 formulas: `in_s` and the 7 live label formulas. No formula holds a literal 0.10, 0.11 or 0.118. Parity at s = 0.1183 (test 3, desktop Excel below) would fail for any variance on a different s |
| s_base and s follow an edit (LibreOffice) | Test 30 sets a History enrolled cell to 0 and recalculates: s_base, s, the header label and 11 contract ranges equal Python (passed in both runs today). I also set s_year to 0.20 and recalculated: `in_s` became 0.2047 and the header label followed. The section and chart notes did not (R51-01), nor did the exact-status flag (R51-02) |
| SHOCK_LABEL text | `sw/labels.py` SHOCK_LABEL equals spec 0C character for character. Cached text on Summary C3: "Year-to-year variation included: 0.11 from public ABA data on law school yields (fall 2011 to 2025 entering classes) plus 0.043 for the uncertainty in a starting point built from 3 of your past classes; total 0.118." RESPONSE_LABEL unchanged. The "under 5%" / "over 95%" display applies under `public` in Python (`labels.shock_on`) and Excel (`XL_SHOCK_ON`) |

### Item 2. Labels

| Check | Result |
|---|---|
| `dictionary.csv` against `client_labels_review_v2.xlsx` | 442 review rows compared on label, definition, section, tier and order: 439 identical; the 3 different rows are the ones the review marks for Phase 5.1 rewording (IN-041, OUT-177, OUT-217). 7 client-safe rows not in the review (R51-03). The Jason column is empty on every row, so no override was missed |
| Conventions | No "base-cycle" or "base cycle" in any client label or definition. "Total", "(mean)", "(projected)", "(optional)" applied as listed. "Average" appears only in definitions ("averaged over") and in the tie-rule sentence about the ABA, not as a label. The Overview and Notes on method each carry the (mean) and (projected) lines (PDF pages 1 and 36) |
| Code names, IDs, config keys in client text | Rendered PDF text (both PDFs, 36 pages each, extracted with PDFKit) scanned for names with underscores, review and decision IDs, `rho`, `ntr_y1`, `gross_y1`, `all_jd`, `entering_y1`, `C_any`, `dE`, error values and -999: one hit, "sw/synth_cells.py" in the Summary header (R51-07). Inputs column A and notes: no config key or ID (R51-04 for document references) |

### Item 3. Baseline comparison

| Where | Result |
|---|---|
| Value | Middle case, PDF page 1 and Summary row 33: $0, $68,669, $56,155, -$16,340, -$74,768, equal to each scenario's first-year net tuition revenue minus Baseline's ($3,681,323 - $3,612,654 = $68,669, and so on; the last differs by $1 from the rounded figures, from rounding). Positive means more revenue |
| Formula and named range | `SUM_NTR_CHANGE_VS_BASELINE` = Summary C629:G631 (rows Low, Middle, High). Each cell is the scenario's ledger NTR minus Baseline's, for its own case; Baseline's column is 0 in every case. `SUM_PRICE_OF_TARGET` is gone (test 31 asserts it) |
| Label | "Change in total first-year net tuition revenue compared with Baseline ($)"; definition "This scenario's total first-year net tuition revenue minus Baseline's; a positive figure means more revenue than Baseline." Same in the dictionary (OUT-049), Summary, Overview and Definitions |
| Chart | No chart draws it (CP-5 has no such chart; `workbook_charts.json` has no series on it). Nothing to change |
| Leftovers | Only in README line 100 and the Methods reference (R51-06). The spec's section 3 "price of the target" is read as this figure, as 0C says |

### Item 4. Cleanup items P5-2 to P5-6, in the PDF

| Item | Result | Where |
|---|---|---|
| P5-2 chance chart labels near zero | No overlap; the five "under 5%" labels on the GPA median row touch but read | Page 3 |
| P5-2 class target label | To the right of the last point; the "Class cap" label above the line at the right | Page 3 |
| P5-2 "not applicable" and the hold text on one line | "not applicable: at or above the expected class" on one line (page 22); "held until the LSAT basis is confirmed" on one line in every held column | Page 22; hold PDF page 20 |
| P5-2 whole-JD rows under `entering_y1` | One line: "Whole JD program figures: not used (the goal covers the entering class only)" | Page 7 |
| P5-2 break-even text | Right-aligned with the numbers (wrapping, R51-09) | Page 19 |
| P5-2 one term "base-year" | Used throughout; "base year" appears only as a noun in comparisons, as the conventions allow | All pages |
| P5-2 continued pages | The class table's continued pages carry only "F. What does a smaller class cost?" in A:B; the long subtitle is from column C on the first page only | Pages 20 to 25 |
| P5-2 narrative at multiplier 1 | "Top-score applications: the same as last year." for multiplier 1; "1.2 x last year's" for the larger pool | Page 27 |
| P5-3 no config keys in labels | Holds (Inputs is not printed; checked in the workbook) | R51-04 |
| P5-4 middle case defined on the Overview | "Middle case: the middle of three assumptions about how strongly admitted students respond to aid; the Summary also shows the Low and High cases, in which they respond less or more." | Page 1 |
| P5-5 chart 3 note | "The labels follow the figures when levers are edited; whether chances below 5% and above 95% read this way is set when the workbook is built." Whether desktop Excel shows the clamped data labels was not seen (charts cannot be checked by the comparison script) | Page 3 |
| P5-6 rerun report names | `report_excel_rerun_E145_20261130-134946.json` written at 13:49:46; `report_excel.json` last written 13:43:59, so the rerun did not overwrite it | `output/mutation/` |

### Item 5. Suite and mutation

Rerun today, one after the other, with `-rs` to list skip reasons:

| Run | Result | Report says |
|---|---|---|
| Without `YA_FIXTURE_PATH` | **318 passed, 73 skipped** (6 min 2 s). Skips: 72 in test 6 and 1 in test 28, all "YA_FIXTURE_PATH not set" | 318 passed, 73 skipped. Agrees |
| With `YA_FIXTURE_PATH` | **388 passed, 3 skipped** (5 min 46 s). Skips: `test_06_reproduce.py::test_pass_criterion` for Baseline NTR, Baseline score margin and Baseline GPA margin, each "not derivable from the file" | 388 passed, 3 skipped. Agrees; the report left the skip reasons unchecked, and they are the same three Baseline figures as at Phase 5 |

No failure in either run.

Mutation reports:

| Report | Result |
|---|---|
| `output/mutation/report.json` (Python, Nov 26 16:44) | 212 mutants, 212 caught, no equivalents, no warning, no survivor. Baseline 312 passed, 79 skipped, 391 collected, fixture set, nothing deselected, every mutant run collected 391. Phase 5.1 mutants N124 to N141 present (18). The run started about Nov 23 16:00 (end minus 269,314 s wall), after the last source edit (Nov 23 13:56, `sw/lo.py`); since then only `tests/mutation_check.py` changed (Nov 30 13:44, the E145 retarget), so the report covers today's code. The per-mutant times sum to 1,539,042 s over 6 jobs (about 2 hours per mutant against a 170 s baseline), consistent with sleep or contention; not verified. There is no console log for this run (`p51_python_run.txt` does not exist); the report is the only record |
| `output/mutation/report_excel.json` (Excel, Nov 30 13:43) | 179 mutants: 178 caught, 1 "not applied" (E145), no equivalents, no warning, no survivor. Baseline 188 passed, 3 skipped, 191 collected, fixture set, nothing deselected. Phase 5.1 mutants E159 to E172 present (14), all caught. A "not applied" mutant makes the run exit non-zero (`mutation_check.py` line 1414), so this full run did not pass on its own |
| `report_excel_rerun_E145_20261130-134946.json` | E145 caught by `test_27_fix_pass.py::test_hold_workbook_equals_python`. The retarget changes only the format name in E145's two strings, from `"hold"` to `"hold_ov"` (the format at `sw/workbook.py` line 3129); the mutant still points the held Overview row at column D, a blank cell of the merged hold text, instead of C. Same intent |

Every survivor listed as equivalent with a reason: there are no survivors in either mode, and both `equivalent` lists are empty.

### Desktop Excel parity (report section 4 item 1; added at Jason's request)

`tests/compare_excel_saved.py` on `output/synthetic/2027/944f1c404a6a/workbook_sentinel_excel_copy.xlsx` (saved 14:47 by "Microsoft Macintosh Excel 16.0300"): build id `944f1c404a6a` accepted, so the current code, dictionary, config and scenarios still hash to the sentinel's id. **61,936 formula cells compared: 0 value mismatches, 0 cells still at -999, 0 formula differences, no edited inputs**, on all 13 formula sheets including Overview (90) and Charts (84). Report written to the scratch folder, not to `output/excel_check/`; rerun without `--report` to record it there. Windows Excel is still unchecked (DECISIONS Nov 30 lists it before delivery).

Note: `workbook_sentinel.xlsx`, which the report names, is no longer in the build folder; only the Excel-saved copy and `workbook.xlsx` are. The comparison rebuilds from the code, so it did not need the original.

## 4. Not verified

- How desktop Excel draws the charts (data labels, the clamp, the target label). The comparison covers cell values and formulas only.
- Windows Excel.
- R51-08 (an edit of a whole cohort to zero) and the `client` shock-source switch in R51-01: inferred from the formulas, not run.
- The Python mutation run's duration (sleep or contention).
- The hold PDF pages other than 1 to 3 and 20 were read as extracted text, not looked at.
- The README's other test descriptions and the guides beyond the two leftovers in R51-06.

## 5. For Jason

1. Decide R51-01 and R51-02: fix before the tag (both are small; a builder session with a rerun of tests 3, 7 and 30 and the Excel mutants), or carry them to PD-1.
2. Read the ten new strings and three reworded ones (R51-03), and decide R51-05 and R51-10.
3. Then commit, including the two untracked tests, and tag `phase5-accepted`.

This review uses synthetic data only and holds no Richmond figures. It needs your review before it goes to anyone outside the team.
