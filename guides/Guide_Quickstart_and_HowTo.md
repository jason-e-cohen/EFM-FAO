# EFA + FAO scenario workbook: quickstart and how-to guide

**For:** an analyst picking this project up cold, a year from now or for a new client. You should be comfortable with Excel, a terminal and basic statistics; you do not need to have read anything else first.
**State described:** December 10, 2026: polish fix pass (spec 0F) built on synthetic data, not yet reviewed or committed; the polish pass (spec 0E) is reviewed and committed as a checkpoint (`d0a5b3a`); last accepted: PD-1 with its fix pass PD-1.1 (tag `pd1-accepted`, build `84323e731d76`). The state lines below give each phase since Phase 4. Section 11 says how to keep this guide current.
**Companion:** `guides/Methods_Reference.md` explains the equations and tests in depth. This guide tells you what to do; that one tells you why it is right.

### State lines

| Phase | Date | What it added | State | Build | Report |
|---|---|---|---|---|---|
| Phase 4 and 4.2 | Nov 19 to 20 | Distribution sheet, guardrail and render tests, the LSAT hold, break-even notes | Accepted Nov 20, tag `phase4-accepted` | `877a03692ad9` | `Reviews, Audits, and Specs/Review_Phase4_Build.md`; `Review_Phase4_FixPass.md` (repository root) |
| Phase 5 | Nov 21 | Client text from the data dictionary; Summary ordered by client question (sections A to H); Overview sheet; native charts; PDF opens with Overview and charts. No computed figure changed (spec 0B) | Checkpoint commit `26cbf19`; accepted with 5.1 on Dec 3 | `2d11a9ffb19e` | No separate report in the repository; `DECISIONS.md` Nov 21 |
| Phase 5.1 | Nov 23 to 30 | Two-part year-to-year variation (s_year plus s_base); approved label review v2 applied; Baseline comparison as scenario minus Baseline; 0C cleanup | Accepted Dec 3, tag `phase5-accepted` | `944f1c404a6a` | `Reviews, Audits, and Specs/Report_Phase5_1_Build.md`, `Review_Phase5_1_Build.md` |
| PD-1 | Dec 3 | Spec 0D: acceptable class range and the chance below it, continuing revenue from two inputs, projected admit rate, gap to the revenue goal, percentile-target tiers, client-reported percentiles, `--config-local`, `prep/segment_shares.py`, LSAT-only hold, scenario descriptions, incentive rows by case, live copies of the variation label | Checkpoint commit `40056a5`; accepted with PD-1.1 on Dec 8 | `4f167fc5e8e0` | `Reviews, Audits, and Specs/Report_PD1_Build.md` (guide edits in its Appendix A), `Review_PD1_Build.md` |
| PD-1.1 | Dec 6 | Excel's 255-character limit on quoted text (`sw/xltext.py`); per-scenario `class_range`; segment allocation that matches the state file's counts; case-insensitive path refusals; Checks row for negative continuing revenue | Accepted Dec 8, tag `pd1-accepted` (desktop Excel for Mac: 62,243 formula cells, 0 mismatches, 0 formula differences) | `84323e731d76` | `Reviews, Audits, and Specs/Report_PD1_1_Build.md`, `Review_PD1_1_Build.md` |
| Polish pass | Dec 8 | Spec 0E: label line once per printed page; new Overview; universal table format with "--" for intentional blanks and bold runs; Summary and Charts rewording; Levers renamed What-If; range labels without numbers; new Checks rows; label review v3 | Checkpoint commit `d0a5b3a`; reviewed (PP-01 to PP-20), not accepted | `c5ba63146164` | `Reviews, Audits, and Specs/Report_Polish_Build.md`, `Review_Polish_Build.md` |
| Polish fix pass | Dec 10 | Spec 0F: About These Figures sheet before the Overview, Overview as one table with frozen panes; the class-target and plausible-span sentences; mutation statuses (`timeout`, `--standing`); small-cell refusal; `--config-local` in the Excel check; print fixes (one-point band, bold runs, footnotes, "--" alignment, page n of N, charts); Checks text client-safe, label review v4; test 35 | Checkpoint commit `fc561f0`; reviewed (PF-01 to PF-14), not accepted; desktop Excel for Mac: 0 value mismatches, 0 formula differences | `067384196fbb` | `Reviews, Audits, and Specs/Report_Polish_Fix_Build.md` |
| Final polish follow-up | Dec 11 | Spec 0G: the plain-language response statement on client pages; the date line (`--prepared`) in place of the build id; fitted chart axes with a Checks row per chart, dot-and-whisker class and revenue charts, at most two charts per page; Scenario Descriptions; print fixes PF-01, PF-03, PF-05, PF-07; `--standing` counts every defined mutant; label review v5; test 36 | Built, not reviewed, not committed; desktop Excel not yet run | `611d9baad791` | `Reviews, Audits, and Specs/Report_Polish_Final_Build.md` |
| Last polish fixes | Dec 17 | Spec 0H: gridline labels print their exact values; every printed page carries its section title ("(continued)" after the first); a live notice on the Charts sheet when a value leaves its chart's axis; reference lines named in the legend; taller paired charts; tuition x axis on the grid's steps; the date line on one line; the variation as a percentage; the statement at the left margin; the "not used" note merged; test 37 | Built, not reviewed, not committed; desktop Excel not run | `720ffde6679a` | `Reviews, Audits, and Specs/Report_Polish_Last_Build.md` |

---

## How to use this guide

| If you want to... | Go to |
|---|---|
| Understand what this project is in five minutes | 1 |
| Find your way around the folder | 2 |
| Get the code running on your machine | 3 |
| Build and check a workbook from synthetic data | 4 |
| Set up a new client (or the next cycle for an existing one) | 5 and 6 |
| Know what must be true before anything goes to a client | 7 |
| Understand how work gets done here (build, review, decide, commit) | 8 |
| Fix something that broke | 9 |
| Look up a term | 10 |

---

## 1. What this project is

**The problem.** A college or law school sets admit rates and scholarship awards for its incoming class. Those choices determine how many students enroll, their academic profile (for example the median LSAT) and the revenue left after scholarships. Schools plan this in spreadsheets with no measure of risk: they see one expected class, not the chance it overshoots a cap, falls below an acceptable range or misses a median.

**What we built.** A **scenario workbook**: a Python program that reads a school's cell-level admissions history and the scenarios it wants to test, and writes an Excel workbook with live formulas. For each scenario the workbook shows the expected class, its 90% range, the chance the class exceeds the cap, lands within the acceptable range or falls below it, the chance of holding the median and other score percentiles, first-year net tuition revenue (`ntr_y1`) with the gap to the revenue goal, the discount rate and the projected admit rate, plus what-if tables and charts. It **evaluates** the client's scenarios; it never recommends one.

**What a "cell" is.** Admits are grouped into cells: residency (in-state or out-of-state) x an optional priority segment (for Richmond, New York and Pennsylvania applicants) x a test-score band (LSAT 170+, 167 to 169, ...) x a GPA class (high, low, blank). Each cell has applications, admits, an award amount and enrollees per cohort. Everything is computed on cells; there is no student-level data anywhere in the workbook.

**The bigger picture.** The workbook is one piece of a larger design (`02_methodology_v2.8.md`): an estimation pipeline that measures how enrollment responds to aid (from randomized tests or natural experiments), and an optimizer that proposes award grids. Those are specified but not built. Until a school has that evidence, the workbook's response to award changes is a **placeholder the client chooses**, and every printed page that shows figures depending on it carries, once, the label "Response based on client-input".

**First client.** University of Richmond School of Law (2027 entering class). Richmond gave us its consultant's scenario workbook (the "Yellow Arrows" or "YA" file), which we use as a validation fixture: our workbook reproduces its scenarios exactly ("reproduce mode"). Richmond's own cell data have not yet arrived (`DECISIONS.md`, OD-18); every live build so far is on synthetic data. Reproduce builds (validation only) read the fixture on Jason's Mac and write only under the git-ignored `output/`.

---

## 2. Map of the folder

Top level (`~/projects/EFA_FAO`):

| Path | What it is | When you need it |
|---|---|---|
| `CLAUDE.md` | Project rules, file map, deferred features. Claude Code reads it first in every session | Always; read the Rules section before touching client data |
| `DECISIONS.md` | Every decision by date, with the reason and IDs; open questions at the end | When you wonder "why is it like this?" |
| `Prototype_Spec_Scenario_Workbook_v0.6.md` | The build specification. Sections 0A to 0F are amendments; **the latest governs** where they differ (0F the polish fix pass, 0E for presentation, 0D for the Richmond pre-delivery changes, 0C for year-to-year variation) | When building or changing the workbook |
| `02_methodology_v2.8.md` | The full method, including the unbuilt pipeline; Appendix F defines every metric | When you need a definition or the bigger design |
| `01_executive_read_v2.8.md`, `03_technical_roadmap_v2.8.md` | Short summary; build plan, annual cycle (5B), reproducibility (5C) | Planning |
| `Reviews, Audits, and Specs/` | Build reports and independent reviews of each phase, the audits, the S1 requirements, Jason's PDF notes (`PDF_Notes_Dec02.md`), the Richmond call notes (the Yellow Arrows assessment there is git-ignored) | Understanding why a rule exists |
| `Report_O37_Shock_Calibration.md`, `analysis/`, `aba509data/` | Calibration of year-to-year variation from public ABA 509 data (fall 2011 to 2025) | Revisiting s_year |
| `guides/` | This guide and the methods reference | Start here |
| `prototypes/scenario_workbook/` | **The code.** See below | Running anything |
| `efa_fao/` | The earlier pipeline mockup (undergraduate, synthetic) and the data request generator (`efa_fao/docs/data_request_v3/`) | Data requests; later pipeline work |
| `_superseded/` | Old versions, kept for history | Rarely |
| `Richmond Law - 2027 Scenarios for Client.xlsx` | The client's confidential workbook (git-ignored). **Never copy it off this Mac** | Reproduce mode and fixture tests only |

Inside `prototypes/scenario_workbook/`:

| Path | What it is |
|---|---|
| `README.md` | Status lines, commands, module table, test notes. The most current operating notes |
| `docs/data_dictionary/` | Every variable: analyst name, workbook label, plain name, purpose, formula, what it feeds, and the client text (label, definition, section, order, tier). Edit `dictionary.csv` only; `build_dictionary.py` writes `Data_Dictionary.md` and an .xlsx; test 28 fails when the code and the dictionary drift apart |
| `config/<client>.yaml` | One file per client, committed: policy settings and public figures only (score bands, thresholds, class cap, target and range, risk settings, segments) |
| A local config outside the repository | Anything taken from a client's files and financial figures, merged at build with `--config-local` (5.3) |
| `config/scenarios_<name>.yaml` | The scenarios to evaluate (Baseline first, then children that change a few levers) |
| `config/synthetic.yaml`, `scenarios_synthetic.yaml` | A synthetic client used by tests and demos |
| `config/tools.yaml` | Machine settings (LibreOffice path and acceptance version) |
| `requirements.lock` | Exact package versions |
| `sw/` | The program (module table in the README) |
| `prep/segment_shares.py` | Data preparation: splits cells into segment and non-segment cells from client state counts (5.4) |
| `tests/` | Tests 0 to 35 (20 is the mutation check, run on demand), the mutant lists, and the Excel comparison script |
| `output/` | Everything generated. Git-ignored, because builds from client data contain client values |

---

## 3. Setting up your machine

You need: a Mac (the project environment `.venv` is a macOS build), Python 3.12, Git, LibreOffice, Microsoft Excel, and Claude Code.

1. **Get the code.**
   ```bash
   git clone https://github.com/jason-e-cohen/EFM-FAO.git ~/projects/EFA_FAO
   cd ~/projects/EFA_FAO
   ```
   The repository is private; you need access from Jason.
2. **Python environment.** If `.venv` is missing or broken, create it with conda, as `CLAUDE.md` says, and install the locked versions:
   ```bash
   conda create -y -p ./.venv python=3.12
   .venv/bin/pip install -r prototypes/scenario_workbook/requirements.lock
   ```
3. **LibreOffice.** `brew install --cask libreoffice`. It is not put on your PATH; `config/tools.yaml` holds its path (`/Applications/LibreOffice.app/Contents/MacOS/soffice`) and the acceptance version (26.8.3.1). Test 10 fails when the installed version differs; 24.2 rounds one probe cell differently (see 9).
4. **Claude Code.** Install the native build (`claude install`), make sure `~/.local/bin` comes first on your PATH, and start sessions with `claude --model opus` from the project folder. Check the version is current (`claude --version`); old versions cannot use current models.
5. **Check it works.**
   ```bash
   cd prototypes/scenario_workbook
   ../../.venv/bin/python -m pytest tests -q
   ```
   At the last accepted build (PD-1.1), without the client fixture 359 tests passed and 73 skipped (the fixture tests); with it (`YA_FIXTURE_PATH`), 429 passed and 3 skipped (Baseline figures the client file cannot supply) (`Report_PD1_1_Build.md`). Later passes change these counts; the current ones are in the latest build report (`Reviews, Audits, and Specs/Report_Polish_Final_Build.md`: 426 passed and 73 skipped without the fixture, 496 passed and 3 skipped with it). A full run takes about ten minutes (621 s with the fixture).

**Shell tip.** When pasting command blocks into zsh, do not include `# comments` after commands; zsh passes them as arguments.

---

## 4. Your first build (synthetic data, about 10 minutes)

This walks through the whole loop on data that is not confidential.

1. **Build.**
   ```bash
   cd ~/projects/EFA_FAO/prototypes/scenario_workbook
   ../../.venv/bin/python -m sw.build --config config/synthetic.yaml --data synthetic --seed 101 \
     --scenarios config/scenarios_synthetic.yaml --out output/ --pdf --sentinel
   ```
   With `--sentinel` it writes the sentinel copy only, under `output/synthetic/2027/<build_id>/`: `workbook_sentinel.xlsx` (every stored value set to -999, for the Excel check), `workbook_sentinel_charts.json` (the chart specification the PDF render uses) and `workbook_sentinel_Summary.pdf` (rendered from a LibreOffice recalculation of the sentinel copy). It does not write `workbook.xlsx`. For the deliverable form, run the same command without `--sentinel` into the same folder: it writes `workbook.xlsx`, `workbook_charts.json` and `workbook_Summary.pdf` under the same build id.
2. **Read the PDF first.** It is what a client reads: About These Figures (key terms, one line per scenario, what shapes these figures), the Overview ("Overview: Scenarios at a Glance": the statement, the "--" legend and the headline table; with About, up to three pages), the Charts (at most two per page, value axes fitted to the figures, the class and revenue charts as a dot per scenario with its likely range as a whisker), then the Summary ("Summary of the Proposed Scenarios", sections A to G, Scenario Descriptions, H technical detail, Definitions, Notes on method). Every page carries its section title; a page after the first reads "(continued)" (spec 0H item 2). Every gridline label on a chart is its exact value; the cap, target and goal lines are named in the legend. If the Charts sheet shows a red notice in its title row after a What-If edit, a value has left its chart's axis: rebuild the workbook before printing the charts (0H item 3). Every page header carries the date line ("Prepared {date}", with "Applications to date as of {date}" where the config sets `pool_ytd_as_of`), which also prints under the titles of About, the Overview and the Summary; the build id prints only on the README sheet and RunLog. Every footer reads "page n of N" over the whole PDF. Each printed page carries one grey plain-language statement under its header, built from the parts that apply (spec 0G item 13): the planning assumption about the response, always; normal year-to-year swings and the fixed admit plan where the page shows chances or likely ranges; the priority segment's share source where segment figures appear; the What-If sentence while any scenario sets a yield shift or application lift. The analyst labels ("Response based on client-input", the variation label with its sources) stay in Notes on method, the Ledger and the technical sheets. A value left out on purpose prints "--". A class target outside the tested sizes is named in a sentence under What shapes these figures.
3. **Read the workbook.** Open `workbook.xlsx` (written by the build without `--sentinel`, step 1). Start at `README`, then `About These Figures`, `Overview` (its panes are frozen at the table header) and `Summary`. Inputs are blue cells on `Inputs` and on the `What-If` sheet (renamed from "Levers" in the polish pass; in formulas it is quoted, `'What-If'!A1`). Everything else is a formula. `Checks` must show OK (integrity, not opinions about awards). Among its rows: the class against the cap and acceptable range, each scenario's range (CK-052), negative continuing revenue under `all_jd` (CK-053) and, since the polish pass, a cut in a score band whose class-size column is left off the print (CK-054), groups whose yield the yield what-if pushes past its floor or cap (CK-055; this replaced the printed clip table) and a past class with no admitted or enrolled students (CK-056). `RunLog` records the build id, code hash, data hash, config paths and hashes, and package versions.
4. **Prove Excel agrees with Python.** Open `workbook_sentinel.xlsx` in Excel. Excel recalculates on open, replacing every -999. Use Save As to save a copy in the same folder, then:
   ```bash
   ../../.venv/bin/python tests/compare_excel_saved.py output/synthetic/2027/<build_id>/<your copy>.xlsx
   ```
   For a client build made with a local config, pass the same local config and data: `tests/compare_excel_saved.py <your copy>.xlsx --config-local <client data folder>/config/<client>.local.yaml --data <cells.csv>`. The script refuses a local config inside the repository and refuses to run without one when RunLog names one.
   You want 0 value mismatches, 0 cells still at -999 and 0 formula differences. The script refuses files that are not a recalculated sentinel of the current build id, so it cannot pass by accident. A formula difference matters even when values agree: PD-1's desktop check found Excel had rewritten seven label formulas whose quoted text exceeded 255 characters (`DECISIONS.md` Dec 6); since PD-1.1 every formula passes through `sw/xltext.py`, which splits such text.
5. **Try a lever.** On the What-If sheet, change a scenario's admit rate, award or acceptable class range, let Excel recalculate, and watch the Summary. The chances within and below the range follow a range edit; the range rows in Summary section A show each scenario's range. `Checks` says "rebuild needed" if you change something fixed at build (for example the median threshold), and flags a range that is out of order, outside the supported range, above the cap or not holding the class target; the chances for that scenario then print "--".

**What the build id means.** It is a hash of the config's values (the merged config under `--config-local`; comments and key order do not count), the cell data, the scenario file, `requirements.lock`, the code (`sw/*.py`) and `dictionary.csv`. The preparation date (`--prepared YYYY-MM-DD`, default the build day) is not part of it. Two workbooks with the same id are the same apart from RunLog's timestamp, file hashes and the date line. Any code or label change gives a new id, and the Excel check has to be redone for it.

---

## 5. Setting up a new client

Plan on two to four weeks, most of it waiting for data. Do the steps in order.

### 5.1 Confidentiality first
- Create the client's data folder **outside** the code folder (the convention is `~/client_data/<client>/`, read only by Claude Code on Jason's Mac). Client data, fixtures and client workbooks never go into git, Supabase, a public link or another client's work (`CLAUDE.md`, Rules).
- Agree the small-cell policy in writing. The default suppresses groups under 10, with complementary suppression; a client may elect to show small cells to named, authenticated roles. Record the sign-off in the SOW (methodology section 9). The prototype suppresses nothing: it shows every cell, and `sw.build` and `sw.reproduce` refuse a config whose `client.small_cell_policy` is anything but `none`. A client under the default rule, and any public or marketing material, needs suppression applied outside the prototype.
- Check before sharing anything outside Frankel that it contains no other client's information.

### 5.2 Request the data
Generate the data request from `efa_fao/docs/data_request_v3/`:
```bash
cd ~/projects/EFA_FAO/efa_fao/docs/data_request_v3
python build_request.py --program law --institution "<Institution>" --date "<date>" --due "<date>"
```
(`--program undergraduate` for a college.) The command is the one the data-request README gives: a `python` with `python-docx`, `openpyxl` and `pyyaml` installed. The project `.venv` lacks `python-docx` (`DECISIONS.md` Dec 6, PD1-06), so do not run it with `../../../.venv/bin/python`. For the scenario workbook you need, at minimum: cell-level applications, admits, award and enrollees for three cohorts; published tuition by year; the class target, cap and acceptable range; need and other aid totals; for a whole-school revenue goal, the paying continuing-student count and their award total; state-level counts if a geographic segment matters; weekly complete applications at or above the pool threshold if pool growth to date matters. Ask for test-score bands **by each student's highest score** (the ABA 509 basis; see 5.5).

### 5.3 Write the client config
Copy `config/richmond.yaml` to `config/<client>.yaml` and edit every value. A missing required value stops the build with a message. Some optional keys have product defaults (`sw/config.py` `DEFAULTS`: for example `unscored_in_median: excluded`, `pooling_min_admits: 30`, `budget_basis: total_aid`, `ntr_goal_basis: entering_y1`, `trim.protect_segment: below_threshold`); set them explicitly when the client's policy differs.

**Committed config and local config.** The committed config holds only the client's stated policy settings and public figures. Anything taken from the client's files, and financial figures (`continuing.*`, `ntr_target`, `ntr_goal_basis: all_jd`, `pool_ytd_growth`, `client_reported_by_cohort`), go in a local config in the client's data folder, merged at build:
```bash
../../.venv/bin/python -m sw.build --config config/<client>.yaml --config-local <client data folder>/config/<client>.local.yaml \
  --data <cells.csv> --scenarios <scenarios.yaml> --out output/
```
Mappings merge; lists and scalars replace. A local path inside the repository is refused (compared after resolving links, ignoring letter case). RunLog lists both paths (home as `~`) and their hashes, never their values (spec 0D BR-10).

The fields that matter most:

| Field | What to put | Common mistake |
|---|---|---|
| `cycle.base_cycle`, `plan_cycle`, `history` | Latest complete cohort, the year being planned, the cohorts you have | Forgetting to roll these forward next year |
| `tuition_by_cohort`, `tuition_base`, `tuition_by_year_usd` | Published tuition by cohort; base-cycle tuition; the plan-year figure in dollars if the client gives one | Using a percentage when the client quoted dollars |
| `score.bands`, `pool_threshold`, `floor`, `percentile_targets` | The client's own bands; the score above which pool growth applies; the floor; targets as `{q, t}` with each `t` a band bound. The first median target and the 25th percentile are headline rows; the other targets standard | A target `t` that is not a band bound (the loader rejects it) |
| `class.cap`, `target`, `range`, `supported_range`, `what_if` | Hard cap; planned class; the acceptable class `[lo, hi]`; the tested range of targets; sizes for the class-size table. The loader requires lo <= target <= hi <= cap. A legacy `class.band` loads as `[target - band, target + band]` | Target above cap, or a range past the cap |
| `class.plausible_range` | Optional display text: plausible outcomes, printed beside the acceptable range and the cap on About These Figures, only when set. No calculation reads it | Treating it as a constraint |
| `need.total`, `reference_class` | Need aid and the class it was budgeted for | |
| `ntr_target`, `ntr_goal_basis` | The revenue goal; `entering_y1` (first-year revenue of the entering class) or `all_jd` (whole school). Under `all_jd` give `continuing.paying_count` (continuing students without a full-tuition award) and `continuing.awards_usd` (their award total); continuing revenue is derived at each scenario's tuition. `continuing_ntr_usd` is rejected | Entering a fixed continuing-revenue figure |
| `risk.common_shock_sd`, `shock_source` | s_year, the public part of year-to-year variation (law 0.11) and its source (`public`); the build adds s_base from the client's own history | Using the law value for an undergraduate client (the label's wording is law-specific; undergraduate wording is deferred) |
| `segments` | Optional priority segment (one per scenario), with `members_label` (printed in section D) and `share_source` (`assumed`, or `client_counts` after 5.4) | Defining a segment the cell data does not carry |
| `aba_509_by_cohort` | Public ABA 509 figures (law) for the History reconciliation | Leaving it out: you lose the cheapest data check |
| `client_reported_by_cohort` | Optional client-reported percentiles (`score_p10` to `score_p75`), checked on History like the 509 and labeled "client-reported (preliminary)"; local config | Putting them in the committed config |
| `hold_position_rows` | True while the score basis is unconfirmed: every LSAT median and percentile figure reads "held until the LSAT basis is confirmed". GPA figures still show | Forgetting to set it back to false once the basis is confirmed |

### 5.4 Prepare the cell data
The build reads a long table, one row per cell x cohort:
`cell_id, residency, segment, score_lo, gpa_class, cohort, apps, admits, award_usd, enrolled`.
`residency` is `in` or `out`; `segment` is blank or the configured segment name; `score_lo` is the band's lower bound (blank if unscored). Any other column is rejected, which keeps protected attributes out.

If the client gives state-level counts, split each cell of the segment's residency into segment and non-segment parts with `prep/segment_shares.py` (outside `sw/`). Keep its inputs and output in the client data folder: it refuses an output path inside the repository; it does not check where the inputs are, so that is on you:
```bash
../../.venv/bin/python prep/segment_shares.py --cells <cells.csv> --states <states.csv> --segment <segment name> \
  --members <state codes> --in-state <state codes> --out <client data folder>/<date>_prep/cells_segmented.csv
```
Per cohort and stage (applications, admits, enrolled) it allocates the state file's segment count across the residency's cells in proportion to each cell's count, the same share in every score band and GPA class, so segment totals equal the state file (PD1-01). Band-level counts (`--band-counts`) replace the share band by band. The summary reports the gap between the two files' residency totals and warns when it exceeds 2% of the state file's total. Then set `share_source: client_counts`; the workbook labels the segment "Segment counts allocated from the client's state totals (the same share in every score band)".

### 5.5 Check the data before modeling
Build once and read the **History** sheet's 509 reconciliation (and the client-reported block if given) and the **Checks** sheet. For Richmond the check found that the client workbook's lower LSAT bands disagree with the published 509 percentiles. That is why the LSAT median and percentile rows are held until the score basis is confirmed (OD-14). A past class with no admitted or enrolled students leaves s_base and s "not computed" and Checks names it (CK-056). Do not skip this.

### 5.6 Write the scenarios
`config/scenarios_<client>.yaml`: Baseline first (latest-cohort rates and awards), then children that name a parent and change only what differs (pool multiplier, tuition, class target, acceptable class range `class_range: [lo, hi]`, incentive, yield shift, per-cell overrides). Each scenario may carry a `description`: one line of plain text, at most 200 characters, printed on About These Figures and the What-If sheet. Write descriptions with the client. Use `config/scenarios_synthetic.yaml` as the pattern. A client's own scenarios are entered in a run-time file outside git; a client workbook used as a fixture is never copied into the repository.

### 5.7 Build, check, review
Build with `--pdf --sentinel`, run the desktop Excel check (4, step 4) on a Mac **and** on Windows, read the PDF page by page, then get an independent review (8) before anything is sent.

---

## 6. The next cycle for an existing client

The annual cycle is in the roadmap (section 5B). In practice:

1. **After census (October).** Load the census actuals. Compare last cycle's adopted scenario with what happened: class, medians, `ntr_y1`, segment enrolled, each against its 90% range. Record the miss; it is the start of calibrating the year-to-year variation with the client's own errors.
2. **Before the cycle (November to December).** In the client config, roll `base_cycle`, `plan_cycle` and `history` forward one year; add the new cohort's tuition and 509 figures; update the continuing counts and award totals in the local config; refresh the cell data (and rerun 5.4 if state counts are used). Rebuild, check, review.
3. **In cycle (January to May).** Update `pool_ytd_growth` and `pool_ytd_as_of` weekly from complete applications at or above the pool threshold against the same week of the prior cycle (a series of all applications does not qualify) and read the pool strip. Save each scenario revision as a new build.
4. **At award decisions.** Mark the adopted scenario and keep its build id; next October's comparison uses it.

---

## 7. Before anything goes to a client

A checklist. All of it, every time.

- [ ] The full suite passes on the Mac `.venv`, with and without the fixture where one applies. The mutation check, both modes run one after the other on an otherwise idle machine, leaves no mutant unresolved: `tests/mutation_check.py --standing` and `--excel --standing` print "unresolved: none". A `timeout` is not a catch; rerun it with `--only` until a test catches it.
- [ ] The desktop Excel check passes on this exact build id, on Mac **and** Windows Excel: 0 value mismatches, 0 cells at -999, 0 formula differences. (Windows Excel has not yet checked any build.)
- [ ] `Checks` shows OK, or every message is explained; the History 509 reconciliation has been read and any disagreement explained or held.
- [ ] Every printed page carries the plain-language statement once (spec 0G item 13): the response sentence always, the swings-and-admit-plan sentence where chances or ranges appear, the segment sentence where segment figures appear, the What-If sentence while any scenario sets a shift or lift. Notes on method keeps the analyst labels. The date line is the edition's (`--prepared`). Probabilities near 0 or 1 read "under 5%" or "over 95%". Intentional blanks read "--".
- [ ] Held rows are held (LSAT figures under `hold_position_rows`); GPA figures show.
- [ ] Client values sit in the local config and the run-time scenario file, not in git.
- [ ] Every client string added or changed since the last approved label sheet has been approved (8, "Client text").
- [ ] An independent review has been done (8) and its findings resolved.
- [ ] No other client's information is in the file; the small-cell policy matches the client's written election (the prototype builds only under `none`; anyone outside the client's named roles gets suppressed material, prepared outside the prototype).
- [ ] Jason has reviewed the workbook and the PDF. Nothing client-facing goes out without human review.

---

## 8. How work gets done here

The project runs as a loop of separate Claude Code sessions, with Jason deciding:

| Role | What it does | Where |
|---|---|---|
| **Builder** | Implements a phase or fix pass against the spec; runs every test and the mutation check; writes `Report_<phase>_Build.md`; never edits specs or commits | Fresh Claude Code session, Opus, high effort |
| **Reviewer** | Independent: re-runs tests, checks formulas by hand, tries its own mutants and scans, checks the fixture rule, writes `Review_<phase>_Build.md` | Fresh session; never the builder's |
| **Advisor** | Turns reviews into decisions and prompts; edits spec, methodology and `DECISIONS.md` | A planning session (chat) |
| **Jason** | Decides; reads the PDF; runs the desktop Excel check; commits and tags | Terminal and Excel |

The cycle for each phase: **spec change, then build, then review, then decisions, then fix pass, then Excel check, then commit and tag.** Tags mark accepted states (`phase4-accepted`, `phase5-accepted`, `pd1-accepted`; next `polish-accepted`). Commit only through Jason, from the Mac terminal.

**Client text.** Every client-visible label, definition, section, order and tier comes from `docs/data_dictionary/dictionary.csv` (spec 0B CP-1). Bold runs are marked `**...**` in the CSV and written as Excel rich text. A wording change is a CSV edit and a rebuild. After a pass that adds or changes client text, write the label sheet for Jason against the last approved one:
```bash
../../.venv/bin/python docs/data_dictionary/build_dictionary.py --review --since output/client_labels_review_v3.xlsx
```
It writes the next version, `output/client_labels_review_v4.xlsx`: every client-visible row with its text as reviewed then and now, what changed, and rows dropped since (spec 0E item 7, 0F item 9). The Checks sheet ships to the client, so every Checks row is client-safe text. `--check` reports whether `Data_Dictionary.md` is current.

Rules that matter in every session: the spec is the brief (the latest amendment governs); report test failures rather than tuning to pass; keep fixture and client values out of everything except `output/` and the client data folder; decisions go in `DECISIONS.md` with a date and reason.

---

## 9. When something breaks

| Symptom | Likely cause | Fix |
|---|---|---|
| `claude` shows an old version or old models | Old npm copy first on PATH | `claude install`; put `~/.local/bin` first in `~/.zshrc` |
| Tests that use LibreOffice skip | `soffice` not found | Check `config/tools.yaml` or set `SOFFICE_PATH` |
| Excel parity test passes but you doubt it | Never trust a parity run without the sentinel | Use the sentinel copy and `compare_excel_saved.py` |
| Desktop check: values agree but formula differences | Excel rewrote a formula, for example a quoted text piece over 255 characters (`_xlfn._LONGTEXT`) | Make sure the formula is written through `Book.fx` or the narrative writer, which call `sw/xltext.py`; test 33 scans every formula |
| The rounding probe on `Checks` differs | Old LibreOffice (24.2 rounds one boundary case differently) | Use LibreOffice 26.8; follow desktop Excel if engines differ |
| Compare script refuses your file | Not a recalculated sentinel of the current build id, or code changed since the build | Rebuild with `--sentinel`, open in Excel, Save As, compare again |
| Config error at build | A required value is missing or invalid (by design), or the config sets `continuing_ntr_usd` | Read the message; fill the value in the client config or the local config |
| "inside the repository" refusal | `--config-local` or the prep output points into the repository | Keep client files in the client data folder |
| `Checks` says "rebuild needed" | A build-time input was edited in Excel | Change it in the config and rebuild |
| `Checks` flags a class range; its chances print "--" | The range on the What-If sheet is out of order, outside the supported range, above the cap or does not hold the target | Fix the range |
| s_base reads "not computed" | A History class has no admitted or enrolled students (CK-056) | Check the cell data for that cohort |
| `prep/segment_shares.py` warns about a gap | The cell file's and the state file's residency totals differ by more than 2% | Find the cause (applicants with no state, coding) before using the split |
| Mutation run stops | Memory | `--jobs 2` |
| Mutation report lists timeouts | The machine was loaded (another suite, mutation run or LibreOffice job), or the mutant makes a test hang | Rerun those IDs with `--only` on an idle machine, then `--standing` |
| Config error "small-cell suppression is not built" | `client.small_cell_policy` is not `none` | The prototype shows every cell; set `none` only for a client whose named roles may see every cell, otherwise suppress outside the prototype |
| zsh errors like `command not found: not` | Comments pasted after commands | Paste commands without `#` comments |

---

## 10. Glossary

| Term | Meaning |
|---|---|
| Cell | A group of admits sharing residency, segment, score band and GPA class |
| Cohort, base cycle, plan cycle | An entering class; the latest complete one ("base year" in client text); the one being planned |
| Scenario, Baseline, parent | A set of lever values; the status quo; the scenario a child changes |
| Lever | A scenario input on the What-If sheet: admit rate, award, pool multiplier, tuition, class target, acceptable class range, incentive, yield shift |
| What-If sheet | The lever sheet (named "Levers" before the polish pass; code names and named-range prefixes keep "Levers") |
| Acceptable class range | The client's acceptable class `[lo, hi]`; the workbook shows the chance the class lands within it and the chance it falls below it. Per scenario, editable |
| Pool multiplier | Growth in applications at or above the pool threshold, relative to the base cycle |
| Segment | A client-defined priority group of cells (Richmond: New York and Pennsylvania) |
| `ntr_y1` | First-year net tuition revenue of the entering class: tuition minus merit, need and specialty aid |
| Continuing revenue | Under `all_jd`: paying continuing students x the scenario's tuition, less their awards |
| Discount rate (entering, first year) | Institutional aid divided by gross first-year tuition of the entering class |
| Net margin above median (at t) | Enrolled at or above score t minus enrolled below it (mean over likely outcomes); for other percentiles, counted in swaps |
| Percentile target `{q, t}` | "At most a share q of scored enrollees below score t" (median: q = 0.5) |
| Shrink path | The rule that cuts admits from the lowest bands first to reach a smaller class |
| Pool strip, yield strip | Tables of outcomes across pool multipliers and yield shifts |
| Year-to-year variation (s) | A common shock to all yields in a cycle: s = sqrt(s_year^2 + s_base^2), s_year public (law 0.11), s_base the uncertainty in the client's own starting point |
| Label line | One grey line under each printed page's header carrying the required labels once |
| About These Figures | The first printed sheet: key terms, one line per scenario, what shapes these figures |
| "--" | A value left out on purpose: not applicable to this scenario |
| Local config | The client file outside the repository merged at build with `--config-local` |
| Reproduce mode | Running the client's own workbook scenarios through our ledger to prove we match it |
| Sentinel copy | A workbook whose stored values are all -999, so an Excel check cannot pass without recalculation |
| Mutation check | Deliberately breaking one formula at a time to prove the tests notice; a mutant is caught only when a test fails (a timeout is not a catch) |
| Fixture | The client's workbook used only for validation; it stays on the Mac |
| "Response based on client-input" | The label on pages with figures that depend on assumed, not estimated, price sensitivity |

---

## 11. Keeping this guide current

Update this guide when a phase is accepted or a rule changes, and add its state line above. The facts most likely to go stale: test counts (3), commands and file names (4, 5.2 to 5.4), the config fields (5.3), the checklist (7) and the sheet names. The README in `prototypes/scenario_workbook/` is updated by every build session and is the place to check first if this guide and the code disagree.
