# Spec S7 v0.1: EFA + FAO dashboard (scenario evaluator, policy grid, lineage, editions)

**Date:** December 17, 2026 | **Owner and sign-off:** Jason Cohen | **Status:** draft v0.1 for review (D1). Not signed off. Open decisions DB-OD-5 to DB-OD-13 accepted by Jason on Dec 17 as recommended (DB-14 to DB-22; section 11). | **Author:** dashboard-track advisor session | **Reads with:** `CLAUDE.md`; `DECISIONS.md` (DB-1 to DB-22); `Reviews, Audits, and Specs/Handoff_Dashboard_Kickoff_Dec17.md`; `03_technical_roadmap_v2.8.md` sections 1, 4, 5 and 8; `Prototype_Spec_Scenario_Workbook_v0.6.md` sections 0 to 0H, 2 and 15; `02_methodology_v2.8.md` sections 5, 6, 9 and Appendix F; `Reviews, Audits, and Specs/S1_Requirements_and_User_Stories.md` (FR-55, FR-61, FR-71 to FR-80, NFR-01, NFR-04).

Generic throughout: no client value appears here. Where a client is named it is only to cite a decision. Change tags for later versions: **[S7 v0.n, ID]**. Review findings will be **S7R-n**. Open questions for Jason are **DB-OD-n** (section 11; DB-OD-1, 3 and 4 closed Dec 17 as DB-12, DB-8 and DB-13; DB-OD-5 to 13 closed Dec 17 as DB-14 to DB-22; DB-OD-2 stays open until D2).

---

## 0. Rules that bind this spec

1. **One evaluator (DB-2; spec v0.6 section 15 item 1; FR-73).** The dashboard never computes a figure. Option A reads a build's exported contract. Option C sends lever edits to a Python service that runs the same `sw/` ledger. No browser re-implementation, no derived figures in TypeScript (differences, ratios, sums and percentages of contract figures included). Formatting a figure for display is not computing it (section 4.0.6).
2. **No recommendation.** The evaluator scores scenarios the client writes and recommends nothing. No view ranks, highlights a "best" scenario, or uses guardrail vocabulary (exceptional, anomalous, out of bounds, recommended). The workbook's test 7 vocabulary list applies to every client string on the dashboard.
3. **Aggregates only (NFR-01; DECISIONS section 2).** No student-level field ever reaches Supabase, the compute service, the browser or a PDF. Cell aggregates are allowed (DB-12).
4. **Small cells.** The prototype implements no suppression (spec 0F, PP-02). The dashboard refuses any edition, tenant or institution whose `small_cell_policy` is not `none`, and requires a stored sign-off record for `none` (FR-76). Suppression is out of scope until it exists in `sw/`.
5. **Client data (BR-10 as extended by DB-12; DB-4).** Synthetic data only until D6. Source files never leave Jason's Mac. Reproduce-mode builds (which carry Yellow Arrows fixture values) are never exported or loaded. Scenario 4 reaches Supabase only as the run-time scenario file's levers and the ledger's outputs, for the client's named roles. No client figure appears in this spec, in git, in a log line, in an advisor chat or in a web search.
6. **Code ownership (handoff section 5).** The dashboard imports `prototypes/scenario_workbook/sw/` and never edits it. Anything needed in `sw/`, the contract or `dictionary.csv` is a request to the workbook track through Jason (section 10).
7. **Protected attributes** never appear in any table, view, request or export.
8. **Closed decisions** in `DECISIONS.md` section 2 stay closed.

---

## 1. Purpose and scope

**Purpose.** Give a client's named roles an authenticated web view of the same scenario results the Excel workbook delivers: published, dated editions first (A), then live what-ifs computed by the ledger (C). It lets the client look at and test the scenarios it writes. It does not replace the workbook or the policy document.

**In v1 (DB-1, DB-2, DB-11):**

| Item | Phase |
|---|---|
| View 2, scenario evaluator: Overview-style headline table, Summary sections A to H, the what-if tables (section F), charts 1 to 7 | D4 (A) |
| View 3, policy grid: award by fine-matrix cell for each scenario beside Baseline, step sizes, projected yield by cell (needs G-2, section 10), chart 8 | D4 (A) |
| Method and lineage panel, linked from every view | D4 (A) |
| Editions list, edition selector, side-by-side comparison of two editions | D4 (A) |
| PDF export of a view (client-side) | D4 |
| Live what-ifs: edit What-If levers, compute through the service, drafts, saved scenarios (DB-8), audit log | D5 (C) |

**Out of v1:** views 1 (funnel and pacing), 4 (market context) and 5 (equity audit), which need the estimation pipeline (DB-1); any recommendation or optimized grid; the goal-seek helper, multi-year and trajectory views (deferred); student-level data in any form; editing of Inputs-sheet settings (response slopes, year-to-year variation, need total, percentile targets, bands); per-state or finer geography; CSV or Excel download from the dashboard (judgment call, section 9); small-cell suppression; Windows-specific checks (no workbook is produced here).

---

## 2. Users and roles

Roles extend the schema enum (`efa_fao/sql/schema.sql` lacks `aid_office`; FR-61 notes this). One membership per user per institution.

| Role | Who | Sees | May do |
|---|---|---|---|
| `enrollment_team` | Client, named | Published, unexpired editions of its institution; every view, small cells included (policy `none` with sign-off); its own drafts; its institution's saved scenarios | Select and compare editions; export a view to PDF; (D5) create drafts, run what-ifs, save, rename, archive its own saved scenarios |
| `leadership` | Client, named | As `enrollment_team` | As `enrollment_team` (DB-19) |
| `aid_office` | Client, named | As `enrollment_team` | As `enrollment_team` (DB-19) |
| `analyst` | Frankel | Every edition of institutions it is a member of, including staged ones; every saved scenario; not other users' unsaved drafts | Load (through the loader on the Mac), publish, withdraw editions; adopt a saved scenario for the next build (section 5.6); run what-ifs |
| `admin` | Frankel (Jason, or whom he names) | As `analyst`, plus memberships and the audit log | Invite and remove accounts, set roles, record the small-cell sign-off |

`gate_approver` (S1) is not a dashboard role. Accounts are invite-only, about 3 to 5 named client users per institution (DB-9). Public sign-up is off. A new auth user without a membership row sees nothing (no default role). The 509 shell's `handle_new_user` trigger, which gives every new user the `analyst` role, is not carried over (section 6.4).

The three client roles see the same fields (FR-55 acceptance: "RLS test shows the same fine-matrix and small-cell fields to the three roles"). Role differences are in what each may do, not what each may see.

---

## 3. Editions

**3.1 Definition.** An edition is one published live-mode build: one `build_id` (the workbook's, `sw/build.py`), with its preparation date (`--prepared`, spec 0G item 14) and, where set, its applications-to-date date. The dashboard edition and the workbook of the same build id show the same figures. A reproduce-mode build is never an edition.

**3.2 Cadence and identity (DB-10).** Weekly or every two weeks during the cycle. One edition per build id per institution; the loader refuses a second load of the same build id. A weekly refresh normally changes the local config (for example applications to date) and so the build id.

**3.3 Lifecycle.**

| Status | Set by | Client roles see it |
|---|---|---|
| `staged` | Loader (Mac) after every check passes | No |
| `published` | Analyst, in the app (function `publish_edition`) | Yes, until `visible_until` |
| `withdrawn` | Analyst, with a reason | No; the editions list shows "Withdrawn on {date}" to analysts only |
| `expired` | Daily job when `visible_until` passes | No |

`visible_until` = the earlier of the cycle end date (set by the analyst at publish; default none) and `published_at` + 365 days (DB-10). Deletion after expiry: section 6.6 (DB-18).

**3.4 Default edition.** The newest published edition. A banner on any older edition: "A newer edition, prepared {date}, is available." with a link.

**3.5 Listing.** Section 4.4.

**3.6 Comparing two editions.** Side by side, the headline rows (Overview rows, sections A to E) of scenarios matched by name, in two adjacent column groups, each under its own date line. Scenarios present in only one edition show "--" in the other. No difference column: a difference is a computed figure, so v1 shows the two values only (judgment call; what would change it: if Jason wants differences, the loader computes them in Python at publish time against the previous edition, stores them as a contract-like range, and a test checks them). `DECISIONS.md` section 3 defers edition-to-edition comparison of workbooks; this item is the dashboard's and is in the handoff's D4 scope, so it is kept at this minimal form (DB-20).

**3.7 Code and text versions.** Each edition stores its `code_hash` and a snapshot of the client text it was built with (section 6.2), so an older edition keeps its own wording. Live what-ifs (section 5) run only on an edition whose `code_hash` equals the deployed compute service's; older editions are read-only, with the line "Live what-ifs are available on the newest edition." (judgment call; what would change it: a need to run what-ifs on an older edition, which would mean deploying one compute service per code hash).

---

## 4. Views

### 4.0 Shared page frame and rules

**4.0.1 Frame (every view).**
```
+--------------------------------------------------------------------------------+
| [Frankel mark]  {Institution name}          Edition: [Prepared {date} v]  [user]|
|  Scenario evaluator | Policy grid | Editions                Method and lineage >|
+--------------------------------------------------------------------------------+
| {View title}                                                                    |
| Prepared {Month D, YYYY} | Applications to date as of {date}   (date line)     |
| {Plain-language statement for this view, one grey line}                        |
| -- not applicable to this scenario   (legend, once per view)                  |
| [banner if any: newer edition / draft results / edition expiring]              |
| ...view body...                                                                |
| footer: Confidential: prepared for {institution}'s named roles. page help link |
+--------------------------------------------------------------------------------+
```
Frankel branding (DB-9) for chrome only; chart colors follow 4.0.5.

**4.0.2 Plain-language statement (spec 0G item 13; `CLAUDE.md` label rule).** One line per view, under the date line, assembled from the dictionary pieces that apply to what the view shows:

| Piece (dictionary id) | Shown when |
|---|---|
| OUT-374 response sentence | Always on views 2 and 3 and on any draft result |
| OUT-375 swings and admit plan | The view shows a chance or a likely range (view 2; view 3 only if it shows projected yield ranges) |
| OUT-376 or OUT-377 segment | Segment figures appear; which one by the edition's `segment.share_source` |
| OUT-378 What-If sentence (dashboard wording, 4.0.7) | Any scenario on the page sets a yield shift or an application lift |

The analyst labels (`RESPONSE_LABEL` verbatim, the variation label, `ASSUMPTION_LABEL`, the segment labels) appear in the lineage panel's Notes on method, never repeated under each chart or table.

**4.0.3 Client text.** Every client-visible figure label, definition, section, order and tier comes from the edition's snapshot of `dictionary.csv` (`client_safe = Y` rows), with templates filled by `sw/dictionary.py` at export (section 6.2), so the dashboard does not re-implement template logic. Bold runs (`**...**`) render as bold. Code names, config keys, decision IDs, file paths and internal document names never appear on a client page (spec 0B CP-2; R51-07; PP-12).

**4.0.4 Values left out, held, flagged.**
- "--" for any value left out on purpose, with the legend once per view; screen readers read "not applicable".
- Held figures (`hold_position_rows`): the contract dump already carries `labels.HOLD_POSITION` text ("held until the LSAT basis is confirmed") in place of every held value; the view prints that text, and no held series is drawn (CP-5).
- Flagged class ranges (spec 15 item 12): when the edition's class-range check for a scenario is not OK, the chances within and below the range print "--" for that scenario, whatever the contract range holds. Needs the check status in the export (G-3).
- Probabilities beyond 5% and 95% print "under 5%" and "over 95%" (methodology section 5 labels).
- Text values that the contract carries in numeric positions (no goal, break-even notes, incentive validity sentence, "more than $X") print as text.

**4.0.5 Chart rules** (CP-5 as amended by 0E item 5, 0G item 12, 0H items 1 to 8). Recharts (the shell's library) in the browser; SVG primitives in the PDF (section 9).
- Each title states the question it answers (the workbook's titles, from the dictionary). X and Y axis titles with units.
- One color per scenario, the same in every chart and the same as the workbook: the export carries each scenario's color from `sw/charts.py` (Okabe-Ito, Baseline grey). No red-green coding of good and bad; no 3D; no pie charts.
- Class and revenue by scenario: dot-and-whisker (expected value as a dot, likely range (90%) as a whisker) on a fitted axis, with cap, target and goal as reference lines named in the legend (FP-04).
- Chance chart: 0 to 100%, data labels with the "under 5%" / "over 95%" rule; a chance that does not apply is omitted (N45); legend in bar order; held medians not drawn.
- Line charts (pool, yield, tuition, smaller class): value axis fitted to the plotted values with a small margin, zero not forced, five to eight gridlines on readable steps; every gridline label equals its value (FP-01); the smaller-class chart keeps one axis across scenarios (FP-06); the tuition chart's x ticks at the tuition grid's steps (FP-07).
- Bars (merit by score band, chart 8) start at zero.
- A 90% outcome range and the Low and High cases are never drawn as one range (methodology section 6, range kinds). Middle case throughout charts.
- Every chart has a "Show the figures" table with the same values (accessibility, 8.4) and a one-to-two-sentence note from the dictionary (0E item 5).
- Axis fitting and gridline steps are display logic in TypeScript; they choose ticks, not figures. A unit test applies the FP-01 rule (every tick label equals its value under the axis's format).

**4.0.6 Formatting.** One formatting module maps each contract range to a format by the dictionary `unit` and the workbook's number formats (P2-05: counts `#,##0`, dollars `$#,##0`, scores `0`; probabilities as whole percents with the 5% and 95% rule; discount rate as a percent with one decimal). Rounding only; no arithmetic. A test checks each contract range's format against the workbook's number format for the same named range.

**4.0.7 Dashboard-only text.** A few dictionary strings name workbook sheets ("set on the What-If sheet"). The dashboard needs its own wording for those and for its UI strings (view names, buttons, states, banners). They live in `dashboard/app/src/text/dashboard_text.csv`, owned by the dashboard track, one row per string with an `adapts` column naming the dictionary id it rewords where there is one; Jason reviews it as he reviewed the workbook labels (DB-21).

**4.0.8 Common states.**

| State | Behavior |
|---|---|
| No membership | "Your account has no access yet. Contact {Frankel contact}." No institution data loaded |
| No published edition | "No edition has been published yet." Analysts also see staged editions |
| Loading | Skeleton rows; no partial figures. An edition loads all-or-nothing |
| Load error | "This edition could not be loaded. Try again." with a retry; the error id, never a figure, goes to the log |
| Expired or withdrawn edition requested by link | "This edition is no longer available." Link to the newest |
| Older edition | Banner 3.4 |
| Draft results shown (D5) | Banner "Draft: computed {time} on the edition prepared {date}; not part of a published edition." |
| Session expired | Return to login; unsaved draft edits kept in memory until the page closes |

### 4.1 View 2: scenario evaluator

**Purpose.** Show each scenario's class, revenue and aid, academic profile, priority segment and incentive with their ranges and chances, the what-if tables and the charts, as the workbook's Overview, Summary and Charts do (roadmap section 4 view 2; FR-55).

**Wireframe.**
```
Scenario evaluator
Prepared ... | statement | legend
[Scenarios: (x) Baseline (x) S1 (x) S2 ...]   [Case: Middle | Less responsive | More responsive]
+-------------------------------------------------------------------------------+
| At a glance (Overview headline rows, sections A to E)                         |
|                       | Baseline | S1 | S2 | ... | What this means             |
| A Class size          |          |    |    |     |                             |
|   Expected class      |   ...    |    |    |     | {client_definition}         |
|   Likely range (90%)  | lo - hi  |    |    |     |                             |
|   Chance above cap    |          |    |    |     |                             |
|   ...                                                                         |
| B Revenue and aid ... C Academic profile ... D {segment} ... E Incentive ...  |
+-------------------------------------------------------------------------------+
| Charts: [1 class] [2 revenue] [3 chances]   (two per row on wide screens)    |
+-------------------------------------------------------------------------------+
| Details by section (collapsible, Summary order):                              |
|  > A Class size   > B Revenue and aid   > C Academic profile   > D Segment    |
|  > E Incentive    > F What-if tables    > G Award distribution               |
|  > Scenario descriptions   > H Technical detail (collapsed by default)       |
+-------------------------------------------------------------------------------+
| F What-if tables: [Applications (pool) | Yield | Tuition | Class size]       |
|   scenario selector; table; chart 4, 7, 6 or 5 beside it                      |
+-------------------------------------------------------------------------------+
| [Export this view to PDF]                       Method and lineage >          |
```
- Rows and order: the dictionary's `client_section`, `client_order`, `client_tier` (headline in "At a glance", headline then standard in Details, technical in H), as on the Overview and Summary.
- The case selector switches every table between the Middle, less responsive and more responsive cases (the contract's case rows). "At a glance" is Middle only, as on the Overview. Charts are Middle only.
- The scenario selector hides columns; it never reorders or ranks. Baseline is always first.
- Scenario descriptions (N4) under the table; a scenario without one shows "--".

**Data contract.** Grain: s (scenario) x k (case) unless stated. Names are the contract names (spec 15 item 11; `sw/contract.py`); "G-n" marks a figure the current dump does not carry (section 10).

| Block | Contract names | Grain | Notes |
|---|---|---|---|
| A Class size | `class_mean`, `class_lo90`, `class_hi90`, `p_class_over_cap`, `p_class_in_band`, `p_class_below_range`, `admit_rate_projected`; class cap, target and range per scenario (G-3 levers block) | s x k | In-range and below-range chances "--" when the range check fails (G-3) |
| B Revenue and aid | `gross_y1`, `merit`, `need`, `specialty`, `aid`, `avg_aid`, `ntr_y1`, `ntr_lo90` and `ntr_hi90` (G-4), `discount_entering_y1`, `ntr_change_vs_baseline`, `p_ntr_y1_ge_target`, `p_jd_ntr_ge_goal`, `ntr_gap_to_goal`, `continuing_ntr` and `jd_ntr` under `all_jd` (G-4) | s x k | Text values (no goal, not used) print as text |
| C Academic profile | `margin_t`, `p_median_t`, `p_median_t_rho05`, `share_at_or_above_t`, `unscored_count`, `margin_q_t`, `p_pct_q_t`, `p_pct_q_t_rho05`, `pct_band_q` | s x k x t; s x k x target; s x q | Held under `hold_position_rows` (text in the dump); the GPA median shows |
| D Segment | `segment_enrolled`, `segment_lo90`, `segment_hi90`, `p_segment_goal`, `p_segment_goal_exact`, `segment_share`; segment goal per scenario (G-3) | s x k | The normal form `p_segment_goal`, as the workbook prints, with `p_segment_goal_exact` beside it in H (DB-22); "no segment cells in the data" when empty (FR-77) |
| E Incentive | `incentive_cost`, `incentive_paid_anyway`, `incentive_paid_anyway_share`, `additional_enrollees`, `aid_per_additional`, `ntr_per_additional`, `incentive_valid` | s x k | Baseline "--"; invalid comparison: every row "--" and the validity sentence; "more than $X" text from the export, not composed in the browser (G-4) |
| F What-if tables | `tuition_whatif[p]`, `net_tuition_line_fixed`, `net_tuition_line_scaled`, `yield_strip[d]`, `breakeven_shift_class`, `breakeven_shift_ntr`, `pool_strip[m]`, `pool_breakeven_m`, `class_table[N]` | s x grid; s | Columns per `contract.strip_columns`; band-cut columns shown only where non-zero in the edition (0E item 4 F), from an export flag (G-3) |
| G Distribution | `full_tuition_n`, `no_merit_award_n`, `barbell`, `top_quartile_merit_share`, `evidence_extrapolated_share` | s x k | |
| Lineage-dependent labels | shock parts (`s_year`, `s_base`, `s`), shock source, segment share source, any shift or lift per scenario | edition; s | From the export's edition block (6.2) |

**Charts on this view:** 1 class, 2 revenue, 3 chances, 4 pool (with its companion, chance above the cap), 5 smaller class (scenario chosen in section F), 6 tuition, 7 yield. Same titles, notes and axis titles as the workbook; growth-to-date marker on chart 4 from the edition (`pool_ytd_growth`, if set, with `POOL_YTD_LABEL`).

**View-specific states.** One scenario only (Baseline): sections E and the Baseline comparison rows show "--". No incentive in any scenario: section E collapses to one line "No scenario in this edition has an incentive." Target outside the supported range: the sentence OUT-370 in the Details header for that scenario (PP-13).

### 4.2 View 3: policy grid

**Purpose.** Show the award each scenario sets in every fine-matrix cell beside Baseline's (the latest cohort's awards), which cells changed, the full-tuition cells, the step sizes between adjacent score bands, and projected yield by cell, as the workbook's What-If `AWARD_MATRIX` and Distribution sheets do (roadmap section 4 view 3; spec 15 items 5 and 6). Plain tables: no threshold, color scale or message on step sizes (spec 15 item 6).

**Wireframe.**
```
Policy grid
Prepared ... | statement | legend
[Scenario: S1 v]  compared with [Baseline]   [Case for projected yield: Middle v]
Block: [Residency: in | out]  [Segment: all | {segment members_label} | other]
+------------------------------------------------------------------------------+
| Award per admitted student ($)                                               |
| LSAT band     |  GPA 3.83+        |  GPA below        |  GPA blank           |
|               | Base | S1 | proj. | Base | S1 | proj. | Base | S1 | proj.    |
| 170 or higher | ...  | Full tuition |   ...                                   |
| 167-169       |      | [changed]    |                                         |
| ...                                                                          |
+------------------------------------------------------------------------------+
| Step sizes ($): award at a band minus award at the next lower band          |
| (residency x segment x GPA class; Baseline and S1 side by side)             |
+------------------------------------------------------------------------------+
| Chart 8: Where do merit dollars go? (merit by score band, all scenarios)    |
| [Export this view to PDF]                             Method and lineage >   |
```
- Cell order: residency (in, out), segment (blank first), `score_lo` descending, GPA class (hi, lo, blank), as the workbook (spec section 2).
- Band labels as printed in the workbook ("158-160", "170 or higher", a single score for a one-point band; PP-04, PF-11), from the export (G-1), not built in the browser.
- "Changed" marks cells where the scenario's award or full-tuition flag differs from its parent (`ledger.award_changes`), as the What-If sheet's grey fill; a text marker plus a pattern, not color alone. Awards typed on full-tuition cells are not shown (they change nothing).
- Award amounts describe policy, not projections; they carry no range (NFR-04 stated reason, one line under the table: "Awards are the scenario's settings; projected figures carry their cases."). Projected yield and projected enrolled by cell carry the case selector.

**Data contract.**

| Figure | Source | Grain | Status |
|---|---|---|---|
| Resolved award (after full-tuition flag, tuition scaling and incentive, capped at tuition) | `AWARD_MATRIX` | s x cell | In the dump, rows unkeyed (G-1) |
| Full-tuition flag, award changed versus parent | scenario cell levers; `ledger.award_changes` | s x cell | Not in the dump (G-3) |
| Step sizes with their keys (residency, segment, GPA class, upper band, lower band) | `STEP_SIZES` / `ledger.awards` | s x step | Values in the dump, keys not (G-1) |
| Projected applications, admit rate, admits, yield, enrolled by cell | ledger case arrays (`LedgerCase.apps`, `rate`, `admits`, `yld`, `mu`) | s x k x cell | Not in the contract (G-2) |
| Merit by score band (chart 8) | Distribution sheet | s x band | Not in the contract as a named figure (G-2) |
| Cell keys and band labels | cells and dictionary band label rule | cell | Not in the dump (G-1) |

**Disclosure note.** Projected enrolled by cell can be below one student. Under policy `none` with the sign-off this is shown to the named roles (methodology section 9). Under any other policy the dashboard refuses the edition (rule 0.4).

**States.** Scenario equals Baseline: comparison columns identical, no "changed" markers. Empty block (no cells in a residency x segment): "No cells in this group." G-2 not delivered by D4: the projected columns and chart 8 are left out and the view says "Projected yield by cell will appear in a later release." (fallback; see section 10).

### 4.3 Method and lineage panel

**Purpose.** On every view, a side panel (and its own printable page) saying what produced the figures and how to read them (roadmap section 4: "Methodology, data quality, and lineage are a linked panel on every view").

**Content.**

| Block | Content | Source |
|---|---|---|
| This edition | Prepared date; applications-to-date date; plan cycle; data line ("Data: synthetic (seed n)" or "Data: client cell history as supplied ({first} to {last} entering classes)", never a path; R51-07) | Export edition block |
| How the figures are made | Middle, less and more responsive cases in plain words (Key terms, OUT-326 to OUT-330); what shapes these figures (OUT-333 to OUT-336, OUT-379, the fixed-plan note) | Dictionary snapshot, filled at export |
| Notes on method | The analyst labels verbatim: `RESPONSE_LABEL`, the variation label with s_year, s_base and s, `ASSUMPTION_LABEL` where it applies, the segment label, `STICKER_LABEL`, `POOL_STRIP_LABEL`; range kinds (methodology section 6) | `sw/labels.py` via the export |
| Definitions | Every label shown on the current view with its `client_definition` | Dictionary snapshot |
| Checks | The edition's checks that a reader needs: class range per scenario; target outside the supported range; full-tuition conflicts count; negative continuing revenue (CK-053) | Export (G-3) |
| Lineage (analysts: full; client roles: first two lines) | Build id; code hash; dictionary hash; merged-config hash (hash only); scenario-file hash; cells hash; git commit; response source; shock source; small-cell policy and sign-off date; loader version; loaded and published by and when | Export, editions table |

Client roles see the build id and the code version as one line ("Edition {short build id}, evaluator {short code hash}") so a question can cite them; hashes of client inputs are analyst-only (judgment call: they reveal nothing, but they mean nothing to a client either).

**States.** Missing piece in an older export format: "Not recorded for this edition." Never blank.

### 4.4 Editions

**Purpose.** List the institution's editions, choose the one every view shows, compare two (3.6).

**Wireframe.**
```
Editions
| Prepared       | Applications to date | Scenarios | Status    | Visible until |       |
| Dec 14, 2026   | Dec 12, 2026         | 5         | Published | ...           | View  |
| Nov 30, 2026   | ...                  | 4         | Published | ...           | View  |
[Compare: (o) Dec 14  (o) Nov 30 ]  [Compare]
Analysts also see: Staged (Publish / Discard), Withdrawn (reason), build id, loaded by.
```

**Data contract.** `editions` rows (6.1): prepared date, applications-to-date date, scenario count, status, `visible_until`; comparison reads the two editions' headline ranges.

**States.** One edition: Compare disabled with "Comparison needs two published editions." An edition expiring within 14 days: a note in its row.

### 4.5 Disclosure review (roadmap section 8)

Each view passes this checklist before D4 acceptance and again at D6 on the client's edition:

1. No student-level field in the export, the database, the network responses or the PDF (automated scan, 8.5).
2. Small-cell policy `none` with a stored sign-off; otherwise refused.
3. No protected attribute anywhere (automated scan of keys and labels).
4. Held figures show the hold text; no held series drawn.
5. The plain-language statement present once; analyst labels only in the panel.
6. No code name, config key, decision ID, path or internal document in client text (test 35 rules applied to the export's client text and `dashboard_text.csv`).
7. No other client's data; Scenario 4 only in its client's project (DB-4).
8. Guardrail vocabulary absent (test 7 list).

---

## 5. Live what-ifs (option C, D5)

### 5.1 Editable levers

Exactly the What-If sheet's live levers (dictionary `layer = input_scenario`, `status = live`). Inputs-sheet settings are not editable.

| Group | Levers (scenario-file names) |
|---|---|
| Header | `tuition_increase_pct`, `award_scale_with_tuition`, `pool_multiplier`, `specialty_usd`, `need_total`, `class_target`, `class_cap`, `class_range` (lo, hi), `bonus_usd`, `bonus_scope`, `bonus_min_score`, `segment`, `segment_pool_lift_pct`, `segment_goal`, `yield_shift_pts`, `yield_shift_pts_in`, `yield_shift_pts_out`, `yield_shift_pts_segment`, `discount_target` |
| Per cell | `admit_rate`, `award_usd`, `full_tuition` |
| Text | `name`, `description` (at most 200 characters, one line, plain text; `sw/build.py` `check_description`) |

Display-only fields (`plan_year`, `bonus_pool_usd`) are shown, not edited. A draft is always a child of one of the edition's scenarios (its parent) and inherits every lever it does not set, as on the What-If sheet. A draft cannot be the parent of another draft in v1 (judgment call: keeps the request a single appended child; what would change it: clients building chains of what-ifs).

Validation is `sw`'s own: the service builds the scenario through `scenarios_from_specs`, and a `ConfigError` message returns as the error text (rewritten to plain words where it names a field, through `dashboard_text.csv`). The browser checks only types and empty fields before sending.

### 5.2 Request and response

`POST /evaluate` on the compute service, with the user's Supabase JWT.

Request:
```json
{ "edition_id": "uuid", "draft_id": "uuid or null",
  "parent": "scenario name in the edition",
  "levers": { "pool_multiplier": 1.2, "class_target": 135 },
  "cell_levers": [ { "cell_id": "...", "award_usd": 12000 } ],
  "name": "text", "description": "text" }
```
Response (200):
```json
{ "request_hash": "sha256", "code_hash": "...", "edition_id": "...",
  "computed_at": "ISO time", "duration_ms": 0,
  "scenario": { "name": "...", "parent": "...", "levers": {}, "cell_levers": [] },
  "contract": { "<range name>": { "rows": [], "values": [] } },
  "checks": { "class_range": "OK or message", "...": "..." },
  "notices": [] }
```
`contract` carries the draft's column of every range (and its rows of every strip) in the same layout as the edition export (6.2), so the views render a draft exactly as a published scenario. The parent's and Baseline's figures come from the edition; an identity test (8.2) guarantees they are what the service would compute.

Service steps: verify the JWT; check membership and role; check the edition is published and unexpired (analysts: also staged); refuse with 409 if the service's `code_hash` differs from the edition's; load the edition's inputs (6.3) with the service role; append the draft to the edition's scenario file as a child of `parent`; run `make_run` and `contract.compute`/`dump` (plus the G-1 to G-4 exports); return the draft's slice. No other input is accepted from the browser: cells, config and the other scenarios always come from the stored edition.

Errors: 400 malformed; 401 no or bad token; 403 no membership or role; 404 edition or parent not found; 409 code mismatch or edition not live ("This edition was built with an earlier evaluator; live what-ifs are available on the newest edition."); 422 lever invalid (the `sw` message, plain words); 429 too many requests; 500, 503 and 504 ("The figures could not be computed. Your edits are kept; try again."). The browser never shows a partial result; on any error it keeps the previous result, marked "not updated".

### 5.3 Latency

Target, proposed and set by D2: p95 at most 5 s for a warm evaluation and at most 15 s from a cold start, at the client's scenario count and cell count, measured from the browser. DB-2 accepts seconds. The UI computes on an explicit "Compute" action (not on every keystroke), shows progress after 1 s, and cancels a superseded request.

### 5.4 Drafts and saved scenarios (DB-8)

| | Draft | Saved |
|---|---|---|
| Visible to | Its author only | The institution's named roles and Frankel analysts |
| Stored | `scenario_drafts` with status `draft` | Same row, status `saved`, with author and saved date |
| Labeled | "Draft" | "Saved by {name}, {date}; not part of a published edition" |
| Edited by | Author | Author; others "Save as copy" |
| Lives | With its edition; expires with it | With its edition; expires with it (DB-18) |
| Enters an edition | Never | Only when an analyst adopts it and builds (5.6) |

Results are not stored as truth: a saved scenario stores its levers; its figures are recomputed on open (cached by `request_hash`, 6.1) and labeled with the computation time.

### 5.5 Concurrency

- The service is stateless; any number of requests can run, capped per user at one in flight (newer cancels older) and per institution at a rate set in D2.
- Identical requests (same `request_hash`: edition, canonical parent, levers, cell levers, code hash) return the cached result.
- Saved scenarios carry a `version`; a save with a stale version is refused with "Someone else saved this scenario since you opened it." and offers "Save as copy" (optimistic locking).
- A new edition published while a user has a draft open: the draft stays on its edition; a banner offers "Copy this draft to the newest edition" (levers copied, figures recomputed).

### 5.6 From a saved scenario to an edition (DB-8 default, confirmed as DB-16)

1. An analyst marks a saved scenario "adopted for the next build" (audit-logged).
2. On the Mac, `dashboard/loader/pull_adopted.py` writes the adopted scenarios' levers to a scenario-file fragment in the client's data folder outside the repository (the same refusal of in-repository paths as `--config-local`).
3. The analyst merges it into the run-time scenario file, builds the workbook and exports the edition as usual. The new edition's scenario carries a description written with the client and the provenance "from a scenario saved by {name} on {date}".
4. The saved scenario stays on its old edition, marked "adopted into the edition prepared {date}".

### 5.7 Audit log

One row per event: account invited, role changed, removed; login (from Supabase Auth logs, linked); edition loaded, published, withdrawn, expired, deleted; draft created; what-if computed (user, edition, request hash, duration, status; no levers, no figures); scenario saved, renamed, archived, adopted; PDF exported (view, edition). Readable by `admin`; analysts see their institution's. Kept for the life of the institution's engagement plus one year (DB-18).

### 5.8 Failure behavior

- Service down: views 2 and 3 keep working on the published edition; the What-If panel shows "Live what-ifs are unavailable right now." Published figures never depend on the service.
- Code mismatch: 409 as above; read-only.
- A lever value that makes the ledger raise (for example a target outside the reject range): 422 with the `sw` message; the previous result stays.
- A lever value inside the reject range but outside the supported range: computed, with the OUT-370 sentence and the Checks status, as in the workbook.

---

## 6. Data model, loader, security

### 6.1 Tables (Supabase Postgres, one project per client; DB-5, DB-12, DB-13, DB-17)

The pipeline schema's `scenarios` table belongs to the old optimizer and is not used. Migrations live in `dashboard/supabase/migrations/`, numbered as in the 509 repository.

| Table | Key columns | Notes |
|---|---|---|
| `institutions` | `id`, `slug`, `name`, `is_synthetic`, `small_cell_policy` (check `= 'none'`), `small_cell_signoff` (date, scope, roles, recorded_by) | The pipeline schema's `min_cell_size >= 10` check is dropped here; the refusal rule replaces it |
| `memberships` | `user_id`, `institution_id`, `role` (`admin`, `analyst`, `enrollment_team`, `leadership`, `aid_office`), `active` | Invite-only |
| `editions` | `id`, `institution_id`, `build_id` (unique per institution), `prepared`, `pool_ytd_as_of`, `plan_cycle`, `status`, `visible_until`, `format_version`, `code_hash`, `dictionary_hash`, `lineage` (jsonb: hashes, commit, sources; no paths, no values), `export_sha256`, `loaded_by`, `loaded_at`, `published_by`, `published_at`, `withdrawn_reason` | |
| `edition_scenarios` | `edition_id`, `ord`, `name`, `parent`, `description`, `color`, `levers` (jsonb), `cell_levers` (jsonb), `provenance` | Levers are what the What-If sheet shows |
| `edition_cells` | `edition_id`, `ord`, `cell_id`, `residency`, `segment`, `score_lo`, `gpa_class`, `band_label` | Keys only, no counts |
| `edition_ranges` | `edition_id`, `range_name`, `grain`, `row_keys` (jsonb), `col_keys` (jsonb), `values` (jsonb) | One row per contract range; jsonb keeps the dump's mixed numbers, text and nulls exactly (judgment call against one row per value: nothing queries single figures, and a round trip is exact) |
| `edition_text` | `edition_id`, `key`, `kind` (label, definition, statement, note, chart), `text`, `section`, `ord`, `tier`, `unit` | Snapshot of client text, templates filled |
| `edition_checks` | `edition_id`, `scenario`, `check`, `status` | G-3 |
| `edition_inputs` | `edition_id`, `cells_history` (jsonb), `config_merged` (jsonb), `scenario_file` (text), `inputs_sha256` | For the compute service only (D5; allowed by DB-15). Readable by analysts and the service role; not by client roles |
| `scenario_drafts` | `id`, `institution_id`, `edition_id`, `author`, `parent`, `name`, `description`, `levers`, `cell_levers`, `status` (draft, saved, archived, adopted), `version`, timestamps | |
| `whatif_cache` | `request_hash`, `edition_id`, `code_hash`, `result` (jsonb), `created_at` | Readable by whoever may read the draft that produced it |
| `audit_log` | `id`, `institution_id`, `user_id`, `action`, `object_ref`, `details` (jsonb, no figures), `at` | |

### 6.2 Edition export format (`efa-fao-edition/1`)

Written by `dashboard/compute/export_edition.py` on the Mac, which imports `sw` and does not modify it. It reruns the build's inputs through `sw` (`load_config`, `load_cells`, `scenarios_from_specs`, `make_run`, `contract.compute`, `contract.dump`, `ledger.awards`, `config.check_class_range`, `sw/dictionary.py`) and refuses unless the computed `build_id` equals the build id in the workbook's RunLog it is pointed at.

```
{ "format": "efa-fao-edition/1",
  "edition": { build_id, prepared, pool_ytd_as_of, client_id, plan_cycle, base_cycle, mode: "live",
               data_kind, data_seed | data_cohorts, git_commit, code_hash, dictionary_hash,
               merged_config_hash, scenarios_hash, cells_hash, requirements_hash, uncommitted_files,
               response_source, shock: {source, s_year, s_base, s}, hold_position_rows,
               small_cell_policy, ntr_goal_basis, segment: {name, members_label, within, share_source},
               display_config: {cap, target, range, supported_range, plausible_range, measures,
                                bands, median_thresholds, percentile_targets, grids} },
  "scenarios": [ {name, parent, description, color, levers, cell_levers} ],
  "cells": [ {cell_id, residency, segment, score_lo, gpa_class, band_label} ],
  "contract": { "<RANGE_NAME>": {grain, row_keys, col_keys, values} },
  "extensions": { G-1 to G-4 until they are contract names },
  "checks": [ {scenario, check, status} ],
  "text": [ {key, kind, text, section, order, tier, unit} ],
  "inputs": { cells_history, config_merged, scenario_file }      (D5 only; DB-15)
}
```
`display_config` carries only what views print; it is a whitelist, not the merged config. `inputs` is written to a separate file so a read-only (A) load never carries it.

### 6.3 Loader

`dashboard/loader/load_edition.py`, run by Claude Code on Jason's Mac with the client project's service key from the macOS keychain or an environment variable outside the repository. It refuses, with a message and nothing written, when:

1. The JSON fails the format schema, or a range's `values` shape does not match its row and column keys.
2. `mode` is not `live` (reproduce builds carry fixture values).
3. `small_cell_policy` is not `none`, or the institution has no stored sign-off.
4. `data_kind` is `client` and the institution `is_synthetic`, or the reverse.
5. `uncommitted_files` is not empty for a client edition (a client edition is built from committed code).
6. Any key or text matches the student-level or protected-attribute deny list (student identifiers, names, emails, dates of birth, ZIP5, race, ethnicity, gender and their variants).
7. A client text row is not `client_safe` in the dictionary snapshot.
8. The build id is already loaded for the institution.

It writes the edition as `staged` in one transaction, then reads it back through the anon key as an analyst user and compares with the file (round trip, 8.1). Publishing is a separate act in the app.

### 6.4 Security

- **Projects.** One Supabase project per client (DB-12: "Richmond's own Supabase project"), one for synthetic demos; never the public 509 project. One app deployment and one compute deployment per client project, same code, separate URLs, keys and logs; no cross-client routing; the synthetic demo is one more (DB-17).
- **Auth.** Supabase Auth, email and password or magic link (judgment call: magic link avoids password handling; D4 builder confirms the client's mail system accepts the links); public sign-up disabled; MFA for `admin` and `analyst` (judgment call). No default role on sign-up.
- **Row-level security.** Enabled on every table. Client roles: `select` on `editions` and their child tables where status is `published` and `now() < visible_until` and they are a member; `select`, `insert`, `update` on their own drafts, `select` on saved scenarios of their institution. Analysts and admins: `select` on all of their institutions' rows. No `insert`, `update` or `delete` on edition tables for any user (service role only); publish and withdraw through `security definer` functions that check the role. `edition_inputs`: no policy for client roles; analysts `select`; the compute service reads it with the service role.
- **Keys.** The anon key is the only key in the browser. The service role key lives only in the loader's environment on the Mac and in the compute service's secret store; never in git, never in the browser bundle (a build check scans the bundle).
- **Compute service.** Verifies the JWT against the project's signing keys; checks membership itself before reading anything with the service role; logs request ids, user ids, durations and statuses, never levers or figures; request bodies not logged by the host (D2 confirms the host's settings).
- **Transport and headers.** HTTPS only; a content security policy that allows only the app's origin, the Supabase project and the compute service; no third-party scripts or analytics on client pages (judgment call).
- **Small-cell refusal.** In the loader (6.3 item 3), in the database (`institutions` check), and in the app (a tenant whose policy is not `none` renders nothing).

### 6.5 Size

Ranges per edition: about 60 (the current `contract_table`), each a few hundred values at most at a class of about 150 and five scenarios. An edition is well under 1 MB of JSON (to measure in D3).

### 6.6 Retention

Editions and their drafts are hidden at `visible_until` (DB-10). Deleted 30 days after, with a deletion row in the audit log; the build itself stays on the Mac under the workbook's own retention; the cycle end date is entered by the analyst at publish (DB-18). `whatif_cache` rows older than 30 days are deleted.

---

## 7. Compute host and the D2 spike

### 7.1 Requirements

| Requirement | Detail |
|---|---|
| Runtime | Python 3.12; `sw/` and its run-time imports (numpy, scipy, pandas, PyYAML), at the versions in `requirements.lock`; no xlsxwriter, openpyxl, LibreOffice or pytest at run time |
| Code identity | Deployed from a git tag; reports its `code_hash` computed exactly as `sw/build.py` `code_hash` does, so it can refuse a mismatched edition |
| Data access | Reads `edition_inputs` and `editions` from the client's Supabase project with the service role; writes `whatif_cache` and `audit_log` |
| Auth | Verifies Supabase JWTs; no other credential accepted from the browser |
| Latency | 5.3 targets |
| Isolation | One deployment per client project (DB-17) |
| Logs | No figures, levers or request bodies; retention per the host's settings, recorded |
| Region | Same region as the Supabase project |
| Determinism | Same inputs and code give the same figures; Linux against macOS differences measured (7.2 item 6) |

### 7.2 Spike questions (D2; decides DB-OD-2: Vercel Python function or a container service, DB-13)

For each candidate host, a builder session deploys a minimal `/evaluate` that runs the synthetic edition and answers:

1. Does `requirements.lock` resolve on the host's Linux image with the same versions? Which wheels differ?
2. Package size against the host's limit.
3. Cold-start time; warm p50 and p95 for one draft on a synthetic edition with five scenarios and the full strips and class table; where the time goes (`make_run`, strips, `trim.class_table`, `risk.segment_exact`).
4. Time limits per request and how a timeout is reported.
5. Data access: latency of reading `edition_inputs` from Supabase; whether the inputs can be cached per instance safely.
6. Figures on the host against the Mac for the same request: largest absolute and relative difference over every contract value (sets the parity tolerance in 8.2).
7. Secrets handling, log settings (request bodies off), region choice, cost at the expected load (3 to 5 users, tens of requests a day).
8. Effort to deploy one instance per client project.

Accepted when DB-OD-2 is decided with the numbers above in a report file.

---

## 8. Tests and acceptance

The 509 shell has no test suite; the dashboard adds one. Tools (judgment call): Vitest for the app's units, Playwright for end-to-end, pytest for the exporter, loader and compute service, SQL tests run against a local or branch database for row-level security (`supabase test db` with pgTAP, or plain SQL assertions if pgTAP is unavailable; the D3 builder confirms).

### 8.1 Exporter and loader (D3)

- The exporter's dump equals `contract.dump(run)` for the same build, value for value (exact; text exact).
- The exporter refuses when its build id differs from the workbook's RunLog.
- Loader round trip: every range, scenario, cell, text and check row read back through the API under an analyst JWT equals the export (exact; numbers compared as IEEE doubles).
- Every refusal in 6.3 has a test with a crafted export.
- Deny-list scan of a real synthetic export: no match.

### 8.2 Parity (FR-73)

- **Dashboard equals export (D4).** Playwright opens each view for every scenario and case of a synthetic edition; every figure cell carries `data-range`, `data-row`, `data-col`; the test checks the displayed text equals the formatting module applied to the export value at that position, for every contract value the view shows. Held, "--" and text values included.
- **Endpoint equals ledger (D5).** For a set of drafts covering every lever in 5.1 (one lever each, plus three combined), the endpoint's slice equals `contract.dump` run locally on the edition's scenario file with the draft appended: exact on the same platform; within the tolerance D2 measures across platforms (proposed 1e-9 relative).
- **Ledger equals Excel (D5).** For the same draft set, build a workbook from the edition's inputs with the draft appended and run the workbook suite's Excel parity (test 3, LibreOffice forced recalculation). This reuses the workbook track's harness; no new Excel test is written here.
- **Identity (D5).** A draft with no edits returns, for its own column, exactly the parent's published figures (all ranges where the parent comparison does not enter; the parent-dependent incentive rows are checked against their definitions).
- **PDF equals screen (D4).** The PDF's extracted text contains the same formatted values as the screen for the exported view.

### 8.3 Row-level security (D3, D4)

A matrix test: for each role (three client roles, analyst, admin, a user with no membership, an anonymous request) x each table x each operation (select, insert, update, delete) x edition status (staged, published, withdrawn, expired), the expected allow or deny. Plus: a member of institution A cannot read institution B in the synthetic project's two demo institutions; another author's draft is invisible; the service key is absent from the browser bundle.

### 8.4 Accessibility (D4)

WCAG 2.2 AA as the target. axe-core in Playwright on every view and state: no serious or critical violations. Keyboard path through every control; focus visible; every chart has its table; no information by color alone ("changed" cells, scenario identity also by label); contrast of the Okabe-Ito colors against the background checked, with direct labels where a color fails.

### 8.5 States and disclosure (D4)

Each state in 4.0.8 and each view's states rendered from crafted exports (empty, held, flagged range, no incentive, invalid incentive, no segment cells, single scenario, expired, withdrawn). The disclosure checklist (4.5) items 1, 3, 6 and 8 are automated scans of the export, network responses and PDF text.

### 8.6 Acceptance per phase

| Phase | Accepted when |
|---|---|
| D1 | This spec reviewed by a fresh Claude Code session, findings settled with Jason, signed off |
| D2 | Spike report file; DB-OD-2 decided |
| D3 | 8.1 and 8.3 pass; contract gaps G-1 to G-4 delivered or their fallbacks agreed; synthetic project created |
| D4 | 8.2 (dashboard equals export, PDF), 8.3, 8.4, 8.5 pass on synthetic data; builder report and separate reviewer report; Jason's walkthrough; Design artifact of views 2 and 3 marked up and settled (DB-11) |
| D5 | 8.2 (endpoint, Excel, identity) pass; latency within the D2 target; concurrency tests (stale save refused, cache hit, cancel); audit rows for every event in 5.7; builder, reviewer, Jason's walkthrough |
| D6 | PD-2 accepted; client edition loaded with Scenario 4; named accounts created; disclosure review on the client edition; pre-delivery review; Jason's sign-off |

Every builder prompt ends with "write the report to a file before the session ends". Builder and reviewer are separate fresh sessions.

---

## 9. Export

- **PDF of a view (DB-11).** Client-side with `@react-pdf/renderer` as in the 509 shell: the view as shown (selected scenarios and case), with the date line, the statement once per page, the "--" legend, section titles with "(continued)" on later pages (FP-02), "page n of N" footers over the whole file, and the confidentiality footer. Charts redrawn as SVG from the same export values and the same axis and color rules (4.0.5). File name: `{institution slug} {view} {prepared date}.pdf`, built from letters, digits, spaces, hyphens and periods. Each export is audit-logged. Draft results export with the draft banner on every page.
- **Aggregates only.** The PDF contains only what the view shows.
- **No CSV or Excel download in v1** (judgment call: the workbook already delivers the figures through the secure channel, and a download from the dashboard is a second file channel; what would change it: a client request, then CSV of a view's tables with the same rules).
- **Files rule.** The client's own export of its view is its action; the PDF footer names the named roles. Frankel staff sending dashboard PDFs to anyone follow `CLAUDE.md` (files to named roles through the secure channel).

---

## 10. Requests to the workbook track (through Jason)

What the dashboard needs that the current contract does not carry. Shown by reading `sw/contract.py` (`SK` list, `dump`) and `docs/data_dictionary/dictionary.csv` on Dec 17; not yet confirmed by running a build.

| ID | Gap | Evidence | Needed by |
|---|---|---|---|
| G-1 | `AWARD_MATRIX` and `STEP_SIZES` rows have no keys in the dump (cell ids and step keys exist in `run.cells` and `ledger.awards`, but `dump` keeps values only); band labels ("158-160", "170 or higher") are built in the workbook writer | `contract.dump`: `out["AWARD_MATRIX"]` and `out["STEP_SIZES"]` lists of values | View 3 (D4) |
| G-2 | No cell-level ledger figures (applications, admit rate, admits, yield, enrolled by cell x scenario x case) and no merit-by-band figure in the contract; roadmap section 4 view 3 asks for projected yield by cell | Not in `SK`, `STRIPS` or `DIST_SK` | View 3 (D4) |
| G-3 | No check statuses in the dump (class-range verdict per scenario, which spec 15 item 12 tells a contract reader to honor; target outside supported range; full-tuition conflicts; CK-053), no per-scenario levers (cap, target, range, goal, shift, lift), no band-cut "shown" flags | `dump` returns ranges only; checks are computed in `config.check_class_range` and the workbook's Checks writer | View 2 states and labels (D4) |
| G-4 | Headline and standard figures the Overview and Summary print that have no contract range: `ntr_lo90`, `ntr_hi90` (headline, OUT-039, OUT-040; chart 2's whisker), `continuing_ntr`, `jd_ntr`, segment goal; text outcomes composed in the writer ("more than $X") | `compute` has `ntr_lo90`, `ntr_hi90`, `continuing_ntr`, `jd_ntr`; `SK` omits them; dictionary rows OUT-039 and OUT-040 cite no named range | View 2 (D4) |

**Two routes (decided: DB-14).**

| Route | What | For | Against |
|---|---|---|---|
| B (recommended) | Workbook track amends spec 15 item 11 and `contract.py`: names for G-2 and G-4 figures (with Summary or Ledger ranges where the workbook has the cells), keys for G-1, a `checks` block for G-3; test 9 enumerates them; one new test that every `client_safe` headline or standard output row in the dictionary maps to a contract name | The contract stays the one list of what any reader may show; Excel parity covers the new names; the dashboard's exporter stays thin | Work for the workbook track after `polish-accepted`; touches the build id (code hash) |
| A | The dashboard's exporter reads the same figures from `sw`'s public objects (`run.lcs`, `ledger.awards`, `config.check_class_range`) without changing `sw` | No cross-track work; possible now | Figures outside item 11, so spec 15 item 11 ("every figure a dashboard reads") stops being true unless amended in text; Excel parity of those values is indirect (test 3 covers every formula cell, Ledger sheets included, but by cell, not by name) |

Decision (DB-14, Dec 17): B for the figures (G-2, G-4) and the checks (G-3); A for keys and display metadata (G-1, levers, band labels, colors) because they are not figures. Fallback if B is not ready for D4: A for everything, flagged in the export's `extensions` block, converted to contract names when B lands.

Also requested (no code): the workbook track's guides mention that a build can be exported as an edition (D3 onward).

---

## 11. Open questions and decisions

Jason accepted the recommendations on DB-OD-5 to DB-OD-13 on December 17, 2026, before the S7 review; they are recorded in `DECISIONS.md` as DB-14 to DB-22. A review finding can still reopen one through Jason.

| ID | Question | Status |
|---|---|---|
| DB-OD-2 | Compute host: Vercel Python function or a container service | Open; decided from the D2 report (section 7.2). Blocks D5 |
| DB-OD-5 | Contract gaps G-1 to G-4: route A or B | Closed (DB-14): B for figures and checks (the workbook track extends spec 15 item 11 and `contract.py` after `polish-accepted`); A for keys and display metadata; fallback A for everything, flagged in `extensions`, if B is not ready for D4 |
| DB-OD-6 | Does DB-12 cover the ledger inputs the compute service needs | Closed (DB-15): yes. The cell history counts and the merged config, including the local config's financial figures (continuing counts and award totals, revenue goal, applications to date, client-reported percentiles), may be stored in `edition_inputs` in the client's own Supabase project, readable only by analysts and the compute service; source files stay on the Mac |
| DB-OD-7 | May a client-saved scenario enter a published edition | Closed (DB-16): only when an analyst adopts it and builds (5.6) |
| DB-OD-8 | Deployment topology | Closed (DB-17): one app deployment and one compute deployment per client project, same code; the synthetic demo is one more |
| DB-OD-9 | Retention after visibility ends | Closed (DB-18): editions, drafts and cache deleted 30 days after `visible_until`, logged; audit log kept for the engagement plus one year; cycle end date entered by the analyst at publish |
| DB-OD-10 | Which client roles may run what-ifs and save | Closed (DB-19): all three named client roles |
| DB-OD-11 | Edition comparison in v1 | Closed (DB-20): side by side, no differences; the workbook-comparison deferral in `DECISIONS.md` section 3 is unchanged |
| DB-OD-12 | Dashboard-only client text | Closed (DB-21): `dashboard/app/src/text/dashboard_text.csv`, owned by the dashboard track, reviewed by Jason like the workbook labels; `dictionary.csv` stays the workbook track's |
| DB-OD-13 | Segment goal chance on the dashboard | Closed (DB-22): the normal form, as the workbook prints; the exact value in H beside it |

## 12. Judgment calls in this draft

| Item | Choice | What would change it |
|---|---|---|
| 3.6 | No difference column in edition comparison | Jason wants differences (then computed in Python at publish) |
| 3.7 | Live what-ifs only on editions built with the deployed code | Need to test what-ifs on older editions |
| 4.3 | Input hashes analyst-only | A client asks for full lineage |
| 5.1 | A draft's parent is always an edition scenario | Clients want chains of drafts |
| 6.1 | One jsonb row per contract range | A need to query single figures in SQL |
| 6.4 | Magic-link login; MFA for Frankel roles; no third-party scripts | Client IT rules |
| 8 | Vitest, Playwright, pytest, pgTAP | A builder finds a tool unavailable |
| 9 | No CSV download in v1 | Client request |

## 13. Not verified in this draft

- No build was run; G-1 to G-4 are read from code, not from a dump. The reviewer should confirm them on a synthetic build.
- `sw/__init__.py` and the run-time import set were not traced fully; D2 confirms what the service must install.
- Recharts and `@react-pdf/renderer` were not checked for dot-and-whisker and fitted-axis support; the D4 builder confirms or proposes a drawing approach within the same rules.
- Host limits (package size, time limits, cold start) are not stated here on purpose; D2 measures them.
- Supabase Auth's current options for disabling sign-up, MFA and magic links were not checked against current documentation.
- Workbook text for the dashboard variants (4.0.7) is not drafted.
