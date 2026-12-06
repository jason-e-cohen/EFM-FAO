# PD-1 build review: Richmond pre-delivery pass, part 1

**Date:** December 4, 2026 | **Reviewer:** independent session (Claude Code on Jason's Mac) | **Spec:** `Prototype_Spec_Scenario_Workbook_v0.6.md` section 0D (v0.6.6) with "PD-1 additions, Dec 3"; methodology v2.8 Appendix F items 7, 9, 21, 26 to 29; `DECISIONS.md` Nov 30 and Dec 3 | **Build reviewed:** working tree on HEAD cdc4e25 (uncommitted PD-1 changes under `prototypes/scenario_workbook/`); synthetic build `4f167fc5e8e0` | **Report reviewed:** `Reviews, Audits, and Specs/Report_PD1_Build.md`

**Data:** synthetic only. The Yellow Arrows fixture was read only by the test suite on this Mac, through `YA_FIXTURE_PATH`. Nothing under `~/client_data` was opened or listed. No figure in this review comes from the fixture or from Richmond; every figure below is from the synthetic world (seed 101) or from synthetic test counts written for this review.

Nothing was fixed or committed. The only file written in the repository is this review. Scratch builds, recalculations and check scripts are in the session scratchpad. The two suite runs rewrote the git-ignored test outputs under `output/`, as a normal run does; the mutation reports were read, not rerun.

## 1. Verdict

PD-1 does what spec 0D and the Dec 3 additions ask, and the report's counts reproduce. Every figure I recomputed by hand on the synthetic build agrees with Python to 4e-9 or better (section 4). Every printed copy of the variation label follows an `s_year` or shock-source edit after LibreOffice recalculation, including a scan of every cell of every sheet for copies the build did not register (24 copies, none missed). The exact segment status turns stale after an `s_year` edit. Both mutation reports postdate the last source edit and list all 38 new mutants as caught.

One Medium finding concerns PD-2 rather than any figure in the synthetic build: `prep/segment_shares.py` reproduces the state file's segment counts only when the cell file's residency totals equal the state file's. When the cells also hold applicants with no state, a share of them goes to the segment, and the summary reports no difference (PD1-01). This should be settled before the tool runs on Richmond's files. The other findings are Low.

Recommendation: accept PD-1 for a tag once Jason has decided PD1-01 (fix before PD-2, or carry it to PD-2 with the summary change below) and applied or handed on the guide edits in the report's Appendix A (R51-06, second half, still open).

| ID | Finding | Severity | Confidence | Shown or suspected |
|---|---|---|---|---|
| PD1-01 | `prep/segment_shares.py`: when the cell file's residency totals include applicants with no state, the segment receives a share of them; the summary neither gives the state-file segment count nor flags the difference | Medium | high | Shown (synthetic counts) |
| PD1-02 | The in-repository refusal (`--config-local` and the prep tool's `--out`) is bypassed by a path in a different letter case; macOS's file system is case-insensitive. A prep output written that way is not git-ignored | Low | high | Shown |
| PD1-03 | No Excel check of the live class-range inputs: an Inputs edit with lo above hi gives a negative "chance within the acceptable range"; a target outside the range is not flagged | Low | high | Shown by reading the formulas (not run) |
| PD1-04 | Stale text: dictionary OUT-045 still gives the formula `continuing_ntr_usd + ntr_y1` and "continuing (client-supplied)"; README line 39 still says two builds share a build id only if they differ in RunLog's timestamp alone | Low | high | Shown |
| PD1-05 | The exact segment status's stale message names expected enrollment, goal and cells, not year-to-year variation, although an `s` edit now triggers it | Low | high | Shown |
| PD1-06 | Outside PD-1's folder: data request v3 (`efa_fao/docs/data_request_v3/spec/fields.csv` line 187, `GAP_LOG.md` line 130) still asks for `continuing_ntr_usd` and says "we hold it fixed", which BR-4 replaced | Low | high | Shown |
| PD1-07 | Continuing inputs are checked for sign only: award totals above paying count x tuition give negative continuing revenue without a message | Low | medium | Suspected (no client case seen) |

## 2. Findings

### PD1-01. Segment shares: applicants with no state can enter the segment silently (Medium, high confidence, shown)

Spec 0D BR-8: "Applicants with no state are not reassigned." "Tests on synthetic state counts: cell totals preserved, segment totals reproduced per cohort and stage." DECISIONS Nov 30, PD-0: "Small differences from the public 509 are consistent with applicants who have no state in the file (not verified)."

The tool computes share = member states / residency states, leaving out rows with no state (`shares()`, lines 81 to 106), and then splits every residency cell by that share (`allocate()`, lines 150 to 174). The segment total at a stage is therefore share x (the cells' residency total). That equals the state file's segment count only when the cells' residency total equals the state file's residency total. If the cell file counts applicants with no state inside its out-of-state cells, the segment receives share x those applicants.

Shown on synthetic counts (scratch script `hand/seg.py`; 3 cohorts, 20 out-of-state cells, members NY and PA):

| Case | Largest difference, allocated segment total minus state-file segment count | Adjustment reported |
|---|---|---|
| A. Cell out-of-state totals equal the state file's | 3e-14 (reproduced) | 0 |
| B. Cells also hold 20 applications, 8 admits, 3 enrolled with no state per cohort, coded out-of-state | 5.6 applications (for example 288.6 against 283; admits 160.2 against 158; enrolled 51.9 against 51) | 0 at every stage |

In case B the summary JSON shows the share and the allocated total but not the state-file count, and "adjusted" is 0, so nothing tells the analyst. The module docstring's "the segment totals are reproduced exactly when no adjustment is needed" holds only in case A. Test 32 (`test_segment_shares_allocation`) checks the segment total against share x the cells' residency total, which is true by construction, not against the state file's count.

Effect, suspected: on Richmond's cells, segment enrolled, the segment goal chance and the segment incentive cells would be overstated by the share of no-state applicants coded out-of-state. The size depends on PD-2 data the 0D data need already asks for ("the count and residency coding of applicants with no state").

What would fix it (judgment call for Jason): at minimum, the summary gives per cohort and stage the state-file segment count, the state-file residency total, the cells' residency total and their difference, and the tool warns when the difference is not zero. Whether the no-state applicants should then stay wholly in the non-segment cells (the literal reading of "not reassigned"; the segment total then equals the state count) or be split proportionally (today's behavior) depends on how Richmond codes them, which PD-2 will show. A test against the state-file count would close the gap in test 32.

### PD1-02. Case-variant paths pass the in-repository refusal (Low, high confidence, shown)

`sw/config.py` `inside_repo` and `prep/segment_shares.py` `refuse_in_repo` compare `os.path.realpath` strings. On macOS, `realpath` resolves symbolic links but does not fold letter case, and the file system is case-insensitive.

| Path given | `--config-local` | prep `--out` |
|---|---|---|
| `config/x.local.yaml` (relative, inside) | refused | refused |
| repository path as spelled on disk | refused | refused |
| a symbolic link into the repository | refused | refused |
| `/Users/jasoncohen/PROJECTS/EFA_FAO/x.local.yaml` | allowed | allowed |
| `/users/jasoncohen/projects/efa_fao/prototypes/x.local.yaml` | allowed | allowed |

`os.path.exists("/Users/jasoncohen/PROJECTS/EFA_FAO/CLAUDE.md")` is True, so these resolve inside the repository. A local config there is still git-ignored (`*.local.yaml`), but a prep output (`cells_segmented.csv` and its `.summary.json`) written that way is not covered by `.gitignore` (checked with `git check-ignore`) and would hold client-derived counts. Fix: compare case-folded real paths on case-insensitive volumes, or compare `os.stat` device and inode of the repository root against each parent of the target. Reaching this needs a mistyped path; tab completion gives the real case.

### PD1-03. Live class-range inputs are not checked in Excel (Low, high confidence, shown by reading)

The loader enforces lo <= target <= hi <= cap (`_class_range`), but `in_class_range_lo` and `in_class_range_hi` are live inputs, and nothing on Checks tests them. "Chance the class lands within the acceptable range" is `NORMSDIST((hi+0.5-M)/sd) - NORMSDIST((lo-0.5-M)/sd)` (`sw/workbook.py` lines 1666, 2593), which is negative when an edit puts lo above hi + 1. A live edit of `in_class_target` outside the range is also not flagged (the existing Checks row compares the target with the cap and the supported range only). Not run in LibreOffice; the sign follows from the formula. A Checks row like R4-11's would close it.

### PD1-04. Stale text in the dictionary and README (Low, high confidence, shown)

- `docs/data_dictionary/dictionary.csv` OUT-045 (`jd_ntr`): location "continuing (client-supplied) + ntr_y1", formula "continuing_ntr_usd + ntr_y1", depends on "IN-036" (now the paying count). The rendered `Data_Dictionary.md` line 3963 carries the same. Test 28 does not compare these free-text fields with the code.
- `README.md` line 39: "The build id is a hash of the config ... two builds share it only if they are the same apart from RunLog's timestamp." Under C13 the id hashes the merged config's values, so a comment-only edit to either config keeps the build id while RunLog's file hashes change. Shown: builds with the same local config and with a comment line added share build id `47f05d27c3e8`, with local-file hashes `2d57a1f8fda2...` and `8bfe5d18d47a...`. The README's "Local config" paragraph states the new rule correctly; line 39 was not updated.

### PD1-05. The stale message does not name the new cause (Low, high confidence, shown)

After the `s_year` edit (section 5), the exact segment status reads "stale: segment expected enrollment, goal or cells changed since the build; rebuild for the exact value" (`labels.EXACT_STALE`). A user who changed only `s_year` or History is told something else changed. Adding "or year-to-year variation" is a label change, so it belongs in the 0E label sheet.

### PD1-06. The data request still asks for the retired figure (Low, high confidence, shown; outside PD-1's folder)

`efa_fao/docs/data_request_v3/spec/fields.csv` line 187 asks for `continuing_ntr_usd`: "Send your budget figure; we hold it fixed." `GAP_LOG.md` line 130 describes the same. BR-4 replaced it with the paying continuing count and their award total, and spec 0D section 15 item 10 (OD-18) lists those. The data request is outside `prototypes/scenario_workbook/` and outside PD-1's brief; it needs the change before any version goes to Richmond.

### PD1-07. Continuing inputs: no plausibility check (Low, medium confidence, suspected)

`continuing.awards_usd` is the award total of students without a full-tuition award, so it should be below `paying_count` x tuition. The loader checks only that both are non-negative; `paying_count: 0` with a positive award total, or awards above paying count x tuition, give negative continuing revenue and a larger effective goal without a message. Not seen in any config; Richmond's inputs arrive in PD-2.

## 3. Spec 0D, item by item

"Test" is what I confirmed in the test code and the two suite runs; "Code" is what I read. Section 4 has the hand checks.

| 0D item | Test | Code | Verdict |
|---|---|---|---|
| BR-1 class range | 16, 19, 32 (`test_class_range_loader`, `test_range_not_target_is_read`, `test_evaluator_from_100_to_150`, Richmond-shaped workbook equals Python); N143, N144, E173, E188 | `cf_class` and `exact_class` take (lo, hi); Excel reads `in_class_range_lo/hi`; legacy band loads as [t - b, t + b]; loader order check; Richmond config as 0D. No remaining code reads the target where the cap or range is meant (grep of `class_target` and `TGT`: trim target, break-evens, notice, Checks only) | Done. PD1-03 |
| BR-2 percentile targets | 21, 32 (`test_overview_headline_targets`, two-page Overview); N160 | `row_tier`: first median and the first q = 0.25 target headline; dictionary text generic (no Richmond value found in `dictionary.csv` added lines) | Done |
| BR-4 continuing revenue | 21, 25 (derived value, moves with tuition, zero inputs equal `entering_y1`), 26, 27, 3 edge build; N145, N146, N163, E180, E185, E186 | `continuing_ntr` = paying x T - awards at the scenario's rounded tuition; effective target and gap per scenario in Python and Excel; old key rejected with a message naming both inputs; `CONTINUING_LABEL` verbatim | Done. PD1-04, PD1-07 |
| BR-6 projected admit rate | 3, 32; N147, E178 | Ratio of sums over all cells; Summary A standard, Overview headline; Notes on method line; History Total row has the admit rate by cohort (checked in the build: `=IF(H102>0,L102/H102,"")`) | Done |
| BR-7 pool growth to date | 28 | No code change; Inputs note and README carry `POOL_YTD_ALL_APPS` | Done |
| BR-8 segment shares | 32 (allocation, band counts, adjustment, in-repo refusal, label); N156 to N158, N161 | Reads by path, refuses in-repo output, stage shares, band-level replacement, feasibility interval, label text verbatim | Done, with PD1-01 and PD1-02 |
| BR-9 client-reported percentiles | 32, edge build; N155, E184 | Same band test as the 509 rows; own History block and Checks rows; report only | Done |
| BR-10 local config | 32 (merge rules, refusal, build id, RunLog shows no values), reproduce refusal; N152 to N154 | Deep merge as specified; refusal; build id on the merged config; RunLog paths with `~` and hashes | Done. PD1-02, PD1-04 |
| Hold narrowed to LSAT | 27, 29; N149, N150, E187 | `is_held` returns False for GPA median figures; GPA strip columns and the GPA-hi count show; narrative and chance chart follow | Done |
| Nov 20 cosmetics | 10 | Narratives width; orphan-page fold in `lo.page_setup` (approximation: page height 468 pt, header rows not deducted) | Done; the fold rule is beyond 0D (report section 6, item 3) |
| R51-01 | 30 (History edit), 32 (`s_year` edit); E182, E183 | `write_note` makes every note with a label clause a formula on Summary C3; `shock_copies` lists 24 cells | Done; confirmed independently (section 5) |
| R51-02 | 32; E181 | `+(MAX(in_s-s_build,s_build-in_s)>1E-9)` in the status formula | Done. PD1-05 |
| R51-06 | none (text) | README wording changed; guides not edited (report section 6, item 1) | Half done; Appendix A of the report is for Jason |
| N7 below-floor chance | 2, 4, 14, 18, 19, 32; N142, E174 to E177 | Summary, Overview, class table, pool and yield strips, contract range; `plausible_range` loads and shows on Inputs only | Done |
| N9 gap to the goal | 25, 3; N148, E179 | Expected revenue minus the goal; under `all_jd`, ntr_y1 + continuing - goal; "--" with no goal | Done |
| N34 incentive figures by case | 13, 32; N159, N162 | Each case against the parent's same case; six Summary rows | Done |
| N4 descriptions | 32; N151 | One line, at most 200 characters, string not formula; every synthetic scenario has one | Done |
| N24, N31 Richmond config | 21 | Cap 150; `members_label: New York and Pennsylvania` | Done |

## 4. Hand checks on one synthetic build

Build `47f05d27c3e8`: `config/synthetic.yaml` and `config/scenarios_synthetic.yaml`, seed 101, with a synthetic local config in the scratchpad (`ntr_goal_basis: all_jd`, `ntr_target` 30,000,000, `continuing.paying_count` 200, `continuing.awards_usd` 3,000,000; every value invented for this check). Script `hand/hand_check.py` recomputes each figure from the Ledger arrays (admits, yield, award, tuition, need rate, specialty) with `math.erf`, not the package's risk functions, and s from the 0C formula: s_year 0.11, s_base 0.043482, s 0.118282 (the README's 0.0435 and 0.1183). Range [132, 140], cap 140.

All five scenarios x three cases (15 rows) were compared with `vals["sk"]`. Largest absolute difference: P(lo <= class <= hi) 1.7e-16, P(class < lo) 1.1e-16, P(class > cap) 1.1e-16, admit rate 0, continuing revenue 0, effective target 0, gap 3.7e-9 dollars, JD total 3.7e-9 dollars, paid-anyway dollars 2.9e-11, paid-anyway share 1.1e-16, additional students 1.1e-14.

Baseline, middle case, written out:

| Figure | By hand | Formula |
|---|---|---|
| Expected class M, sd | 129.14, 18.20 | M = sum A y; V = sum A y (1 - y) + s^2 M^2 |
| P(132 <= class <= 140) | 0.1822 | Phi((140.5 - M)/sd) - Phi((131.5 - M)/sd) |
| P(class < 132) | 0.5516 | Phi((131.5 - M)/sd) |
| Projected admit rate | 0.3915 | sum admits / sum applications |
| Continuing revenue at T = 57,150 | 8,430,000 | 200 x 57,150 - 3,000,000 |
| Gap to the goal | -17,957,346 | (ntr_y1 mean + continuing) - 30,000,000 |

Continuing revenue at two tuitions. The scenario "Smaller class, scaled awards" plans 5.5% (T = 56,850) against Baseline's 57,150: continuing 8,370,000 against 8,430,000, a difference of 60,000 = 200 x 300. On Baseline's tuition what-if (Middle), each row gives continuing = 200 x T - 3,000,000 and JD total = continuing + ntr_y1, and each step moves continuing by 200 x the tuition step (50,000 for 250, 60,000 for 300). The note reads `CONTINUING_MOVES`.

Paid-anyway share, all three cases (each case against the parent's same case; F21):

| Scenario (parent) | Low | Middle | High |
|---|---|---|---|
| Out-of-state incentive (Baseline) | 0.8499 | 0.7281 | 0.6272 |
| Segment incentive (Baseline) | 0.7876 | 0.6419 | 0.5357 |
| Larger pool, softer yield (Out-of-state incentive) | 0.9530 | 0.9466 | 0.9407 |

Additional students for the first row: 7.75, 15.50, 23.25. The share falls as response rises, as it should.

The Excel side of these figures was not recalculated for this all_jd build; the suite's parity checks cover them (test 3's edge build runs `all_jd` with continuing inputs, 0 mismatches in both runs below).

## 5. The specific confirmations asked for

| Check | Result |
|---|---|
| `--config-local` refuses in-repo paths | Yes for relative paths, the repository spelled as on disk, and symbolic links into it; no for a different letter case (PD1-02) |
| Build id changes with the local file | Yes. No local file `4f167fc5e8e0` (the report's sentinel id); local file A `47f05d27c3e8`; A with `paying_count` 201 `de0e0af00cca`; A plus a comment line `47f05d27c3e8` (C13: comments do not change the id) |
| `prep/segment_shares.py` reproduces segment totals by cohort and stage | Yes when the cell and state files agree on residency totals (difference 3e-14, all nine cohort-stage pairs); no when the cells hold no-state applicants (PD1-01). Cell totals preserved in both cases |
| Every copy of the variation label follows an `s_year` edit after LibreOffice recalculation | Yes. `s_year` set to 0.20 on a copy, recalculated with `lo.recalc`: 24 of 24 registered copies (Summary 17, Charts 6, Overview 1) carry the new text, 0 cells anywhere carry the old text. A scan of every cell of every sheet before the edit found 24 cells holding the label and none unregistered. The same with `shock_source` set to `illustrative` (24 cells, new text) and to `client` (label gone everywhere) |
| Exact segment status turns stale after an s edit | Yes: "current" before, stale after the `s_year` edit for the one scenario with a segment goal; "current" after a shock-source switch that leaves s unchanged |
| No Richmond data-derived value in any tracked file (git grep) | None found. Searched the PD-1 additions in tracked and new files (`git diff`, `prep/`, `tests/test_32_pd1.py`, `tests/mutants_pd1.py`) and the dictionary for Richmond names, NY/PA spelled out, 63,500 and the policy numbers. Hits are Brandon's stated policy settings in `config/richmond.yaml` (cap 150, target 140, range 130 to 148, plausible range 120 to 160, percentile targets 166, 165, 161, 158, 167, `members_label`), which BR-10 allows, and tests that read that file. Not verified against the values in Richmond's files: I did not open `~/client_data` (section 7) |
| Suite with `YA_FIXTURE_PATH` | 408 passed, 3 skipped in 386 s. Skips: test 6 Baseline NTR, score margin and GPA margin, "not derivable from the file" (as at Phase 5.1). Agrees with the report |
| Suite without it | 338 passed, 73 skipped in 362 s. Skips: 72 in test 6 and 1 in test 28 (the fixture-number scan), all "YA_FIXTURE_PATH not set". Agrees with the report (338 and 73; Phase 5.1 had 318 and 73, so the 20 new tests all run without the fixture) |
| Mutation reports cover the new mutants | Yes. `output/mutation/report.json`: 234 results, all caught, including N142 to N163 (22) and the Python retargets named in `tests/mutants_pd1.py`. `report_excel.json`: 195 results, all caught, including E173 to E188 (16) and the Excel retargets. Both written Dec 3 at 20:04 and 20:11, after the newest source file (18:24), with `fixture: true`. Read, not rerun |

## 6. The report's judgment calls (its section 4)

I agree with C1, C3 to C9 and C11 to C19 as written. Three need Jason's attention:

- **C2 (range fixed in config while scenarios move their target).** For Richmond, the class-table rows below 130 will show P(class < 130) near 1, and a scenario aimed at the five-year path (100 to 115) will also show P(within 130 to 148) near 0, which reads as a warning about a class the school chose. On the synthetic build, "Smaller class, scaled awards" (target 120) reports P(class < 132) of 0.30 against a range that does not contain its target. Defensible for this cycle (Brandon gave one range); worth a sentence in Notes on method, or a per-scenario range, before a shrink scenario goes to Richmond.
- **C10 (file formats).** PD1-01 depends on how Richmond's state file and cells code applicants with no state; settle it with PD-2's first files.
- **C13 (build id ignores comments).** Sound, but README line 39 still states the old rule (PD1-04).

## 7. Not verified

- Desktop Excel (Mac or Windows) on any PD-1 build. Parity here is LibreOffice only.
- The values in Richmond's files: the git-grep check looked for Richmond names and stated figures, not for the counts in `~/client_data`, which I did not open. A check that reads those files and reports only hit counts can be run if Jason wants it.
- The Excel side of the hand-checked all_jd build (section 4); covered by test 3's edge build, not by my own recalculation.
- The mutation runs: reports read, not rerun (about 3 hours on 4 jobs).
- The PDF: no page of the sentinel PDF was inspected by this review.
- The orphan-page fold rule in `sw/lo.py`: read; its page height ignores header rows and repeated titles, so a page near the 20% line could still split. Only test 10 covers it.
- PD1-03's negative probability: from the formula; not recalculated.
- The config key-order sensitivity the report notes (section 5): not investigated.

## 8. Other observations

- The report's departure 2 (an `ls ~/client_data` early in the build session): nothing in the working tree or the outputs I read shows a value from it. I cannot confirm what the command printed.
- `config/richmond.yaml` line 1 still says "Richmond values live only here"; under BR-10 the committed file holds policy settings only and client values go in the local config. A comment, not a value.
- This review holds no Richmond figure from a client file. It needs Jason's review before any part of it is shared outside Frankel.
