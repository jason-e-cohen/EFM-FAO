# Last polish fixes build review (spec 0H)

**Date:** December 17, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0H (0G where 0H refers to it); `DECISIONS.md` (Dec 17, "final follow-up reviewed; last polish fixes"); `CLAUDE.md`; `Reviews, Audits, and Specs/Review_Polish_Final_Build.md` (FP-01 to FP-11); `Reviews, Audits, and Specs/Report_Polish_Last_Build.md` | **Diff reviewed:** working tree against `93153d8` (the final-follow-up checkpoint) | **Build reviewed:** synthetic `720ffde6679a` (held `4afc6ca6f4f7`, synthetic reproduce `35d946930c6c`)

**Data:** synthetic only. The Yellow Arrows fixture was read only on this Mac, through `YA_FIXTURE_PATH`, by my suite run with the fixture. This review quotes no figure from it. Nothing under `~/client_data` was opened or listed. Every figure below comes from the synthetic world (seed 101).

**What was written:** this review only. Nothing was fixed or committed. My two suite runs rewrote the git-ignored outputs under `output/phase1/` to `output/phase4/`, as any run does. `git status` is the same at the end as at the start.

**Scratch files** (`/private/tmp/claude-502/s/356149717103/scratchpad/`):
- `base/` (`git archive 93153d8`), `cur/` (copy of the working tree), `out_base/`, `out_cur/`: main, held, synthetic reproduce and sentinel builds on seed 101, `--prepared 2026-12-17`
- `tools/`: `compare_names.py`, `compare_cells.py`, `scan_formulas.py`, `axes.py`, `notice_check.py`, `pdf2png.py`, `pdftext.py`, `montage.py` (written for this review; none imports `sw/` except `notice_check.py`, which uses `sw.lo` to drive LibreOffice)
- `notice/`: the What-If edits for FP-03, with the rendered PDFs of two edits
- `img/`: page images and contact sheets; `main.txt`, `held.txt`, `sent.txt`, `base.txt`: PDF text
- `suite_nofix.log`, `suite_fix.log`

## 1. Verdict

The pass does what 0H asks. Every item checks out on the PDFs, the chart XML and a LibreOffice copy. No computed figure changed. The report's suite counts, mutation figures and `--standing` output reproduce. I found no Critical, High or Medium finding: three Low and five nits. Two of the Low findings and most nits predate this pass or sit outside 0H's wording.

**Recommendation:** accept 0H. Before `polish-accepted`, two steps remain, as `DECISIONS.md` (Dec 17, "Next") already plans:
- the desktop Excel for Mac comparison on `720ffde6679a`. The legend entries deleted per series, the wider number formats and the D1 notice formula have been checked in LibreOffice and the XML only.
- Jason's read of the PDF.

LP-02 needs a decision from Jason; it does not block acceptance. LP-01 matters for the next pass's harness. Client-facing work needs human review before anything from this build goes to Richmond.

| Check | Result |
|---|---|
| Suite, fixture unset (19:24 to 19:34) | 449 passed, 73 skipped, 0 failed (566 s); every skip is a fixture skip |
| Suite, fixture set (19:34 to 19:44) | 519 passed, 3 skipped, 0 failed (572 s); the 3 skips are test 6's Baseline `ntr`, `margin_score`, `margin_gpa` ("not derivable from the file") |
| Build ids | `93153d8` gives `611d9baad791`, `68cd91e021c5`, `a820f5401015` again; the working tree gives `720ffde6679a` (the builder's sentinel id) |
| Figures | 0 differing cells in every named range of the main, held and synthetic reproduce builds (section 4) |
| PDF | My main PDF's text equals the builder's sentinel PDF text page for page (43 pages); held 42 pages |
| Mutation | Python 310 of 310, Excel 226 of 226, 0 timeouts; `--standing` unresolved none, exit 0 in both modes (section 5) |

Both suite counts equal the report's runs 1b and 2b. The runs ran one at a time; only light reads (chart XML, PDF text and images) ran beside them.

## 2. Findings

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| LP-01 | **Excel-mode mutants are close to the harness's time limit.** The slowest Excel mutant took 842 s against the 900 s per-suite limit (`tests/mutation_check.py:1500`): E211 841.7 s, E209 822.0 s, E210 807.7 s (all caught by `test_35_polish_fix.py::test_render_about_footers_and_bold_runs`), E213 788.6 s. In the final follow-up the slowest took 629 s (`Review_Polish_Final_Build.md` section 5). The page sheets add LibreOffice work to every render. A timeout is never a catch, so a slightly busier machine or one more render step in the next pass would leave mutants unresolved | Low | high | Shown (report_excel.json) |
| LP-02 | **The Charts notice fires after almost any What-If edit, and only on the first Charts page.** The tuition chart's fitted axis runs $3.50M to $3.75M (data $3.52M to $3.71M). A Baseline pool multiplier of 1.05 takes its top value to $3,753,161; a yield shift of +1 point takes it to $3,875,647. Either edit fires CK-062 for that chart and shows the notice (section 3, item 3). The check is correct (the values do leave the axis), and 0H item 3 asks for exactly this line. The cost is that the notice will show after most edits a client makes. It prints only at the top of the first Charts page (PDF p. 4); the tuition chart is on p. 7, which carries no notice. 0H says "a live line at the top of the Charts sheet", so both behaviours are within the spec. **Judgment call for Jason:** accept as is, widen the axis margin on narrow money axes (AXIS_PAD, 5% now), or repeat the line on each Charts page's title row. What would change it: how often clients are expected to edit What-If before a rebuild | Low | high | Shown (LibreOffice recalculation; render) |
| LP-03 | **The workbook's own Summary sheet, printed from Excel, still has no section title on continued pages.** `Summary` prints A1:Y606 at 70% with A:B repeated and no title rows; its header is the date line (0G item 14). 0H item 2 is built in the PDF render (page sheets) and on the workbook's Charts sheet ("Charts (continued)" rows), not on the workbook's Summary, About or Overview print setup. This is unchanged from `93153d8`. Whether it matters depends on whether anyone prints the workbook rather than the PDF; the quickstart guide calls the PDF "what a client reads" (`guides/Guide_Quickstart_and_HowTo.md:130`) | Low | high | Shown (print settings); impact suspected |
| LP-04 (nit) | Held PDF pp. 25 and 28 (class table, second column group): the title row is sized for two lines but the title prints on one, so the grey band has an empty line above the statement. Main pp. 27 and 30 do not show it | Nit | high | Shown |
| LP-05 (nit) | On the single-chart pages with a cap line (pool what-if p. 6, yield p. 8) the legend starts at the plot's right edge, so the dashed cap line ends at the legend's line samples (on p. 8 between "Out-of-state incentive" and "Segment incentive"). No label touches anything; FP-04 is met. A small gap between plot and legend would read more cleanly | Nit | high | Shown (3x zoom) |
| LP-06 (nit, pre-existing) | Identical in `93153d8`: (a) the pool what-if's second-column-group pages (main pp. 22, 24) print the growth-to-date label without its values, which sit in the first group's columns; (b) Scenario Descriptions splits "Larger pool, softer yield" across pp. 33 and 34, so p. 34 opens with "Projected outcome" and no scenario name; (c) the chance chart's "Outcome" axis title sits just above the category label "Chance the median score is 166 or higher" and touches it (p. 5); (d) the "A. Class size" grey band runs past the table's last column (p. 10). The report lists (d) as seen and not compared with the previous build | Nit | high | Shown (both builds) |
| LP-07 (nit) | README line 3 still reads "v0.6.8; amendments 0A to 0F". It has been stale since 0G | Nit | high | Shown |
| LP-08 (nit) | The report's formula count (64,884) differs from my scan of the same file (67,420). My scanner counts sheet formulas, conditional-format and validation formulas, defined names and chart references; the previous review's 67,419 for `611d9baad791` used the same scope, and the one extra is the D1 notice. The longest-piece and What-If results agree, so this is a scope difference, not a defect | Nit | medium | Shown (counts); the builder's scope suspected |

## 3. 0H items

| Item | State | Evidence |
|---|---|---|
| 1 FP-01 | Done | Every value axis of every chart, main and held (13 axes each), read from the chart XML with my own parser and half-away-from-zero rounding: bounds, major unit and format all fixed, and every gridline label equals its value (table below). Merit now $0.00M to $1.75M by $0.25M. Count axes step in whole students. On the page images the labels read the same |
| 2 FP-02 | Done in the PDF | Every page of both PDFs (43 main, 42 held) opens with its section title below the header, "(continued)" on every later page of a section, Charts pages included (text extraction, confirmed on the images). The header keeps the date line. Scale is the same on every page of a section: the statement and title font sizes are identical across each section's pages in both PDFs (for example 5.99/8.29 pt on all six class-table pages), which settles the report's open "per-page scale" item for seed 101. The workbook's own Summary print is unchanged (LP-03) |
| 3 FP-03 | Done | Charts!D1 is a formula over Checks C44:C51 (the eight CK-062 rows), empty as built. My LibreOffice copies (table below) show the notice after each edit that carries a value past an axis and only then; in the rendered PDF of two edits it prints in dark red bold on one line beside "Charts" (p. 4). LP-02 notes where it shows and how often |
| 4 FP-04 | Done | No reference-line label on any plot. Class chart legend: "Class cap" (dashed) and "Class target" (dash), no dot series; revenue chart legend: "Revenue goal for the entering class"; pool and yield charts list "Class cap" in their legends. The growth-to-date label sits at the top of its dotted line and touches no line or legend on seed 101 (p. 6). LP-05 is a nit |
| 5 FP-05 | Done | Paired plot heights measured on 1.8x page images: class 155.6 pt, revenue 156.1, chance on the pool page 155.6, tuition 156.1, smaller class 156.1, merit 156.1. Test 36's floor is 150 pt. Charts still take six pages |
| 6 FP-06 | Unchanged, as 0H says | Smaller-class axis $1.00M to $4.00M by $0.50M; labels exact |
| 7 FP-07 | Done | Tuition x axis 5.0 to 6.5 by 0.5, a label at each plotted increase (p. 7). Pool x axis 0.8 to 1.6 by 0.1; yield x axis -3 to 3 by 1 |
| 7 FP-08 | Done | p. 10: "Prepared December 17, 2026 \| Applications to date as of November 15, 2026" on one line; in `93153d8` it wrapped "as / of" |
| 7 FP-10 | Done | The statement starts at the left margin on every page, including the pool what-if (pp. 21 to 24) and class table (pp. 26 to 31) pages, first and continued |
| 7 FP-11 | Done | p. 16: "not used (the goal covers the entering class only)" on one line across the figure columns, left-aligned |
| 8 FP-09 | Done | About p. 1: "Normal year-to-year swings in enrollment are built in: yields that typically move about 12% up or down from one year to the next, beyond enrollment chance. Notes on method gives the parts and sources." (s = 0.118; Notes on method keeps "combined 0.118" with its parts). The wording matches the model: the shock scales yield as `1 + s·z` (`sw/risk.py:269`), so s is a relative standard deviation and "about 12% up or down" describes one standard deviation of it. The formula is `TEXT(in_s,"0%")` |
| 9 Final runs | Reproduced | Section 1 and section 5. Label review v6: 555 rows; 552 unchanged, 2 new (OUT-383, OUT-384), 1 with label and definition changed (OUT-379), as the report says |

**Value axes in the chart XML** (main; held identical):

| Chart | Axis | Range and step | Format | Labels |
|---|---|---|---|---|
| Class | value | 80 to 200 by 20 | `#,##0` | 80 ... 200 |
| Revenue | value | $2.5M to $5.0M by $0.5M | `"$"#,##0.0,,"M"` | $2.5M ... $5.0M |
| Chances | value | 0 to 100% by 10% | `0%` | 0% ... 100% |
| Pool what-if | x / y | 0.8 to 1.6 by 0.1 / 100 to 200 by 20 | `0.0` / `#,##0` | exact |
| Pool chance | x / y | 0.8 to 1.6 by 0.1 / 0 to 100% by 20% | `0.0` / `0%` | exact |
| Smaller class | value | $1.00M to $4.00M by $0.50M | `"$"#,##0.00,,"M"` | exact |
| Tuition | x / y | 5.0 to 6.5 by 0.5 / $3.50M to $3.75M by $0.05M | `0.0` / `"$"#,##0.00,,"M"` | exact |
| Yield | x / y | -3 to 3 by 1 / 100 to 180 by 10 | `0` / `#,##0` | exact |
| Merit | value | $0.00M to $1.75M by $0.25M | `"$"#,##0.00,,"M"` | $0.00M, $0.25M ... $1.75M |

**FP-03 by hand** (copies of my main build; What-If edited with openpyxl, recalculated in LibreOffice 26.8 through `sw.lo.recalc`):

| Edit (Baseline, inherited by its children) | CK-062 rows that fire | Charts!D1 |
|---|---|---|
| None (as built) | none of 8 | empty |
| Pool multiplier 1.05 | tuition | notice |
| Yield shift +1 point | tuition | notice |
| Pool multiplier 1.6 | class, revenue, smaller class, tuition, yield, merit | notice; PDF p. 4 shows it |
| Pool multiplier 0.6 | class, revenue, tuition, yield | notice; PDF p. 4 shows it |

Each of my four edits moved at least one plotted value past an axis, so the empty notice is shown here only as built; test 37 and mutant E218 cover the formula's other side.

## 4. Figures and formula text

| Build (seed 101) | `93153d8` id | 0H id | Names | Cells | Differing | Moved |
|---|---|---|---|---|---|---|
| Main | `611d9baad791` | `720ffde6679a` | 136 | 4,253 | 0 | 0 |
| Held | `68cd91e021c5` | `4afc6ca6f4f7` | 136 | 4,253 | 0 | 0 |
| Synthetic reproduce | `a820f5401015` | `35d946930c6c` | 136 | 2,949 | 0 | 0 |

The comparison reads each name's cached values (Python's; exact for text, 1e-12 relative for numbers). I also compared every cell of every sheet, main and held:
- Only README, About These Figures, RunLog and Charts differ.
- README and RunLog: the build id and hashes.
- About These Figures: the FP-09 sentence.
- Charts: the chart data block sits 26 rows lower, because the charts grew and the "Charts (continued)" rows were added. Aligned by that offset it is identical (36 rows main, 34 held).

LibreOffice's agreement with the cached values is test 3's, which passed in both of my runs.

**Formula scan** (my scanner reads the raw XML: sheet formulas, conditional formats, validations, defined names, chart references; a doubled quote counts once, length in UTF-16 units; it flags a planted 300-character piece and an unquoted `What-If!`):

| File | Formulas | Longest quoted piece | Over 255 | Unquoted What-If or `Levers!` |
|---|---|---|---|---|
| Main (my build) | 67,420 | 255 | 0 | 0 |
| Held | 63,847 | 255 | 0 | 0 |
| Synthetic reproduce | 44,506 | 255 | 0 | 0 |
| Sentinel (my build) | 67,420 | 255 | 0 | 0 |
| Builder's sentinel `output/synthetic/2027/720ffde6679a/` | 67,420 | 255 | 0 | 0 |
| `93153d8` main | 67,419 | 255 | 0 | 0 |

The fixture reproduce build was not scanned.

## 5. Mutation

**Reports and logs** (`output/mutation/report.json`, `report_rerun_N107-N223_20261217-153753.json`, `report_excel.json`; `last_python.log`, `last_python_rerun.log`, `last_excel.log`):

| Run | Finished | Baseline | Result | Timeouts | Longest mutant |
|---|---|---|---|---|---|
| Python, full, 6 jobs, fixture set | 15:26:57 | 418 passed, 103 skipped (521) | 308 caught, N107 and N223 survived | none | 553 s (N107) |
| Python, `--only N107,N223` | 15:37:53 | 419 passed, 103 skipped (522) | 2 caught | none | 218 s |
| Excel, full, 6 jobs, fixture set | 17:21:46 | 316 passed, 3 skipped (319) | 226 caught | none | 842 s (E211; LP-01) |

- **Collected counts:** every mutant's `collected` equals its run's baseline, so there is no count mismatch.
- **Catches:** every `caught` names a failing test. Counting no timeout as caught, the result is 310 of 310 and 226 of 226. `equivalent` is empty, so neither survivor was marked equivalent or redefined.
- **New mutants:** N234 to N247 and E216 to E219 are each caught by a 0H test (tests 10, 36, 37; E219 by test 3). The retargeted N225, N228, E156 and E211 are caught.
- **Survivors:**
  - N107 is caught on rerun by the new `test_37::test_figure_column_text_wraps_in_its_own_cell`.
  - N223 is caught by `test_36::test_collapsed_jd_row_inside_figure_columns`.

**`--standing`** (run by me, read-only):

| Mode | Output | Exit |
|---|---|---|
| Python | "full run 2026-12-17T15:26:57 and 1 later rerun(s): 310 caught; defined mutants: 310; unresolved: none" | 0 |
| Excel | "full run 2026-12-17T17:21:46 and 0 later rerun(s): 226 caught; defined mutants: 226; unresolved: none" | 0 |

**File times** agree with the report's sequence:
- `sw/workbook.py` 12:18, `tests/mutants_last.py` 12:22 and `dictionary.csv` 12:34 all predate the Python run (12:56).
- `sw/lo.py` (15:27:39) and `test_37` (15:28:39) changed after the Python run and before the rerun and the Excel run (15:37).
- No file under `sw/` or `tests/` changed after the Excel run.

**The 308 earlier Python results** predate the `merge_note_row` fix. The fix only makes that function skip a row that is already merged. N224 ("not used" merged past the last figure column) acts on that row and was not rerun. Its over-wide merge now stays as written, for test 36 to see, so I expect it is still caught; this is not verified.

## 6. PDF pages

I looked at every page of my main PDF (43; text identical to the builder's sentinel PDF) and of my held PDF (42) as images:
- The chart pages (4 to 9) of both PDFs at 1.8x.
- Pp. 1, 2, 3, 10 and 16 of the main PDF at 1.4x.
- Every other page in 2x2 contact sheets at 0.85x, with zooms where needed (main pp. 5, 6, 8; held pp. 25, 28).

For comparison I viewed pp. 4 to 10 and 21, 22, 33 and 34 of the `93153d8` build. I extracted the text of all of them.

| Pages (main) | Content | Notes |
|---|---|---|
| 1 | About These Figures | FP-09 sentence; date twice (header, row 2), as accepted in 0G |
| 2, 3 | Overview; p. 3 "(continued)" | Statement, legend and header on both |
| 4 to 9 | Charts; "Charts (continued)" on 5 to 9 | FP-01, FP-04, FP-05, FP-07; LP-05; LP-06(c) |
| 10 | Summary title, A | FP-08; LP-06(d) |
| 11 to 15 | B, C (13 continued), D, E | |
| 16 to 31 | F: tuition (16), payments (17), yield (18, 19), yield break-evens (20), pool (21 to 24), pool break-evens (25), class table (26 to 31) | FP-10, FP-11; LP-06(a) |
| 32 | G | |
| 33, 34 | Scenario Descriptions | LP-06(b) |
| 35 | H | |
| 36 to 42 | Definitions | |
| 43 | Notes on method | Analyst variation figure kept |

**Held PDF:** the same structure in 42 pages, with these differences:
- Held figures read "held until the LSAT basis is confirmed".
- The chance chart leaves out the medians and says so.
- H runs to two pages (33, 34), each titled.
- Notes ends "This workbook: held".
- LP-04 appears on pp. 25 and 28.

Footers read "page n of 43" (held "of 42") on every page.

## 7. Builder's choices (report section 3)

| Choice | Assessment |
|---|---|
| FP-04: reference lines named in the legend, no on-plot labels | Accept. It meets "clear the dots, lines and legend" for any data, which a placement rule could not promise. The class target's legend sample (a short dash) is small but readable. LP-05 is cosmetic |
| Growth-to-date label kept on the plot | Accept. On seed 101 it touches nothing. The curves rise with the multiplier and the label sits at the axis top, so a collision needs a curve near the top at the growth-to-date point; possible on other data, not seen |
| FP-01: decimals follow the step; count axes whole | Accept. Exact labels on every axis; "$0.00M" at the merit chart's base is exact if a little formal. Test 37's random-set test covers the helper beyond seed 101 |
| FP-02: one sheet per printed page; A:B no longer repeated | Accept. It meets item 2 on every PDF page. The scale holds across each section's pages (section 3), and the page count is unchanged (43, 42). The costs: about 445 added lines in `sw/lo.py`, slower renders (LP-01), and the workbook's own print untouched (LP-03). A:B still print on every page, because each page sheet shows them |
| Page sheet names | Accept; they do not print |
| Charts title rows, in the workbook as well | Accept. The 26-row shift of the Charts data block changes no named range, and the desktop Excel check compares against a rebuild, so it is unaffected |
| FP-03: notice in the Charts title row (D1:O1) | Accept. It prints on one line at the top of the sheet, as 0H words it. Whether it should repeat on each Charts page is LP-02's call |
| FP-05: margins 0.5 in, paired charts 19 rows | Accept. Plots of about 156 pt, six Charts pages |
| FP-09: whole percent | Accept. "About 12%" suits leadership; one decimal would suggest a precision the illustrative s does not have |
| Item 9: N107 handled by a direct test; N223 by narrowing `merge_note_row` | Accept. Neither mutant was weakened or marked equivalent. The new wrap test guards the Nov 20 rule directly instead of relying on one cell of the seed-101 build |

## 8. What was not verified

- **Desktop Excel** (Mac or Windows) on `720ffde6679a`. The deleted legend entries, the wider number formats, the D1 notice formula and the Charts title rows were checked in the XML and LibreOffice only.
- **The render workbook's own chart XML.** The PDF's charts are drawn again from `workbook_charts.json`. I read their gridline labels on the page images, not in the render workbook's XML.
- **Other seeds.** The chart, page and scale checks are on seed 101, main and held. Test 37's random-set test covers the axis helper only.
- **The fixture reproduce build:** not built, scanned or rendered here.
- **The mutation harness:** not rerun. Its figures come from the reports and logs, and the 308 earlier Python results from before the fix (section 5).
- **Guides and README:** read in the diff only, not line by line.
- **LP-02's frequency:** shown for three small Baseline edits, not across a range of edits or scenarios.
