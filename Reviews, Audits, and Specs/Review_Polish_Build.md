# Polish pass build review (spec 0E)

**Date:** December 8, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0E, items 1 to 10; `DECISIONS.md` Dec 3 to Dec 8; `Reviews, Audits, and Specs/PDF_Notes_Dec02.md` (N1 to N46) | **Build reviewed:** working tree on tag `pd1-accepted` (665569b) with the uncommitted polish changes; synthetic build `c5ba63146164` | **Report reviewed:** `Reviews, Audits, and Specs/Report_Polish_Build.md`

**Data:** synthetic only, apart from one reproduce-mode render of the Yellow Arrows fixture. The fixture was read only on this Mac, through `YA_FIXTURE_PATH`, by the test suite and by that render. The render went to the session scratchpad, and this review quotes no figure from it. Nothing under `~/client_data` was opened or listed. Every figure below comes from the synthetic world (seed 101).

Nothing was fixed or committed. The only file written in the repository is this review. Scratch builds, edited copies, page images and check scripts are in `/private/tmp/claude-502/s/059678440252/scratchpad/`. The two suite runs rewrote the git-ignored outputs under `output/`, as any run does. I read the mutation reports and did not rerun them. A subagent read the two guides and the README against the code (section 8). I confirmed its three most serious findings myself; the rest are marked as its findings.

## 1. Verdict

The polish pass does what 0E asks, and no computed figure moved. The report's counts reproduce:
- Suite: 449 passed and 3 skipped with the fixture (9 min 9 s); 379 passed and 73 skipped without it (8 min 28 s).
- Build id: `c5ba63146164` again from the same inputs.
- Mutation: 257 of 257 Python and 211 of 211 Excel mutants caught by a named failing test, once the nine timeouts are set aside and the reruns are counted.

**Figures.** Every named range in the main, held and synthetic reproduce builds matches the `pd1-accepted` build on seed 101: 135 names and 4,252 cells in the main build. The one change is the text of `INC_INCENTIVE_VALID`, which N36 asked for.

**Labels and ranges.** My own raw-XML scanner checked five builds: main, held, synthetic reproduce, fixture reproduce and `pd1-accepted`. In the four polish builds it finds no quoted piece over 255 characters and no unquoted What-If reference. It does find the old `Levers!` references in the `pd1-accepted` build, so it can see the fault. In a LibreOffice copy, a What-If edit to one scenario's range makes the copy equal a fresh build on all 117,061 compared cells, apart from the build id (PD11-01). An out-of-order range prints "--" in every printed copy of the two range chances (PD11-02).

**PDFs.** I read every page of the synthetic PDF (41 pages) as images. I also read every held page that carries held content (Overview, charts, C, the F strips and class table, the scenarios in words, H) and twelve pages of the fixture's reproduce PDF (29 pages).

**Findings.** Three Medium findings, all in the guides and the check tool, none in a computed figure. Seventeen Low findings, most of them print layout.

**Recommendation.** Proceed to Jason's label sheet and PDF read, and to the desktop Excel for Mac check on `c5ba63146164`. Before the Richmond live build (PD-2), fix PP-01 to PP-03, PP-04 and PP-07, and decide PP-13.

## 2. Findings

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| PP-01 | The quickstart (step 1) and README line 54 say a `--pdf --sentinel` build writes `workbook.xlsx` and `workbook_sentinel.xlsx`, and step 3 says to open `workbook.xlsx`. A sentinel build writes only `workbook_sentinel.xlsx`, `workbook_sentinel_charts.json` and `workbook_sentinel_Summary.pdf` (`sw/build.py:294`) | Medium | high | Shown (code) |
| PP-02 | The quickstart (5.1) says "The default suppresses groups under 10". The prototype suppresses nothing: `client.small_cell_policy` is required and echoed on README B20 ("Small cells are shown (small_cell_policy: ...)") whatever its value (`sw/workbook.py:4990`). A second client on the default policy would get every small cell printed | Medium | high | Shown (code) |
| PP-03 | `tests/compare_excel_saved.py` has no `--config-local`. It rebuilds without the local config (line 157) and refuses a copy whose build id differs. Every Richmond build uses a local config (BR-10), so the desktop Excel check, which guide 5.7 tells the analyst to run, will refuse Richmond's saved copy. This has been the case since PD-1 | Medium | high | Shown (code read; not run) |
| PP-04 | A one-point score band prints "166-166" (N30's rule gives lower bound and next bound minus one). Seen in the fixture's reproduce PDF, "Band where the 75th percentile LSAT score is likely to fall". Richmond's bounds include 165, 166 and 167 (BR-2), so the live build can print it too | Low | high | Shown (reproduce PDF p. 3) |
| PP-05 | Bold runs are missing from PDFs of builds without an Overview (reproduce mode). `rich_map` is passed only through `_render_book` (`sw/lo.py:1059`); the section-only path at line 1066 has none | Low | high | Shown (reproduce PDF pp. 1, 3; code) |
| PP-06 | `rich_map` matches cells by their text, so the strip and class-table headers that read like a section C label pick up its runs. They print in regular weight with one bold run, beside bold headers | Low | high | Shown (synthetic PDF pp. 15, 16, 19, 21, 23, 26) |
| PP-07 | Footnotes are cut off on the second column group of tables printed across pages: the pool what-if footnote on p. 21 and the class-table footnote on pp. 27 and 28 show only their first words per line. The first group's page has the full text | Low | high | Shown |
| PP-08 | R51-09 is only partly done. (a) Break-even text still wraps to four lines (p. 22, "below the smallest multiple in the table"). (b) The pool what-if's in-body title is cut ("grow more ...") with no rest of the title on its first page (pp. 18, 19; reproduce p. 12). (c) Tall blank rows appear in the pool table at the growth-marker rows, because the marker wraps on the other column group (pp. 18, 20), and in several rows of A, B, D and H | Low | high | Shown |
| PP-09 | In rows whose values are text ("Built from", "How to read the cost...", the validity row, approximation flags, band rows), "--" and the text are left-aligned, so "--" does not line up with the right-aligned figure columns (0E item 3) | Low | high | Shown (pp. 7, 9, 12, 32) |
| PP-10 | Overview page 1 prints the "--" legend twice: under the label line, and as the last Key terms bullet ("- -- not applicable to this scenario") | Low | high | Shown |
| PP-11 | Label review v3 leaves out CK-054, CK-055 and CK-056 (dictionary `client_safe` N) and the C7 message "high end above the class cap". The Checks sheet ships in the client workbook, and 0E item 7 asks for every client string added or changed | Low | high | Shown |
| PP-12 | R51-04 ("no client-visible note cites an internal document") is not fully met. The README sheet cites "DECISIONS.md" (B18), "spec section 15 item 11" (B19), "methodology section 9" and "Jason's review" (B20). The Summary contract title (A606, below the print area) cites the spec. All this text predates the pass | Low | high | Shown |
| PP-13 | The class-target notice no longer prints anywhere (builder's choice 9). Spec section 2 (B5-1) says a target outside the supported range "carries a plain notice". It now appears only on Checks, which a PDF reader does not see | Low | medium | Shown (choice 9; not rendered with such a target) |
| PP-14 | Mutation process. (a) The Python-mode full run and its rerun ran on trees from before the last edits: `dictionary.csv` at 15:50, then `sw/lo.py`, `sw/workbook.py` and `sw/narrative.py` at 16:21 to 16:23. All 257 Python and 211 Excel mutants still apply to the final tree, and the final suite passes, but Python mode was not rerun. (b) N180 renames `s_subhead`, so the build crashes and test 3 catches it. It does not show that the blank-cell test catches a missing merge | Low | high | Shown (file times, apply check) |
| PP-15 | The contract value `INC_INCENTIVE_VALID` now carries prose ("The scenario differs in more than the incentive."). Spec section 3 (line 282) and section 11 test 13 still quote "not valid: parent differs...". No reader parses it today; "valid" is unchanged | Low | high | Shown |
| PP-16 | Stale or wrong statements in the guides and README beyond PP-01 to PP-03 (section 8) | Low | high | Subagent's findings, spot-checked |
| PP-17 | The Overview sentence "Class sizes from 120 to 150 are shown as plausible outcomes ... so the figures show what a miss looks like" (synthetic) points to figures that do not exist: nothing prints the plausible span, and Baseline's likely range (99 to 159) is wider than it. The wording is Jason's call (N7) | Low | medium | Shown (p. 1) |
| PP-18 | Chart cosmetics. The "Class cap" label sits on the lines of the applications chart (p. 5). The Y title of the cap-chance chart runs above its plot. The "under 5%" data labels crowd (known since Phase 5) | Low | high | Shown |
| PP-19 | The Overview and Charts footers read "page 2 of 41": the count is the whole PDF. This predates the pass | Low | high | Shown |
| PP-20 | Nits. A dangling comment in `sw/labels.py` (the `[PD-1.1, C2]` line above the removed `RANGE_PER_SCENARIO`). The narratives print "priority segment priority:" with the synthetic members label. The held chart note ends without a period. The pool marker column prints "--" in every row but the marker's | Low | high | Shown |

## 3. 0E items and Jason's notes

| Item / note | State | Evidence |
|---|---|---|
| 1 Label line once per page (N17, N22) | Done | Every page of the synthetic PDF has one grey line under its header, beginning with RESPONSE_LABEL verbatim. Notes on method (p. 41) also lists it as a defined term. No section note or chart boilerplate remains. Test 7 changed to match |
| Narrowest label line | Acceptable | Sections printed across pages carry a copy over each column group, about 55 to 60% of the page width: 4 lines on the yield what-if (p. 15), 5 on the held class table (held p. 22) and on the reproduce pool table (p. 12). No overflow or clipping |
| 2 Overview (N1 to N8) | Done | Title; Key terms (six bullets, cases "about half as" and "about one and a half times as" responsive, live from Inputs); Scenarios from `description`; What shapes these figures (fixed-plan note verbatim, plausible span beside range and cap, client-set and calculated inputs, "recommend none"); table after a page break; 3 pages. N6 definition. PP-10, PP-17 |
| 3 Table format (N3, N5, N12, N15, N23, N25, N38) | Done, with layout items | Sentence-case centered headers, grey bands, rules above and below each scenario block (pp. 13 to 28), "--" for left-out values (test 34 checks figure columns on the Summary in Python values; test 3 holds Excel to them), legend on Overview and Summary, bold measure-and-threshold and case clauses. PP-05, PP-06, PP-09 |
| 4 Summary A to H (N20 to N33, N35 to N44) | Done | Title and executive summary with build and data line (R51-07, synthetic and reproduce). C title "C. Academic profile (LSAT score and GPA)" and "LSAT score" rows in the Richmond-config reproduce build. The synthetic measure is "score". Net-margin labels and 0E definitions (p. 35). Bands "158-160" (PP-04). B case definitions (N26). D title and row order from `members_label` ("New York and Pennsylvania" in reproduce). E: no incentive "--"; invalid comparison prints "--" in every comparison row with the new validity text (p. 12); grid-cell count in H. F display copies; class table without the two columns; band columns 170 to 165 left off, 161 to unscored printed; CK-054 OK. H clip table gone, footnote and CK-055 |
| 5 Charts (N16 to N19, N45, R51-09) | Done, cosmetics open | Title; notes one or two sentences from the dictionary; both axis titles on all nine charts (pp. 4 to 6); "Class size" and "First-year net tuition revenue ($)" on the trim chart; no "#N/A" (segment goal drawn only for its scenario; LibreOffice render; desktop Excel not checked); legend in bar order; yield-chart cap label below the line. PP-08, PP-18 |
| 6 R51-04, 07, 08, 10 | 07, 08, 10 done; 04 partly | Inputs A65 "Risk and response". R51-08 by tests 30 and 34 only (no such history in a build I rendered). SHOCK_LABEL says "combined". PP-12 |
| 7 Label review v3 | Written | 520 client-visible rows plus 3 dropped; counts match the report (29 label, 11 definition, 25 both, 81 new). PP-11 |
| 8 Tests and mutants | Done | Test 34 (17 tests) and edits to 0, 3, 7, 10, 18, 26 to 33. Test-weakening check: test 7's removed assertions are the ones 0E reverses (labels in narratives and chart notes); the "not drawn" chart-note assertion went with them (see section 9, choice 2) |
| 9 What-If (N46) | Done | Sheet renamed; 44,620 quoted `'What-If'!` references and 0 unquoted in the main build; no "Levers" in any cell text of the main or reproduce build |
| 10 PD11-01, PD11-02, C7, guides | Done; guides with findings | Section 7; guides in section 8 |
| N4, N7, N9, N24, N31, N34 (PD-1 items) | Present | Scenario lines, below-range chance and gap rows, cap 150 in the Richmond-config build, case rows in E |
| N35 "more than $X" | By tests only | Test 34 checks it on a tiny build in Python and Excel; no synthetic scenario adds under half a student |
| N43 unreachable rows "--" | By tests only | Every synthetic row is reachable; the footnote prints (p. 26) |

## 4. No computed figure changed

I built `pd1-accepted` (from `git archive`) and the current tree on seed 101: the main build (`84323e731d76`, the accepted id; `c5ba63146164`), the held build (`73da789b8bd1`; `35359868d857`) and the synthetic reproduce build (`2832d69e315e`; `4609ab07be65`). I compared every defined name's cached values (Python values) at 1e-12 relative tolerance.

- Main and held builds: 135 common names and 4,252 cells. Only `INC_INCENTIVE_VALID` differs (text, N36). `in_shock_label` is new (choice 3). 81 names moved below the print area with their tables (choice 4).
- Synthetic reproduce: 135 names and 2,948 cells, with the same single difference.

Not compared: the LibreOffice-recalculated values of the old build (test 3 ties both trees' Excel to their Python).

## 5. 255-character rule and What-If quoting

The scan reads every `<f>`, defined name, conditional format, validation and chart formula in the raw XML of each workbook. It shares no code with `sw/xltext.py` or openpyxl.

| Build | Formulas | Longest quoted piece | Unquoted What-If | `Levers!` references |
|---|---|---|---|---|
| Main `c5ba63146164` | 67,323 | 255 | 0 | 0 |
| Held `35359868d857` | 63,750 | 255 | 0 | 0 |
| Synthetic reproduce `4609ab07be65` | 44,506 | 255 | 0 | 0 |
| Fixture reproduce `a42c84ff17b5` (formulas only) | 35,826 | 255 | 0 | 0 |
| `pd1-accepted` `84323e731d76` (control) | 63,842 | 255 | 0 | 13,240 (the scan sees references) |

The longest piece in all four polish builds is a 255-character working-values note, at Excel's limit and allowed.

## 6. PDFs read page by page

- **Synthetic** (`output/phase4/Summary_render.pdf` from this session's suite run; 41 pages): Overview 1 to 3, Charts 4 to 6, Summary 7 to 29, Scenarios in words 30 to 31, H 32 to 33, Definitions 34 to 40, Notes on method 41. I read every page. No -999, error value or "#N/A" was seen.
- **Held** (`Summary_render_hold.pdf`; 38 pages): pages 2, 3, 4, 9, 10, 14, 15, 17, 18, 20 to 23, 29 and 30, which carry the held content, read in full. Held columns collapse to one "median and percentile figures" column in the strips and the class table (fix (e) of the report). Overview and C rows read "held until the LSAT basis is confirmed". GPA figures show. The chance chart omits the score rows and says so. Held build fine apart from PP-20's missing period. The other held pages match the synthetic PDF in layout; I compared them only by page count and position.
- **Fixture reproduce** (`sw.reproduce --pdf` to the scratchpad; 29 pages; 57 criteria pass, 0 fail, 3 not derivable): pages 1, 3, 5, 6, 12, 20 and 29 read for layout and labels; no figure is quoted here. This is where the LSAT naming, "New York and Pennsylvania" and the client data line were confirmed, and where PP-04 and PP-05 were found. Section D reads "no priority-segment students in the data" in every cell, three lines tall. That is expected (the fixture has no segment cells), but the page is heavy.

## 7. PD11-01, PD11-02, C7

- **PD11-01 (shown).** I repeated the PD-1.1 review's method. I built with every scenario on one range (the scenario file without its `class_range` line; build `a7c17c927a6d`). In a copy I set "Out-of-state incentive" to [128, 140] on What-If and recalculated in LibreOffice. I compared the copy with a fresh build whose scenario file gives that range (`7e0d3daf03b0`). Of 117,061 cells on every sheet but RunLog, two differ: the build id on README B4 and Summary A2. No label kept the build-time range. The remaining "132" texts are the Overview's Inputs-range sentence and the Checks "class against cap" rows, and they agree with the fresh build.
- **PD11-02 (shown).** In a second copy I set "Segment incentive" to [139, 131]. Its in-range and below-range chances print "--" in section A, the Overview, the yield and pool what-ifs and the class table. The negative chances (about -0.15) remain only in the contract tables below the print area (choice 12). Every printed negative percentage is a growth rate or the discount-target room, which are correct.
- **C7.** Checked by test 34 (Python, and a LibreOffice What-If cap edit), which the E203 rerun shows fails when the clause is removed. I did not repeat it.

## 8. Guides and README (subagent read; three findings confirmed by me)

The subagent read `guides/Guide_Quickstart_and_HowTo.md`, `guides/Methods_Reference.md` and `prototypes/scenario_workbook/README.md` end to end. It checked about 260 claims: CLI flags, CK texts, label constants, equations, tags and counts. It found no client cell value in them. I confirmed PP-01, PP-02 and PP-03 in the code. Its other findings (Low, shown by its reading):

| Where | Issue |
|---|---|
| README:88 | Says `mutants_polish.py` holds "one retarget, E114, and no new mutant"; it holds N176 to N186, E195 to E204 and 16 retargets |
| README:159 (test 7) | Keeps two superseded claims (labels in chart notes; ASSUMPTION_LABEL in narratives) that test 7 now asserts the opposite of |
| Quickstart 5.2 | The data-request command uses `.venv`, which lacks python-docx; the data-request README names no other Python |
| Quickstart checklist :222 | "catches every mutant" with no warning that a timeout is reported as caught |
| Quickstart :83, Methods :36, 9.1, App. B | "Tests 0 to 33"; test 34 left out |
| README:187 | Overview "at most two pages"; test 32 asserts three |
| README:30, :175; `mutation_check.py` help and docstring | Test 34 missing from the LibreOffice and Excel-mode lists |
| README:179, 182, 199, 204; Methods :251, 270 to 272 | Label quotations from before Phase 5 ("pool grid", "not used (entering_y1)", "linear approximation") |
| Methods :246 | NTR mean omits the fixed need departure (`sw/ledger.py:98`) |
| Methods :268 | Says every strip carries P(class < lo); the tuition what-if does not |
| Quickstart :189 | Says prep enforces inputs outside the repository; only the output is refused |
| Quickstart :158 | "No product defaults"; `sw/config.py:33` has several |
| Quickstart :127, :225; README:129 | PDF order (H after the scenarios in words) and ASSUMPTION_LABEL coverage stated differently from the build |
| Quickstart :3, :46; README:3 | "Every build so far is on synthetic data"; reproduce builds read the fixture |
| Methods :381 | Cites DECISIONS Nov 21 for Phase 5 reruns that the mutation reports, not DECISIONS, record |
| Quickstart :98 | Builds `.venv` with `venv`; CLAUDE.md says conda |

## 9. Builder's choices (report section 4)

| # | Assessment |
|---|---|
| 1 Label line as a row, repeated with the header | Accept. It keeps the line live (R51-01). Seen to repeat on every continued page |
| 2 Labels per page | Accept as a judgment call. A strict reading of 0E item 1 puts SHOCK_LABEL and the fixed-plan note on every page; the build adds them only where chances or ranges print, which is what the labels describe. The class and revenue chart notes no longer say the Low and High cases are not drawn (B4-9 asks every range to say its kind); "likely range" is defined in Key terms, so the range kind is still stated, once |
| 3 Label source moved to Inputs | Accept |
| 4 Display copies; contract below the print area | Accept. Shown: every contract figure unchanged, names unchanged. The workbook now holds each F table twice; the titles "Interface contract table ..." make the copies clear |
| 5 Band columns left off the print, not hidden | Accept. Spec 0E item 4 F should say "left off the printed copy" |
| 6 Chance chart order | Accept. Legend reads in bar order (p. 4) |
| 7 Balanced column breaks | Accept. Copies of the label line run 4 to 5 lines, none clipped. The footnotes on later groups are clipped (PP-07), a separate fault |
| 8 ASSUMPTION_LABEL as a page-level live clause | Accept as a judgment call. Cost: the clause prints on pages and for scenarios with no client-input assumption. If Jason wants the detail back, the clause could name the scenarios that set a shift or lift (one formula, under 255 characters per piece) |
| 9 Class-target notice dropped from the print | Do not accept as is (PP-13). Put it in "What shapes these figures" as a formula that prints only when a scenario's target is outside the supported range |
| 10 Column B may stay empty | Accept |
| 11 Printed held cells static | Accept. The hold is a build setting |
| 12 Contract keeps figures on a flagged range | Accept for the print. Shown: the contract then holds negative chances (about -0.15). Spec section 15 should say that a reader must treat the chances as unavailable when the range's Checks row is not OK; the policy document and dashboard are not built yet |
| 13 CK-054 by MAX and MIN | Accept. Within the section 6 function list |
| 14 Section D keeps 0E's order | Accept |

**Documents that disagree.** I confirm all four the report lists:
- Methodology F29 against PD-1.1 C10. The methodology should be updated to the allocation as built.
- 0E item 4 F "hidden" against choice 5.
- `config/richmond.yaml` line 1 ("Richmond values live only here") against line 3 (BR-10). Line 1 should defer to BR-10.
- Phase 5 has no build report.

I add three:
- Spec section 3 line 282 and section 11 test 13 quote the old validity text (PP-15).
- Spec section 2's "carries a plain notice" against choice 9 (PP-13).
- Spec section 0B's design rules (line 89: "a note under each chart carries the section 4 labels") against 0E item 1. 0E governs, but a reader of 0B alone would build the old notes.

## 10. Tests and mutation

| Check | Result |
|---|---|
| Suite with `YA_FIXTURE_PATH` | 449 passed, 3 skipped, 0 failed (9 min 9 s) |
| Suite without it | 379 passed, 73 skipped, 0 failed (8 min 28 s) |
| Python mode, full run (`report_polish_full.json`, `polish_python.log`) | 257 mutants: 254 caught by a test, 3 survived (N113, N140, N173), 0 timeouts, longest 442 s |
| Python rerun (`report_rerun_N113-N140-N173_*.json`) | 3 of 3 caught by test 34 |
| Excel mode, full run (`report_excel_polish_full.json`, `polish_excel.log`) | 211 mutants: 201 caught by a test, 9 caught by timeout (E172, E183, E189, E192, E193, E197, E199, E200, E203), 1 not applied (E122) |
| Excel rerun 1 (`polish_excel_rerun.log`) | E189, E192, E193, E197, E200 caught by tests 33 and 34; E122, E172, E183, E199, E203 survived |
| Excel rerun 2 (`polish_excel_rerun2.log`, on the final code) | 5 of 5 caught (tests 27, 10, 30, 34, 34) |
| Final, no timeout counted | Python 257 of 257; Excel 211 of 211; no rerun catch is a timeout |
| Every polish mutant (N176 to N186, E195 to E204) and retarget (E42, E99, E114, E115, E122, E141, E159, E160, E164, E172, E183, N122, N138, N139, N162, N173) | Present in the reports and caught by a named failing test. Each still applies exactly once to the final tree (my check over all 468). E195, E196, E198 and E204 are caught by test 3's Excel-equals-Python comparison, which is the right test for an Excel-only formula change. PP-14 on N180 and on the Python run's tree |

I ran no mutation mode. The two suites ran one at a time, and no LibreOffice job of mine ran alongside them.

## 11. Not verified

- Desktop Excel (Mac or Windows) on `c5ba63146164`: not opened. This covers rich text, banded cells rewritten in XlsxWriter's table, "--" display formulas, N45 in Excel's chart engine and the What-If rename. This is the next step in DECISIONS Dec 8.
- About 25 of the held PDF's 38 pages were matched to the synthetic pages by position, not read; 17 of the reproduce PDF's 29 pages were not read.
- R51-08, N35's "more than $X" and N43's "--" rows: by the tests only; no rendered build had those cases.
- C7 in LibreOffice: by test 34 only.
- A Richmond-shaped live build: not possible (OD-09); the reproduce build stands in for the Richmond labels.
- The guide findings in section 8 beyond PP-01 to PP-03 are the subagent's reading. I spot-checked the evidence for some of them, not all.
- The 120 to 160 framing and the label review content are Jason's to judge; I checked mechanics, not wording.

Everything here rests on synthetic data, apart from the reproduce render, which this review quotes no figure from. Any version built on Richmond data needs human review before it goes to Richmond's named roles.
