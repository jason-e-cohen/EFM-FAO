# Spec S7 v0.3: EFA + FAO dashboard (scenario evaluator, policy grid, lineage, editions)

**Date:** December 18, 2026 | **Owner and sign-off:** Jason Cohen | **Status:** v0.3, not signed off. v0.1 (`2de8398`) reviewed in `Reviews, Audits, and Specs/Review_S7_v0.1.md` (S7R-1 to S7R-29; dispositions in section 14). v0.2 (`f273167`) re-reviewed in `Reviews, Audits, and Specs/Review_S7_v0.2.md` (S7R2-1 to S7R2-21: 0 Critical, 2 High, 7 Medium, 11 Low, 1 nit; dispositions in section 15). Decisions DB-23 to DB-28 (Dec 17) and DB-29 to DB-31 (Dec 18): the request to the workbook track is now the workbook writer's printed record (DB-29). Next: the Design artifact of views 2 and 3 for Jason's markup (DB-24), then sign-off; the workbook track's dry pass of the writer settles the printed list. | **Author:** dashboard-track advisor session | **Supersedes:** `Spec_Dashboard_S7_v0.2.md` (moved to `_superseded/`) | **Reads with:** `CLAUDE.md`; `DECISIONS.md` (DB-1 to DB-31); `Reviews, Audits, and Specs/Handoff_Dashboard_Kickoff_Dec17.md`; `03_technical_roadmap_v2.8.md` sections 1, 4, 5, 5C and 8; `Prototype_Spec_Scenario_Workbook_v0.6.md` sections 0 to 0H, 2 and 15; `02_methodology_v2.8.md` sections 5, 6, 9 and Appendix F; `Reviews, Audits, and Specs/S1_Requirements_and_User_Stories.md` (FR-55, FR-61, FR-71 to FR-80, NFR-01, NFR-04).

Generic throughout: no client value appears here. Change tags: **[S7 v0.2, S7R-n]** and **[S7 v0.3, S7R2-n]** mark text changed by a review finding; untagged text is carried from v0.1. Open questions are **DB-OD-n** (only DB-OD-2 is open).

---

## 0. Rules that bind this spec

1. **One evaluator (DB-2; spec v0.6 section 15 item 1; FR-73).** The dashboard never computes a figure. Option A reads a build's exported contract; option C sends lever edits to a Python service that runs the same `sw/` ledger. No browser re-implementation and no derived figures in TypeScript (differences, ratios, sums, percentages, equality flags between figures). Formatting a figure for display is not computing it (4.0.6). **[S7 v0.3, S7R2-15]** Comparing two editions' printed text and matching scenarios by name are presentation, not figures. **[S7 v0.2, S7R-19]** Drawing geometry is not a figure: whiskers are drawn between the contract's low and high ends, a marker at the position the contract gives, on axes whose settings come from Python (4.0.5).
2. **The printed record comes from the workbook writer [S7 v0.2, S7R-6, S7R-7, S7R-8; S7 v0.3, S7R2-1 to S7R2-4; DB-23, DB-29].** The workbook writer (`sw/workbook.py`) records every cell it places on a client sheet: sheet and cell, the text as shown ("--", the hold text, "under 5%" and "over 95%", text outcomes applied), number format, alignment and bold runs, keyed by dictionary row and its placeholders. The dashboard renders from that record, for published editions and for drafts alike (section 10). Nothing printed is listed by hand on the dashboard side, and TypeScript holds no display rule the writer holds.
3. **No recommendation.** The evaluator scores scenarios the client writes and recommends nothing. No view ranks, highlights a "best" scenario, or uses guardrail vocabulary (the workbook's test 7 list applies to every client string on the dashboard).
4. **Aggregates only (NFR-01; DECISIONS section 2).** No student-level field ever reaches Supabase, the compute service, the browser or a PDF. Cell aggregates are allowed (DB-12, DB-15).
5. **Small cells.** The prototype implements no suppression (spec 0F, PP-02). The dashboard refuses any edition or institution whose `small_cell_policy` is not `none`, and requires a stored sign-off record for `none` (FR-76). **[S7 v0.2, S7R-28; DB-25]** The synthetic institution's sign-off record reads "synthetic data, no real students (PP-02)"; the synthetic deployment may be shown to prospects (Jason, Dec 17; Cat confirmed). Only synthetic data is ever shown to prospects or in marketing. **[S7 v0.3, S7R2-8; DB-30]** The exception is written into `CLAUDE.md` (Rules) and methodology section 9. The app itself also renders nothing for an institution whose policy is not `none` (restored from v0.1).
6. **Client data (BR-10 as extended by DB-12 and DB-15; DB-4).** Synthetic data only until D6. Source files never leave Jason's Mac. **[S7 v0.2, S7R-27]** The exporter reads the build's RunLog mode first and refuses `reproduce` before anything else; it never imports `sw.reproduce`. A client's run-time scenario file carries no scenario derived from the Yellow Arrows fixture except Scenario 4 (Scenarios 1 to 3 are not covered by the Nov 18 exception). Scenario 4 reaches Supabase only as levers and ledger outputs, for the client's named roles. No client figure appears in this spec, git, a log line, an error message, an advisor chat or a web search.
7. **Code ownership (handoff section 5).** The dashboard imports `prototypes/scenario_workbook/sw/` and never edits it. Anything needed in `sw/`, the contract or `dictionary.csv` is a request to the workbook track through Jason (section 10).
8. **Protected attributes** never appear in any table, view, request or export.
9. **Closed decisions** in `DECISIONS.md` section 2 stay closed.

---

## 1. Purpose and scope

**Purpose.** Give a client's named roles an authenticated web view of the same scenario results the Excel workbook delivers: published, dated editions first (A), then live what-ifs computed by the ledger (C). It does not replace the workbook or the policy document.

**In v1 (DB-1, DB-2, DB-11, DB-20):**

| Item | Phase |
|---|---|
| View 2, scenario evaluator: headline table, Summary sections A to H, what-if tables (section F), charts 1 to 7 | D4 (A) |
| View 3, policy grid: award by fine-matrix cell, step sizes, projected figures by cell and chart 8 when the export carries them (4.2) | D4 (A) |
| Method and lineage panel | D4 (A) |
| Editions list and edition comparison (DB-20 adds comparison to DB-1's list; DB-28) | D4 (A) |
| Admin pages: memberships, sign-off record, audit log | D4 |
| PDF export of a view | D4 |
| Live what-ifs: lever editor, compute service, drafts, saved scenarios (DB-8, DB-16, DB-19), audit log | D5 (C) |

**Out of v1:** views 1, 4 and 5 (DB-1); any recommendation or optimized grid; goal-seek, multi-year and trajectory views; student-level data; editing Inputs-sheet settings; finer geography; CSV or Excel download (9); small-cell suppression; **[S7 v0.2, S7R-26]** the scholarship policy document (roadmap section 4 view 3; spec 15 item 5), which stays a separate deliverable; a view 3 PDF is titled "Policy grid view", never "policy".

---

## 2. Users and roles

Roles extend the pipeline schema's enum with `aid_office` (FR-61). One membership per user per institution.

| Role | Who | Sees | May do |
|---|---|---|---|
| `enrollment_team` | Client, named | Published, unexpired editions of its institution; every view, small cells included; its own drafts; its institution's saved scenarios | Select and compare editions; export a view to PDF; (D5) create drafts, run what-ifs, save, rename, archive its own saved scenarios (DB-19) |
| `leadership` | Client, named | As `enrollment_team` | As `enrollment_team` (DB-19) |
| `aid_office` | Client, named | As `enrollment_team` | As `enrollment_team` (DB-19) |
| `analyst` | Frankel | Every edition of its institutions, staged included; every saved scenario; edition lineage; not other users' unsaved drafts | Load (through the loader on the Mac), publish, withdraw; adopt a saved scenario (5.6); run what-ifs |
| `admin` | Frankel (Jason, or whom he names) | As `analyst`, plus memberships and the audit log | Invite and remove accounts, set roles, record the small-cell sign-off |

The three client roles see the same fields (FR-55). `gate_approver` (S1) is not a dashboard role. Accounts are invite-only, about 3 to 5 named client users per institution (DB-9); public sign-up is off; a user without a membership sees nothing. The 509 shell's `handle_new_user` trigger (default role `analyst`) is not carried over. **[S7 v0.2, S7R-13]** Frankel roles sign in with a second factor, enforced in row-level security by the JWT's assurance level (`aal2`), not only in the UI. Invites, role changes and removals run server-side (6.4).

---

## 3. Editions

**3.1 Definition.** An edition is one published live-mode build: one `build_id` (`sw/build.py`), with its preparation date (`--prepared`, spec 0G item 14) and, where set, its applications-to-date date. The dashboard edition and the workbook of the same build id show the same figures and the same printed text. A reproduce-mode build is never an edition.

**3.2 Cadence and identity (DB-10).** Weekly or every two weeks during the cycle. One edition per build id per institution. **[S7 v0.2, S7R-25]** The preparation date is not part of the build id, so a build with unchanged inputs cannot be issued again under a later date; a new edition needs changed inputs (normally the applications to date). The loader refuses the second load and says so.

**3.3 Lifecycle.**

| Status | Set by | Client roles see it |
|---|---|---|
| `staged` | Loader (Mac) after every check passes | No |
| `published` | Analyst, through `publish_edition` | Yes, until `visible_until` |
| `withdrawn` | Analyst, with a reason, through `withdraw_edition` | No |
| `expired` | Scheduled job when `visible_until` passes (6.6) | No |

`visible_until` = the earlier of the cycle end date (entered by the analyst at publish) and `published_at` + 365 days (DB-10, DB-18). Deletion: 6.6.

**3.4 Default edition.** The newest published edition. On any older edition, a banner: "A newer edition, prepared {date}, is available."

**3.5 Listing.** 4.4. **Comparison.** 4.5 (DB-20).

**3.6 Versions.** **[S7 v0.2, S7R-8, S7R-20]** Each edition stores `code_hash` (every `sw/*.py`, as `sw/build.py` computes it, `workbook.py` and `lo.py` included), `dictionary_hash` and `requirements_hash`, and its own printed text, so an older edition keeps its wording. Live what-ifs run only on an edition whose three hashes equal the deployed compute service's; otherwise the edition is read-only, with the line "Live what-ifs are available on the newest edition." Consequence: any change to any `sw/*.py`, the dictionary or the lock (a workbook-only change included) makes existing editions read-only for what-ifs until a new edition is built and the service redeployed from the same commit. Judgment call; what would change it: a need for what-ifs on older editions (one service per hash set).

---

## 4. Views

### 4.0 Shared page frame and rules

**4.0.1 Frame (every view).**
```
+--------------------------------------------------------------------------------+
| [Frankel mark]  {Institution name}          Edition: [Prepared {date} v]  [user]|
|  Scenario evaluator | Policy grid | Editions | (Admin)    Method and lineage >  |
+--------------------------------------------------------------------------------+
| {View title}                                                                    |
| Prepared {Month D, YYYY} | Applications to date as of {date}   (date line)     |
| {Plain-language statement for this view, one grey line}                        |
| -- not applicable to this scenario   (legend, once per view)                  |
| [banner if any: newer edition / draft results / edition expiring]              |
| ...view body...                                                                |
| footer: Confidential: prepared for {institution}'s named roles.                |
+--------------------------------------------------------------------------------+
```
Frankel branding (DB-9) for chrome only; chart colors follow 4.0.5.

**4.0.2 Plain-language statement (spec 0G item 13).** One line per view, under the date line, assembled from the pieces that apply to what the view shows:

| Piece | Shown when |
|---|---|
| OUT-374 response sentence | Always on views 2, 3, 4.5 and on any draft result |
| OUT-375 swings and admit plan | The view shows a chance or a likely range |
| OUT-376 or OUT-377 segment | Segment figures appear; which one by the edition's segment share source |
| OUT-378 (dashboard wording, DB-21) | Any scenario on the page sets a yield shift or an application lift |

Which pieces print on each block comes from the printed record (the writer's own statement line per page and block), not from TypeScript tests on lever values. **[S7 v0.2, S7R-6]** The analyst labels appear verbatim in the lineage panel's Notes on method.

**4.0.3 Client text [S7 v0.2, S7R-7; S7 v0.3, S7R2-1, S7R2-9, S7R2-19].** Every client-visible label, definition, footnote, section title and narrative is the workbook's printed text for the same position, from the printed record, with its bold runs. Which strings are client text is decided by what the writer prints on a client sheet, not by the dictionary's `client_safe` flag (a wording check). `STICKER_LABEL` prints under the tuition what-if table as the workbook prints it; under chart 6 the dashboard adds the FR-74 sentence from `dashboard_text.csv`. A printed string that names a workbook sheet (What-If, Inputs, Checks, Trim, Ledger, Distribution, "Summary section", "section H") is replaced by its dashboard wording from `dashboard_text.csv`, whose `adapts` column names the record position or dictionary id it replaces (DB-21). Code names, config keys, decision IDs, paths, internal document names and sheet names never appear on a client page (8.5 scan).

**4.0.4 Values left out, held, flagged [S7 v0.2, S7R-2, S7R-6; S7 v0.3, DB-29].** The printed record gives, for every position, the text as shown. The dashboard prints exactly that. The writer's rules it reflects, for reference:
- "--" where a value is left out on purpose, with the legend once per view; screen readers read "not applicable".
- Hold (`hold_position_rows`): the LSAT median and percentile figures, the share and count at or above a held threshold, the count below the floor when the floor is a held threshold (F-1), the held strip columns and narratives print "held until the LSAT basis is confirmed"; no held series is drawn.
- Flagged class range (spec 15 item 12): the in-range and below-range chances print "--" for that scenario in section A, in the yield and pool strips' range columns and in the class table's below-range column.
- Class table: rows trimming cannot reach print "--" across, with one footnote; band-cut columns appear only for bands cut somewhere in the edition.
- "under 5%" and "over 95%" apply only while the shock source is `illustrative` or `public`, for values strictly below 0.05 or above 0.95.
- Text outcomes in numeric positions ("more than $X", the invalid-comparison sentence, no goal, not used, break-even notes) print as text.

**4.0.5 Charts** (CP-5 as amended by 0E item 5, 0G item 12, 0H items 1 to 8). Recharts in the browser; SVG in the PDF.
- Titles, notes, axis titles with units, and legend names from the export (4.0.3). Each chart's note links to its definition in the lineage panel (roadmap section 4).
- One color per scenario, as in the workbook: the export carries each scenario's color (Okabe-Ito, Baseline grey). No red-green coding, no 3D, no pie charts.
- Class and revenue by scenario: dot-and-whisker; the whisker runs between the contract's `class_lo90` and `class_hi90` (or `ntr_lo90` and `ntr_hi90`), never from offsets computed in TypeScript **[S7R-19]**. Cap, target and goal are reference lines named in the legend (FP-04); the goal line is the export's per-scenario effective goal (it varies with tuition under `all_jd`; S7R-1).
- Chance chart: 0 to 100%; labels follow 4.0.4; a chance that does not apply is omitted (N45); held medians not drawn.
- **[S7 v0.2, S7R-19; S7 v0.3, S7R2-3]** Chart composition comes from the record: each chart's series, outcomes shown or left out (goal and segment-goal chances only when set; held medians left out), order, legend entries, reference lines, the axis note when the axis does not start at zero, and value-axis `min`, `max`, `major_unit` and number format (the workbook's `fit_chart_axes`, FP-01 tested in the workbook suite). For a draft, the service's record for the run with the draft appended. The smaller-class chart keeps one axis across scenarios (FP-06); the tuition chart's ticks fall on the tuition grid (FP-07). Chart 4's growth-to-date marker is the pool strip's `marker` column.
- Bars (chart 8) start at zero. A 90% outcome range and the Low and High cases are never drawn as one range. Middle case throughout charts.
- Every chart has a "Show the figures" table with the same printed values.

**4.0.6 Formatting [S7 v0.2, S7R-17, S7R-29].** One formatting module applies the workbook's number format of each position (carried in the export: counts `#,##0`, dollars `$#,##0`, scores `0`, probabilities and rates as the workbook prints them). Rounding only. "--" and figures right-aligned; text values left-aligned (PP-08, PP-09). The record carries each position's text as shown, so the dashboard formats nothing printed; this module serves only the "Show the figures" tables and tooltips, which reuse the record's text where it exists. The 8.2 test compares the screen with the record and the record with the workbook's PDF render.

**4.0.7 Dashboard-only text (DB-21).** `dashboard/app/src/text/dashboard_text.csv`, owned by the dashboard track: one row per string, an `adapts` column naming the dictionary id it rewords where there is one, reviewed by Jason as he reviewed the workbook labels. The test 35 rules (no code names, keys, IDs, paths, internal documents) and test 7 vocabulary apply to it.

**4.0.8 Common states.**

| State | Behavior |
|---|---|
| No membership | "Your account has no access yet. Contact {Frankel contact}." Nothing loaded |
| No published edition | "No edition has been published yet." Analysts also see staged editions |
| Loading | Skeleton rows; no partial figures; an edition loads all-or-nothing |
| Load error | "This edition could not be loaded. Try again." with a retry; an error id, never a figure, goes to the log |
| Expired or withdrawn edition by link | "This edition is no longer available." Link to the newest |
| Older edition | Banner 3.4; what-ifs off if its hashes differ (3.6) |
| Draft results shown (D5) | Banner "Draft: computed {time} on the edition prepared {date}; not part of a published edition." |
| Session expired | Return to login; unsaved draft edits kept in memory until the page closes |

**4.0.9 Every number with its range or a stated reason [S7 v0.2, S7R-16; NFR-04, FR-55].**

| Where | How the rule is met |
|---|---|
| View 2 "At a glance", charts, edition comparison | Middle case, with the likely range beside each class and revenue figure; one line above the block: "Middle case. Less and more responsive cases: Details, case selector." with OUT-326 as the definition |
| View 2 Details and section F | Case selector over every range; likely ranges and chances where the workbook prints them |
| View 3 awards and step sizes | Policy settings, not projections: "Awards are the scenario's settings; projected figures carry their cases." |
| View 3 projected figures by cell | Case selector |
| Draft results | As the published view they appear in |

A test (8.5) walks every rendered figure and checks it sits in a block that shows its cases or range or carries one of these lines.

### 4.1 View 2: scenario evaluator

**Purpose.** Show each scenario's class, revenue and aid, academic profile, priority segment and incentive with their ranges and chances, the what-if tables and the charts, as the workbook's Overview, Summary and Charts do (roadmap section 4 view 2; FR-55).

**Wireframe.**
```
Scenario evaluator
Prepared ... | statement | legend
[Scenarios: (x) Baseline (x) S1 (x) S2 ...]   [Case: Middle | Less responsive | More responsive]
+-------------------------------------------------------------------------------+
| At a glance (Overview headline rows, sections A to E)   Middle case. ...      |
|                       | Baseline | S1 | S2 | ... | What this means             |
| A Class size  ...  B Revenue and aid  ...  C Academic profile  ...            |
| D {segment members_label}  ...  E Incentive  ...                              |
+-------------------------------------------------------------------------------+
| Charts: [1 class] [2 revenue] [3 chances]   (two per row on wide screens)    |
+-------------------------------------------------------------------------------+
| Details by section (collapsible, Summary order):                              |
|  > A  > B  > C  > D  > E  > F What-if tables  > G Award distribution          |
|  > Scenario descriptions   > H Technical detail (collapsed by default)       |
+-------------------------------------------------------------------------------+
| F What-if tables: [Applications (pool) | Yield | Tuition | Class size]       |
|   scenario selector; table with its footnote; chart 4, 7, 6 or 5 beside it   |
+-------------------------------------------------------------------------------+
| [Export this view to PDF]                       Method and lineage >          |
```
- Rows, order and tier as the Overview and Summary print them (the printed record). "At a glance" and charts are Middle case; the case selector switches Details and section F.
- The scenario selector hides columns; it never reorders or ranks. Baseline is always first.

**Data contract [S7 v0.2, S7R-1; S7 v0.3, S7R2-1, S7R2-3].** Authoritative: every position the printed record carries for About These Figures, the Overview, the Summary (A to H, Scenario Descriptions, Definitions, Notes on method) and the Charts. The table below is a guide to what those sheets print, not a list to implement; rows printed with `client_safe = N` (for example OUT-041, OUT-042, OUT-044, OUT-046, OUT-098 and the lever rows) and rows the reviews found later (OUT-025, the growth-to-date row OUT-110, OUT-028 band text, OUT-052, OUT-063, the Overview's combined range rows) are included by the record without being listed. Grain s x k unless stated.

| Block | Printed figures (contract name or dictionary id) | Grain |
|---|---|---|
| A Class size | `class_mean`, `class_lo90`, `class_hi90`, `p_class_over_cap`, `p_class_in_band`, `p_class_below_range`, `admit_rate_projected`; applications and admits, total, in-state, out-of-state (OUT-002 to OUT-007); each scenario's cap, target and acceptable range | s x k; s |
| B Revenue and aid | `gross_y1`, `merit`, `need`, `specialty`, `aid`, `avg_aid`, `ntr_y1`, `ntr_lo90`, `ntr_hi90` (OUT-039, OUT-040), `discount_entering_y1`, the scenario's discount target and `margin_to_target` (OUT-050), plan-year tuition (OUT-273), `ntr_change_vs_baseline`, `p_ntr_y1_ge_target`, `p_jd_ntr_ge_goal`, `ntr_gap_to_goal`, the effective goal per scenario, `continuing_ntr`, `jd_ntr` (OUT-045) | s x k; s |
| C Academic profile | `margin_t`, `p_median_t`, `p_median_t_rho05`, `share_at_or_above_t`, `unscored_count`, `margin_q_t`, `p_pct_q_t`, `p_pct_q_t_rho05`, `pct_band_q`; `enrolled_at_or_above` (OUT-013), `enrolled_below_floor` (OUT-015), `enrolled_gpa_hi` (OUT-016), `gpa_blank_count` (OUT-018) | s x k x t; s x k x target; s x q |
| D Segment | `segment_enrolled`, `segment_lo90`, `segment_hi90`, `p_segment_goal` (normal form, DB-22), `p_segment_goal_exact` (in H), `segment_share`, `segment_apps` (OUT-053), `segment_admits` (OUT-054), `segment_merit` (OUT-057), `segment_goal` (OUT-060), `segment_approximate` (OUT-064; FR-77 flag below 30 expected) | s x k |
| E Incentive | `incentive_cost`, `incentive_paid_anyway`, `incentive_paid_anyway_share`, `additional_enrollees`, `aid_per_additional` with its kind (OUT-071), `ntr_per_additional`, `incentive_valid`, `merit_change` (OUT-068), `ntr_change` (OUT-069), `bonus_implied_by_pool` (OUT-075), `incentive_cells` (OUT-073) | s x k |
| F What-if tables | `tuition_whatif[p]` with `example_award` (OUT-084) and the two net-tuition sentences, `yield_strip[d]`, `breakeven_shift_class`, `breakeven_shift_ntr`, `pool_strip[m]` with `marker`, `pool_breakeven_m`, `class_table[N]` | s x grid; s |
| G Distribution | `full_tuition_n`, `no_merit_award_n`, `barbell`, `top_quartile_merit_share`, `top_quartile_merit` (OUT-151), Distribution `merit` (OUT-152), `evidence_extrapolated_share` | s x k |
| Narratives | The two narratives per scenario (OUT-130 to OUT-135) as the workbook prints them, hold applied | s |
| Labels and flags | Shock parts and source, segment share source; statement, masks and axes come with the record | edition; s |

**Charts:** 1 class, 2 revenue, 3 chances, 4 pool (with its companion), 5 smaller class, 6 tuition, 7 yield; as 4.0.5.

**View-specific states [S7 v0.3, S7R2-15].** As the record prints them: Baseline only, section E and the Baseline comparison rows print "--"; no incentive in any scenario, "At a glance" leaves section E out (as the Overview does) and Details prints section E with "--" (as the Summary does); target outside the supported range, OUT-370 for that scenario (PP-13).

### 4.2 View 3: policy grid

**Purpose.** Show the award each scenario sets in every fine-matrix cell beside a comparison column, the full-tuition cells, which award settings changed from the scenario's parent, the step sizes between adjacent score bands, and projected figures by cell (roadmap section 4 view 3; spec 15 items 5 and 6). Plain tables: no threshold, color scale or message on step sizes.

**Wireframe.**
```
Policy grid view
Prepared ... | statement | legend
[Scenario: S1 v]  compared with [its parent: Baseline v | Baseline]   [Case for projected figures: Middle v]
Block: [Residency: in | out]  [Segment: all | {members_label} | other]
+------------------------------------------------------------------------------+
| Award per admitted student ($)            * award setting changed from {parent}|
| LSAT band     |  GPA 3.83+            |  GPA below            |  GPA blank       |
|               | {cmp} | S1 | yield    | {cmp} | S1 | yield    | ...              |
| 170 or higher | ...   | Full tuition  |                                          |
| 167-169       |       | 14,000 *      |                                          |
+------------------------------------------------------------------------------+
| Step sizes ($): award at a band minus award at the next lower band          |
| (residency x segment x GPA class; comparison and S1 side by side)           |
+------------------------------------------------------------------------------+
| Chart 8: Where do merit dollars go?  (when the export carries merit by band) |
| [Export this view to PDF]                             Method and lineage >   |
```
- **[S7 v0.2, S7R-9]** The comparison column defaults to the scenario's parent, named in the header; Baseline is the other choice. The marker "*" means "award setting changed from {parent}" (`ledger.award_changes`, as the What-If sheet's grey fill), shown as a symbol and in the cell's accessible name, never by color alone. The dashboard shows no "differs from the comparison column" flag unless the export carries one.
- Cell order: residency (in, out), segment (blank first), `score_lo` descending, GPA class (hi, lo, blank). Band labels from the export ("158-160", "170 or higher", a single score for a one-point band).
- Award amounts carry the 4.0.9 stated reason; projected figures carry the case selector.

**Data contract.**

| Figure | Source | Grain |
|---|---|---|
| Resolved award | `AWARD_MATRIX`, keyed by cell | s x cell |
| Full-tuition flag; award setting changed from parent | scenario cell levers; `ledger.award_changes` (section 10 item C) | s x cell |
| Step sizes, keyed (residency, segment, GPA class, upper band, lower band) | `STEP_SIZES` / `ledger.awards` | s x step |
| Projected applications, admit rate, admits, yield, enrolled by cell | DB-23 addition (G-2) | s x k x cell |
| Merit by score band (chart 8) | DB-23 addition (G-2); no `sw` function today | s x band |
| Cell keys and band labels | DB-23 addition (G-1) | cell |

**[S7 v0.2, S7R-10]** Until the DB-23 export carries projected figures by cell and merit by band, view 3 leaves those columns and chart 8 out and says "Projected figures by cell will appear in a later release." This fallback governs G-2; neither figure is ever computed by the dashboard's exporter.

**Disclosure note.** Projected enrolled by cell can be below one student; shown to the named roles under policy `none` with the sign-off; any other policy is refused. Under the hold, cell-level figures show, as on the workbook's Ledger and Distribution sheets.

**States.** Scenario equals its comparison column: identical columns, no markers. Empty block: "No cells in this group."

### 4.3 Method and lineage panel

**Purpose.** On every view, a side panel (and a printable page) saying what produced the figures and how to read them.

**Wireframe [S7 v0.2, S7R-15].**
```
+------------------------------- Method and lineage ----------------------+
| This edition: Prepared {date} | Applications to date {date} | {data line}|
| > How the figures are made     (Key terms; what shapes these figures)   |
| > Notes on method              (analyst labels, range kinds)            |
| > Definitions                  (labels on this view; anchors per chart) |
| > Checks                       (per scenario)                           |
| > Lineage   Edition {short build id}, evaluator {short code hash}       |
|             [analysts: full lineage table]                              |
+--------------------------------------------------------------------------+
```

**Content.**

| Block | Content | Source |
|---|---|---|
| This edition | Prepared date; applications-to-date date; plan cycle; data line, never a path (R51-07) | Export |
| How the figures are made | Key terms (OUT-326 to OUT-330); what shapes these figures (OUT-333 to OUT-336, OUT-379, the fixed-plan note) | Printed record |
| Notes on method | `RESPONSE_LABEL`, the variation label, `ASSUMPTION_LABEL` where it applies, the segment label, `STICKER_LABEL`, `POOL_STRIP_LABEL`; range kinds | Printed record |
| Definitions | Every label on the current view with its definition; one anchor per chart | Printed record |
| Checks | Per scenario: class range, target outside the supported range, full-tuition conflicts, negative continuing revenue (CK-053) | Export checks |
| Lineage | Client roles: build id and code hash, short. Analysts: build id, code, dictionary and lock hashes, merged-config, scenario-file and cells hashes, git commit, response and shock source, small-cell policy and sign-off date, loader version, loaded and published by and when | `editions` (client-visible columns) and `edition_lineage` (analysts only; S7R-24) |

**States.** Missing piece in an older export: "Not recorded for this edition." Load error: as 4.0.8.

### 4.4 Editions list

```
Editions
| Prepared       | Applications to date | Scenarios | Status    | Visible until |       |
| Dec 14, 2026   | Dec 12, 2026         | 5         | Published | ...           | View  |
[Compare: (o) Dec 14  (o) Nov 30 ]  [Compare]
Analysts also see: Staged (Publish / Discard), Withdrawn (reason), build id, loaded by.
```
Data: `editions` rows. States: one edition (Compare disabled: "Comparison needs two published editions."); an edition expiring within 14 days (a note in its row).

### 4.5 Edition comparison [S7 v0.2, S7R-14; DB-20]

**Purpose.** Put two published editions' headline figures side by side, so a reader sees how the figures moved between dates. No difference column (a difference is a computed figure).

**Wireframe.**
```
Comparing editions
Prepared {date A}  vs  Prepared {date B}
{statement assembled from both editions' flags}   legend
[Scenario: S1 v] (scenarios matched by name)
+----------------------------------------------------------------------+
|                          | Prepared {A} | Prepared {B} |               |
| A Class size  Expected class  | ...      | ...          |               |
|               Likely range    | lo - hi  | lo - hi      |               |
| ... Overview headline rows, sections A to E, Middle case ...            |
| Settings that differ: (cap, target, range, goal, tuition, segment)      |
|               | {A value}    | {B value}    |                           |
+----------------------------------------------------------------------+
```
**Data contract.** The Overview headline positions of the two editions (printed record, Middle case) for the chosen scenario; the per-scenario settings both editions carry; each edition's date line. A setting row appears when the two editions' printed setting text differs (presentation, rule 0.1).

**States.** Scenario in one edition only: the other column "--" and "Not in the edition prepared {date}". One edition expired between selection and load: "This edition is no longer available." Different code or dictionary versions: each column uses its own edition's labels; where the labels differ, the row shows both. The two editions' statement flags are combined (a piece shows if either edition needs it).

### 4.6 Admin pages (D4) [S7 v0.2, S7R-15]

```
Admin
Members: | Name | Email | Role [v] | Status | [Remove] |   [Invite member]
Small-cell sign-off: policy none | signed {date} | scope | roles | recorded by
Audit log: [filters: user, action, date]  | time | user | action | object |
```
Visible to `admin` (members, sign-off, audit log) and `analyst` (audit log of its institutions). States: invite sent; invite failed ("The invitation could not be sent."); last admin cannot be removed; no audit rows. Invites, role changes and removals call the server-side function (6.4); the page never holds a service key.

### 4.7 Disclosure review (roadmap section 8)

Each view (4.1 to 4.6, 5.1a) passes this before D4 or D5 acceptance and again at D6 on the client's edition:

1. No student-level field in the export, the database, network responses or the PDF (automated scan, 8.5).
2. Small-cell policy `none` with a stored sign-off; otherwise refused.
3. No protected attribute anywhere (automated scan).
4. Held figures show the hold text; no held series drawn (automated with a held synthetic edition).
5. The plain-language statement present once, with the right pieces; analyst labels only in the panel (automated, as workbook test 7).
6. No code name, config key, decision ID, path or internal document in client text (automated, test 35 rules).
7. No other client's data; Scenario 4 only in its client's project; no other fixture-derived scenario (S7R-27).
8. Guardrail vocabulary absent (automated, test 7 list).

---

## 5. Live what-ifs (option C, D5)

### 5.1 Editable levers

The What-If sheet's live levers, plus a draft's name and description (description is display-only on the What-If sheet; on the dashboard it is a draft field, at most 200 characters, one line).

| Group | Levers (scenario-file names) |
|---|---|
| Header | `tuition_increase_pct`, `award_scale_with_tuition`, `pool_multiplier`, `specialty_usd`, `need_total`, `class_target`, `class_cap`, `class_range` (lo, hi), `bonus_usd`, `bonus_scope`, `bonus_min_score`, `segment`, `segment_pool_lift_pct`, `segment_goal`, `yield_shift_pts`, `yield_shift_pts_in`, `yield_shift_pts_out`, `yield_shift_pts_segment`, `discount_target` |
| Per cell | `admit_rate`, `award_usd`, `full_tuition` |
| Text | `name`, `description` |

Lever labels are the What-If sheet's labels (part of the What-If record, section 10 A) or their `dashboard_text.csv` wording. A draft is a child of one of the edition's scenarios and inherits every lever it does not set. A draft cannot be the parent of another draft in v1 (judgment call). Validation is `sw`'s own (`scenarios_from_specs`). **[S7 v0.3, S7R2-13]** Each `ConfigError` carries an error code and the field it names (request to the workbook track, section 10 item F); the service returns the code and field, and the browser shows the plain wording for that code from `dashboard_text.csv`. No `sw` message text reaches a client (test 35 scan over every 422 response).

### 5.1a Lever editor wireframe and states [S7 v0.2, S7R-15]

```
What-if                                    [My drafts v] [Saved scenarios v]
Built from: [Baseline v]   Name: [__________]   Description: [__________]
+------------------------------ Settings --------------------------------+
| Tuition increase over the base year (%)   [ 4.0 ]  (Baseline: 3.5)      |
| Applications as a multiple of the base year [ 1.10 ]                     |
| Class target [ 138 ]  Class cap [ 140 ]  Acceptable range [132]-[140]   |
| Incentive per admitted student ($) [   ]  Who receives it [ v ]  ...    |
| Change in yield (points) [  ]  in-state [ ] out-of-state [ ] segment [ ] |
+------------------------------ By cell ---------------------------------+
| [Residency v] [Segment v]   LSAT band x GPA: admit rate | award | full tuition |
|   inherited values in italics; edited values marked "edited"             |
+--------------------------------------------------------------------------+
[Compute]  [Save]  [Save as copy]  [Discard]     status line
```
Results appear in views 2 and 3 as one more column, marked "Draft".

| State | Behavior |
|---|---|
| Computing | Progress after 1 s; Compute stays enabled; a newer Compute replaces the older request on the server (5.5) |
| Not updated | After an error, the previous result stays, marked "not updated" |
| 422 | The plain wording for the error code beside the field it names; nothing computed |
| 409 | "This edition was built with an earlier evaluator; live what-ifs are available on the newest edition." Editor read-only |
| Stale save | "Someone else saved this scenario since you opened it." Offers Save as copy |
| Service down | "Live what-ifs are unavailable right now." Published views unaffected |
| Edits unsaved on leaving | Browser prompt before closing the page |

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
Response (200) **[S7 v0.2, S7R-8]**:
```json
{ "request_hash": "sha256", "code_hash": "...", "dictionary_hash": "...", "requirements_hash": "...",
  "edition_id": "...", "computed_at": "ISO time", "duration_ms": 0,
  "scenario": { "name": "...", "parent": "...", "levers": {}, "cell_levers": [] },
  "record": { "...": "the printed record for the edition's scenarios plus the draft (section 10)" },
  "ranges": { "...": "keyed contract ranges and added figures for the same run" },
  "checks": [ { "scenario": "...", "check": "...", "status": "OK or message" } ] }
```
**[S7 v0.3, S7R2-4]** The response carries the whole run's printed record, not the draft's slice: appending a draft can change build-wide layout (class-table band columns, whether section E shows, the statement, chart axes). While a draft is shown, the view renders every column from the response; the published scenarios' figures in it equal the edition's (identity, 8.2), and only layout may differ. Closing the draft returns to the edition's record.

Service steps: verify the JWT; read `editions` and the caller's membership with the caller's JWT (row-level security applies); refuse with 409 unless the service's code, dictionary and lock hashes equal the edition's and the edition is published and unexpired (analysts: also staged); read `edition_inputs` through the restricted function (6.4); append the draft as a child of `parent`; run `make_run` and the writer in record mode (no file, no LibreOffice); return the run's record, ranges and checks. Cells, config and the other scenarios always come from the stored edition.

Errors: 400 malformed; 401; 403; 404 edition or parent not found; 409 hash mismatch or edition not live; 422 lever invalid (error code and field); 429 too many requests; 500, 503, 504 ("The figures could not be computed. Your edits are kept; try again."). Messages carry no figures.

### 5.3 Latency

Target, proposed and confirmed in D2: p95 at most 5 s warm and at most 15 s from a cold start, at the client's scenario and cell counts, measured from the browser. **[S7 v0.2, S7R-18]** Measured over 200 requests after a warm-up: 50 each of a header-lever draft, a per-cell award draft, an incentive draft and a draft with three levers combined, at one request at a time; cold start measured over 20 forced cold starts. The reviewer's cloud run (about 0.2 s for `make_run`, `compute` and `dump` with five scenarios and 90 cells) suggests the ledger is fast; the writer's record pass is new and D2 measures it.

### 5.4 Drafts and saved scenarios (DB-8, DB-16, DB-19)

| | Draft | Saved |
|---|---|---|
| Visible to | Its author | The institution's named roles and Frankel analysts |
| Labeled | "Draft" | "Saved by {name}, {date}; not part of a published edition" |
| Edited by | Author | Author; others "Save as copy" |
| Lives | With its edition (DB-18) | With its edition (DB-18) |
| Enters an edition | Never | Only when an analyst adopts it and builds (5.6) |

A saved scenario stores levers, not figures; figures are recomputed on open (cached by `request_hash`) and labeled with the computation time. **[S7 v0.3, S7R2-6]** A draft is created only through `create_draft`, a `security definer` function that sets `author` to `auth.uid()`, `status` to draft, `version` to 1, takes `institution_id` from the edition, and refuses an edition that is not published and unexpired; clients have no `insert` on `scenario_drafts`. Each draft row carries the author's display name for "Saved by {name}". **[S7 v0.2, S7R-13]** Status changes (draft to saved, saved to archived, adopted) go only through `security definer` functions; clients may update only `name`, `description`, `levers` and `cell_levers` of their own rows while the status is draft or saved, with the `version` checked in the function.

### 5.5 Concurrency

- Requests are stateless for figures. **[S7 v0.2, S7R-18]** Limits (one request in flight per user, a rate per institution) are enforced with a small store; D2 names it (a Postgres table `whatif_requests` in the client project, or the host's own store). **[S7 v0.3, S7R2-14]** A newer request from the same user replaces the in-flight record; the older request's result is discarded when it finishes.
- **[S7 v0.3, S7R2-5]** Identical requests (same `request_hash`: edition, canonical parent, levers, cell levers, name, description, the three hashes) return the cached result. The cache is read and written only by the service through its functions; no user role selects it.
- A save with a stale `version` is refused with the message in 5.1a.
- A new edition published while a draft is open: the draft stays on its edition; a banner offers "Copy this draft to the newest edition" (levers copied, figures recomputed).

### 5.6 From a saved scenario to an edition (DB-16)

1. An analyst marks a saved scenario "adopted for the next build" (through a function; audit-logged).
2. On the Mac, `dashboard/loader/pull_adopted.py` writes the adopted scenarios' levers to a scenario-file fragment under `~/client_data/<client>/`, refusing in-repository paths (the PD1-02 rule).
3. The analyst merges it into the run-time scenario file, builds the workbook and exports the edition. The new scenario's description is written with the client and carries "from a scenario saved by {name} on {date}".
4. The saved scenario stays on its old edition, marked "adopted into the edition prepared {date}".

### 5.7 Audit log [S7 v0.2, S7R-13, S7R-18]

Events: account invited, role changed, removed; login (Supabase Auth logs, linked); edition loaded, published, withdrawn, expired, deleted; draft created; what-if computed (user, edition, request hash, duration, status; no levers, no figures); scenario saved, renamed, archived, adopted; PDF exported (view, edition). Every row is written by a `security definer` function or trigger, never by a client `insert`. **[S7 v0.3, S7R2-16]** Client-side events use `record_client_event`, which sets `user_id` to `auth.uid()`, takes the institution from the caller's membership, accepts actions from a closed list (client roles: PDF export only) and stores only view and edition ids in `details`. Readable by `admin`; analysts see their institutions'. Kept for the engagement plus one year (DB-18). D4 events (load, publish, withdraw, PDF export, membership changes) are tested at D4; D5 events at D5.

### 5.8 Failure behavior

- Service down: published views keep working; the editor shows "Live what-ifs are unavailable right now."
- Hash mismatch: 409, read-only.
- A lever outside the reject range: 422 with the `sw` message; the previous result stays.
- A lever inside the reject range but outside the supported range: computed, with OUT-370 and the Checks status, as in the workbook.

---

## 6. Data model, loader, security

### 6.1 Tables (one Supabase project per client; DB-5, DB-12, DB-13, DB-17)

Migrations in `dashboard/supabase/migrations/`, numbered as in the 509 repository. The pipeline schema's `scenarios` table and its `min_cell_size >= 10` check are not used.

| Table | Key columns | Client roles |
|---|---|---|
| `institutions` | `id`, `slug`, `name`, `client_id` (config `client.id`) **[S7R-3]**, `is_synthetic`, `small_cell_policy` (check `= 'none'`), `small_cell_signoff` (date, scope, roles, recorded_by) | Select own |
| `memberships` | `user_id`, `institution_id`, `role`, `active` | Select own row |
| `editions` | `id`, `institution_id`, `build_id` (unique per institution), `prepared`, `pool_ytd_as_of`, `plan_cycle`, `status`, `visible_until`, `format_version`, `code_hash`, `dictionary_hash`, `requirements_hash`, `export_sha256` | Select where published and `now() < visible_until` (tested directly, not through the daily job) |
| `edition_lineage` **[S7R-24]** | `edition_id`, input hashes, git commit, sources, loader version, `loaded_by`, `loaded_at`, `published_by`, `published_at`, `withdrawn_reason`, the loader's fixture attestation (4.7 item 7) | None |
| `edition_scenarios` | `edition_id`, `ord`, `name`, `parent`, `description`, `color`, `levers`, `cell_levers`, `provenance` | Select (with edition) |
| `edition_cells` | `edition_id`, `ord`, `cell_id`, `residency`, `segment`, `score_lo`, `gpa_class`, `band_label` | Select (with edition) |
| `edition_ranges` | `edition_id`, `range_name`, `grain`, `row_keys`, `col_keys`, `values` (jsonb each) | Select (with edition) |
| `edition_record` | `edition_id`, `sheet`, `record` (jsonb: the printed record of one client sheet) | Select (with edition) |
| `edition_checks` | `edition_id`, `scenario`, `check`, `status` | Select (with edition) |
| `edition_inputs` | `edition_id`, `cells_history`, `config_merged`, `scenario_file`, `inputs_sha256` (DB-15) | None; analysts select; the compute service through a function |
| `scenario_drafts` | `id`, `institution_id`, `edition_id`, `author`, `author_name`, `parent`, `name`, `description`, `levers`, `cell_levers`, `status`, `version`, timestamps | Own drafts; saved of own institution; no insert (`create_draft`); column-limited update (5.4) |
| `whatif_cache` | `request_hash`, `institution_id` **[S7R-23]**, `edition_id`, hashes, `result`, `created_at` | None **[S7R2-5]**; the service through its functions |
| `whatif_requests` | per-user in-flight and rate records (if D2 chooses Postgres) | None |
| `audit_log` | `id`, `institution_id`, `user_id`, `action`, `object_ref`, `details` (no figures), `at` | None (admins and analysts by policy) |

One jsonb row per range keeps the dump's mixed numbers, text and nulls exactly (judgment call).

### 6.2 Edition export (`efa-fao-edition/1`) [S7 v0.2, S7R-2, S7R-4, S7R-5]

Written by `dashboard/compute/export_edition.py` on the Mac. It is a thin wrapper: it reads the build's RunLog, refuses `reproduce` first, reruns the build's inputs through `sw` (`load_config`, `load_cells`, `scenarios_from_specs`, `make_run`) and calls the workbook track's record mode and range export (section 10). It refuses unless the computed `build_id` equals the RunLog's.

```
{ "format": "efa-fao-edition/1",
  "edition": { build_id, prepared, pool_ytd_as_of, client_id, plan_cycle, base_cycle, mode: "live",
               data_kind, data_seed | data_cohorts, code_hash, dictionary_hash, requirements_hash,
               response_source, shock: {source, s_year, s_base, s}, hold_position_rows,
               small_cell_policy, ntr_goal_basis, segment: {name, members_label, within, share_source} },
  "lineage": { git_commit, merged_config_hash, scenarios_hash, cells_hash, uncommitted_files },
  "scenarios": [ {name, parent, description, color, levers, cell_levers} ],
  "cells": [ {cell_id, residency, segment, score_lo, gpa_class, band_label} ],
  "ranges": { "<RANGE_NAME>": {grain, row_keys, col_keys, values} },
  "record": { "<sheet>": [ {cell, dictionary_id, placeholders, kind, shown_text, value, number_format, align, bold_runs, scenario, case, block} ],
              "charts": [ {chart, title, note, axis_titles, axis_note, series, reference_lines, legend, value_axis} ] },
  "checks": [ {scenario, check, status} ] }
```
plus a separate inputs file `{cells_history, config_merged, scenario_file}` (D5; DB-15).

- Every range is keyed: row and column keys come from the workbook track's range export (section 10 C), never from a layout the wrapper re-derives.
- The hold is applied by the writer to every printed position (the record shows what the workbook shows) and by the export to every range and added figure through `contract.is_held` and `held_strip_col`; the wrapper adds no figure of its own.
- **Location.** Client editions are written to `~/client_data/<client>/editions/<build_id>/` (edition file and inputs file); the wrapper and loader refuse any path inside the repository (case-insensitive, links resolved, as PD1-02). Synthetic editions may be written to `dashboard/output/`, which D3 adds to `.gitignore` (checked with `git check-ignore` in 8.1; S7R2-18). The inputs file stays beside the build on the Mac, under the build's retention.
- **Messages.** Every wrapper and loader message names keys, ranges, checks and positions, never values.
- **Size.** About 66 KB for the synthetic dump (58 ranges; the largest, `CT_CLASS_TABLE`, 1,305 values); cell-level figures add about 6,750 values at 90 cells and five scenarios; the record adds the client sheets' text; measured in D3.

### 6.3 Loader

`dashboard/loader/load_edition.py`, run by Claude Code on Jason's Mac with the client project's service key from the macOS keychain or an environment variable outside the repository. It refuses, writing nothing, when:

1. The JSON fails the format schema, or a range's keys do not match its value, display and format shapes.
2. `mode` is not `live`.
3. `small_cell_policy` is not `none`, or the institution has no stored sign-off.
4. `data_kind` is `client` and the institution `is_synthetic`, or the reverse.
5. **[S7R-3]** The export's `client_id` differs from the institution's `client_id`, or the project URL differs from the one recorded for that client in the loader's local settings (outside the repository).
6. `uncommitted_files` is not empty for a client edition.
7. **[S7R-29]** Any key matches the deny list (exact key patterns: `student_id`, `applicant_id`, `lsac_id`, `email`, `first_name`, `last_name`, `dob`, `date_of_birth`, `zip`, `zip5`, `race`, `ethnicity`, `gender`, `sex`, and their case variants; scenario and cell `name` keys are allowed), or any text matches the protected-attribute vocabulary.
8. **[S7R2-1]** A record position fails the test 35 scan (code name, config key, decision ID, path, internal document) once dashboard adaptations are applied, or a sheet name remains that `dashboard_text.csv` does not adapt.
9. The build id is already loaded for the institution (3.2).
10. **[S7R-4]** The edition file's path is inside the repository for a client edition.

It writes the edition as `staged` in one transaction, then reads it back under an analyst session and compares with the file (8.1). **[S7R2-7]** The read-back uses a dedicated synthetic-test analyst account with a TOTP factor whose secret is in the Mac's keychain, so the session reaches `aal2`; D3 confirms this works from a script, or the read-back uses a read-only database role instead. Publishing is a separate act in the app.

### 6.4 Security [S7 v0.2, S7R-11, S7R-12, S7R-13]

- **Projects and deployments (DB-17).** One Supabase project, one app deployment and one compute deployment per client, same code, separate URLs, keys and logs; one more for the synthetic demo; never the public 509 project.
- **Hosting sign-off.** The compute host is a Vercel Python function or a container service (DB-13, DB-OD-2). If D2 chooses a host other than Vercel, Cat's hosting sign-off is extended to it (provider, region, log retention) and recorded before any client edition's inputs reach it (DB-26).
- **Auth.** Supabase Auth; invite-only; public sign-up off; no default role. Frankel roles need `aal2` (second factor), checked in every policy that grants them more than a client role and **[S7R2-7]** inside every Frankel-only function (publish, withdraw, adopt, sign-off record, audit read) and in the invite Edge Function, from the caller's JWT, as well as the role. Login method (magic link or password) confirmed by the D4 builder against the client's mail system.
- **Server-side paths.** Invites, role changes and removals: a TypeScript Supabase Edge Function using the Auth admin API (Deno; DB-5's Python limit does not apply), callable by `admin` only, with the service key in the project's secrets. Publish, withdraw, adopt, draft status changes and every audit row: `security definer` SQL functions that check the caller's role.
- **Row-level security.** Enabled on every table, per the 6.1 column "Client roles". No `insert`, `update` or `delete` on edition tables for any user (loader only). Column privileges limit client updates on `scenario_drafts` (5.4).
- **Compute service credential.** No service-role key and never the project's JWT signing secret on the host **[S7R2-12]**. The service reads `editions` and memberships with the caller's JWT, and reads `edition_inputs` and reads and writes `whatif_cache`, `whatif_requests` and `audit_log` only through `security definer` functions, connecting as a Postgres login role with `EXECUTE` on those functions only (through the connection pooler). A test shows the credential cannot read or write any other table.
- **Keys.** The anon key is the only key in the browser; a build check scans the bundle for service keys.
- **Logs.** Request ids, user ids, durations, statuses; never levers, figures or request bodies (host settings confirmed in D2).
- **Transport.** HTTPS only; a content security policy allowing only the app's origin, the client's Supabase project and its compute service; no third-party scripts or analytics.

### 6.5 Size

Small: tens of ranges, a few thousand values per edition at five scenarios and about 90 cells (6.2).

### 6.6 Retention [S7 v0.2, S7R-18, S7R-23]

Scheduled jobs in each client project (`pg_cron`, or the host's scheduler if `pg_cron` is unavailable; the D3 builder confirms): daily, set `expired` when `visible_until` passes; delete an edition, its drafts and its cache 30 days after `visible_until`, with an audit row (DB-18). Cache rows are also deleted 30 days after creation (both rules apply; the earlier wins). Each job has a test on a branch database with the clock moved.

---

## 7. Compute host and the D2 spike

### 7.1 Requirements

| Requirement | Detail |
|---|---|
| Runtime | Python 3.12; `sw/` and its run-time imports at the versions in `requirements.lock` (numpy, scipy, pandas, PyYAML, xlsxwriter for the writer's record mode); no LibreOffice, openpyxl or pytest |
| Code identity [S7R-20] | Deployed from a git tag with every `sw/*.py`, `dictionary.csv` and `requirements.lock` byte for byte; reports `code_hash` as `sw/build.py` computes it, and the dictionary and lock hashes |
| Data access | 6.4 (caller's JWT; restricted functions) |
| Latency | 5.3 |
| Isolation | One deployment per client project (DB-17) |
| Logs | 6.4 |
| Region | Same as the Supabase project |
| Hosting | Vercel, or a container service with Cat's sign-off extended first (DB-26) |
| Figures | Within the 8.2 tolerance of the Mac's for the same request |

### 7.2 Spike questions (D2; decides DB-OD-2)

For each candidate, a builder session deploys a minimal `/evaluate` on the synthetic edition and answers:

1. Does `requirements.lock` resolve on the host's Linux image with the same versions? Which wheels differ?
2. Package size against the host's limit.
3. Cold start; warm p50 and p95 under the 5.3 mix; where the time goes, the writer's record pass separately.
4. Request time limits; how a timeout is reported.
5. Reading `edition_inputs` through the restricted function: latency; whether per-instance caching is safe.
6. **[S7R-17]** Pass or fail against the fixed tolerance (8.2): every printed figure on the host against the Mac for the same requests.
7. **[S7R-20]** The reported code, dictionary and lock hashes equal the Mac's for the same commit.
8. **[S7R-12, S7R2-12]** How the host connects as the function-only Postgres role (pooler, TLS), where its password is stored; confirm neither the service-role key nor the JWT secret is needed.
9. **[S7R-18]** Where the in-flight and rate limits live.
10. Secrets, log settings (request bodies off), region, cost at 3 to 5 users and tens of requests a day, effort per client deployment.
11. For a container service: what Cat's sign-off would need (provider, region, log retention).

Accepted when DB-OD-2 is decided with these answers in a report file.

---

## 8. Tests and acceptance

Tools (judgment call): Vitest, Playwright, pytest, and SQL tests against a branch or local database (pgTAP where available; the D3 builder confirms).

### 8.1 Exporter and loader (D3)

- The export's ranges equal `contract.dump(run)` where the contract has them (exact; text exact).
- `git check-ignore dashboard/output/x.json` succeeds.
- Every range's keys match its shapes; every strip row's keys equal `contract.strip_rows`.
- A held synthetic export (hold on): every position the workbook holds prints the hold text, the added figures included (as workbook test 27). **[S7R-2]**
- The wrapper refuses a reproduce build and a build id mismatch; it never imports `sw.reproduce`.
- Loader round trip: everything read back under an analyst JWT equals the export (exact; numbers as IEEE doubles); a crafted export with NaN and infinity values is refused or round-trips as specified.
- A crafted export for every refusal in 6.3, including wrong `client_id`, wrong project and in-repository path. **[S7R-3, S7R-4]**
- Messages: a crafted failing export with known values; no message contains a value.
- Deny-list scan of a real synthetic export: no match.

### 8.2 Parity (FR-73) [S7 v0.2, S7R-17]

- **Record equals the printed workbook (workbook track, with DB-29).** For the main, held and flagged-range synthetic builds, every record position's shown text equals the text at the same sheet and cell in the workbook's PDF render (`sw/lo.py`, which applies the 5% and 95% clamp, the hold and the masks), read from the render's recalculated cells. **[S7R2-2]**
- **Dashboard equals record (D4).** For one synthetic build (two for 4.5), Playwright reads every printed position on views 2, 3 and 4.5 (`data-sheet`, `data-cell`) and compares the screen text with the record's shown text, or with the `dashboard_text.csv` wording where a position is adapted.
- **Export equals ledger (D3).** As 8.1.
- **Endpoint equals ledger (D5).** For drafts covering every lever in 5.1 (one lever each, plus three combined), the endpoint's record and ranges equal the record mode and range export run locally on the edition's inputs with the draft appended. Tolerance fixed now as test 3's: exact for integers and text, 1e-6 relative otherwise with 1e-9 absolute near zero **[S7R2-11]**; a text difference is reported with its underlying figures; D2 reports pass or fail against it.
- **Ledger equals Excel (D5).** For the same drafts, build a workbook from the edition's inputs with the draft appended and run the workbook suite's Excel parity (test 3, LibreOffice forced recalculation).
- **Identity (D5).** A draft with no edits returns exactly its parent's published figures, apart from the parent-dependent incentive rows (checked against their definitions), and leaves every published column's record unchanged, layout included. A draft that cuts a new score band adds that class-table column for every scenario, as the workbook would. **[S7R2-4]**
- **PDF equals screen (D4).** The PDF's extracted text holds the same printed values as the screen for the exported view.

### 8.3 Security (D3, D4, D5)

A matrix test: each role (three client roles, analyst with and without `aal2`, admin, a user without membership, anonymous, the compute service's credential) x each table and function x each operation x edition status (staged, published, withdrawn, expired), with the expected allow or deny. Plus: cross-institution reads denied in the synthetic project's two demo institutions; another author's draft invisible, the what-if cache unreadable by any user role **[S7R2-5]**; a client cannot insert a draft directly, and `create_draft` refuses a staged, withdrawn or expired edition **[S7R2-6]**; a client cannot change a draft's status, author, institution, edition or version directly; a client cannot insert an audit row, and `record_client_event` refuses any action outside its list **[S7R2-16]**; analyst and admin sessions at `aal1` are refused by every Frankel-only function and the invite Edge Function **[S7R2-7]**; the service key absent from the browser bundle; invite-only (a sign-up attempt fails; a new user without membership sees nothing).

### 8.4 Accessibility (D4)

WCAG 2.2 AA. axe-core on every view and state: no serious or critical violations. Keyboard path through every control; visible focus; every chart has its table; no information by color alone; scenario colors checked for contrast, with direct labels where a color fails.

### 8.5 States, disclosure, ranges (D4)

Each state in 4.0.8 and each view's states rendered from crafted exports (empty, held, flagged range, unreachable class-table rows, no incentive, invalid incentive, no segment cells, single scenario, expired, withdrawn). Disclosure checklist items 1, 3, 4, 5, 6 and 8 automated (4.7); the item 6 scan includes workbook sheet names **[S7R2-9]**. 6.6 jobs take an as-of date argument so the tests can move the clock. **[S7R-16]** The 4.0.9 test: every rendered figure sits in a block that shows its cases or range or carries a stated-reason line.

### 8.6 Acceptance per phase

| Phase | Accepted when |
|---|---|
| D1 | v0.1 reviewed (done); v0.2 focused re-review with findings settled; Design artifact of views 2 and 3 marked up by Jason and settled (DB-24); Jason's sign-off |
| D2 | Spike report; DB-OD-2 decided; Cat's sign-off extended if the host is not Vercel |
| D3 | 8.1, 8.3 (tables, functions, jobs) pass; section 10 item C delivered or the section 10 fallback in use (items A and B needed by D4); synthetic project created |
| D4 | 8.2 (dashboard equals workbook, PDF), 8.3, 8.4, 8.5 pass on synthetic data; D4 audit events (5.7); builder report and separate reviewer report; Jason's walkthrough; optionally a look by the client's enrollment team on the synthetic deployment (DB-24) |
| D5 | 8.2 (endpoint, Excel, identity) pass; latency (5.3) within target; concurrency (stale save, cache hit, cancel, limits); D5 audit events; builder, reviewer, Jason's walkthrough |
| D6 | PD-2 accepted; client edition loaded with Scenario 4; named accounts; disclosure review on the client edition; walkthrough with a client enrollment-team user (roadmap phase 4; DB-24); pre-delivery review; Jason's sign-off |

Every builder prompt ends with "write the report to a file before the session ends". Builder and reviewer are separate fresh sessions.

---

## 9. Export

- **PDF of a view (DB-11).** Client-side with `@react-pdf/renderer`: the view as shown, with the date line, the statement once per page, the "--" legend, section titles with "(continued)" (FP-02), "page n of N" over the whole file, at most two charts per page (0G item 12), "--" right-aligned and text left-aligned, and the confidentiality footer. Charts drawn from the same printed values and axis settings. File name `{institution slug} {view} {prepared date}.pdf` from letters, digits, spaces, hyphens and periods; view 3's reads "Policy grid view" (S7R-26). Each export recorded through the audit function. Draft results export with the draft banner on every page.
- **Aggregates only.** The PDF holds only what the view shows.
- **No CSV or Excel download in v1** (judgment call; what would change it: a client request).
- **Files rule.** The client's own export of its view is its action; Frankel staff sending dashboard PDFs follow `CLAUDE.md` (named roles, secure channel).

---

## 10. Request to the workbook track (DB-14 widened by DB-23, reframed by DB-29; through Jason)

After `polish-accepted` (tagged Dec 18 on `e4d3364`). The workbook writer and `sw` provide what the dashboard reads; the dashboard's wrapper and compute service only call them. Gaps it closes: G-1 to G-4 (`Review_S7_v0.1.md` section 2, S7R-1) and the printed-layer gaps (`Review_S7_v0.2.md`, S7R2-1 to S7R2-4, S7R2-9).

| Item | What |
|---|---|
| A. Record mode of the writer | `sw/workbook.py` can run on a `Run` without writing a file or calling LibreOffice and return the printed record: for every cell it places on a client sheet (About These Figures, Overview, Charts, Summary with Scenario Descriptions, Definitions and Notes on method, and the What-If `AWARD_MATRIX` block and Distribution step-size table that view 3 shows), the sheet and cell, dictionary row id and placeholders where the cell comes from the dictionary, the kind (label, figure, text outcome, footnote, heading, statement, narrative), the text as shown (number format applied; "--", hold text, "under 5%" and "over 95%" and text outcomes as the workbook and its PDF render show them), the underlying value where there is one, number format, alignment, bold runs, and the scenario, case and block it belongs to. Built from the writer's own maps (`self.printed`, `overview_cells`, the display copies); no second set of rules |
| B. Chart record | For each chart as built: title, note (with the axis note when applied), axis titles, series and their source positions, outcomes included or left out, order, legend entries, reference lines, value-axis settings (`fit_chart_axes`) |
| C. Keyed ranges and added figures | Every contract range with row and column keys from `sw`'s structures; contract names for the printed figures without one (the S7R-1 list and those the record exposes), the effective goal per scenario, the cell-level ledger figures (applications, admit rate, admits, yield, enrolled by cell x scenario x case), merit by score band as an `sw` function, `ledger.award_changes` per scenario; the hold applied (`is_held`, `held_strip_col`) |
| D. Checks | Every Checks row the client workbook prints, per scenario, with its status text |
| E. Runs with a draft | A and B work on a run with an appended scenario; the record then reflects the whole run's layout |
| F. Error codes | Each `ConfigError` the scenario loader raises carries a stable code and the field it names (S7R2-13) |

Tests asked for: test 9 enumerates the new contract names; the record equals the PDF render at every recorded position for the main, held and flagged-range synthetic builds (8.2); a dry pass on a synthetic run lists every client-sheet cell the writer places, and the record covers each (the reviewer's suggested check); every recorded label position resolves to a dictionary row or a named literal; Excel parity covers the new named ranges.

Also asked (text only): move the literal footnotes and Notes-on-method entries into `dictionary.csv` where practical (the record carries them either way); qualify spec 0G item 14's deferral as "workbooks" (DB-28); mention edition export and record mode in the guides.

**Fallback (DB-14, conditioned by S7R-10; S7R2-10).** Without items A and B no view has its text, so D4 waits for them. D3 (schema, loader, security, exporter skeleton on keyed ranges) can proceed on item C alone or on the route A fallback for keys; any figure read that way is shown only with a test against the workbook cell that prints it.

## 11. Decisions

| ID | Decision |
|---|---|
| DB-OD-2 | Open: compute host, decided by D2 (7.2) |
| DB-14 to DB-22 | Accepted Dec 17 before the review (see `DECISIONS.md`) |
| DB-23 | DB-14 widened: the workbook track's export function returns keyed ranges, added figures, checks, display masks, printed text and chart axes, tested against the printed workbook (section 10) |
| DB-24 | Design artifact of views 2 and 3 after v0.2 settles and before sign-off; walkthrough with a client enrollment-team user at D6; Jason may also show the synthetic deployment to that team at D4 |
| DB-25 | Synthetic demo exempt from the small-cell default rule when shown to prospects (synthetic data, no real students; Jason, Dec 17); its sign-off record says so |
| DB-26 | If the compute host is not Vercel, Cat's hosting sign-off is extended before client inputs reach it |
| DB-27 | The S7R dispositions in section 14 |
| DB-28 | DB-20 adds edition comparison to DB-1's v1 list; workbook spec 0G item 14's deferral is read as workbooks only |
| DB-29 | DB-23 reframed: the request to the workbook track is the writer's printed record (record mode, chart record, keyed ranges and added figures, checks, drafts, error codes), tested against the workbook's PDF render (section 10); the dashboard renders from the record |
| DB-30 | DB-25's exception written into `CLAUDE.md` (Rules) and methodology section 9; Cat confirmed (Jason, Dec 18) |
| DB-31 | The S7R2 dispositions in section 15 |

---

## 12. Judgment calls

| Item | Choice | What would change it |
|---|---|---|
| 3.6 | What-ifs only on editions whose hashes match the service | Need for what-ifs on older editions |
| 4.2 | Comparison column defaults to the parent | Jason prefers Baseline |
| 4.5 | No difference column; settings rows by text comparison (presentation) | Jason wants differences (computed in Python at publish) |
| 5.2 | A draft shows the whole run's record, so published columns may change layout while it is open | Jason prefers the edition's layout fixed (then the record function takes the edition's layout as input) |
| 5.1 | A draft's parent is an edition scenario | Clients want chains of drafts |
| 6.1 | One jsonb row per range | A need to query single figures in SQL |
| 6.4 | Edge Function for invites; `security definer` functions for writes | A platform limit found in D3 |
| 8 | Vitest, Playwright, pytest, pgTAP | A tool unavailable |
| 9 | No CSV download in v1 | Client request |

## 13. Not verified

- The record mode (section 10 A, B) is specified from the reviews' reading of `workbook.py` (`self.printed`, `overview_cells`, display copies); the workbook track's dry pass settles what it covers and how long it takes.
- Whether `sw/lo.py`'s render cells give the clamp and mask text in a form a test can read directly (the reviewer found the clamp re-applied in Python in the render); the workbook track confirms with the 8.2 record test.
- No held, flagged-range or `all_jd` build was run by either review or here.
- Supabase: Auth (invite with sign-up off, `aal2` in policies and in `security definer` functions, TOTP from a script), Edge Functions, `pg_cron`, function-only Postgres login roles through the pooler, column privileges: not checked against current documentation; the D3 builder confirms. Recharts error bars and `@react-pdf/renderer` text extraction: D4.
- Host limits and the writer's run time on the host: D2.
- Dashboard text (4.0.7), including the sheet-name adaptations: not drafted.

## 14. Review dispositions (`Review_S7_v0.1.md`; DB-27)

Section references in this table are to v0.2. DB-29 restructured section 10 and replaced the display mask and text export with the printed record; section 15 records the effect.

| ID | Severity | Disposition | Where |
|---|---|---|---|
| S7R-1 | High | Accepted: full list of printed figures without contract names, by dictionary id, in the view 2 contract and the DB-23 request | 4.1, 10 B |
| S7R-2 | High | Accepted: hold applied by the export function to every printed position; held synthetic export tested | 4.0.4, 6.2, 8.1 |
| S7R-3 | High | Accepted: `client_id` on institutions; loader refuses a client or project mismatch | 6.1, 6.3, 8.1 |
| S7R-4 | High | Accepted: exports under `~/client_data/<client>/editions/`; in-repository paths refused; messages without values | 6.2, 6.3, 8.1 |
| S7R-5 | Medium | Accepted: every range keyed by the export function | 6.2, 10 A, 8.1 |
| S7R-6 | Medium | Accepted, by route B (DB-23): display masks from Python; 5%/95% rule conditional; flagged-range rule extended to strips | 0.2, 4.0.4, 10 D |
| S7R-7 | Medium | Accepted: printed text from the export; `STICKER_LABEL` under the tuition table and chart 6; footnotes and lever labels requested | 4.0.3, 10 E |
| S7R-8 | Medium | Accepted: draft responses carry the printed slice; refusal on code, dictionary or lock hash | 3.6, 5.2 |
| S7R-9 | Medium | Accepted: comparison column defaults to the parent; marker named "changed from {parent}" | 4.2 |
| S7R-10 | Medium | Accepted: fallback conditioned; 4.2's fallback governs G-2; merit by band never computed by the wrapper | 4.2, 10 |
| S7R-11 | Medium | Accepted: Cat's sign-off extended for a non-Vercel host (DB-26) | 6.4, 7.1, 7.2, 8.6 |
| S7R-12 | Medium | Accepted: no service key on the host where possible; caller's JWT; restricted functions | 6.4, 8.3 |
| S7R-13 | Medium | Accepted: Edge Function for invites; `security definer` functions for writes and audit; column privileges; `aal2` | 2, 5.4, 5.7, 6.4, 8.3 |
| S7R-14 | Medium | Accepted: edition comparison view | 4.5 |
| S7R-15 | Medium | Accepted: wireframes and states for the panel, editor and admin pages | 4.3, 4.6, 5.1a |
| S7R-16 | Medium | Accepted: per-view rule and test | 4.0.9, 8.5 |
| S7R-17 | Medium | Accepted: tolerance fixed at FR-72's; screen compared with the workbook's printed text | 4.0.6, 8.2, 7.2 |
| S7R-18 | Low | Accepted: latency sample, jobs, statement test, audit timing, MFA and invite tests, limit store | 5.3, 5.5, 5.7, 6.6, 8.3, 8.5 |
| S7R-19 | Low | Accepted: geometry is not a figure; whiskers between contract ends; marker from the contract; axes from Python | 0.1, 4.0.5, 10 F |
| S7R-20 | Low | Accepted: hash scope and lockstep stated; D2 confirms the hash on the host | 3.6, 7.1, 7.2 |
| S7R-21 | Low | Accepted with Jason's timing (DB-24) | 8.6 |
| S7R-22 | Low | Accepted: DB-28; request to qualify 0G item 14 | 10, 11 |
| S7R-23 | Low | Accepted: `institution_id` on the cache; both deletion rules stated | 6.1, 6.6 |
| S7R-24 | Low | Accepted: analyst-only lineage in its own table | 4.3, 6.1 |
| S7R-25 | Low | Accepted: a re-dated unchanged build is refused; stated | 3.2 |
| S7R-26 | Low | Accepted: policy document out of v1; view 3 PDF titled "view" | 1, 9 |
| S7R-27 | Low | Accepted: fixture-derived scenarios other than Scenario 4 excluded; reproduce refused first | 0.6, 4.7, 6.2 |
| S7R-28 | Low | Accepted with Jason's confirmation (DB-25) | 0.5 |
| S7R-29 | nit | Accepted: description as a draft field; size figures; exact deny-list keys; chart-definition anchors; alignment and two charts per PDF page | 4.0.5, 4.0.6, 5.1, 6.2, 6.3, 9 |

## 15. Re-review dispositions (`Review_S7_v0.2.md`; DB-31)

| ID | Severity | Disposition | Where |
|---|---|---|---|
| S7R2-1 | High | Accepted: client text is what the writer prints, not the `client_safe` flag; refusal 8 rewritten; the record includes OUT-041, 042, 044, 046, 098 and the lever rows | 4.0.3, 4.1, 6.3, 10 |
| S7R2-2 | High | Accepted, by DB-29: the record carries each printed cell's shown text; the record is tested against the PDF render, the dashboard against the record | 0.2, 8.2, 10 |
| S7R2-3 | Medium | Accepted, by DB-29: the record covers About These Figures, every printed figure, writer rule, footnote and chart composition; `award_changes` in item C | 4.0.5, 4.1, 10 |
| S7R2-4 | Medium | Accepted: the draft response carries the whole run's record; identity test covers layout | 5.2, 8.2, 12 |
| S7R2-5 | Medium | Accepted: no user role reads the cache; name and description in the cache key | 5.5, 6.1, 8.3 |
| S7R2-6 | Medium | Accepted: `create_draft` only; no client insert | 5.4, 6.1, 8.3 |
| S7R2-7 | Medium | Accepted: `aal2` checked inside every Frankel-only function and the invite Edge Function; loader read-back at `aal2` or through a read-only role | 6.3, 6.4, 8.3 |
| S7R2-8 | Medium | Accepted: exception written into `CLAUDE.md` and methodology section 9; Cat confirmed (DB-30) | 0.5 |
| S7R2-9 | Medium | Accepted: sheet-name strings adapted through `dashboard_text.csv` `adapts`; parity compares adapted positions with it; sheet-name scan | 4.0.3, 8.2, 8.5 |
| S7R2-10 | Low | Accepted: D4 waits for record mode; D3 can proceed on keyed ranges | 10 |
| S7R2-11 | Low | Accepted: test 3's tolerance with its absolute floor | 8.2 |
| S7R2-12 | Low | Accepted: no service key and no JWT secret on the host; function-only Postgres role | 6.4, 7.2 |
| S7R2-13 | Low | Accepted: error codes from `sw`, plain wording in `dashboard_text.csv`, scan of 422 responses | 5.1, 5.1a, 5.2, 10 F |
| S7R2-14 | Low | Accepted: a newer request replaces the in-flight record server-side | 5.1a, 5.5 |
| S7R2-15 | Low | Accepted: text comparison and name matching are presentation; section E follows the record | 0.1, 4.1, 4.5 |
| S7R2-16 | Low | Accepted: `record_client_event` constrained | 5.7, 8.3 |
| S7R2-17 | Low | Accepted: wireframe uses the synthetic config's values | 5.1a |
| S7R2-18 | Low | Accepted: D3 adds `dashboard/output/` to `.gitignore`; checked | 6.2, 8.1 |
| S7R2-19 | Low | Accepted: chart 6's sticker-price sentence from `dashboard_text.csv` | 4.0.3 |
| S7R2-20 | Low | Accepted: every Checks row the client workbook prints | 10 D |
| S7R2-21 | nit | Accepted: two builds for 4.5; class-table below-range column; `held_strip_col`; size; app-level small-cell refusal and `gate_approver` restored; `visible_until` tested directly; fixture attestation in lineage; cold-start sample; author display name | 0.5, 2, 4.0.4, 5.3, 5.4, 6.1, 6.2, 8.2 |
