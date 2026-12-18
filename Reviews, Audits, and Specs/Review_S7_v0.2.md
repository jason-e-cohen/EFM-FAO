# Review: Spec S7 v0.2 (EFA + FAO dashboard, D1 focused re-review)

**Date:** December 18, 2026 | **Reviewer:** fresh Claude Code session (dashboard track) | **Spec reviewed:** `Spec_Dashboard_S7_v0.2.md` (working tree, untracked), against v0.1 at `2de8398` | **Findings:** S7R2-1 to S7R2-21 | **For:** Jason Cohen and the dashboard-track advisor

## 0. What was done

Read `CLAUDE.md`; `DECISIONS.md` (the three dashboard-track entries of Dec 17, DB-1 to DB-28; sections 2 to 4); `Reviews, Audits, and Specs/Review_S7_v0.1.md`; `Spec_Dashboard_S7_v0.2.md`; v0.1 from `git show 2de8398` (section structure diffed, sections 2 and 6.4 compared). Read from `prototypes/scenario_workbook/`: `sw/contract.py` (all); `sw/workbook.py` (Summary helpers and guards, sections A to H, section F display copies and strips, net-tuition lines, break-evens, narratives, Definitions, Notes on method, About These Figures, Overview, Charts data and placement, `fit_chart_axes`, the clamp formats); `sw/lo.py` (function list, the clamp in the render); `docs/data_dictionary/dictionary.csv` (scripted queries); `docs/data_dictionary/build_dictionary.py` (`safe_problems`); `tests/test_07_guardrails.py` (vocabulary), `tests/test_03_excel_equals_python.py` (tolerance); `config/synthetic.yaml`; `.gitignore`; methodology section 9; S1 FR-72 to FR-74.

Nothing was run except read-only scripts over `dictionary.csv`, `workbook.py` and the spec text. No ledger run, no workbook built. `workbook.py`, `lo.py` and `dictionary.csv` carry uncommitted 0H edits; this review reads the working tree. Not opened: the Yellow Arrows workbook, `~/client_data/`, any `output/richmond_law` folder. `YA_FIXTURE_PATH` not set. Nothing edited except this report.

## 1. Summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | |
| High | 2 | S7R2-1, S7R2-2 |
| Medium | 7 | S7R2-3 to S7R2-9 |
| Low | 11 | S7R2-10 to S7R2-20 |
| nit | 1 | S7R2-21 (several items) |

The dispositions are mostly applied: 20 of 29 closed, 9 partly closed, none not closed (section 3). The remaining gaps cluster in two places. First, the DB-23 request (section 10). It does not cover About These Figures. It misses several writer rules and printed strings. It does not give the workbook cell behind each printed position, and both parity tests need that cell. It also treats `client_safe` as "printed to the client". The workbook does not use the flag that way. Second, the new security text: there is no path for creating a draft, the `aal2` check sits only in RLS policies (which the server-side functions bypass), and every member can read the what-if cache. No guardrail vocabulary was found in the spec (test 7 pattern run over the full text).

## 2. Findings

| ID | Severity | Section | Finding |
|---|---|---|---|
| S7R2-1 | High | 4.0.3, 6.3 item 8, 10 B and E | The workbook prints rows marked `client_safe = N`; the loader would refuse every edition, or parity fails |
| S7R2-2 | High | 8.2, 10 (tests) | The parity tests read named ranges, which are the unmasked contract cells below the print area, and openpyxl cannot read the 5%/95% text |
| S7R2-3 | Medium | 10 B, D, E | Request misses About These Figures, several printed figures, writer rules, footnotes, chart text and `award_changes` |
| S7R2-4 | Medium | 5.2, 10 G | Appending a draft can change build-wide layout (columns, sections, statement, axes) for published columns; the response returns only the draft's slice |
| S7R2-5 | Medium | 6.1, 6.4, 5.4, 5.5 | `whatif_cache` readable by membership exposes other users' unsaved drafts; the cache key omits the name, which the printed text carries |
| S7R2-6 | Medium | 5.4, 6.1, 8.3 | No defined path or constraints for creating a draft |
| S7R2-7 | Medium | 2, 6.4, 8.3 | `aal2` is checked only in RLS policies; `security definer` functions and the Edge Function bypass them |
| S7R2-8 | Medium | 0.5; DB-25 | DB-25 conflicts with the `CLAUDE.md` rule and methodology section 9 as written |
| S7R2-9 | Medium | 4.0.3, 4.0.7, 8.2; DB-21 | Exported strings name workbook sheets; 8.2 fails by design on reworded positions; no scan for unreworded ones |
| S7R2-10 | Low | 10 (fallback) | "Display masks and text wait" leaves no labels, so the fallback means D4 waits |
| S7R2-11 | Low | 8.2, 7.2 | Tolerance lacks test 3's absolute floor near zero |
| S7R2-12 | Low | 6.4, 7.2 item 8 | A "key for that role only" may mean holding the JWT secret |
| S7R2-13 | Low | 5.1, 5.8 | `ConfigError` text: through `dashboard_text.csv` (5.1) or "the `sw` message" (5.8) |
| S7R2-14 | Low | 5.1a, 5.5 | "A newer Compute cancels the older" conflicts with "one request in flight per user" |
| S7R2-15 | Low | 0.1, 4.1, 4.5 | TypeScript compares settings text, matches scenarios by name, and decides section E collapse from levers |
| S7R2-16 | Low | 5.7, 6.4 | The audit function for client-side events is not constrained |
| S7R2-17 | Low | 5.1a | Wireframe shows a client's class settings |
| S7R2-18 | Low | 6.2 | `.gitignore` does not cover `dashboard/output/` today |
| S7R2-19 | Low | 4.0.3 | `STICKER_LABEL` under chart 6 is text the workbook does not print there |
| S7R2-20 | Low | 10 C | "The other Checks rows a reader needs" is not testable |
| S7R2-21 | nit | various | Small items |

### S7R2-1 (High). Printed rows that are not `client_safe`

**Shown.** `client_safe` is a text-hygiene flag: `build_dictionary.safe_problems` checks `client_label`, `client_definition`, `plain_name` and `description` for code names, review IDs, config keys and numbers. It does not mark what the client workbook prints. The Summary writer prints these rows, which are `client_safe = N` (code reading of `sec_A`, `sec_B`, `sw_yield_be`):

| Row | Name | Where printed |
|---|---|---|
| OUT-041 | `ntr_target` | Summary B (`q_row`) |
| OUT-042 | `ntr_target_effective` | Summary B; chart 2 goal line and its legend name |
| OUT-044 | `continuing_ntr` | Summary B (`q_direct`) |
| OUT-046 | `p_jd_ntr_ge_goal` | Summary B |
| OUT-098 | `breakeven_shift_ntr` (heading) | Summary F, yield break-even table |
| IN-093, IN-098, IN-099, IN-111, IN-144, IN-145 | lever rows | Summary A and B; chart 1 legend (IN-098, IN-099) |

Consequences:
- 6.3 refusal 8 ("a client text row is not marked client-safe by the export") refuses every edition.
- If the dashboard drops those rows instead, 8.2 parity fails.
- Section 10's "also asked" covers only IN-092 to IN-145. Its mapping test covers only client-safe rows. So OUT-044, which is printed and has no contract name, is in neither 10 B nor the test. 4.1 B nevertheless lists `continuing_ntr` as a printed figure.

**Fix.**
- Base refusal 8 and item E's flag on "printed on a client sheet" (the writer's printed list), not on `client_safe`. Alternatively, the workbook track reviews these rows and marks them client-safe.
- Add OUT-041, 042, 044, 046 and 098 to the text request. Add OUT-044 to 10 B.
- Define the mapping test over rows the client sheets print, not over `client_safe` rows.

### S7R2-2 (High). The parity tests read the wrong cells

**Shown.**
- **Named ranges are not printed cells.** The workbook's named ranges (`SUM_*`, `TW_*`, `YS_*`, `PS_*`, `CT_*`) are the contract block below the print area (`sw_contract`, `_contract_block`; `sw_tuition` and the other strips are written with `no_print_reg`). What prints are display copies: section A to E rows via `_row`, `guarded` and `dash_ref`; section F via `f_display` and `copy_cell`; the Overview via `overview_cells`. Those copies apply "--", `range_guard`, `ct_guard`, the comparison guards and the merged hold cell. A contract cell holds a number where the printed cell shows "--".
- **The clamp is not in the cell.** "under 5%" and "over 95%" are conditional formats (`workbook.py` lines 583 to 587; chart data labels at line 4233). The cell's own format is `0%`. openpyxl returns the cached number and does not evaluate conditional formats. The PDF render re-applies the clamp in Python (`lo.py` 1263 to 1267, 1565).
- **Composed text.** The Overview's combined range rows are composed text (`"$x.xxM to $y.yyM"`, `"lo to hi"`). They have no named range.

So 8.2's "workbook's printed text at the same named range and position … read with openpyxl" compares against unmasked values and cannot produce the clamp text. Section 10's test ("items A to F equal what the built synthetic workbook prints at the same positions") has the same gap.

**Fix.**
- Item D (or a new item H) carries, for every printed position, the workbook cell that prints it (sheet and cell, from the writer's own maps).
- The reference text is read from that cell: the cached value through its number format. The clamp and conditional number formats come either from a rendering that applies them (LibreOffice "as shown" export, to be confirmed) or from item D's mask, stated as such.
- State which applies in 8.2 and in the section 10 test.

### S7R2-3 (Medium). What the section 10 request misses

**Shown** (code reading of `w_about`, `w_overview`, `sec_A` to `sec_H`, `sec_F`, `sw_pool_be`, `sw_notes` and `w_charts`):

| Kind | Missing from section 10 (and 4.1 or 4.3 where noted) |
|---|---|
| About These Figures (a client sheet; not named in 10 B or E) | Case ratios in words (`ratio_words` from the slopes); the variation percentage (OUT-379, from `s`); the plausible-span sentence (OUT-334); the target-outside sentences (OUT-370; 4.1's state depends on them); scenario lines with the root text (OUT-371) and "--" plus legend for a missing description |
| Printed figures, no contract name | OUT-025 `pct_expected_below` (held name, printed in H); OUT-044 (S7R2-1); OUT-041; the growth-to-date row above the pool table (OUT-110: growth or "not set", as-of date or `POOL_YTD_NO_DATE`, nearest multiple); the tuition what-if's extra row (OUT-082 text); OUT-028 band text (`band_words` in Excel); OUT-052 members label per scenario; OUT-063 status text; the Overview's combined range rows |
| Writer rules not in D | `no_incentive_guard` and `comparison_guard` (section E). Overview row selection: D only with a segment, E only when some scenario has an incentive, OUT-009/010/039/040 replaced by combined rows. Tier and order per row instance (`row_tier`, `row_sort_key`; technical rows moved to H under "from section" subheads). The pool-strip marker shown only in its row, blank elsewhere, not "--". `NOT_USED` rows under the entering basis. Statement pieces per printed block (`labline_text` arguments differ by section; `has_segment_figures`) |
| Chart rules not in F | Chances chart outcomes: OUT-043 only with a goal, OUT-061 only with a segment goal, held medians left out; outcome and scenario order (R51-09). Goal line only with a goal. `chart_axis_note` appended when the axis does not start at zero. Chart 5 only in live builds with a class table. Legend entries deleted (FP-04) |
| Text not in E's list or "also asked" | Chart titles, notes, axis titles and legend names. Footnotes under the net-tuition lines and the yield break-even table. The pool break-even note (`be_note`, literal). Notes on method literal headings and entries (Net margin, Priority segment, Incentive figures, Award distribution, Mean, Projected, Range kind). "not set". The "Scenario" column header |
| View 3 data | `ledger.award_changes` (4.2's marker) is in no item; `compute()` holds it and `dump` drops it |

**Fix.** Enumerate items D and E by client sheet: About These Figures; Overview; Summary A to H with Scenario Descriptions, Definitions and Notes on method; Charts. Add the rows above to B, chart composition to F, and `award_changes` to A or B. Widen the "also asked" footnote list. Name About These Figures in B's scope sentence.

### S7R2-4 (Medium). Drafts can change the build-wide layout

**Shown.** Several printed decisions depend on every scenario in the run:
- `band_cut_in_build` decides the class table's columns for all scenarios.
- `overview_rows` and section E presence depend on whether any scenario has an incentive.
- The What-If statement piece depends on any scenario setting a shift or lift.
- `fit_chart_axes` fits over every scenario.

A draft with an incentive, or one that cuts a new band, changes the layout of the published columns. 5.2 returns "the draft's slice" plus `axes` and `statement_flags` only.

**Fix.** The response carries the run's build-wide layout: visible columns, sections and rows, statement, axes. The view re-renders published columns under it. Alternatively, the export function takes "layout from the edition" for drafts, and the spec says which. 8.2 identity adds: an unedited draft leaves the layout unchanged, and a draft that cuts a new band adds that column for every scenario (or does not, per the choice).

### S7R2-5 (Medium). The what-if cache exposes drafts

**Shown.** 6.1 gives `whatif_cache` "Select by membership". The cached `result` is the 5.2 response, which includes `scenario.name`, `levers`, `cell_levers` and printed text filled with the draft's name. 5.4 limits a draft to its author, and section 2 bars analysts from other users' unsaved drafts. Also, `request_hash` (5.5) excludes name and description. A second draft with the same levers but another name gets the first draft's cached text and name.

**Fix.** No client or analyst `select` on `whatif_cache`; the service reads it through its function. Cache only figures and layout keyed by `request_hash`, and fill name-bearing text per request, or include name and description in the hash.

### S7R2-6 (Medium). Creating a draft

**Shown.** v0.1 gave clients `insert` on their own drafts. v0.2 constrains updates and status changes (5.4) but says nothing about `insert`. A direct insert could set `status = 'saved'` or `'adopted'`, another `author`, any `version`, or an `edition_id` that is staged or withdrawn. 8.3 tests only direct changes.

**Fix.** Create drafts through a `security definer` function (author `auth.uid()`, status `draft`, version 1, edition published and unexpired, institution taken from the edition), or an insert policy with those checks. Add both cases to 8.3.

### S7R2-7 (Medium). Second factor outside RLS

**Shown.** Section 2 and 6.4 enforce `aal2` "in every policy". Publish, withdraw, adopt, the sign-off record and invites run in `security definer` functions or an Edge Function with the service key, and neither is subject to RLS policies. 6.4 says those functions "check the caller's role", not the assurance level. So an analyst or admin session at `aal1` (password only) could still call publish, withdraw or invite. 8.3 lists "analyst with and without `aal2`" and "admin", but not admin without `aal2`.

**Fix.**
- Every Frankel-only function and the Edge Function check `aal2` from the JWT as well as the role.
- 8.3 adds admin without `aal2`, and each function called at `aal1`.
- State how the loader's read-back "under an analyst JWT" (6.3) obtains `aal2` from a script on the Mac. Not verified whether this is practical.

### S7R2-8 (Medium). DB-25 against the rule text

**Shown.** Rule 0.5 and DB-25 exempt the synthetic demo from the default small-cell rule when shown to prospects. `CLAUDE.md` (Rules: "public and marketing material always uses the default rule … confirmed Dec 17, O43 closed, DB-7") and methodology section 9 ("Always the default rule … whatever the client elects", `02_methodology_v2.8.md` line 633) still say otherwise. The Dec 17 evening entry lists only the `CLAUDE.md` file map as changed. DB-7 recorded Cat's confirmation of the rule as written. The reasoning (no real students, PP-02) is sound; this finding is about the rule text, not the decision.

**Fix.** Add the exception to `CLAUDE.md` Rules (as the other exceptions are written) and a note in methodology section 9. Tell Cat, since DB-7 recorded her confirmation of the unamended rule.

### S7R2-9 (Medium). Strings that name workbook sheets

**Shown.** Exported text names sheets:
- OUT-336 "Set by the client on the What-If sheet …"
- OUT-378 "… set on the What-If sheet."
- OUT-012 definition "(Inputs for Baseline; … What-If sheet)"
- OUT-015 definition "set on Inputs"
- OUT-349 "Summary section G has …"
- The class-table footnote "(Trim sheet)" and the yield-strip footnote "Checks counts …"

DB-21 and 4.0.2 reword such strings in `dashboard_text.csv`. 8.2 compares every position with the workbook's text, so reworded positions fail by design. No test finds a sheet reference that was not reworded; test 35's rules cover code names, keys, IDs, paths and documents, not sheet names.

**Fix.** Item E flags each string that names a sheet, or `dashboard_text.csv`'s `adapts` column is the list. 8.2 compares adapted positions with `dashboard_text.csv`. Add a scan that no rendered client string names a workbook sheet (What-If, Inputs, Checks, Trim, Ledger, Distribution, "Summary section", "section H").

### S7R2-10 (Low). The fallback cannot render

**Shown.** Section 10's fallback says "display masks and text wait". Rule 0.2 and 4.0.3 take every label from the export's printed layer, so without item E no view has labels.

**Fix.** State that the fallback means D4 waits for items D and E. Or allow a text fallback with a test against the workbook's printed text (S7R2-2).

### S7R2-11 (Low). Tolerance near zero

**Shown.** 8.2 fixes "exact for integers and text, 1e-6 relative otherwise". Test 3 uses "1e-6 relative (1e-9 absolute near zero)". Many figures are zero by construction: Baseline's `ntr_change_vs_baseline`, and incentive rows without an incentive. A relative rule there demands exact equality across platforms. Text that embeds formatted figures ("more than $X", the net-tuition sentences) can also differ across platforms at a rounding boundary.

**Fix.** Adopt test 3's rule. For text, keep exact comparison, but report any difference with its underlying figures.

### S7R2-12 (Low). The role-limited credential

**Suspected** (not checked against Supabase documentation). Supabase's API keys are anon and service role. A key "for that role only" (6.4) most likely means a JWT minted with the project's JWT secret, and that secret can also mint service-role tokens.

**Fix.** 7.2 item 8 rules out holding the JWT secret on the host. Prefer a Postgres login role with `EXECUTE` on the named functions only, connected through the pooler, or a scoped key if the platform offers one.

### S7R2-13 (Low). Validation messages

**Shown.** 5.1: a `ConfigError` "returns as plain-language text through `dashboard_text.csv`". 5.8: "422 with the `sw` message". `sw` messages are analyst text and can name config keys.

**Fix.** Ask the workbook track for an error code per `ConfigError`, mapped in `dashboard_text.csv`, and run the test 35 scan over every 422 message.

### S7R2-14 (Low). Cancel versus in-flight limit

**Shown.** 5.1a: "a newer Compute cancels the older request". 5.5: one request in flight per user. A browser abort does not stop the server, so the newer request meets the limit (429).

**Fix.** The newer request replaces the in-flight record server-side. Or the browser waits for the older request to finish.

### S7R2-15 (Low). Logic left in TypeScript

**Shown.**
- 4.5 shows a settings row "when the two editions' printed setting text differs" and matches scenarios by name. Rule 0.1 bans "equality flags between figures" in TypeScript; judgment call 12 (4.5) covers the row but rule 0.1 does not.
- 4.1's "section E collapses to 'No scenario in this edition has an incentive.'" needs a test on lever values in TypeScript, which 4.0.2 avoids for statement flags. It is also not the workbook's behavior: the Summary prints E with "--", and only the Overview drops it.

**Fix.** Rule 0.1 states that comparing two editions' printed text is presentation. The export carries a "has incentive" flag, or the dashboard follows the Overview and Summary rules from item D.

### S7R2-16 (Low). Audit function scope

**Shown.** 5.7: "a client-side event (PDF export) calls a function that records it". Unconstrained, a client could write arbitrary audit rows.

**Fix.** The function sets `user_id = auth.uid()` and takes the institution from the membership and the action from a closed list (PDF export only for client roles). `details` is limited to view and edition ids. Add to 8.3.

### S7R2-17 (Low). Client values in a wireframe

**Shown.** 5.1a shows "Class cap [150] Acceptable range [130]-[148]". Those are a client's stated settings (`CLAUDE.md`, working rule 2, BR-1). The spec header says "no client value appears here". The synthetic config has cap 140 and range 132 to 140 (`config/synthetic.yaml` lines 43 to 45).

**Fix.** Use the synthetic values or placeholders.

### S7R2-18 (Low). `.gitignore`

**Shown.** 6.2 says `dashboard/output/` is covered by `.gitignore`. Today `.gitignore` covers `efa_fao/outputs/` and `prototypes/scenario_workbook/output/` only.

**Fix.** Write "which D3 adds to `.gitignore`", with a `git check-ignore` test.

### S7R2-19 (Low). Sticker-price line under chart 6

**Shown.** 4.0.3 prints `STICKER_LABEL` under chart 6. The workbook's chart 6 note (OUT-347) does not carry it; it is printed under the tuition what-if table only. The dashboard would print a string that the export, as item E defines it, does not carry.

**Fix.** Take it from `dashboard_text.csv`, or ask the workbook track to add it to the chart 6 note (FR-74: "every tuition output").

### S7R2-20 (Low). Checks list

**Shown.** Item C: "and the other Checks rows a reader needs". No test can check that.

**Fix.** Name the rows, or write "every Checks row the client workbook prints, with its status text".

### S7R2-21 (nit)

- 8.2 "For one synthetic build … views 2, 3 and 4.5": view 4.5 needs two builds.
- 4.0.4's flagged-range bullet omits the class table's below-range column (`ct_guard` adds `range_guard`); the mask comes from Python anyway.
- 6.2 "through `contract.is_held`": the strips use `held_strip_col`.
- 6.5 "a few thousand values": cell-level figures add about cells x scenarios x cases x 5 (about 6,750 at 90 cells, 5 scenarios).
- Dropped from v0.1 without a disposition: the app-level small-cell refusal (v0.1 6.4) and "`gate_approver` is not a dashboard role" (v0.1 section 2).
- Client RLS on `editions` should test `visible_until` directly, not wait for the daily job.
- 4.7 item 7 (no other fixture-derived scenario) is an attestation; record it in `edition_lineage` at load.
- 5.3 sets no sample for the cold-start p95.
- Memberships are "select own row", so "Saved by {name}" needs the author's display name on the draft row or a view.

## 3. Per-finding verdicts (S7R-1 to S7R-29)

| ID | Verdict | Note |
|---|---|---|
| S7R-1 | Partly closed | List applied in 4.1 and 10 B. Missing: OUT-044 (in 4.1 B, not 10 B), OUT-025, the growth-to-date row, About These Figures; the list was filtered by `client_safe` (S7R2-1, S7R2-3) |
| S7R-2 | Closed | 4.0.4, 6.2, 8.1. Verification depends on S7R2-2 |
| S7R-3 | Closed | 6.1, 6.3 item 5, 8.1 |
| S7R-4 | Closed | 6.2, 6.3 item 10, 8.1. `.gitignore` claim: S7R2-18 |
| S7R-5 | Closed | 6.2, 10 A, 8.1 |
| S7R-6 | Partly closed | Route B stated; rules missing from D (S7R2-3); the clamp and masked cells cannot be read as 8.2 says (S7R2-2) |
| S7R-7 | Partly closed | `STICKER_LABEL` placed; footnote list incomplete (S7R2-3); printed rows marked not client-safe (S7R2-1); sheet names (S7R2-9); chart 6 (S7R2-19) |
| S7R-8 | Closed | Printed slice and three hashes. New: cache sharing (S7R2-5), draft layout (S7R2-4) |
| S7R-9 | Partly closed | Default and marker wording applied; `award_changes` is not in the request (S7R2-3) |
| S7R-10 | Closed | Fallback conditioned; 4.2 governs G-2. Text fallback: S7R2-10 |
| S7R-11 | Closed | 6.4, 7.1, 7.2 item 11, 8.6 D2; DB-26 |
| S7R-12 | Closed | 6.4, 8.3, 7.2 item 8. Credential mechanism: S7R2-12 |
| S7R-13 | Partly closed | Draft creation (S7R2-6), `aal2` in functions (S7R2-7), audit function scope (S7R2-16) |
| S7R-14 | Closed | 4.5 has wireframe, contract, states and statement. TypeScript comparison: S7R2-15 |
| S7R-15 | Closed | 4.3, 4.6, 5.1a |
| S7R-16 | Closed | 4.0.9, 8.5 |
| S7R-17 | Partly closed | (a) fixed but no absolute floor (S7R2-11); (b) reads named ranges and cannot get the clamp (S7R2-2) |
| S7R-18 | Closed | Latency sample, jobs, statement test, audit timing, MFA and invite tests, limit store. Cold-start sample: nit |
| S7R-19 | Closed | 0.1, 4.0.5, 10 F |
| S7R-20 | Closed | 3.6, 7.1, 7.2 item 7 |
| S7R-21 | Closed | 8.6, DB-24 |
| S7R-22 | Closed | DB-28; 10 "also asked" |
| S7R-23 | Closed | `institution_id` and both deletion rules. New exposure: S7R2-5 |
| S7R-24 | Closed | `edition_lineage`, no client policy |
| S7R-25 | Closed | 3.2 |
| S7R-26 | Closed | 1, 4.2, 9 |
| S7R-27 | Closed | 0.6, 4.7 item 7, 6.2, 8.1 |
| S7R-28 | Partly closed | Applied in 0.5; the rule text in `CLAUDE.md` and methodology section 9 is unchanged (S7R2-8) |
| S7R-29 | Closed | 4.0.5, 4.0.6, 5.1, 6.2, 6.3 item 7, 9 |

Closed 20; partly closed 9; not closed 0.

## 4. Check 3: security model (2, 5.4, 5.7, 6.1, 6.4, 8.3)

| What a client role can still do, or a gap | Finding |
|---|---|
| Read other users' unsaved drafts (levers, name) through `whatif_cache` | S7R2-5 |
| Insert a draft as saved or adopted, as another author, or against a staged or withdrawn edition | S7R2-6 |
| Write arbitrary audit rows through the client-event function | S7R2-16 |
| Frankel role at `aal1` publishes, withdraws, adopts or invites through functions | S7R2-7 |
| Host credential broader than intended (JWT secret) | S7R2-12 (suspected) |

No contradiction found between 2, 5.4, 6.1 and 6.4 beyond these. Clients have no select on `edition_inputs`, `edition_lineage` or `audit_log`; edition tables have no client writes; invites run server-side; the browser holds the anon key only.

## 5. Check 4: the new views

| View | Wireframe | Data contract | Empty and error states | Disclosure review | Computed or composed outside Python |
|---|---|---|---|---|---|
| 4.5 Edition comparison | Yes | Yes (Overview headline positions; settings) | Yes | 4.7; statement combined | Settings-text comparison and name matching (S7R2-15) |
| 4.6 Admin pages | Yes | Tables (6.1) | Yes | 4.7 | None |
| 5.1a Lever editor | Yes (client values: S7R2-17) | 5.1, 5.2 | Yes | 4.7 | "Cancel older" against the limit (S7R2-14) |
| 4.0.9 Ranges rule | n/a | n/a | n/a | n/a | None; test in 8.5 |
| 4.1 (changed) | Yes | Yes (gaps: S7R2-1, S7R2-3) | Yes | Yes | Section E collapse from levers (S7R2-15) |

## 6. Check 5: testability of the new criteria in section 8

| Criterion | Testable as written | Note |
|---|---|---|
| 8.1 keys match shapes; strip keys equal `strip_rows` | Yes | |
| 8.1 held synthetic export | Yes | Needs a held synthetic build (as test 27) |
| 8.1 wrapper refuses reproduce, never imports `sw.reproduce` | Yes | Import check by static scan |
| 8.1 crafted refusals incl. `client_id`, project, in-repository path | Yes | |
| 8.1 messages carry no values | Yes | |
| 8.2 dashboard equals workbook | No | Named ranges are not the printed cells; clamp not readable (S7R2-2); sheet-name rewording (S7R2-9); 4.5 needs two builds (nit) |
| 8.2 endpoint equals ledger, fixed tolerance | Partly | No absolute floor (S7R2-11) |
| 8.2 ledger equals Excel for drafts | Yes | Reuses test 3 on the Mac |
| 8.2 identity | Yes | Add layout invariance (S7R2-4) |
| 8.3 matrix with `aal2`, service credential, draft and audit protections | Partly | Draft insert, admin at `aal1`, functions at `aal1` missing (S7R2-6, S7R2-7) |
| 8.5 4.0.9 walk | Yes, once figures and blocks carry data attributes | Define the attributes with 8.2's |
| 5.3 latency sample | Warm yes; cold start no | nit |
| 6.6 jobs "with the clock moved" | Yes, if the job takes an as-of date | Postgres `now()` cannot be moved simply; not verified |
| 4.7 item 7 | Attestation only | nit |
| Section 10 test "items A to F equal the printed workbook" | No, as for 8.2 | S7R2-2 |

## 7. Check 6: other new problems

- Citations checked and correct: OUT-326 to 330, OUT-333, OUT-334, OUT-336, OUT-363, OUT-370, OUT-371, OUT-374 to 379 against `dictionary.csv`. OUT-335 does not exist (4.3 cites "OUT-333 to OUT-336"; harmless as a range). The 6.2 size figures match `Review_S7_v0.1.md` section 2. 5.3 "about 0.2 s" matches the review (0.10 s plus 0.08 s).
- Guardrail vocabulary: none in the spec (test 7's pattern over the full text). Protected-attribute words: none in `dictionary.csv`, `labels.py` or `narrative.py`, so 6.3 refusal 7's text scan should not fire on legitimate text.
- Client values: S7R2-17 only. The 4.2 wireframe values (GPA 3.83, bands 167-169 and 170 or higher) match the synthetic config.
- DB-14 to DB-28 against sources: only DB-25 conflicts with a source as written (S7R2-8).

## 8. Not verified

- Nothing was run against the ledger or a built workbook. The printed-row inventory (S7R2-1, S7R2-3) comes from reading `workbook.py` and from scripted scans of literal row ids in its client-sheet writers. Rows printed through computed ids may be missed. A dry pass of `Book` listing `self.printed`, `overview_cells` and `srow` on a synthetic run would confirm the list.
- `workbook.py`, `lo.py` and `dictionary.csv` were read with uncommitted 0H edits; line numbers refer to the working tree.
- Whether LibreOffice's "as shown" export applies conditional number formats (S7R2-2 fix).
- Supabase specifics: keys for custom roles, `aal` in `security definer` functions and Edge Functions, column privileges on insert, `pg_cron` testing (S7R2-6, S7R2-7, S7R2-12). Not checked against current documentation.
- A held, flagged-range or `all_jd` build: not run. The `NOT_USED` rows and the flagged-range masks are read from code.
- The Checks, Distribution and What-If sheets were read only where views 2 and 3 depend on them. History, Response, Ledger and Trim were not reviewed.
- Roadmap section 8 and workbook spec sections 0 to 0H and 15 were not re-read; this review relies on the v0.1 review's reading of them.
