# Phase 5.1 build report

**Date:** November 30, 2026 | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0C (v0.6.5) | **Base commit:** 5a10139 (working tree uncommitted; nothing committed in this session) | **Data:** synthetic only. The Yellow Arrows fixture was read only by test 6, on this Mac, through `YA_FIXTURE_PATH`.

The builder session's final report was lost before it was delivered. This report rebuilds it from the working tree, the build outputs and today's runs. Every figure marked "Nov 30" was produced in this session. The Python mutation result comes from the builder's Nov 26 run, and no code under `sw/` or `tests/` changed after that run (section 3).

## 1. Status

| Step | State |
|---|---|
| Build (spec 0C: O37 two-part s; P5-1 to P5-6) | Done, uncommitted |
| Test suite, with and without the fixture | Passes (Nov 30) |
| Python mutation check | 212 of 212 caught (Nov 26) |
| Excel mutation check | 179 of 179 caught (Nov 30). One mutant was retargeted (section 3) |
| Final synthetic sentinel | `944f1c404a6a` |
| Desktop Excel parity on the sentinel | Not run |
| Independent review; Jason's look at the PDFs; commit; tag `phase5-accepted` | Pending |

## 2. What was built, by spec 0C item

| 0C item | What was built | Where | Tests |
|---|---|---|---|
| **O37: two-part year-to-year variation** | s = sqrt(s_year^2 + s_base^2). s_year = `risk.common_shock_sd` = 0.11, the public part (law, ABA 509, fall 2011 to 2025; `Report_O37_Shock_Calibration.md` section R). s_base^2 = (1/H^2) x sum_h (1 - y_h)/(A_h x y_h) over the History cohorts, all cells (A_h = admits, y_h = enrolled/admits). A cohort with no admits or no enrolled is a config error. Every variance uses the total s: class, NTR, median, percentile, segment, yield strip, pool strip, the exact segment probability, and the simulation | `sw/risk.py` (`shock_parts`, `total_s`, `shock_text`, `shock_labels`); `sw/ledger.py`, `sw/strip.py`, `sw/mc.py` | 30 (items 1, 2); 2, 4, 13, 22 adapted |
| O37 in Excel | Inputs shows s_year, `in_s_base` (a formula on the History Total row) and `in_s`. Every variance formula reads `in_s`, and nothing except `in_s` and the label reads `in_common_shock_sd`. An edit to History moves s_base, s, the label and every figure that depends on them | `sw/workbook.py` | 30 (items 4, 5), 3 |
| O37 configs | `shock_source: public` and `common_shock_sd: 0.11` in both `config/synthetic.yaml` and `config/richmond.yaml` | configs | 0, 28 |
| O37 label and tails | Under `public`: "Year-to-year variation included: {s_year} from public ABA data on law school yields (fall 2011 to 2025 entering classes) plus {s_base} for the uncertainty in a starting point built from {H} of your past classes; total {s}." Under `illustrative`, the old text with the total s. Under `client`, no label. "Under 5%" and "over 95%" appear under both `illustrative` and `public` | `sw/labels.py`, `sw/narrative.py`, `sw/workbook.py` | 30 (item 3) |
| **P5-1: label review** | `output/client_labels_review_v2.xlsx` (approved Nov 23) is applied in `dictionary.csv` (285 lines changed), with these conventions: Total, (mean), (projected), "Mean ... per student", median named, (optional) with what a blank means, every comparison naming its reference, "base-year". The Overview and the Notes on method each state (mean) and (projected) in one line. `Data_Dictionary.md` was regenerated | `docs/data_dictionary/` | 28, 31 (item 2) |
| P5-1: Baseline comparison | `price_of_target` (Baseline minus scenario) is replaced by `ntr_change_vs_baseline` (scenario minus Baseline; positive means more revenue), in Python, Excel, the contract (`SUM_NTR_CHANGE_VS_BASELINE`) and the dictionary together | `sw/ledger.py`, `sw/contract.py`, `sw/workbook.py` | 31 (item 3), 3, 19 |
| **P5-2: the "reads poorly" list** | Chances chart: taller, with thicker bars, so the "under 5%" labels no longer overlap. Class chart: the target label sits to the right of the last point. "Not applicable" and the hold text stay on one line. Under `entering_y1` the three whole-JD rows collapse into one line. Break-even text is right-aligned with the numbers. One term, "base-year". Continued pages carry only the title's question in A:B, and page titles are cut at the question, never mid-phrase. The narrative reads multiplier 1 as "the same as last year" | `sw/lo.py`, `sw/workbook.py`, `sw/narrative.py` | 31 (items 4 to 6), 10 |
| **P5-3: no config keys in labels** | Column A and the italic note column on Inputs carry no config key, code name or review ID. The grey setting column keeps the code names (CP-1) | `sw/workbook.py`, dictionary | 31 (item 1) |
| **P5-4: middle case defined** | The Overview defines the middle case and the Low and High cases in one line | dictionary, `sw/workbook.py` | 31 (item 2) |
| **P5-5: chart 3 clamps** | The chance chart's note (`chart_clamp_note`) says what follows lever edits in Excel and what is set at build | `sw/workbook.py`, dictionary | 31 (item 5) |
| **P5-6: rerun report names** | `mutation_check.py --only` writes `report_rerun_<ids>_<time>.json` (or `report_excel_rerun_...`) and never overwrites a full run's report. Confirmed today: the E145 rerun left `report_excel.json` untouched | `tests/mutation_check.py` | 31 (item 7) |

Beyond the items above, tests 0, 7, 14 to 16, 18, 24, 25, 27 and `tests/toy.py` were adapted to the new labels, the total s and the renamed range. The README describes the variation, the label conventions and the Baseline comparison.

No computed figure was meant to change except through s. Ranges and probabilities move because s rose from 0.10 to the total s (synthetic seed 101: 0.1183).

## 3. Verification

| Check | Result | Source |
|---|---|---|
| Suite with `YA_FIXTURE_PATH` | **388 passed, 3 skipped** (5 min 44 s). Same skip count as Phase 5, where the three were the Baseline figures not derivable from the fixture; skip reasons not rechecked today | Nov 30 |
| Suite without the fixture | **318 passed, 73 skipped** (5 min 37 s) | Nov 30 |
| Python mutation check | **212 mutants, all caught**. Phase 5.1 mutants N124 to N141. Baseline 312 passed / 79 skipped (Excel tests skipped in this mode), fixture set, nothing deselected, no equivalents | `output/mutation/report.json` (Nov 26). No file under `sw/`, `tests/` (other than `mutation_check.py`), `config/` or `dictionary.csv` is newer than that report, so the run covers today's code. Its wall time of 269,314 s probably includes machine sleep (not verified) |
| Excel mutation check, full run | **179 mutants: 178 caught, 1 not applied (E145)**. Phase 5.1 mutants E159 to E172 all caught. Baseline 188 passed / 3 skipped, 191 collected, fixture set, 4 jobs, 3,038 s, no equivalents, no warning. 29 tests catch mutants; test 3 catches 86 of 178 | `output/mutation/report_excel.json`, `output/mutation/p51_excel_run.txt` (Nov 30) |
| E145 rerun | **Caught** by `test_27_fix_pass.py::test_hold_workbook_equals_python` | `output/mutation/report_excel_rerun_E145_20261130-134946.json`, `p51_excel_rerun_E145.txt` (Nov 30) |
| Final synthetic sentinel | **`944f1c404a6a`** (`output/synthetic/2027/944f1c404a6a/workbook_sentinel.xlsx`, built Nov 30 10:14). A fresh build today gave the same id, so the code, dictionary, config, data and scenarios are unchanged since. Today's edits (README, `mutation_check.py`) are outside the build hash | Nov 30 rebuild into scratch; RunLog |
| s parts in that build | s_year 0.11, s_base 0.0435 from 3 history cohorts, s 0.1183 | RunLog |

**Code changed for the mutation check (one change, in the test harness only).** E145 ("Overview held row reads a blank cell of the merged hold text") did not apply because its search text named the format `"hold"`, which Phase 5.1 (P5-2) renamed to `"hold_ov"` for the Overview's bottom-aligned hold text. Only E145's search and replacement strings in `tests/mutation_check.py` were changed to `"hold_ov"`, with a comment. The intent is unchanged: the held Overview row reads a blank cell of the merged hold text. The mutant was caught on rerun. No code under `sw/` and no test assertion was changed. No mutant survived, so no code was changed to make one die.

## 4. Not verified, open

1. **Desktop Excel parity.** Open `output/synthetic/2027/944f1c404a6a/workbook_sentinel.xlsx` in Excel 16 for Mac, save it, then run `tests/compare_excel_saved.py`. No Phase 5 or 5.1 build has been opened in desktop Excel, and Windows Excel has never been checked.
2. **PDFs.** Today's test 10 run wrote `output/phase4/Summary_render.pdf` and `Summary_render_hold.pdf`. Nobody has looked at them for the P5-2 items: label overlap in the chances chart, the target label, the one-line rows, the collapsed whole-JD rows and the continued-page headings. Test 10 checks layout but not appearance.
3. **Independent review.** Not run. Use a separate, fresh session.
4. **Possibly lost content.** Any judgment calls or questions in the lost builder report can't be recovered. Possible candidates for the reviewer and Jason:
   - s_base gives every History cohort equal weight (1/H^2) and uses all cells, not only cells at or above the pool threshold.
   - The `public` label names law-school data, so an undergraduate config would need its own wording (not built; README).
   - The `illustrative` label now shows the total s, not `common_shock_sd`.
5. **Not part of Phase 5.1 (carried to PD-1, spec 0D):**
   - narrowing the hold to LSAT figures;
   - the remaining Nov 20 Summary cosmetics;
   - BR-1, BR-2, BR-4, BR-6, the BR-7 note, BR-8, BR-9 and BR-10.

## 5. Next

1. Close items 1 to 3 above.
2. Jason commits, including `tests/test_30_two_part_s.py` and `tests/test_31_phase51_cleanup.py`, which are untracked, and tags `phase5-accepted`.
3. PD-1 builds from that tag, followed by its own reviewer session.
4. PD-2 waits for OD-18 and OD-09.
