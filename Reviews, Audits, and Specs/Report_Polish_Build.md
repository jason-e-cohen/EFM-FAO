# Polish pass build report (spec 0E)

**Date:** December 8, 2026 | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0E, items 1 to 10 (0E governs; also 0B, 0C); `DECISIONS.md` Dec 3 to Dec 8; `Reviews, Audits, and Specs/PDF_Notes_Dec02.md` (N1 to N46); `Review_Phase5_1_Build.md` (R51-03 to R51-10); `Review_PD1_1_Build.md` (PD11-01, PD11-02, C7); `Report_PD1_Build.md` Appendix A | **Base:** tag `pd1-accepted` (HEAD 665569b, clean tree) | **Data:** synthetic only. `~/client_data` was not read or listed. The Yellow Arrows fixture was read only by the tests and the mutation runs, on this Mac, through `YA_FIXTURE_PATH` | **Nothing committed.**

This is a build report for review. It holds no Richmond figure from a client file. Richmond values in it are the committed policy settings in `config/richmond.yaml`, which BR-10 allows. It needs human review before anything goes to Richmond.

**Status: built, not reviewed, not committed.** Synthetic build **c5ba63146164**. With the fixture: 449 passed, 3 skipped; without: 379 passed, 73 skipped. Mutation: 257 of 257 Python and 211 of 211 Excel mutants caught by a failing test, after the reruns in the heads-up note (section 3). LibreOffice parity 0 mismatches.

## 1. Status

| Step | State |
|---|---|
| Baseline before any change (unchanged tree, scratch copy, with the fixture) | 429 passed, 3 skipped (7 min 37 s) |
| Items 1 to 6, 9, 10 (workbook and render) | built; synthetic build and PDF render checked page by page (below) |
| Item 7 (label review v3) | `--since` built in `build_dictionary.py`; `output/client_labels_review_v3.xlsx` written from the final dictionary |
| Item 8 (tests, mutants) | tests 0, 3, 7, 10, 18, 26 to 33 updated for the 0E behavior; new test 34; 11 Python and 10 Excel polish mutants and 16 retargets (`tests/mutants_polish.py`); final runs done (section 3) |
| Guides and README | rewritten (both guides, `prototypes/scenario_workbook/README.md`); final figures point to section 3 |

## 2. What was built, by item

| Item | What was built | Where |
|---|---|---|
| 1 Labels once per page | One label line (RESPONSE_LABEL; with chances or likely ranges on the page, SHOCK_LABEL and the fixed-plan note; the segment-share label on D, the Overview and the first Charts page; ASSUMPTION_LABEL on the yield what-if and the second Charts page) under every printed page header. Section notes removed; their content is in footnotes or Notes on method. The render repeats the label line with the table header on every page (`print_title_rows` label row to header row); a section printed across pages gets explicit column breaks, balanced widths and a copy of the line over each page's columns. Narratives no longer end with a label list. The label's source cell moved from Summary C3 to Inputs (`in_shock_label`, INT-066), so the Summary label line can be one live formula. Synthetic PDF: 41 pages, each with the line exactly once | `sw/workbook.py` (`labline_text`, `s_labline`, `s_sec`), `sw/lo.py` (`_is_labline`, `fit_heading_to_ab`, `_page_from`), `sw/narrative.py` |
| 2 Overview | Title "Overview: Scenarios at a Glance"; label line and "--" legend; Key terms (six bullets; the less and more responsive cases in words from the Inputs slopes, live); Scenarios (one line each from `description`); What shapes these figures (formulas on Inputs: case tolerance, the fixed-plan note verbatim, plausible range beside the acceptable range and cap, client-set and calculated inputs, "recommend none"); then a page break and the table with its label line and header repeated. No "(middle case)" in any title. Synthetic: 3 pages | `sw/workbook.py` (`w_overview`, `ratio_words`), `sw/lo.py`, `dictionary.csv` OUT-325 to OUT-336 |
| 3 Headers, bands, "--", bold | Headers centered, sentence case ("Figure", "Scenario"); alternating light grey bands and rules above and below each scenario block in every client table (rewritten in place in XlsxWriter's cell table); every intentional blank prints "--" (display formulas and their cached values); figure cells right-aligned so "--" lines up; bold markup `**...**` in dictionary labels written as rich text and carried into the PDF | `sw/workbook.py` (`style_rows`, `fvar`, `dash_f`, `dash_ref`, `rich`), `sw/dictionary.py` (`plain`, `runs`, `mlabel`), `sw/lo.py` (`rich_map`) |
| 4 Summary | Title and executive summary with the build and data line; C title with the score name, "LSAT score" style rows, net-margin labels and definitions, bands "158-160" and "170 or higher"; B less and more responsive definitions; D order and members label; E rules (no incentive "--"; invalid comparison "--"; under half a student "more than $X"); F printed as display copies of the contract tables, which moved below the print area; class table without the expected class and status columns, "--" for unreachable rows with one footnote, band-cut columns printed only where a cut exists in the build (Checks CK-054); H yield-clip table replaced by Checks CK-055 | `sw/workbook.py` (sections A to H, `f_display`, `copy_cell`, `w_checks`) |
| 5 Charts | Title "Charts"; label line at the top of each chart page; notes from the dictionary (OUT-341 to OUT-349); both axis titles on every chart (OUT-350 to OUT-361); N45 (`show_na_as_empty_cell`); R51-09: yield-chart cap label below the line at its right end, chance chart legend in bar order, category names wrap on the class chart | `sw/workbook.py` (`w_charts`), `sw/charts.py` |
| 6 R51-04, 07, 08, 10 | Inputs header "Risk and response"; data line "Data: synthetic (seed n)" or "Data: client cell history as supplied (first to last entering classes)"; a History class with no admitted or enrolled students gives a message in s_base and s and Checks CK-056 names it; SHOCK_LABEL says "combined" | `sw/workbook.py`, `sw/labels.py`, `sw/build.py`, `sw/reproduce.py` |
| 7 Label review v3 | `build_dictionary.py --review --since output/client_labels_review_v2.xlsx` writes `output/client_labels_review_v3.xlsx`: 520 client-visible rows, each with the label and definition as reviewed in v2 beside the current text and a "changed" column; since v2: 29 rows changed in label only, 11 in definition only, 25 in both, 81 new, 3 dropped (listed at the end) | `docs/data_dictionary/build_dictionary.py` (`since_labels`, `next_review_path`, `write_review_since`) |
| 8 Tests and mutants | See section 3. Tests changed for the 0E behavior: 0, 3, 7, 10, 18, 26, 27, 28, 29, 30, 31, 32, 33 (each change tagged `[v0.6.7, ...]` in the test); new test 34 (`tests/test_34_polish.py`, 17 tests; four of them added after the mutation runs, see the heads-up note); test 34 joins the Excel-mode list; test 27's hold check widened to the printed copies. `tests/mutants_polish.py`: N176 to N186 (Python), E195 to E204 (Excel), and 16 retargets (E114, N122, N138, N139, N162, N173, E42, E99, E115, E141, E159, E160, E164, and after the mutation runs E122, E172, E183; each note says what it now targets) | `tests/`, `tests/mutants_polish.py`, `tests/mutation_check.py` |
| 9 What-If | Levers sheet renamed "What-If"; every cross-sheet reference quoted (scan of the main, edge and reproduce builds: 0 unquoted) | `sw/workbook.py` (LEVERS) |
| 10 PD11-01, PD11-02, C7 | Range labels without numbers; each scenario's range in section A; in-range and below-range chances print "--" where Checks flags the scenario's range (the contract ranges keep the figures); Checks flags a range high end above the cap, after order and the supported range and before the target | `sw/workbook.py` (`range_guard`, Checks), `sw/config.py` (`check_class_range`) |
| Guides, README | `guides/Guide_Quickstart_and_HowTo.md`, `guides/Methods_Reference.md` and `prototypes/scenario_workbook/README.md` rewritten to the state after this pass, with state lines for Phase 5, 5.1, PD-1 (its Appendix A worked into the relevant sections), PD-1.1 and this pass; final figures point here | `guides/`, `prototypes/scenario_workbook/README.md` |
| Found while testing | (a) A blank discount target printed empty in Excel and "--" in Python (now "--" in both). (b) New formulas used ISNUMBER, N, LEFT, LEN and ABS, outside the spec section 6 function list (test 3); rewritten with comparisons, MAX and MIN. (c) The yield break-even named ranges took in the footnote row. (d) Every label line had been registered as a copy of the variation label, including lines without it. (e) The held build's printed pool, yield and class tables no longer collapsed their held columns: the display copies left held cells blank, and the render's run detection counted the new footnote row as a table row; both fixed (`f_display`, `lo.held_runs`). (f) The section H sub-headings left blank figure cells; now merged across. (g) The reproduce build's class-size placeholder had no label line. (h) Dead code left by items 1 and 2, found through surviving mutants: the narratives' label-list formula (`narrative.labels_formula_parts` and the reference dict that fed it) and the Overview's old print-rows fallback; removed | `sw/workbook.py`, `sw/lo.py`, `sw/narrative.py` |

## 3. Verification

| Check | Result |
|---|---|
| Synthetic build (`--config config/synthetic.yaml --data synthetic --seed 101 --scenarios config/scenarios_synthetic.yaml --pdf --sentinel`) | Build id **c5ba63146164** (final tree; an earlier build of this pass, 106acddf0199, gave the same page checks). Every cached value written as -999 and recalculated in LibreOffice before the render; the Summary PDF has 41 pages, no -999 and no error value (#VALUE, #REF, #NAME, #DIV, Err:) in its text |
| Label line in that PDF | Each of the 41 pages carries "Response based on client-input" once in its label line (page 41 also names it once as a defined term in Notes on method). Overview 3 pages, Charts 3, Summary sections 7 to 29, Scenarios in words 30 to 31, H 32 to 33, Definitions 34 to 40, Notes on method 41 |
| Full suite with `YA_FIXTURE_PATH` | 449 passed, 3 skipped, 0 failed (8 min 5 s), final tree. Before the mutation fixes: 445 passed, 3 skipped |
| Full suite without `YA_FIXTURE_PATH` | 379 passed, 73 skipped, 0 failed (8 min 20 s), final tree. Before the mutation fixes: 375 passed, 73 skipped |
| LibreOffice parity (test 3, run within the final suite with the fixture) | Main build 64,563 formula cells, 0 mismatches; edge build 115,910, 0; edge build below the range 115,910, 0 (`output/phase2/test03_*report.json`) |
| 255-character rule and the What-If quotes | Scan of the main, edge and reproduce builds: longest quoted piece 255 characters; 0 unquoted cross-sheet references to What-If; longest formula 7,659 characters |
| Mutation, Python mode (`tests/mutation_check.py --jobs 3`) | Full run: 257 mutants, 254 caught, 3 survived (3 h 20 min). The 3 were then caught after test additions (rerun below). See the heads-up note |
| Mutation, Excel mode (`--excel --jobs 5`) | Full run: 211 mutants, 210 "caught", 1 not applied (2 h 8 min). **9 of the 210 were timeouts, not test failures.** See the heads-up note |
| Label review v3 | `output/client_labels_review_v3.xlsx` written (item 7 row above) |

### Heads-up for the evaluator: how to read the mutation counts

Read this before using the mutation figures above or in the README.

1. **The harness counts a timeout as "caught".** `tests/mutation_check.py` gives each mutant's suite run 900 s (`--timeout`). A run that hits the limit is reported with status `caught` and `caught_by: timeout`; no test failed. A timeout can come from the mutant (an endless loop) or, as here, from a loaded machine.
2. **What happened in this pass.** The Excel-mode full run shared the CPU with the Python-mode full run and with a full suite. Nine Excel mutants were "caught" only by timeout: E172, E183, E189, E192, E193, E197, E199, E200, E203. The Python-mode run had no timeouts. In `output/mutation/report_excel_polish_full.json`, those nine show `"status": "caught"` with `"caught_by": "timeout"` and about 900 s.
3. **Rerun with the CPU free** (`--only`, `output/mutation/polish_excel_rerun.log`): E189, E192, E193, E197 and E200 were caught by a failing test (tests 33 and 34). **E172, E183, E199 and E203 survived**, as did E122, which had not applied in the full run (its target appeared twice after the item 4 F display copies).
4. **The eight survivors and what was done.** No mutant was declared equivalent; `EQUIVALENT` stays empty.

| Mutant | Why it survived | Fix |
|---|---|---|
| N113 (render pads a text after a number) | The check lived on the class table's status column, which 0E item 4 F removed | Test 34 `test_texts_after_a_number_are_padded` (the pool what-if's marker column) |
| N140 (hold text on one line) | Same column removed; every hold text in the synthetic builds sits in a merged run | Test 34 `test_an_unmerged_hold_text_widens_its_column` (direct test of `lo.fit_columns`) |
| N173 (retargeted: the PD11-02 guard on the in-range row) | No Python build had a flagged range | Test 34 `test_flagged_range_prints_dash_in_python` |
| E122 (retargeted to the printed held cells) | A copy formula shows the same text; the check only looked at static cells | Test 27 `test_hold_in_python` now requires every printed cell reading the hold text to be that text (choice 11) |
| E172 (Overview print rows) | Its target was a fallback branch no build reaches | Dead branch removed (`sw/lo.py`); retargeted to the live print rows (label line through header), which test 10 checks |
| E183 (narrative label static at build) | 0E item 1 removed the narratives' label list; the formula it fed was dead | Dead code removed (`sw/workbook.py` reference dict, `narrative.labels_formula_parts`); retargeted to the Notes on method copy of the variation label, which the live edits in tests 30 and 32 read (caught by test 30) |
| E199 (CK-054 blind to a cut) | No static build has a cut in a left-out band | Test 34 `test_live_cut_and_cap_checks_in_excel`: a What-If pool multiplier of 2 makes the trim cut left-out bands; CK-054 must count them |
| E203 (C7 cap verdict) | In the synthetic config the supported range ends at the cap, so the supported-range verdict fires first | Same test: one scenario's What-If cap set below its range's high end |

5. **Status of the fixes.** The three Python fixes were confirmed by a Python-mode rerun of N113, N140 and N173 (3 of 3 caught, `output/mutation/polish_python_rerun.log`). The five Excel fixes: see the final rerun row below. Each new test was also run on a scratch copy with the mutant applied (N140, E122 directly; E199 and E203 through a What-If edit tried first in LibreOffice), where it failed for the intended reason.
6. **Not done.** The full runs were not repeated after the fixes; the final figures combine each full run with the reruns of the mutants it missed. Whether the harness should report a timeout as its own status instead of `caught` is a judgment call left to Jason; the harness was not changed. The harness also warns that test 3 accounts for 101 of the 201 test-failure catches in Excel mode; the reruns above are each caught by a named test outside test 3.

| Final rerun (Excel, E122, E172, E183, E199, E203, `output/mutation/polish_excel_rerun2.log`) | 5 of 5 caught by a failing test (tests 27, 10, 30, 34, 34) |

**Final mutation figures:** Python 257 of 257 caught by a failing test (254 in the full run, 3 in the rerun). Excel 211 of 211 caught by a failing test: 201 in the full run, 5 in the first rerun, 5 in the second. No timeouts count toward these figures.

## 4. Choices 0E does not settle

| # | Choice | Why; what would change it |
|---|---|---|
| 1 | The label line is a row under each printed section's title (Summary), under the title on each Overview page and at the top of each Charts page; the render repeats it with the header row. Section A shares the Summary header's line | 0E says "under the page header" for every printed page; a row in the sheet keeps it live (R51-01). A page-header text in the print setup would not follow edits |
| 2 | Which labels a page's line carries: RESPONSE_LABEL always; SHOCK_LABEL and the fixed-plan note where the page shows chances or likely ranges; the segment label on pages with segment figures; ASSUMPTION_LABEL on pages with the yield what-if | 0E lists the labels "that apply"; a single fixed line on every page would also meet it |
| 3 | The variation label's source cell moved to Inputs (`in_shock_label`) | The Summary label line is one merged formula; keeping the cell inside it would be circular |
| 4 | Section F prints display copies; the contract tables (named ranges unchanged) moved below the print area under titles starting "Interface contract table" | Lets the printed tables show "--", drop columns and leave out band-cut columns without changing a named range the policy document or a dashboard reads |
| 5 | Band-cut columns left off the print stay in the contract table (not hidden columns); Checks CK-054 counts non-zero cells in them | Hiding sheet columns would hide scenario columns of every other section |
| 6 | Charts: the chance chart lists outcomes bottom-up and scenarios last-to-first so its legend reads in bar order | LibreOffice lists a bar chart's legend from the bottom bar up |
| 7 | Across-page sections get explicit column breaks with balanced widths | A narrow last page would make its copy of the label line many lines tall |
| 8 | ASSUMPTION_LABEL is a live clause of the label line on every page with scenario figures (Summary sections, Overview, first and third Charts pages): it shows while any scenario sets a yield shift or application lift on What-If; always on the yield what-if pages; never on Definitions and Notes on method | It was in each affected narrative's label list, which 0E item 1 removes. A per-scenario marker would keep the scenario detail; the page-level clause is what "once per page" allows |
| 9 | The class-target notice (a target outside the tested range) is no longer printed: it was part of the narratives' label list; it stays on Checks | 0E removes the list and names no other home. If Jason wants it printed, the Overview's "What shapes these figures" block is the natural place |
| 10 | "No blank cells in client tables" covers figure columns (a column whose header cell is filled). Column B of the A to E and H tables (the unit or case column) stays empty where it has nothing to say, so long labels can run into it | A "--" in column B would cut every long label in the print |
| 11 | Printed held cells carry the hold text directly; the contract cells they copy are fixed at build too | A copy formula would print a blank in each held cell after the first of a merged run |
| 12 | The contract ranges SUM_P_CLASS_IN_BAND and SUM_P_CLASS_BELOW_RANGE keep their figures when Checks flags a range; only the printed rows show "--" (PD11-02) | Data readers (policy document, dashboard) get figures and the Checks flag; 0E speaks to the print |
| 13 | CK-054 counts score bands (columns) with a cut, by MAX and MIN over each left-out column; CK-055 counts groups; CK-056 lists the classes | Spec section 6's function list has no ISNUMBER outside the chart data; MAX and MIN ignore text |
| 14 | Section D keeps 0E's row order, so test 28's "headline rows first" rule skips D | 0E item 4 D sets the order explicitly |

## 5. Not verified

- **Desktop Excel (Mac or Windows).** Not opened. The parity evidence is LibreOffice only (test 3). The new formulas use only spec section 6 functions, and every quoted piece is at most 255 characters, but `tests/compare_excel_saved.py` against a copy saved in desktop Excel has not been run for this build. The rich-text bold runs, the banded rows rewritten in XlsxWriter's cell table, the "--" display formulas and the What-If rename should all be checked in desktop Excel before PD-1's "0 differences" claim is carried forward.
- **A full page-by-page read of the PDFs.** The synthetic sentinel PDF was checked by script (page count, one label line per page, no -999, no error values) and by spot reads of pages 1, 7 and 41. The held build's PDF and the reproduce build's PDF were not rendered or read in this session; the held layout was checked without LibreOffice (test 10, `lo._section_copy`).
- **Fit of the label line on narrow pages.** Tests check that each printed page carries the line once; nobody has looked at how many lines it wraps to on the narrowest across-page section.
- **The guides and README.** Rewritten by a subagent and spot-checked (test rows, state lines, the fixture sentence in Methods Reference section 2, which was already in the committed guide and repeats spec section 10's confounding row, with no figures; and the Quickstart's sentence that the fixture's lower LSAT bands disagree with the 509 percentiles (OD-14), also already committed, with no figures). Not read end to end against the code.
- **Label review v3.** Written; the 65 changed and 81 new client-visible rows have not been reviewed by anyone.
- **The class-target notice** (choice 9) is no longer printed. Nobody has decided that this is acceptable.
- **Richmond data.** No build in this pass used Richmond data; `~/client_data` was not read. The polish has not been seen on a Richmond-shaped build beyond the reproduce-mode tests on the fixture.

### Documents that disagree (found while building; not changed)

| Where | What |
|---|---|
| `02_methodology_v2.8.md` Appendix F item 29 | "Band-level segment counts replace the share where supplied." PD-1.1 (`Report_PD1_1_Build.md` C10) keeps the band counts and sends the rest of the state file's segment count to the other bands, so the total equals the state count; its share's denominator is the cell file's residency total. The code follows PD-1.1 |
| Spec 0E item 4 F | Says band-cut columns with no cut are "hidden"; the build leaves them off the printed copy and keeps them in the contract table (choice 5) |
| `prototypes/scenario_workbook/config/richmond.yaml` line 1 | "Richmond values live only here"; line 3 (BR-10) says the values from client files go in the local config. Left as found |
| Phase 5 | Has no build report; the guides cite `DECISIONS.md` (Nov 21) for it |

Everything in the workbook and PDF is synthetic. Any version built on Richmond data needs human review before it goes to Richmond's named roles.
