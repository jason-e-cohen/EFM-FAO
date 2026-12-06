# PD-1 build report: Richmond pre-delivery pass, part 1

**Date:** December 3, 2026 | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0D (v0.6.6, including "PD-1 additions, Dec 3"); 0A to 0C where 0D is silent | **Base:** tag `phase5-accepted` (fd3595b); the working tree started from HEAD cdc4e25, whose only changes after the tag are documents (no file under `prototypes/` differs) | **Data:** synthetic only. `~/client_data` was not read. The Yellow Arrows fixture was read only by the tests, on this Mac, through `YA_FIXTURE_PATH` | **Nothing committed.**

This is a build report for review. It holds no Richmond figure taken from a client file. It needs human review before anything goes to Richmond.

## 1. Status

| Step | State |
|---|---|
| Build (spec 0D BR-1 to BR-10, the hold narrowed to LSAT, the Dec 3 additions R51-01, R51-02, R51-06, N4, N7, N9, N24, N31, N34; two Nov 20 cosmetics) | Done, uncommitted |
| Suite with `YA_FIXTURE_PATH` | 408 passed, 3 skipped |
| Suite without it | 338 passed, 73 skipped |
| Python mutation check | 234 mutants (212 earlier, 22 PD-1: N142 to N163), all caught |
| Excel mutation check | 195 mutants, all caught (16 new, E173 to E188) |
| LibreOffice parity (test 3 and the PD-1 builds) | 0 mismatches: 62,215 cells (main), 111,292 (each edge build), 41,676 (reproduce integer build); Richmond-shaped and hold builds equal Python |
| Synthetic `--pdf --sentinel` build | `4f167fc5e8e0` (`output/synthetic/2027/4f167fc5e8e0/workbook_sentinel.xlsx`, 62,215 formula cells; `workbook_sentinel_Summary.pdf`, 39 pages, no -999 in its text) |
| Desktop Excel (Mac, Windows) on `4f167fc5e8e0` | Not run |
| Guides (R51-06, second half) | Not edited: outside `prototypes/scenario_workbook/` (section 6, item 1) |
| Independent review | Pending |

Baseline before any change: the unchanged suite on a scratch copy of the tree passed, 388 passed, 3 skipped with the fixture (the Phase 5.1 count), so every later failure was this session's.

## 2. What was built, by 0D item

| 0D item | What was built | Where | Tests |
|---|---|---|---|
| **BR-1** class range | `class.range: [lo, hi]` replaces `class.band`; a legacy band loads as [target - band, target + band]; the loader requires lo <= target <= hi <= cap (a legacy band past the cap is rejected, not clipped). P(lo <= class <= hi), continuity-corrected, in Python (`risk.cf_class`, `exact_class`), Excel (`in_class_range_lo`, `in_class_range_hi` on Inputs) and the yield strip; the named range keeps its name; the label states the range from config. Checks: "Class against cap and acceptable range". Richmond: cap 150, target 140, range [130, 148], `supported_range` [100, 150], `what_if` 100 to 150 (145 and 150 added). Synthetic: cap and target 140 kept, range [132, 140] | `sw/config.py`, `sw/risk.py`, `sw/strip.py`, `sw/workbook.py`, configs | 2, 4, 16, 19, 32 |
| BR-1: 100 to 150, target below the cap | A Richmond-shaped synthetic config (synthetic world and dollars; Richmond's committed class block, targets and segment label) runs targets 100 to 150 under cap 150; its workbook equals Python after LibreOffice recalculates it | `tests/test_32_pd1.py` | 32 |
| **BR-2** percentile targets | Richmond: medians 166 and 165, 25th 161, 10th 158, 75th 167. Tiers by row instance: the first median and the 25th percentile are headline (Overview and the top of section C); the other LSAT targets standard. The Richmond-shaped Overview prints on two pages or fewer | `config/richmond.yaml`, `sw/workbook.py` (`row_tier`) | 21, 32 |
| **BR-4** continuing revenue | `continuing.paying_count` and `continuing.awards_usd` replace `continuing_ntr_usd` (rejected, under either basis, with a message naming the two inputs). Continuing = paying_count x T - awards_usd, T the scenario's rounded plan-year tuition; the effective target (goal - continuing) is per scenario in Python and Excel; the tuition what-if gains two columns (continuing revenue and the whole-JD total at each tuition), so continuing revenue moves by paying_count x the tuition change. `CONTINUING_LABEL` as 0D | `sw/config.py`, `sw/risk.py`, `sw/strip.py`, `sw/contract.py`, `sw/workbook.py`, `tests/edge.py` | 21, 25, 26, 27, 3 (edge build under all_jd) |
| **BR-6** projected admit rate | Total projected admits / total projected applications, per scenario and case (`SUM_ADMIT_RATE_PROJECTED`); Summary section A standard, Overview headline; Notes on method line "Admit rates" (no yield moves). History's Total row already gives the admit rate by cohort (no new row) | `sw/ledger.py`, `sw/contract.py`, `sw/workbook.py`, `sw/labels.py` | 3, 32; mutants N147, E178 |
| **BR-7** pool growth to date | No code change. The Inputs note, the dictionary definition, the README and the Richmond config comment say a series of all applications does not fill `pool_ytd_growth` | dictionary, README | 28 |
| **BR-8** segment shares | `prep/segment_shares.py` (outside `sw/`): per cohort and stage, share = member states / the residency's states (no-state rows not reassigned); each residency cell splits into a segment and a non-segment cell carrying the award; band-level counts replace the share band by band; a feasibility interval keeps both parts valid when stage shares differ, and the summary reports any adjustment; it reads files by path and refuses an output inside the repository. The workbook labels a `share_source: client_counts` segment with 0D's text (segment block, narratives, section D note, chart note) | `prep/segment_shares.py`, `sw/labels.py`, `sw/ledger.py`, `sw/narrative.py`, `sw/workbook.py` | 32; mutants N156 to N158, N161 |
| **BR-9** client-reported percentiles | Optional `client_reported_by_cohort` (score_p10, p25, p50, p75); checked against the History cell data as the 509 quartiles are, labeled "client-reported (preliminary)", report only; its own History block and a Checks row per cohort, beside the 509 block | `sw/config.py`, `sw/ledger.py`, `sw/workbook.py` | 32; edge build (3); mutants N155, E184 |
| **BR-10** local config | `--config-local PATH` on `sw.build` and `sw.reproduce`, deep-merged (mappings merge; lists and scalars replace); a path inside the repository is refused; the build id hashes the merged config; RunLog lists the local path (home as `~`), the local file's hash and the merged hash, never values | `sw/config.py`, `sw/build.py`, `sw/reproduce.py`, `sw/workbook.py` | 3, 32; mutants N152 to N154 |
| **Hold** narrowed | The hold covers LSAT figures only: GPA median rows and ranges, GPA strip columns, the narrative's GPA clause, the GPA-hi count and the chance chart's GPA bar show | `sw/contract.py`, `sw/narrative.py`, `sw/workbook.py` | 27, 29; mutants N149, N150, E187 |
| Nov 20 cosmetics | The narratives page spans the scenario columns only, so it prints larger (two pages, readable); a render rule folds a sliver of a last page back (it caught section A, which the two new rows had pushed one row onto its own page) | `sw/workbook.py`, `sw/lo.py` | 10 |
| README, dictionary | Every change above; 32 dictionary rows added, 1 removed (`INT-020`, the single effective-target cell, now per scenario), 26 changed (16 with client text); `Data_Dictionary.md` regenerated | `README.md`, `docs/data_dictionary/` | 28 |
| **PD-1 additions (Dec 3)** | | | |
| R51-01 | Every printed copy of the variation label (Overview note, each Summary section note, Notes on method, the five narratives, the Charts notes) is a formula on the Summary label cell C3, with its period by source; the chance chart's probability sentence follows the source too. `layout["shock_copies"]` lists them | `sw/workbook.py`, `sw/narrative.py` | 30 (History edit), 32 (s_year edit); E182, E183 |
| R51-02 | The exact segment chance turns stale when `in_s` differs from s at build (`ABS > 1E-9`) | `sw/workbook.py` | 32; E181 |
| R51-06 | README Overview row reads the scenario-minus-Baseline wording; README status and test table updated. Guides not edited (section 6) | `README.md` | |
| N4 | `description`: one line of plain text, at most 200 characters (loader error otherwise); every synthetic scenario has one; Levers shows it | `sw/build.py` | 32; N151 |
| N7 | P(class < lo) beside P(class > cap) on the Summary, Overview, class-size table, pool and yield strips; `SUM_P_CLASS_BELOW_RANGE`. `class.plausible_range` (Richmond [120, 160]) loads and shows on Inputs; no calculation reads it | `sw/risk.py`, `sw/strip.py`, `sw/trim.py`, `sw/workbook.py` | 2, 4, 14, 18, 19, 32; N142, E174 to E177 |
| N9 | `SUM_NTR_GAP_TO_GOAL`: expected revenue minus the goal (under all_jd the JD total minus the goal); "--" without a goal; beside the chance on Summary and Overview | `sw/contract.py`, `sw/workbook.py` | 25, 3; N148, E179 |
| N34 | Section E rows for additional students, paid-anyway dollars and the share under the less and more responsive cases (the INC ranges already carried every case) | `sw/workbook.py` | 13, 32; N159, N162 |
| N24, N31 | Richmond cap 150; `members_label: New York and Pennsylvania` | `config/richmond.yaml` | 21 |

## 3. Verification

| Check | Result | Where |
|---|---|---|
| Baseline (unchanged tree, scratch copy) | 388 passed, 3 skipped with the fixture | `scratchpad/baseline_with_fixture.txt` (session scratch, not kept) |
| Full suite with `YA_FIXTURE_PATH` | 408 passed, 3 skipped (the three Baseline figures not derivable from the fixture, as before) in 394 s | |
| Full suite without it | 338 passed, 73 skipped in 510 s: the earlier Excel-free and fixture skips, plus 13 reproduce-fixture skips and the fixture-number scan in test 28 | |
| Test 32 alone after the last change | 18 passed | |
| LibreOffice parity, main synthetic build `4f167fc5e8e0` | 62,215 formula cells compared, 0 mismatches | `output/phase2/test03_report.json` |
| Parity, edge build (all_jd with continuing inputs, client-reported percentiles, client-counts segment) `596dc869e1a1` | 111,292 cells, 0 mismatches | `output/phase2/test03_edge_report.json` |
| Parity, edge build under `unscored_in_median: below` `3d17d2a485ca` | 111,292 cells, 0 mismatches | `output/phase2/test03_edge_below_report.json` |
| Parity, reproduce-mode integer build `2c354952925c` | 41,676 cells, 0 mismatches, 0 sentinels left | `output/phase3/.../test03_integer_report.json` |
| Parity, Richmond-shaped synthetic build `af835bc15e5a` (cap 150, target 140, range [130, 148], targets 100 to 150) and the hold build `34dfe7310b1e` | Equal to Python (asserted in tests 32 and 27; no separate report file) | `tests/test_32_pd1.py`, `tests/test_27_fix_pass.py` |
| Live edits in LibreOffice | A History edit and an `s_year` edit move every printed label copy; `in_s` away from s at build marks the exact segment chance stale; `in_continuing_paying_count` edit moves the revenue figures | tests 26, 30, 32 |
| Excel mutation check | 195 mutants (179 earlier, 16 PD-1: E173 to E188), all caught, 4,923 s on 4 jobs; 31 catching tests; test 3 catches 94 of 195 (under half) | `output/mutation/report_excel.json`, log `output/mutation/pd1_excel_run.txt` |
| Python mutation check | 234 mutants, all caught, 6,144 s on 4 jobs; unmutated baseline 329 passed, 82 skipped (411 collected, every run the same count); 115 catching tests; the most catches by one test 15 of 234 | `output/mutation/report.json`, log `output/mutation/pd1_python_run.txt` |
| Sentinel PDF | 39 pages; text extracted with PDFKit has no -999; pages 1, 6, 12, 23 and 29 inspected as images (Overview, Summary section A after the orphan fix, section D, the narratives, Checks) | `output/synthetic/2027/4f167fc5e8e0/` |
| Dictionary | 617 rows; `Data_Dictionary.md` current (`--check`); test 28 passes with and without the fixture | `docs/data_dictionary/` |

Retargeted mutants. PD-1 rewrote the text that 19 earlier mutants matched (X24, N58, N64, N67, N73, N86, N96, N139, E80, E87 to E90, E101, E115, RX03, E121, E154, E171). Each keeps its intent on the new text in `tests/mutants_pd1.py` (`RETARGETED`), except N96: its old target (the GPA-hi count under hold) no longer exists because GPA figures are not held, so it now breaks the LSAT-only hold rule in `contract.is_held`. All 19 are caught in the runs above.

## 4. Choices 0D does not settle

Each is a judgment call; the right column says what would change it.

| # | Item | Choice | Would change if |
|---|---|---|---|
| C1 | BR-1, synthetic config | Synthetic keeps cap = target = 140 with range [132, 140]; target below the cap is covered by the Richmond-shaped test config | Jason wants the committed synthetic config to mirror Richmond's shape |
| C2 | BR-1, range per scenario | `class.range` is config-level: a scenario that moves its class target keeps the same acceptable range | Brandon defines the range relative to each scenario's target |
| C3 | BR-1, legacy band | A legacy `band` that would put hi above the cap is rejected, not clipped (the toy fixture moved to a range) | Clipping is preferred for old configs |
| C4 | BR-4, effective target | Per scenario (goal - continuing at that scenario's tuition). The single Inputs cell `in_ntr_target_eff` (`INT-020`) was removed; OUT-042 is a per-scenario Summary row | A single Inputs cell is wanted for display |
| C5 | BR-4, tuition what-if | Two new columns: continuing revenue and the whole-JD total at each tuition (`NOT_USED` under `entering_y1`) | 0E moves or drops them |
| C6 | BR-4, old key | `continuing_ntr_usd` is rejected under either basis, not only under `all_jd`; negative `paying_count` or `awards_usd` is rejected; `all_jd` requires both | A transition period accepting the old key is wanted |
| C7 | N9, sign and shape | Gap = expected revenue minus the goal (positive = above goal); an s x k range like the other Summary figures; "--" when no goal | Brandon reads the gap the other way |
| C8 | BR-6 | Admit rate is s x k (by case); on the Overview by an explicit add (its dictionary tier is standard on the Summary, headline on the Overview); no new History row (the Total row already shows the cohort admit rate) | 0E wants a History admit-rate row |
| C9 | BR-2, tiers | Tier by row instance: the first median target and the 25th percentile are headline; the other LSAT targets standard; the GPA median keeps its dictionary tier (headline) | Brandon names a different headline set |
| C10 | BR-8, file formats | State file long format (cohort, stage, state, count); band file (cohort, stage, score_lo, count); segment cell ids `{residency}-{segment}-{rest}`; blank, NONE or UNKNOWN state = no state, not reassigned; fractional counts allowed | Richmond's files arrive in another shape (PD-2) |
| C11 | BR-8, unequal stage shares | The segment value at each stage is held inside the interval that keeps both parts feasible, and the summary reports the adjustment; totals are exact when no adjustment is needed | A different reconciliation (for example raking) is preferred |
| C12 | BR-9 | Verdicts are static at build, like the 509 rows; one Checks row per cohort, report only | The client-reported figures should be live inputs |
| C13 | BR-10, build id | The build id hashes the merged config's canonical JSON (keys sorted, values only), so every build id changed and a comment-only edit no longer changes it; meta keeps the base file's hash, the local file's hash and the merged hash; RunLog shows paths with home as `~` | The id must change on comment edits |
| C14 | N4 | Descriptions are one line, at most 200 characters; a scenario without one inherits its parent's | Descriptions should stay blank unless written |
| C15 | N7, plausible range | Loads, validated (lo < hi), shown on Inputs only; text use left to 0E | 0D wanted it in Definitions now |
| C16 | R51-01 wording | Copies are formulas on C3; the Overview note's and the chance chart note's sentence order changed slightly; the narrative's label order puts the variation label last so its period by source closes the line | Jason wants the earlier order |
| C17 | Test 7 | Acceptable-range rows are exempt from the rule that every range row is a likely range | |
| C18 | Hold and GPA | `is_held` returns False for every GPA median; the `enrolled_gpa_hi` hold rule was removed | DECISIONS Nov 20 is reopened |
| C19 | Nov 20 cosmetics | Header wrapping and the "Baseline" and "incentive" spacing were left to 0E (column headers are 0E's); "OK sits low" was not identified because the Phase 4.2 report is not in the repository | |

## 5. Not verified

- Desktop Excel (Mac or Windows) has not opened `4f167fc5e8e0` or any PD-1 build; parity is LibreOffice only.
- `prep/segment_shares.py` has run only on synthetic files in test 32, not on Richmond's state counts (PD-2).
- `config/richmond.yaml` does not build on its own: tuition is null until the local config supplies it (by design, BR-10). The Richmond-shaped synthetic config stands in for it.
- The Richmond-shaped build was checked with `hold_position_rows: false` only; the hold is checked on the synthetic world.
- Only five of the 39 PDF pages (plus two earlier renders) were inspected as images; the rest were checked by the render tests and by text extraction.
- The Overview's two-page limit was checked on the synthetic and Richmond-shaped builds, not on Richmond data.
- The config-order sensitivity: writing a config with `yaml.safe_dump` (which sorts keys) changed the synthetic world in test 32, so the generator's draws depend on key order. This predates PD-1; test 32 writes with `sort_keys=False`. Not investigated further.
- No independent review of this build.

## 6. Departures from the brief and the scope rules

1. **Guides not edited (R51-06, second half).** The brief limits the build to `prototypes/scenario_workbook/`, and the permission check denied an edit to `guides/`. The proposed text (state lines, the metric register line for "change in revenue compared with Baseline", new metric rows, the LSAT-only hold, the config and prep notes) is in the session scratchpad as `PROPOSED_guides_R51-06_not_applied.md` and reproduced in Appendix A for Jason to apply or pass to the 0E session.
2. **A stray `ls ~/client_data`.** One file-locate command early in the session included `ls ~/client_data`. Its output was not printed or read, and no file there was opened. No value from it is in any file.
3. **Additions beyond 0D.** The render rule in `sw/lo.py` that folds a last page holding 20% or less back onto the one before (needed because the two new section A rows pushed one row onto its own page), and the narrower narratives merge (a Nov 20 item). Both are covered by test 10.
4. **This report** is written to `Reviews, Audits, and Specs/`, outside `prototypes/scenario_workbook/`, as the brief asks.

No Richmond value from a client file is in any tracked file: Richmond figures in `config/richmond.yaml` are Brandon's stated policy settings (cap, target, range, plausible range, percentile targets) and `members_label`, as BR-10 allows. Nothing is committed.

## Appendix A. Proposed guide edits (not applied)


guides/Methods_Reference.md
- State line: December 3, 2026; spec v0.6.6 (0A to 0D, 0D governs); Phase 5.1 accepted, tag phase5-accepted (build
  944f1c404a6a); PD-1 built on synthetic data, awaiting review.
- Section 8 metric register, line 278: replace "Price of the target (Baseline ntr_y1 - scenario ntr_y1)" with
  "Change in revenue compared with Baseline (scenario ntr_y1 - Baseline ntr_y1; positive = more revenue)" (R51-06).
- Add rows: P(lo <= class <= hi) and P(class < lo) [F7]; projected admit rate [F28]; continuing net tuition [F27];
  gap to the revenue goal (N9); incentive figures by case [F21, N34]; client-reported percentiles (BR-9).
- "Held figures" paragraph: the hold covers LSAT figures only since PD-1; the GPA median, margin, strip columns and
  GPA-hi count show.
- New section 8a "What PD-1 changed": BR-1, BR-4, BR-6, N9, N34, BR-2, BR-8 to BR-10, R51-01, R51-02 (one bullet each).

guides/Guide_Quickstart_and_HowTo.md
- State line: December 3, 2026 (phase5-accepted; PD-1 built, awaiting review).
- 5.3 config table: class.range and plausible_range; ntr_goal_basis with continuing.paying_count and
  continuing.awards_usd (continuing_ntr_usd rejected); client_reported_by_cohort; hold wording (LSAT only); a paragraph on
  the committed config versus the local config (--config-local, outside the repository, RunLog shows path and hash).
- 5.4: prep/segment_shares.py for state counts (share_source client_counts).
- 5.6: scenario descriptions (one line, at most 200 characters, written with the client).
- 7 checklist: GPA figures show under the LSAT hold; client values in the local config.
