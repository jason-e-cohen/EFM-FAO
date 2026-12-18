# Review: Spec S7 v0.1 (EFA + FAO dashboard, phase D1)

**Date:** December 17, 2026 | **Reviewer:** fresh Claude Code session (dashboard track, D1 review) | **Spec reviewed:** `Spec_Dashboard_S7_v0.1.md` at commit `2de8398` | **Findings:** S7R-1 to S7R-29 | **For:** Jason Cohen (sign-off) and the dashboard-track advisor

## 0. What was done

Read `CLAUDE.md`; `Reviews, Audits, and Specs/Handoff_Dashboard_Kickoff_Dec17.md`; `DECISIONS.md` (Dec 17 entries DB-1 to DB-22, sections 2 to 4); roadmap sections 1, 4, 5, 5C, 7 and 8; workbook spec sections 0, 0B to 0H, 2, 7, 8 and 15; methodology sections 5 (solver outputs, scenario evaluator), 6, 9 and Appendix F; S1 FR-55, FR-61, FR-71 to FR-80, NFR-01, NFR-04; `sw/contract.py`, `sw/build.py`, `sw/config.py` (class-range and target checks), `sw/ledger.py` (awards, award changes, kpis), parts of `sw/workbook.py` (footnotes, display guards, merit by band, chart axes, Checks); `docs/data_dictionary/dictionary.csv`; the chart spec of synthetic build `611d9baad791`; `efa_fao/sql/schema.sql` (roles, RLS pattern); the 509 shell's `003_tenants_auth.sql`, `004_rls.sql`, `frontend/package.json` and login page; the prototype README's contract, hold and test rows.

Ran the ledger on synthetic data (seed 101, `config/synthetic.yaml`, `config/scenarios_synthetic.yaml`) through `sw.build` (`load_config`, `load_cells("synthetic", 101)`, `scenarios_from_specs`, `make_run`), then `contract.compute` and `contract.dump`, plus probes of `compute()` keys, `ledger.awards`, `ledger.award_changes`, `config.check_class_range` and a draft appended as a child (identity check). No workbook was written.

**Environment deviation.** The project `.venv` is macOS arm64 and cannot execute in the Linux shell that mounts the repository; that shell has no scipy and no network. The run used Claude's cloud workspace with staged copies of `sw/*.py`, the two synthetic configs, `config/shape_targets.yaml`, `requirements.lock`, `dictionary.csv` and the chart spec: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, PyYAML 6.0.3 (lock: Python 3.12.15, numpy 2.5.4, pandas 3.0.6). The working tree had uncommitted 0H edits to `sw/workbook.py` and `sw/lo.py` only; `contract.py`, `ledger.py`, `risk.py`, `strip.py`, `trim.py` and `config.py` were unchanged from HEAD. The G-n checks depend on which figures the dump carries, not on their values, so the version gap does not affect them; no value was compared with the Mac.

Not opened: the Yellow Arrows workbook, anything under `~/client_data/`, the `richmond_law` build folders. `YA_FIXTURE_PATH` was not set. Nothing edited except this report.

## 1. Summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | |
| High | 4 | S7R-1 to S7R-4 |
| Medium | 13 | S7R-5 to S7R-17 |
| Low | 11 | S7R-18 to S7R-28 |
| nit | 1 | S7R-29 (several items) |

The spec is sound in structure and keeps the main rules (one evaluator, no recommendation, aggregates only, small-cell refusal, Scenario 4 scope). The large gaps are in the data contract: the dump carries far less than the views print (S7R-1, S7R-5), much of what the workbook prints is decided by display rules and text that live only in `sw/workbook.py` (S7R-6, S7R-7), and two loader or exporter protections are missing (S7R-3, S7R-4). G-1 to G-4 are all confirmed; G-1 and G-4 are larger than stated.

## 2. Contract gaps G-1 to G-4 (spec section 10), checked on a synthetic run

Dump: 58 ranges (56 in `contract_table()` plus `p_segment_goal_exact`; `AWARD_MATRIX` 90 x 5, `STEP_SIZES` 72 x 5, largest `CT_CLASS_TABLE` 45 x 29), 66 KB as JSON, values `float`, `None` or text; no non-finite values. Text values seen: "valid", the invalid-comparison sentence, "change under half a student", "not used", "", "OK", the class-table "not applicable" text, the two break-even grid notes and the pool marker text.

| Gap | Verdict | Evidence from the run |
|---|---|---|
| G-1 | **Confirmed, and broader** (S7R-5) | `AWARD_MATRIX` and `STEP_SIZES` carry values only; cell ids are in `run.cells.cell_id`, step keys in `ledger.awards()["step_sizes"]` (`residency`, `segment`, `gpa_class`, `band_upper`, `band_lower`). But no range in the dump carries row or column keys: strip rows drop the scenario and grid value that `contract.strip_rows` returns (for example `TW_TUITION_WHATIF` row 0 is Baseline at 5.0% only by position); `SUM_MARGIN_T` rows are (measure, t) x case by position (score 166, score 165, gpa 3.83); `SUM_SHARE_AT_OR_ABOVE_T` rows follow `score_thresholds` (166, 165, 154), which differ from the median targets; no range names its scenario columns. Band labels are built in the writer (`workbook.py` `band_text`) |
| G-2 | **Confirmed** | No cell-level apps, rate, admits, yield or enrolled in the dump (`LedgerCase` has `apps`, `rate`, `admits`, `yld`, `mu`, `enrolled`; live mode `enrolled == mu`). Merit by score band (chart 8) exists only as inline numpy and Excel formulas in `workbook.py` `_merit_by_band`; there is no `sw` function to read (see S7R-10) |
| G-3 | **Confirmed** | `dump` returns ranges only. `compute()` holds `conflicts` and `award_changes` per scenario but `dump` drops them; the class-range verdict comes from `config.check_class_range(cfg, lo, hi, target, cap)` with `config.scenario_class_range`; the band-cut "shown" rule is the writer's private `band_cut_in_build`; no per-scenario levers. All five synthetic scenarios return "OK" on the range check, so the flagged state could not be exercised |
| G-4 | **Confirmed, and larger** (S7R-1) | `ntr_lo90`, `ntr_hi90`, `continuing_ntr`, `jd_ntr`, `segment_goal` are in `compute()["sk"]` and absent from `SK` (`continuing_ntr` and `jd_ntr` appear only as tuition what-if columns at grid points). `INC_AID_PER_ADDITIONAL` carries "change under half a student" where the workbook prints "more than $X" (0E item 4E); X needs `merit_change`, which is not in the dump |

**Observation for D2.** In the cloud workspace, `make_run` took about 0.10 s and `compute` plus `dump` about 0.08 s for five scenarios and 90 cells; with a draft appended, about 0.09 s. Latency on the host will be dominated by cold start and data access, not the ledger.

**Draft identity (spec 8.2) holds on the synthetic run.** A child of "Larger pool, softer yield" with no edits equals its parent on every non-strip range except the parent-dependent incentive rows (as the spec states), and appending it changes no existing scenario's figures.

## 3. Findings

| ID | Severity | Section | Finding |
|---|---|---|---|
| S7R-1 | High | 4.1, 10 | About 21 figures the Overview, Summary and Distribution print have no contract name and are not in the dump; the spec names 6 |
| S7R-2 | High | 4.0.4, 6.2, 10 | Route A extensions bypass the LSAT hold |
| S7R-3 | High | 6.3 | Loader has no client or institution identity check |
| S7R-4 | High | 6.2, 6.3 | Export file location unspecified; client exports can land in the repository; loader messages may print values |
| S7R-5 | Medium | 10 (G-1), 6.2, 8.2 | No range in the dump is keyed; G-1 understates |
| S7R-6 | Medium | 4.0.4, 4.1 F | The workbook's "--" and visibility rules live in `workbook.py`; the dashboard would re-implement them |
| S7R-7 | Medium | 4.0.3, 4.3, 5.1 | Client text outside `dictionary.csv`; sticker-price label misplaced against FR-74 and FR-80; lever labels not client-safe |
| S7R-8 | Medium | 5.2, 3.7 | Draft responses carry no filled text; the 409 check covers code only |
| S7R-9 | Medium | 4.2 | "Changed" marker compares with the parent, shown beside Baseline |
| S7R-10 | Medium | 10, 4.2; DB-14 | DB-14's fallback conflicts with spec 15 item 11 and FR-73, and with S7 4.2's own fallback |
| S7R-11 | Medium | 7.2; DB-13 | A container-service host would hold client inputs outside the signed-off hosting |
| S7R-12 | Medium | 6.4, 7.1 | Compute service holds the full service-role key |
| S7R-13 | Medium | 2, 5.4, 5.7, 6.4 | No server-side path for invites, roles, audit writes, draft status changes; MFA enforcement undefined |
| S7R-14 | Medium | 3.6 | Edition comparison lacks wireframe, data contract, states and the plain-language statement |
| S7R-15 | Medium | 4.3, 5 | Lever editor and lineage panel lack wireframes and states (roadmap 8) |
| S7R-16 | Medium | 4, 8 | No rule or test for NFR-04 / FR-55 per view |
| S7R-17 | Medium | 8.2 | Cross-platform tolerance is set by the measurement it tests; screen check is against the dashboard's own formatter |
| S7R-18 | Low | 8 | Several criteria have no test or no measure |
| S7R-19 | Low | 0.1, 4.0.5, 4.1 | Chart geometry, axis fitting and the growth marker against the one-evaluator wording |
| S7R-20 | Low | 3.7, 7.1 | `code_hash` covers every `sw/*.py`; service and editions move in lockstep |
| S7R-21 | Low | 8.6 | Acceptance timing differs from DB-11 and roadmap phase 4 |
| S7R-22 | Low | 3.6; DB-20 | DB-20 versus DB-1 wording and spec 0G item 14 |
| S7R-23 | Low | 6.1, 6.6 | `whatif_cache` has no tenant key for RLS; its retention differs from DB-18 |
| S7R-24 | Low | 4.3, 6.4 | "Analyst-only" lineage hashes are readable by client roles under row-level RLS |
| S7R-25 | Low | 3.1, 3.2 | Preparation date is not in the build id; re-dated editions are refused |
| S7R-26 | Low | 1, 4.2 | Scholarship policy document export not addressed |
| S7R-27 | Low | 0.5, 6.2 | Fixture Scenarios 1 to 3; exporter's own reproduce refusal |
| S7R-28 | Low | 0.4, 6.1 | Synthetic demo: sign-off record and the marketing rule |
| S7R-29 | nit | various | Small items |

### S7R-1 (High). The contract gap list is incomplete

**Shown.** Matching every `client_safe = Y`, live, headline or standard output row of `dictionary.csv` with a non-text unit against `contract_table()` names leaves 45 rows. Fourteen are case variants of contract names (OUT-262 to 269, 304 to 309), one duplicates `incentive_cost` (OUT-274) and four are strip grid keys (OUT-081, 095, 109, 129). That leaves these printed figures with no contract name and no place in the dump:

| Section | Rows (dictionary id, analyst name) | In the spec? |
|---|---|---|
| A | OUT-002 to 007 `apps_total`, `apps_in`, `apps_out`, `admits_total`, `admits_in`, `admits_out` | No |
| B | OUT-039/040 `ntr_lo90`/`ntr_hi90`; OUT-045 `jd_ntr` | Yes (G-4) |
| B | OUT-050 `margin_to_target` (and the scenario's `discount_target`); OUT-273 `tuition_echo` (plan-year tuition) | No |
| C | OUT-013 `enrolled_at_or_above`, OUT-015 `enrolled_below_floor`, OUT-016 `enrolled_gpa_hi`, OUT-018 `gpa_blank_count` | No |
| D | OUT-053 `segment_apps`, OUT-054 `segment_admits`, OUT-057 `segment_merit`; OUT-060 `segment_goal` | Goal only |
| E | OUT-068 `merit_change`, OUT-069 `ntr_change`, OUT-075 `bonus_implied_by_pool` | No ("more than $X" only) |
| F | OUT-084 `example_award` | No |
| G | OUT-151 `top_quartile_merit` ($), OUT-152 Distribution `merit`; OUT-289 `merit_by_band` | Chart 8 only (G-2) |

Also absent and needed by the views: the revenue goal each scenario is compared with (`ntr_target_effective`, which under `all_jd` varies with the scenario's tuition; chart 2's reference line and the goal row), which the 6.2 `display_config` whitelist omits; the segment approximation flag (`segment_approximate`, OUT-064; FR-77 requires the flag below 30 expected); `aid_per_additional_kind` (OUT-071); `incentive_cells` (OUT-073, technical); the narrative counts (OUT-130 to 135). Sources: most are in `compute()` (`kpis` has the application, admit and enrolled counts; `money` has `tuition`; the incentive rows have `merit_change` and `ntr_change`; the tuition strip has `example_award` and the two net-tuition sentences, already composed in Python); `margin_to_target` and `bonus_implied_by_pool` come from public ledger functions (`discount_row`, `bonus_implied_by_pool`) that `compute()` does not call; the narratives come from `sw/narrative.py`; merit by band has no `sw` function (S7R-10).

**Fix.** Replace the G-4 row with this list (by dictionary id) in S7 v0.2 and in the DB-14 request; add each to the view 2 data contract blocks. For DB-14's mapping test, define "figure row" as `unit` not `text` and treat case variants as the base name's rows, or the test will report titles and statements as gaps (271 rows match naively).

### S7R-2 (High). Route A extensions bypass the hold

**Shown.** The hold (`hold_position_rows`) is applied inside `contract.dump` (`_apply_hold`) to dumped ranges only. The README's hold rule (line 221) also holds "the share and count at or above a median or percentile t", the count below the floor when the floor is a held t (F-1), and the narratives. `enrolled_at_or_above`, `enrolled_below_floor` and the narratives are not dumped, so an exporter that reads them from `compute()` (route A, or the DB-14 fallback) gets unheld numbers. Spec 4.0.4 relies on "the contract dump already carries labels.HOLD_POSITION". **Suspected:** none was observed in a held build (the synthetic config does not set the hold).

**Not a finding:** view 3's projected enrolled by cell under the hold matches the workbook, whose Ledger and Distribution stay visible (README line 221).

**Fix.** The exporter passes every extension value through `contract.is_held(cfg, name, t, measure)` and writes `HOLD_POSITION` where it applies; 8.1 adds a held synthetic export (hold on) whose extensions are scanned for held figures, as test 27 does for the workbook. Route B should add these names to `HELD_NAMES` handling.

### S7R-3 (High). The loader has no client identity check

**Shown.** 6.3's refusals compare `data_kind` with `is_synthetic` (item 4) but never the export's `client_id` with the target institution or project. With one project per client (DB-17) that is the only guard against loading client A's edition into client B's project, or into the wrong institution of the synthetic project. Roadmap 5C: "each data batch carries `institution_id` and a run refuses a mismatch"; `CLAUDE.md`: never mix one client's confidential information into another's work.

**Fix.** `institutions` gains `client_id` (the config's `client.id`); the loader refuses when the export's `client_id` differs from the institution's, or when the project URL is not the one recorded for that client in the loader's local settings; a crafted-export test for each.

### S7R-4 (High). Where exports live

**Shown.** 6.2 does not say where `export_edition.py` writes the edition JSON or the separate `inputs` file, which under DB-15 carries the local config's financial figures. `sw.build --out` defaults to `prototypes/scenario_workbook/output/` inside the repository (git-ignored), and `.gitignore` does not cover `dashboard/`. 5.6 applies the in-repository refusal only to `pull_adopted.py`. BR-10: anything taken from client files never goes in git. Rule 0.5 also forbids client figures in log lines, but 6.3 says only "refuses, with a message".

**Fix.** Exporter and loader refuse in-repository paths for client editions (the PD1-02 rule: case-insensitive, links resolved); default output `~/client_data/<client>/editions/<build_id>/`; the `inputs` file deleted after load or kept under the same retention as the build; every loader and exporter message names keys, ranges and checks, never values; a test for each.

### S7R-5 (Medium). G-1 understates: nothing in the dump is keyed

**Shown.** Section 2 above. 6.2's export format requires `row_keys` and `col_keys` for every range, and 8.2's Playwright test needs `data-row` and `data-col`, but the spec assumes only two ranges lack keys.

**Fix.** Route A for keys: the exporter takes them from `sw`'s own functions, never from a re-derived layout: `run.scenarios` (columns), `sw.CASES`, `vals["targets"]`, `vals["score_ts"]`, `contract.ct_ptargets`, `risk.SPREAD_QS`, `contract.strip_columns` and `contract.strip_rows` (scenario and grid value per strip row). Route B: ask for a keyed dump in `contract.py`. 8.1 adds: the key count of every range equals its value shape, and every strip row's key equals `strip_rows`.

### S7R-6 (Medium). Display rules live in the workbook writer

**Shown** in `workbook.py`: the class table drops `class_mean` and `status` and prints "--" across a row whose status is neither OK nor "not applicable" (`ct_guard`); band-cut columns show only when cut somewhere in the build (`band_cut_in_build`); the yield strip's in-range and below-range columns and the pool strip's below-range column print "--" when the scenario's range is flagged (`range_guard`), not only section A; "under 5%" / "over 95%" applies only when `shock_source` is illustrative or public, with strict `< 0.05` and `> 0.95` (line 4233, `XL_SHOCK_ON`); ASSUMPTION or OUT-378 applies when any shift or lift is set. Spec 4.0.4 states the probability rule unconditionally and the flagged-range rule for section A only; 4.1 F does not mention the class-table rules. Re-implementing these in TypeScript makes a second set of display rules with no parity test.

**Fix.** Route B: a `display` block in the contract (per range, a mask of positions printed as "--" and the columns printed), computed in Python with the writer's rules; until then the exporter computes the mask with the same rules and 8.2 checks it against the printed cells of the same build (the workbook's cached values, read with openpyxl on the Mac). Correct 4.0.4 to the conditional 5%/95% rule and extend the flagged-range rule to the strips.

### S7R-7 (Medium). Client text outside the dictionary; sticker-price label

**Shown.** (a) The workbook prints literal footnotes that are not in `dictionary.csv`: under the yield strip ("The table ignores the yield floor and cap; ..."), the pool strip (built from `POOL_STRIP_LABEL`, `POOL_YTD_LABEL` and literals), the class table (`CT_FOOTNOTE` plus literals) and the tuition what-if ("Awards are recomputed at each tuition ..."); the merit-by-band note is also literal. (b) The tuition what-if's footnote is `STICKER_LABEL` ("Higher published tuition is not assumed to change applications or enrollment."); S7 puts `STICKER_LABEL` only in Notes on method (4.3). FR-74: "Every tuition output states that sticker price does not change applications or yield"; FR-80: "Labeled 'Sticker-price demand effect not modeled.'" (c) The What-If lever rows IN-092 to IN-145 have client labels but `client_safe = N`; 4.0.3 takes client text only from `client_safe = Y` rows and loader refusal 7 would reject them, yet view 2's per-scenario levers, view 3's award labels and the D5 editor need them. (d) Which placeholders fill each template (`{measure}`, `{t}`, `{q}`, `{ordinal}`, `{members}`, `{band}`) is decided per printed row in `workbook.py` (`self.printed` holds `(section, rid, label, kw)`); "filled by `sw/dictionary.py` at export" would mean re-deriving those arguments.

**Fix.** Request to the workbook track: move the footnotes into dictionary rows; mark the lever rows client-safe or confirm they go to `dashboard_text.csv`. In S7: print `STICKER_LABEL` under the tuition what-if table and chart 6; the exporter takes filled text from the writer's printed list (it runs on the Mac, where the writer is available) or from a new `sw` function, never from its own placeholder logic.

### S7R-8 (Medium). Draft responses and build identity

**Shown.** 5.2's response has `contract`, `checks` and `notices`, no text. Draft-specific text cannot come from the edition snapshot: OUT-370 with the draft's target, the net-tuition line sentences with the draft's figures, "more than $X", the validity sentence, a changed segment's `members_label`, the draft's class-range rows. The browser would compose them. Also, the 409 check compares `code_hash` only, while the build id also hashes `dictionary.csv` and `requirements.lock`; a dictionary edit changes the edition's text but not the code hash.

**Fix.** The response adds a `text` block filled by the service with the same function as the exporter (S7R-7); the service refuses on any mismatch of `code_hash`, `dictionary_hash` or `requirements_lock_hash` with the edition.

### S7R-9 (Medium). The "changed" marker in view 3

**Shown** (synthetic run). `ledger.award_changes` compares a scenario's award settings with its **parent** and ignores the incentive and tuition scaling, while view 3 shows the scenario beside **Baseline**'s resolved awards:

| Scenario | Parent | Cells marked changed | Resolved award differs from Baseline |
|---|---|---|---|
| Out-of-state incentive | Baseline | 0 | 28 |
| Segment incentive | Baseline | 0 | 29 |
| Larger pool, softer yield | Out-of-state incentive | 0 | 28 |
| Smaller class, scaled awards | Baseline | 2 (1 entry ignored) | 61 |

A reader sees different Baseline and scenario figures with no marker, or a marker against a parent not on screen.

**Fix.** Label the marker "award setting changed from {parent}" and name the parent in the table header; or compare with the parent by default and offer Baseline as the second column; a per-cell "differs from the comparison column" flag, if wanted, comes from the export (an equality test of two figures is a derived figure).

### S7R-10 (Medium). DB-14's fallback against the contract rule

**Shown.** DB-14's fallback ("A for everything if B is not ready for D4") puts shown figures outside spec 15 item 11 ("Every figure the policy document or a later dashboard reads. Test 9 enumerates this table") and outside FR-73's acceptance ("Reconciliation test over every contract figure"). S7 4.2 has a different fallback for G-2 (leave the projected columns and chart 8 out). Merit by band has no `sw` function, so "reading `sw` objects" is not possible for it: the exporter would compute a figure itself.

**Fix.** Not a reopening of DB-14: condition the fallback in S7 v0.2 so that every extension figure shown at D4 has a test equating it to the workbook cell that prints it for the same build, and merit by band is never computed by the exporter (chart 8 waits for B, as 4.2 says). State which fallback governs G-2 (4.2's).

### S7R-11 (Medium). Container-service host and hosting sign-off

**Shown.** DB-7: Cat signed off the hosting; DB-5 and DB-13 name Supabase and Vercel. D5 sends client cell history and local-config financial figures (DB-15) to the compute host. If D2 picks "a container service", a provider outside that sign-off would hold them in memory and logs.

**Fix.** 7.2 and 8.6 D5: if the chosen host is not Vercel, Cat's hosting sign-off is extended (provider, region, log retention) before any client edition's inputs reach it; record as a DB entry.

### S7R-12 (Medium). Compute service privileges

**Shown.** 6.4 and 7.1 give the compute service the service-role key and have it "check membership itself". A defect in that check bypasses every RLS policy in the client's project (roadmap 5C: the service role bypasses RLS).

**Fix.** The service reads `editions` and memberships with the user's JWT (RLS applies) and reads `edition_inputs`, writes `whatif_cache` and `audit_log` through a dedicated Postgres role or `security definer` functions limited to those tables; no service-role key on the host if the platform allows; an 8.3 test that the service's credential cannot read other tables.

### S7R-13 (Medium). Server-side paths the spec does not define

**Shown.** The forked shell has no backend (`frontend/` talks to Supabase directly; `003_tenants_auth.sql` is a trigger). (a) Inviting and removing accounts needs the Supabase Auth admin API (service role), which cannot run in the browser. (b) Client-side events must reach `audit_log` (PDF export, save, rename, archive, login link) without letting a client insert or skip rows. (c) `scenario_drafts`: a client with `update` on its own drafts could set `status = 'adopted'`, change `author`, `institution_id` or `edition_id`, or skip the `version` check. (d) "MFA for admin and analyst" has no enforcement (Supabase enforces it only if policies check the JWT's `aal`).

**Fix.** Name the mechanism for each: a TypeScript Supabase Edge Function (Deno; DB-5's Python limit does not apply) or the compute service for invites and roles; `security definer` RPCs or triggers for every audit row and every status transition, with column privileges limiting client updates to name, description, levers and cell levers while status is draft or saved; RLS for Frankel roles requires `aal2`. Add each to the 8.3 matrix.

### S7R-14 (Medium). Edition comparison is under-specified

**Shown.** 3.6 describes the comparison in prose only: no wireframe, no field list (which "headline rows"; which case), no states beyond "--" for unmatched scenarios, and no plain-language statement, though it shows response-dependent figures (`CLAUDE.md`: every output that depends on the response carries the statement; roadmap 8).

**Fix.** Add a 4.5 "Edition comparison" view: wireframe; data contract (the Overview headline ranges, Middle case, each under its own date line); states (one edition, scenario only in one, an expired edition, differing segment or target settings); the statement assembled from both editions' conditions; disclosure review.

### S7R-15 (Medium). Lever editor and lineage panel

**Shown.** Roadmap 8: every dashboard view has a wireframe, data contract, empty and error states and a disclosure review. The D5 lever editor (header levers plus a per-cell grid of three levers over every fine-matrix cell, draft list, save dialog) has no wireframe and only error codes for states; 4.3 has a content table but no wireframe; admin pages (memberships, sign-off record, audit log) have neither.

**Fix.** Text wireframes and states for the editor (computing, not updated, 409, 422 per field, stale save, service down), the lineage panel and the admin pages; note them in the 4.5 checklist.

### S7R-16 (Medium). NFR-04 and FR-55 have no rule or test

**Shown.** FR-55: "Every number carries its sensitivity range or a stated reason it has none"; NFR-04 acceptance: "No unranged number in the policy document or dashboard; 'stated reason' label present where intervals are omitted". S7 shows single-case figures in "At a glance" (Middle only), every chart (Middle only), the edition comparison, view 3's projected columns and draft results, and states no rule for them; only view 3's award amounts carry a stated reason.

**Fix.** State the rule per view (for example "At a glance" carries OUT-326 as its reason, as the workbook's Key terms do; projected columns carry the case selector) and add a test that every displayed figure sits in a block that shows its cases or range or carries a stated reason.

### S7R-17 (Medium). Parity tests that cannot fail as written

**Shown.** (a) 8.2 "Endpoint equals ledger": cross-platform "within the tolerance D2 measures"; a tolerance taken from the measured difference passes by construction. (b) "Dashboard equals export" compares screen text with "the formatting module applied to the export value", so a formatting error consistent across screen and test passes; 4.0.6's format test checks named-range formats only.

**Fix.** (a) Fix the tolerance now (FR-72's: exact for integers, 1e-6 relative otherwise) and have D2 report pass or fail against it. (b) For one synthetic build, compare the screen text with the workbook's printed text for the same named range and position (cached values formatted by the workbook's number formats), including "--", held text and the 5%/95% text.

### S7R-18 (Low). Criteria without a test or a measure

| Criterion | Gap |
|---|---|
| 5.3 latency p95 | Sample size and request mix not stated |
| 3.3, 6.6 expiry and deletion | Job mechanism (for example `pg_cron` in the client project) and tests not stated |
| 4.5 item 5 statement once, right pieces | Not automated; workbook test 7 automates its equivalent |
| 5.7 audit rows | D5 checks "every event in 5.7", but publish, withdraw, load and PDF export are D4 events |
| 6.4 MFA, invite-only, no default role | Not in 8.3 |
| S7R-2, S7R-3, S7R-4 refusals | No tests yet |
| 5.5 one request in flight per user, 429 per institution | A stateless service cannot enforce either without a store; D2 to name it |

### S7R-19 (Low). Chart geometry and the one-evaluator wording

**Shown.** Rule 0.1 forbids "differences" in TypeScript; Recharts' `ErrorBar` takes offsets (high minus value), as Excel's custom error bars do (`workbook_charts.json`: `plus_values`, `minus_values`). 4.1 places chart 4's growth marker from `pool_ytd_growth` (x = 1 + growth is arithmetic); the contract's pool strip already carries a `marker` column. 4.0.5 fits axes in TypeScript, while the build records each chart's axis `min`, `max`, `major_unit` and `num_format` (from `nice_axis`, FP-01) in `workbook_charts.json`.

**Fix.** Rule 0.1: drawing geometry is not a figure, and whiskers are drawn between the contract's `lo90` and `hi90`; the marker comes from the contract `marker` column; export each chart's axis settings with the edition and use them (one axis rule, FP-01 already tested in Python), or keep TypeScript fitting and state that axes may differ from the workbook's.

### S7R-20 (Low). Code hash scope

**Shown.** `build.code_hash` hashes every `sw/*.py`, including `workbook.py` (xlsxwriter) and `lo.py` (LibreOffice). 7.1 requires the service to report the same hash while installing no xlsxwriter. That works only if the deployment ships every `sw/*.py` byte for byte. Any workbook-only change (0H is changing `workbook.py` and `lo.py` now) changes the hash, so every existing edition becomes read-only for what-ifs until a new edition is built and the service redeployed.

**Fix.** State both in 3.7 and 7.1; the D2 spike confirms the hash on the host.

### S7R-21 (Low). Acceptance timing differs from sources

**Shown.** DB-11 and the handoff: the Design artifact of views 2 and 3 is for Jason's markup "when S7 nears sign-off"; 8.6 puts it in D4 acceptance. Roadmap phase 4 acceptance: "Walkthrough with an enrollment-team user"; 8.6 D4 has Jason's walkthrough.

**Fix.** Move the Design artifact to D1 (or record the change as a DB entry); add an enrollment-team-role walkthrough on synthetic data at D4 or D6, or record the deviation.

### S7R-22 (Low). DB-20 and its sources (decision not re-argued)

**Shown.** DB-1 lists "a list of dated editions" (no comparison). Workbook spec 0G item 14: "Comparing one edition with the previous one is a later feature (deferred)", without the "of workbooks" qualifier that `DECISIONS.md` section 3 and DB-20 use.

**Fix.** Record in DB-20 that it adds comparison to DB-1's scope; ask the workbook track, through Jason, to qualify 0G item 14 as workbooks only.

### S7R-23 (Low). What-if cache

**Shown.** `whatif_cache` has no `institution_id`, so "readable by whoever may read the draft that produced it" has nothing to key RLS on, and one row can serve two authors' identical requests. 6.6 deletes rows "older than 30 days"; DB-18 says the cache is deleted 30 days after `visible_until`.

**Fix.** Add `institution_id` and RLS by membership; keep both deletion rules and say so, or align 6.6 with DB-18.

### S7R-24 (Low). Lineage hashes visible to clients

**Shown.** 4.3 makes input hashes analyst-only, but they sit in `editions.lineage`, a row clients may select; RLS is row-level. The same row carries `loaded_by` and `published_by`.

**Fix.** Move analyst-only lineage to a table with no client policy, or grant client roles a view or column list without it.

### S7R-25 (Low). Edition identity and the preparation date

**Shown.** `--prepared` is not in the build id (0G item 14). The loader refuses a second load of the same build id, so an unchanged build cannot be issued as a new dated edition, and the edition's date is whatever the first load carried.

**Fix.** State that a new edition needs changed inputs, or key editions by (build id, prepared date) with the round trip unchanged.

### S7R-26 (Low). Scholarship policy document

**Shown.** Roadmap section 4 view 3: "exportable as the scholarship policy document"; workbook spec 15 item 5 and methodology section 5 (outputs) define that document. S7 offers a PDF of the view and does not mention the policy document in scope or out.

**Fix.** List it in "Out of v1" or define it; if a view 3 PDF could be mistaken for it, its title should say "view", not "policy".

### S7R-27 (Low). Fixture scenarios and the exporter's own refusal

**Shown.** `CLAUDE.md`: the Nov 18 exception covers Scenario 4 only; "Scenarios 1 to 3 are not covered unless Jason extends this". The loader cannot detect fixture-derived scenarios in a run-time scenario file, and 4.5 item 7 checks only "Scenario 4 only in its client's project". The exporter refuses a reproduce build only indirectly (its live rerun will not reproduce the RunLog build id).

**Fix.** 4.5 item 7 adds: the run-time scenario file holds no fixture-derived scenario except Scenario 4; the exporter reads the RunLog mode first, refuses `reproduce` before anything else, and never imports `sw.reproduce`.

### S7R-28 (Low). Synthetic demo

**Shown.** Rule 0.4 requires a stored sign-off for policy `none`, also for the synthetic institution, where there is nothing to sign off. Methodology section 9: public and marketing material "always the default rule". If the synthetic deployment is shown to prospects, it is marketing material under policy `none`. **Suspected** (Jason or Cat to confirm): PP-02's reasoning (synthetic data has no real students) covers it.

**Fix.** Record "synthetic: no real students (PP-02)" as the synthetic institution's sign-off scope, and note in 6.4 that only synthetic data is shown in marketing.

### S7R-29 (nit)

- 5.1 says "exactly the What-If sheet's live levers", but `description` is display-only there (IN-091).
- 6.5: the largest range is 1,305 values (`CT_CLASS_TABLE`), not "a few hundred"; the synthetic dump is 66 KB.
- 6.3 item 6: a deny list on "names" catches the legitimate `name` keys; give exact patterns.
- Roadmap section 4: "every chart links to its definition"; 4.0.5 gives each chart a note, but no link to its definition in the panel.
- 0E item 3: "--" right-aligned and text left-aligned (PP-08); 0G item 12(c): at most two charts per PDF page; neither appears in 4.0.6 or section 9.

## 4. Check 3: one evaluator

The spec states the rule (0.1) and applies it to differences in edition comparison (3.6, DB-20), held figures, text outcomes and draft results. Places where figures, display rules or text would still be computed or composed outside the ledger:

| Where | Issue | Finding |
|---|---|---|
| "--" masks, column visibility, 5%/95% condition, shift/lift condition | Rules exist only in `workbook.py` | S7R-6 |
| Filled templates (placeholders per row) | Logic in `workbook.py` | S7R-7 |
| Draft text (OUT-370, net-tuition lines, "more than $X") | Not in the response | S7R-8 |
| View 3 "changed" versus Baseline | Equality of two figures | S7R-9 |
| Merit by band under the DB-14 fallback | No `sw` function | S7R-10 |
| Whisker offsets, chart 4 marker, axis fitting | Geometry and a marker position | S7R-19 |

No finding that the spec asks the browser for differences, ratios, sums or percentages of contract figures.

## 5. Check 5: roadmap section 8 per view

| View | Wireframe | Data contract | Empty and error states | Disclosure review |
|---|---|---|---|---|
| View 2 | Yes (4.1) | Yes; incomplete (S7R-1, S7R-5) | Yes (4.0.8, 4.1) | Yes (4.5) |
| View 3 | Yes (4.2) | Yes; needs G-1 to G-3 | Yes | Yes (4.2 note, 4.5) |
| Lineage panel | No (S7R-15) | Content table with sources | "Not recorded"; errors inherited | 4.5 (generic) |
| Editions list | Yes (4.4) | Yes | Yes | 4.5 (generic) |
| Edition comparison | No (S7R-14) | Partial | Partial | No statement (S7R-14) |
| D5 lever editor | No (S7R-15) | Request and response (5.2) | Error codes only | Not listed |
| Admin pages | No (S7R-15) | Tables only | No | n/a |

## 6. Check 6: testability of section 8

| Item | Testable as written | Note |
|---|---|---|
| 8.1 exporter dump equals `contract.dump` | Yes | Add keys (S7R-5), held extensions (S7R-2) |
| 8.1 exporter refuses build id mismatch | Yes | |
| 8.1 loader round trip, exact | Yes | The synthetic dump has no non-finite values; keep a test for NaN or infinity anyway (`_num` maps NaN to None, not infinity) |
| 8.1 refusals, deny-list scan | Yes | Add S7R-3, S7R-4 refusals |
| 8.2 dashboard equals export | Partly | Self-referential formatter (S7R-17) |
| 8.2 endpoint equals ledger | Same platform yes; across platforms no | Circular tolerance (S7R-17) |
| 8.2 ledger equals Excel | Yes, on the Mac | Reuses test 3 |
| 8.2 identity | Yes | Holds on the synthetic run (section 2) |
| 8.2 PDF equals screen | Yes | Text extraction from `@react-pdf/renderer` output; confirm in D4 |
| 8.3 RLS matrix | Yes | Add functions, column privileges, `aal2`, service credential (S7R-12, S7R-13) |
| 8.4 accessibility | Yes | axe-core thresholds stated |
| 8.5 states and disclosure | Yes | Items 2, 4, 5, 7 of 4.5 are manual; item 5 can be automated (S7R-18) |
| 8.6 D4 walkthrough, D6 sign-off | Judgment | Roadmap asks for an enrollment-team user (S7R-21) |
| 8.6 D5 latency | Partly | No sample size (S7R-18) |
| 4.0.5 FP-01 tick test | Yes | |
| 4.0.6 format test | Yes | Named ranges only (S7R-17) |
| NFR-04 | No test | S7R-16 |

## 7. Check 7: DB-14 to DB-22 against sources and rules

| Decision | Result |
|---|---|
| DB-14 | Conflict with spec 15 item 11 and FR-73 in its fallback, and with S7 4.2's G-2 fallback: S7R-10. The B route itself agrees with the sources |
| DB-15 | No conflict (`CLAUDE.md` amended); hosting scope of the compute host: S7R-11 |
| DB-16 | No conflict |
| DB-17 | No conflict |
| DB-18 | No conflict with a source; S7 6.6's cache rule differs from it (S7R-23) |
| DB-19 | No conflict (FR-55: the three roles see the same fields) |
| DB-20 | Wording conflict with DB-1 and spec 0G item 14: S7R-22 |
| DB-21 | No conflict; the lever labels question is S7R-7 |
| DB-22 | No conflict; FR-77's approximation flag is missing from the contract (S7R-1) |

## 8. Not verified

- Figures against the Mac's environment (Python 3.12, numpy 2.5.4, pandas 3.0.6); only presence, shape and type were used. Timings are from the cloud workspace, not a candidate host.
- A held build (`hold_position_rows` true) and a flagged class range: neither occurs in the synthetic config; S7R-2 and the range rules are read from code.
- An `all_jd` build (continuing revenue, goal under `all_jd`): not run.
- The workbook's printed output: no workbook was written; display rules and footnotes are read from `workbook.py` (working tree with uncommitted 0H edits).
- Prototype README beyond the contract, hold and test rows; the two guides beyond a search for "dashboard".
- Supabase Auth (invite with sign-up disabled, magic links, MFA `aal`), Edge Functions, `pg_cron`, Recharts error bars and `@react-pdf/renderer` capabilities against current documentation.
- Whether any build under `prototypes/scenario_workbook/output/richmond_law/` holds client data: not opened.
