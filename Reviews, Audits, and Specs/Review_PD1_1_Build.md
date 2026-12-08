# PD-1.1 build review: the PD-1 fix pass

**Date:** December 7, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0D, "PD-1.1 fix pass" items 1 to 5; `DECISIONS.md` Dec 6; `Reviews, Audits, and Specs/Review_PD1_Build.md` (PD1-01 to PD1-07) | **Build reviewed:** working tree on HEAD c7c607a (uncommitted PD-1.1 changes under `prototypes/scenario_workbook/`; no file under `prototypes/` differs between c7c607a and the PD-1 checkpoint 40056a5); synthetic build `84323e731d76` | **Report reviewed:** `Reviews, Audits, and Specs/Report_PD1_1_Build.md`

**Data:** synthetic only. The Yellow Arrows fixture was read only by the test suite on this Mac, through `YA_FIXTURE_PATH`; the fixture's reproduce workbook that the suite writes was scanned for formula lengths and cell addresses only, never values. Nothing under `~/client_data` was opened or listed. Every figure below comes from the synthetic world (seed 101) or from counts invented for this review (state codes AA, BB, CC, DD, ZZ).

Nothing was fixed or committed. The only file written in the repository is this review. Scratch builds, edited copies and check scripts are in the session scratchpad (`/private/tmp/claude-502/s/250663692010/scratchpad/rv/`). The two suite runs rewrote the git-ignored outputs under `output/`, as a normal run does. The mutation reports were read, not rerun.

## 1. Verdict

PD-1.1 does what the five items of the fix pass ask, and the report's counts reproduce: 429 passed and 3 skipped with the fixture, 359 passed and 73 skipped without it, and build id `84323e731d76` again from the same inputs. My own scanner reads the raw XML of each workbook and shares no code with `sw/xltext.py` or openpyxl. It finds no quoted piece over 255 characters in any formula of the main, edge, edge-below, hold, synthetic reproduce, fixture reproduce, Richmond-shaped and sentinel builds, and no `_xlfn._LONGTEXT`. The same scanner finds the seven `_LONGTEXT` rewrites in Excel's saved copy of the PD-1 build, so it can see the fault. In a LibreOffice copy, a range edited on Levers and on Inputs moves every figure that reads it: the copy equals, on every cell of every sheet apart from the build id, a fresh build whose scenario file and config set the same ranges. The Checks row fires for an out-of-order range and for a range outside the supported range. Segment shares reproduce the state file's segment count when the residency totals differ, and the tool warns above 2% and not at or below it. Both path refusals reject every case variant I tried, including a link spelled in another case.

One Medium finding, about labels, not figures. When every scenario shares one range at build (Richmond's case), the headings that state the range keep the build-time numbers after a user moves a scenario's range on Levers, while that scenario's figures use the new range (PD11-01). The report notes this in C5. C2 makes moving the range the intended use, so I rate it above the report's framing. Two Low findings and some observations follow.

Recommendation: proceed to the desktop Excel for Mac check on `84323e731d76` (DECISIONS Dec 6, "Order"). Decide PD11-01 before a Richmond build goes out: fix it in a short pass, or carry it to the polish pass (0E), which rewrites these labels anyway.

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| PD11-01 | Labels shared by several scenarios print the build-time range ("(132)", "(132 to 140)") when every scenario had the same range at build; after a Levers edit of one scenario's range, 11 label cells still state the old range while its figures follow the edit | Medium | high | Shown (LibreOffice) |
| PD11-02 | An out-of-order range typed on Levers is flagged on Checks, but the chance within the range still computes as a negative number (about -0.14), which the Summary's clamp format would print as "under 5%" | Low | high | Value shown (LibreOffice); display from reading the format code, not rendered |
| PD11-03 | README test table row 26 (line 159) still says Checks reports all_jd "with a blank `continuing_ntr_usd`"; the report lists only row 21 (line 154) as left stale | Low | high | Shown |

## 2. Findings

### PD11-01. Shared range labels keep the build-time range after a live edit (Medium, high confidence, shown)

`Book.range_kw` (`sw/workbook.py` line 2158) fills the `{range}` and `{floor}` placeholders once, at build. If every scenario has the same range, they get that range; otherwise they get "set per scenario". The labels it feeds are static strings: OUT-012, the below-floor row, the yield, pool and class-table headings, and the Overview rows.

Shown. I built the synthetic config with the scenario file minus the one `class_range` line, so every scenario shares [132, 140] (build `10a6a915b588`). In a copy I set "Out-of-state incentive" to [128, 138] on Levers and recalculated in LibreOffice. I then compared the copy with a fresh build whose scenario file gives that scenario `class_range: [128, 138]` (build `4563bc213d33`). Every number agrees. Eleven text cells differ:

| Sheet | Cells | Edited copy reads | Fresh build reads |
|---|---|---|---|
| Overview | A8, A9 | "... below the range floor (132)", "... within the acceptable range (132 to 140)" | "(set per scenario)" |
| Summary | A12, A13, A395, A396, A515 (row labels); E177, F177, F226, F285 (strip and class-table headings) | "(132)", "(132 to 140)" | "(set per scenario)" |

So after the edit, the row "Chance the class lands within the acceptable range (132 to 140)" shows, for Out-of-state incentive and its child, the chance on 128 to 138. Section A's two new rows ("Lowest acceptable class", "Highest acceptable class") are formulas and show 128 and 138, so the workbook does hold the true range, two rows away. Charts carry no range text (checked in the chart XML and `workbook_charts.json`).

Why Medium: the Dec 6 decision gives these cells to the user "to test goals and what-ifs", so this edit is the expected use, not an edge case. For Richmond every scenario shares 130 to 148, so a Richmond build always takes the numbered labels. R51-01 made the variation label live in every copy for the same reason (static client text going stale after an Inputs edit). The report's C5 says the same staleness existed before C2 for an Inputs edit of `class.range`. That is true, but before C2 an Inputs edit moved every scenario together, so the shared label could at least have been made true by one formula.

What would fix it (judgment call for Jason):
- (a) Make the shared labels formulas, as R51-01 did: the range text when every scenario's Levers cells agree, else "set per scenario". The pieces stay under 255 characters.
- (b) Drop the numbers from the shared labels and point to section A's two rows.

(a) keeps today's text for Richmond, with no edit; (b) is simpler and fits the polish pass, which is rewriting these labels anyway (0E items 1 and 5).

### PD11-02. An out-of-order live range still prints a chance (Low, high confidence; value shown, display from reading)

On a copy, I set "Segment incentive" to lo 139, hi 131 on Levers and recalculated in LibreOffice. The Checks row reads "low end above the high end", as asked (PD1-03). `SUM_P_CLASS_IN_BAND` for that scenario reads -0.1456, -0.1440 and -0.1422 (low, middle, high cases). Probability cells take the `clamp_lo` conditional format, number format `"under 5%"`, when `in_shock_source` is illustrative or public (both configs use public) and the value is under 0.05 (`XL_SHOCK_ON`, `sw/workbook.py` lines 55, 271, 454 to 467). So the Summary would print "under 5%", with no notice beside it. I did not render the page.

This meets the Dec 6 decision, which asks for a Checks row only. Whether the figure should read "--" when lo > hi (an Excel-only branch; Python refuses lo > hi at load) is Jason's call. Setting the smaller-class scenario's low end to 90 was flagged too: "outside the supported range (100 to 140)".

### PD11-03. A second stale README test-table row (Low, high confidence, shown)

`README.md` line 159 (test 26): "R4-10, R4-11: ... Checks reports all_jd with a blank `continuing_ntr_usd`". BR-4 retired `continuing_ntr_usd`, and the Checks row now reads `in_continuing_paying_count` and `in_continuing_awards_usd` (`sw/workbook.py`, the all_jd row before the PD1-07 row). The report's section 5 lists line 154 (test 21) as left as found, but not this row. Text only.

## 3. The fix pass, item by item

"Test" is what I confirmed in the test code and the two suite runs; "Code" is what I read; "Own check" is what I ran myself.

| Item | Test | Code | Own check | Verdict |
|---|---|---|---|---|
| 1. Excel text limit (PD1-XL) | 33 (four hand cases; scan of main, edge, edge-below, hold, synthetic reproduce, Richmond-shaped); N164, N165, E189 | `split_long_text` at `Book.fx` (line 292) and the narrative cells (line 3011); other write paths (defined names, conditional formats, data validations) carry no long text and are scanned by test 33 | Raw-XML scan of 9 workbooks (section 4) | Done. Desktop Excel not yet run |
| 2. C2 scenario class range | 16 (targets 100 to 140), 32, 33 (loader, verdicts, Levers cells, live edit), 3; N170 to N173, N175, E190 to E192, E194 | Loader takes only `class_range: [lo, hi]`; Baseline from `class.range`; children inherit by `derive` and on Levers by formula; Python readers `risk.class_probs`, `class_dist`, both strips; Excel readers Summary, both strips, class table, Checks | LibreOffice edit vs fresh build, every cell (section 4); hand check of the chances from the expected class and its 90% range | Done. PD11-01, PD11-02 |
| 3. PD1-01 segment shares | 32 (`test_segment_shares_unequal_totals`, allocation, band counts); N168, N169, retargeted N158 | Share = state segment count / the cell file's residency total; band counts keep their bands, the rest spread over the other bands; gap and gap percent per cohort and stage; warning above 2% and when the allocated total differs from the state count | Seven cases on invented counts (section 4) | Done |
| 4. PD1-02 path refusals | 33; N166, N167, retargeted N157 | NFC plus case folding on both resolved paths; `inside_repo` expands `~` | 10 paths through `--config-local`, 6 through the prep CLI (section 4) | Done |
| 5. PD1-04 | 28 | OUT-045 location, formula and links describe the derived figure; `Data_Dictionary.md` matches; README line 39 states the build-id rule | Read | Done. PD11-03 is a neighbouring stale row |
| 5. PD1-05 | 28, 32 | `EXACT_STALE` names year-to-year variation; dictionary OUT-236 matches | Read | Done (label sheet, 0E) |
| 5. PD1-07 | 33; N174, E193 | Per-scenario Checks row; Python and Excel use the scenario's tuition | Own build (section 4) | Done |

## 4. The specific confirmations asked for

| Check | Result |
|---|---|
| No quoted piece over 255 characters in any formula (independent scan) | Yes. My scanner (`rv/scan_xml.py`) reads cell formulas, conditional-format and data-validation formulas, defined names and chart references from the raw XML and unescapes doubled quotes itself. Results for the builds the suite wrote on Dec 7: main `84323e731d76` (63,842 formulas, counting all kinds), edge `3f41e534efd5` (114,061), edge-below `b2b7fc4664b9` (114,061), hold `73da789b8bd1` (61,719), levers `021bb2710ef7` (95,695), synthetic reproduce `2832d69e315e` (42,649), fixture reproduce `efd8f316b6ce` (33,924, both the sentinel and the normal copy), Richmond-shaped `1afe69305fe8` (68,569) and the report's sentinel `84323e731d76`. In every one: 0 pieces over 255 (counted on the text and on the spelling), longest piece 255, 0 `_LONGTEXT`, longest formula 7,654 characters without the `=` (the report's 7,655 with it; hold 3,513). Control: the same scanner on Excel's saved copy of the PD-1 build (`4f167fc5e8e0/workbook_sentinel_excel_copy.xlsx`) finds 7 `_LONGTEXT` formulas, the DECISIONS Dec 6 count |
| LibreOffice: edit a scenario's range on Levers; both chances follow | Yes, and every other figure too. Copy of `84323e731d76` with Inputs `class.range` set to [130, 140] and "Out-of-state incentive" set to [128, 138] on Levers, recalculated in LibreOffice with a fresh profile, compared with a fresh build (`a21b08e33388`) from a local config with `class.range: [130, 140]` and a scenario file giving that scenario `class_range: [128, 138]`. Every cell of every sheet but RunLog agrees within 1e-9 relative. The only differences are the build id on README B4 and Summary A2. So Baseline and "Segment incentive" follow Inputs, "Larger pool, softer yield" follows its parent's Levers cells, "Smaller class, scaled awards" keeps [112, 128], and the Checks, strips, class table, Overview and Trim agree with a build that set the ranges in the files. Labels: see PD11-01 for a build where every range was the same |
| The Checks row fires for an out-of-order range | Yes. "Segment incentive" at [139, 131]: "low end above the high end"; "Smaller class, scaled awards" at [90, 128]: "outside the supported range (100 to 140)"; the other three scenarios "OK"; the "Class against cap" row prints the edited ranges. All five "OK" in the build as written. PD11-02 for the printed chance |
| Hand check of the C2 figures | From `SUM_CLASS_MEAN` and `SUM_CLASS_HI90` (sd = (hi90 - M) / 1.645), using `math.erf`. Baseline, middle case: M 129.14, sd 18.20, P(132 <= class <= 140) 0.1822, P(class < 132) 0.5516. "Smaller class, scaled awards" on [112, 128]: M 141.87, sd 19.66, 0.1870 and 0.0612 (the report's figures). Largest difference over 5 scenarios x 3 cases x 3 chances: 1.1e-16 |
| `prep/segment_shares.py` reproduces the state file's segment totals when residency totals differ | Yes. Cells with no feasibility adjustment (`rv/seg_check2.py`): equal totals, largest difference 2.8e-14, no warning; the review's case B (20, 8 and 3 applicants with no state per cohort in the cells), largest difference 7.1e-15, 9 gap warnings (gaps 2.2% to 5.6%), adjustment 0. With cells that need adjustment (`rv/seg_check.py`), the remaining difference is the feasibility adjustment, reported with its own warning. Cell totals preserved and every split cell feasible in all cases |
| Warns above 2% | Yes. Gaps of 1.99% at every stage: no gap warning; 2.01%: one per cohort and stage. A negative gap (the state file larger) warns too. A state segment count above the cells' residency total is refused with a message naming both. Band counts for one band with unequal totals: totals equal the state count apart from the feasibility adjustment. The CLI prints the warnings to stderr |
| Both path refusals reject a case-variant in-repo path | Yes. `--config-local` (function and the `sw.build` CLI, refused before the file is read): refused for `config/x.local.yaml`, the path as spelled on disk, `/Users/jasoncohen/PROJECTS/EFA_FAO/...`, `/users/.../efa_fao/prototypes/...`, `~/Projects/EFA_FAO/...`, a link into the repository and the same link spelled in capitals; allowed for a sibling folder `EFA_FAO_sibling`, `~/client_data/...` and `EFA_FA0` (a zero). Prep `--out` through the CLI: refused for four case variants, a `..` path and `~/PROJECTS/efa_fao/...`; allowed for the sibling folder |
| The stale message | `labels.EXACT_STALE` and dictionary OUT-236: "stale: segment expected enrollment, goal, cells or year-to-year variation changed since the build; rebuild for the exact value" |
| The negative-continuing warning | Own build with a local config in the scratchpad (`all_jd`, paying count 10, awards $5,000,000; invented): the Python Checks value warns for every scenario with the scenario's own figure ($-4,428,500 at T = 57,150; $-4,431,500 for the 5.5% scenario at T = 56,850; both equal 10 x T - 5,000,000). After an Inputs edit of the award total to 400,000 and a LibreOffice recalculation, all five read "OK" |
| OUT-045 and README line 39 | OUT-045: location, formula `continuing.paying_count x T - continuing.awards_usd + ntr_y1`, links IN-036, OUT-038, IN-035, IN-137, OUT-044; `Data_Dictionary.md` lines 3988 to 3997 match. README line 39 states the build id hashes the config's parsed values (merged under `--config-local`), so a comment or key order does not change it, and that RunLog's file hashes can differ under one id. Both correct. PD11-03 for row 26 |
| Suite with `YA_FIXTURE_PATH` | 429 passed, 3 skipped in 430 s. Skips: test 6 Baseline NTR, score margin and GPA margin, "not derivable from the file" (as at PD-1). Agrees with the report |
| Suite without it | 359 passed, 73 skipped in 398 s. Skips: 72 in test 6 and 1 in test 28 (the fixture-number scan), all "YA_FIXTURE_PATH not set". Agrees with the report (PD-1 had 338 and 73, so the 21 new tests all run without the fixture) |
| Mutation reports cover the new mutants | Yes. `output/mutation/report.json` (Dec 6 18:47): 246 results, all caught, `fixture: true`, 3 jobs; N164 to N175 and the retargeted N157 and N158 each listed and caught (by tests 16, 32 and 33). `report_excel.json` (Dec 6 17:55): 201 results, all caught, `fixture: true`, 5 jobs; E189 to E194 and the retargeted E173 to E177 and E188 each caught (tests 3 and 33). Both postdate the newest source, test, config and dictionary file (`dictionary.csv`, Dec 6 16:19). Read, not rerun. E190 is the spec's Levers-link mutant; E189 the spec's long-piece mutant |

## 5. The report's judgment calls (its section 4)

I agree with C1 to C4, C6 and C8 to C14 as written. Two need Jason:

- **C5 (shared labels at build).** See PD11-01.
- **C7 (a scenario range above that scenario's cap is not flagged).** For Richmond the cap is a physical ceiling, so a range ending above 150 is likely a typing error. A fourth Checks condition costs one clause; Jason's call.

On C3: Excel's own rewrite of the PD-1 build settles part of what the report leaves unverified. In Excel's saved copy, Overview A2 holds a `_LONGTEXT` piece of 255 characters plus two line breaks, written as CR+LF (257 in the file). So Excel counts a line break as one character and cuts at 255 of its internal text, mid-word, as `xltext` counts. In the PD-1.1 build, the longest quoted piece with a line break has 245 characters (Overview), so even a two-character count per break would leave it under the limit. Whether Excel counts a doubled quote once is still untested; no long piece contains one.

## 6. Not verified

- **Desktop Excel (Mac or Windows) on `84323e731d76`.** This is the check that shows the fix works. LibreOffice accepted the long pieces before the fix.
- The mutation runs: reports read, not rerun (about two hours on 3 and 5 jobs).
- PD11-02's printed "under 5%": from the format code; no PDF or Excel render.
- The PDF of `84323e731d76`: no page inspected.
- The narrative-cell split (`sw/workbook.py` line 3011) has no mutant. By the report's scan before the fix, no narrative piece exceeded 255, so a mutant there would change nothing today; test 33's scan is the only guard if a narrative grows. I did not rerun the scan before the fix.
- Richmond's files and their coding of applicants with no state (C11): not opened; PD-2.

## 7. Other observations

- To show a sibling folder is allowed, the prep CLI probe wrote two invented-count files to `/Users/jasoncohen/projects/EFA_FAO_sibling/`, outside the repository. I deleted both files and the folder at once. Nothing else outside the scratchpad was written, apart from this review and the suite's git-ignored outputs.
- `config/richmond.yaml` line 1 ("Richmond values live only here") is still stale, as the report says.
- No Richmond value from a client file appears in the diff or the new files. A search for Richmond names, the people in the correspondence, "New York", "Pennsylvania", 63,500 and `client_data` finds only the committed policy settings (cap 150, range 130 to 148) and existing README text. Not checked against the counts in `~/client_data`, which I did not open.
- This review holds no Richmond figure from a client file. It needs Jason's review before any part of it is shared outside Frankel.
