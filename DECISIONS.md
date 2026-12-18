# EFA + FAO: decision log

**Owner:** Jason Cohen | **Started:** November 16, 2026 | Replaces, as the place to look up decisions, `Change_List_v2.7_draft.md`, `Spec_v0.5_Change_List_draft.md` and `CHANGELOG_v2.4.md` to `CHANGELOG_v2.7.md` (all in `_superseded/`, unchanged, for history). Add new decisions at the top of section 1 with a date, the decider and the documents changed. IDs: V27-n, V27A-n (v2.7 change lists), C-n and D-n (prototype spec), Bn-m (Session B audit findings), A1-n to A3-n (Session A).

## 1. Decisions by date

### December 18, 2026 (Jason): last polish fixes (spec 0H) accepted; polish-accepted

| Decision | IDs |
|---|---|
| Spec 0H built (`Report_Polish_Last_Build.md`; synthetic build `720ffde6679a`; suite 519 passed, 3 skipped with the fixture, 449 and 73 without; mutation 310 of 310 Python, N107 and N223 caught on rerun after the FP-11 fix, 226 of 226 Excel, 0 timeouts, `--standing` nothing unresolved; longest quoted formula piece 255 characters; label review v6) and reviewed (`Review_Polish_Last_Build.md`: claims reproduce; named ranges equal the `93153d8` checkpoint for the main, held and reproduce builds; all 85 pages of the main and held PDFs checked; three Low, five nits, none Critical, High or Medium). Desktop Excel for Mac on `720ffde6679a` (Dec 18): 64,626 formula cells, 0 value mismatches, 0 at -999, 0 formula differences (`output/excel_check/720ffde6679a.json`). Jason reviewed and accepts. The polish pass (0E to 0H) is accepted; tag `polish-accepted` | 0H |
| LP-01 (Low): the slowest Excel-mode mutant took 842 s against the 900 s limit. Raise the Excel-mode limit to 1,500 s before PD-2's first mutation run; a timeout still never counts as caught | LP-01 |
| LP-02 (Low): the Charts notice fires on small What-If edits when a money axis is narrow, and prints only on the first Charts page. The trigger is correct (the chart would clip) and the built PDF carries no notice, so it stays as built; in PD-2 the notice repeats on each Charts page holding an affected chart. Axis margins are not widened (fitted axes answer Jason's note on compressed axes) | LP-02 |
| LP-03 (Low) and the review's nits (held pp. 25 and 28 blank title line; legends against the plot edge on the pool and yield charts; README line 3 cites spec v0.6.8; the four layout quirks present since the checkpoint, including the "A. Class size" band) go to PD-2's pre-delivery pass. LP-03: Excel's own print of the Summary sheet gets its section title on continued pages, without the LibreOffice clipping that removed repeated columns A:B | LP-03 |

### December 18, 2026 (Jason): S7 re-review settled; S7 v0.3 (dashboard track, DB-29 to DB-31)

S7 v0.2 re-reviewed by a fresh Claude Code session (`Reviews, Audits, and Specs/Review_S7_v0.2.md`: S7R2-1 to S7R2-21; 0 Critical, 2 High, 7 Medium, 11 Low, 1 nit; of S7R-1 to S7R-29, 20 closed, 9 partly closed, none open). The advisor's reading: the two High findings and three Mediums share one cause, a request that listed the writer's rules and strings by hand, so the request is reframed (DB-29) rather than patched. Documents changed: `Spec_Dashboard_S7_v0.3.md` (new; v0.2 to `_superseded/`); `CLAUDE.md` (Rules, the small-cell exception for the synthetic demo; file map); `02_methodology_v2.8.md` section 9 (tagged note).

| Decision | IDs |
|---|---|
| DB-23 reframed. The request to the workbook track (through Jason; `polish-accepted` is tagged) is the writer's printed record: `sw/workbook.py` runs in a record mode (no file, no LibreOffice) and returns every cell it places on a client sheet with its text as shown, number format, alignment, bold runs, dictionary row and placeholders, scenario, case and block; plus a chart record, keyed contract ranges with the added figures (cell-level ledger figures, merit by band as an `sw` function, `award_changes`), every printed Checks row, runs with an appended draft, and error codes on `ConfigError`. Tested against the workbook's PDF render. The dashboard renders from the record; nothing printed is listed by hand (S7 v0.3 section 10) | DB-29 |
| DB-25's exception is written into `CLAUDE.md` (Rules) and methodology section 9: the synthetic demo may be shown to prospects under policy `none` (no real students, PP-02). Jason confirmed with Cat (Dec 18) | DB-30 |
| The S7R2 dispositions in S7 v0.3 section 15, including: client text is what the writer prints, not the `client_safe` flag (S7R2-1); a draft response carries the whole run's record, so a draft can change published columns' layout while open (S7R2-4); no user role reads the what-if cache (S7R2-5); drafts created only through `create_draft` (S7R2-6); `aal2` checked inside every Frankel-only function and the invite function (S7R2-7); sheet-name strings adapted through `dashboard_text.csv` (S7R2-9); test 3's tolerance with its absolute floor (S7R2-11); no service key or JWT secret on the compute host (S7R2-12) | DB-31 |

**Next.** Design artifact of views 2 and 3 on synthetic data for Jason's markup (DB-24); S7 sign-off. Jason passes the DB-29 request (S7 v0.3 section 10) to the workbook track; its dry pass of the writer settles the printed list. The D2 compute-host spike may start (it needs the D1 draft and `polish-accepted`).

### December 17, 2026, evening (Jason): S7 review settled; S7 v0.2 (dashboard track, DB-23 to DB-28)

S7 v0.1 reviewed by a fresh Claude Code session (`Reviews, Audits, and Specs/Review_S7_v0.1.md`: S7R-1 to S7R-29; 0 Critical, 4 High, 13 Medium, 11 Low, 1 nit; G-1 to G-4 confirmed on a synthetic run, G-1 and G-4 larger than stated; draft identity holds). The advisor spot-checked three claims (the conditional 5%/95% display, the What-If lever rows not client-safe, printed figures without contract names); all hold. Every finding accepted with the dispositions in `Spec_Dashboard_S7_v0.2.md` section 14. Documents changed: `Spec_Dashboard_S7_v0.2.md` (new; v0.1 to `_superseded/`); `CLAUDE.md` file map.

| Decision | IDs |
|---|---|
| DB-14 widened. The request to the workbook track (through Jason, after `polish-accepted`) is one export function in `sw/` returning keyed ranges, contract names for every figure the Overview, Summary and Charts print (the S7R-1 list by dictionary id, the effective goal, cell-level ledger figures, merit by band as an `sw` function), per-scenario checks, the display mask per printed position (the writer's "--", hold, flagged-range, class-table and 5%/95% rules), the printed text with placeholders filled (footnotes and What-If lever labels included), and chart axis settings; usable on a run with an appended draft; tested against what the built workbook prints (S7 section 10). The dashboard holds no display rule the writer holds | DB-23 |
| Design artifact of views 2 and 3 after S7 v0.2 settles and before sign-off (DB-11's timing kept). Walkthrough with a client enrollment-team user at D6 (roadmap phase 4); Jason may also show the synthetic deployment to that team at D4 | DB-24 |
| The synthetic demo is exempt from the default small-cell rule when shown to prospects: synthetic data, no real students (PP-02); its sign-off record says so; only synthetic data is ever shown to prospects or in marketing (Jason, Dec 17) | DB-25 |
| If D2 chooses a compute host other than Vercel, Cat's hosting sign-off is extended to it (provider, region, log retention) before any client edition's inputs reach it (S7R-11) | DB-26 |
| The S7R dispositions in S7 v0.2 section 14, including: loader refuses a `client_id` or project mismatch (S7R-3); client exports under `~/client_data/<client>/editions/`, in-repository paths refused, messages without values (S7R-4); hold applied to every printed position (S7R-2); DB-14's fallback limited to figures tested against the workbook cell that prints them, merit by band and cell-level figures wait (S7R-10); compute service without a service-role key where possible, writes through `security definer` functions (S7R-12, S7R-13); parity tolerance fixed at FR-72's and the screen compared with the workbook's printed text (S7R-17) | DB-27 |
| DB-20 adds edition comparison to DB-1's v1 list. Request to the workbook track: read spec 0G item 14's deferral as workbooks only (S7R-22) | DB-28 |

**Next.** Focused re-review of S7 v0.2 (fresh Claude Code session); settle its findings; Design artifact of views 2 and 3 for Jason's markup (DB-24); sign-off. Jason passes the DB-23 request (S7 section 10) to the workbook track.

### December 17, 2026, later (Jason): S7 open decisions accepted before review (dashboard track, DB-14 to DB-22)

Jason accepted the advisor's recommendations on the open questions of `Spec_Dashboard_S7_v0.1.md` (section 11) before the S7 review. Documents changed: the S7 draft (status line, sections 2, 3, 4, 5, 6, 7, 10, 11); `CLAUDE.md` (Rules, the DB-12 extension, for DB-15).

| Decision | IDs |
|---|---|
| Contract gaps G-1 to G-4 (S7 section 10: unkeyed award and step rows; no cell-level ledger figures or merit by band; no check statuses or per-scenario levers in the dump; `ntr_lo90`, `ntr_hi90`, `continuing_ntr`, `jd_ntr` and composed text outcomes without contract names). Route B for figures and checks: a request to the workbook track, through Jason, to extend spec 15 item 11 and `contract.py` after `polish-accepted`, with test 9 enumerating the new names and a test that every client-safe headline or standard output maps to a contract name. Route A (the dashboard's exporter reads `sw` objects without editing `sw`) for keys and display metadata, and as the fallback for everything if B is not ready for D4, flagged in the export's `extensions` block (DB-OD-5 closed) | DB-14 |
| DB-12 extended to the ledger inputs live what-ifs need: the client's cell history counts and the merged config, including the local config's financial figures (continuing counts and award totals, revenue goal, applications to date, client-reported percentiles), may be stored in the client's own Supabase project (table `edition_inputs`), readable only by Frankel analysts and the compute service, not by client roles. Source files stay on the Mac; nothing student-level; the other limits stand (DB-OD-6 closed) | DB-15 |
| A client-saved scenario enters a published edition only when an analyst adopts it and builds it into the next edition (DB-8 default confirmed; S7 section 5.6) (DB-OD-7 closed) | DB-16 |
| Deployment: one app deployment and one compute deployment per client Supabase project, same code, separate URLs, keys and logs, no cross-client routing; the synthetic demo is one more (DB-OD-8 closed) | DB-17 |
| Retention: editions, their drafts and the what-if cache are deleted 30 days after `visible_until`, with a deletion row in the audit log; the audit log is kept for the engagement plus one year; the cycle end date is entered by the analyst at publish (DB-OD-9 closed) | DB-18 |
| All three named client roles (enrollment team, leadership, aid office) may run what-ifs and save scenarios (DB-OD-10 closed) | DB-19 |
| Edition comparison in dashboard v1: side by side, no difference column (a difference would be a figure computed outside the ledger). The deferral of edition comparison of workbooks (section 3) is unchanged (DB-OD-11 closed) | DB-20 |
| Dashboard-only client text (UI strings and dashboard wording of dictionary strings that name workbook sheets) lives in `dashboard/app/src/text/dashboard_text.csv`, owned by the dashboard track and reviewed by Jason like the workbook labels; `dictionary.csv` stays the workbook track's (DB-OD-12 closed) | DB-21 |
| The segment goal chance on the dashboard is the normal form, as the workbook prints; the exact probability shows beside it in section H (DB-OD-13 closed) | DB-22 |

**Next.** S7 review by a fresh Claude Code session (`Reviews, Audits, and Specs/Review_S7_v0.1.md`); findings settled; S7 v0.2 for sign-off. Jason passes the DB-14 request to the workbook track.

### December 17, 2026 (Jason): dashboard governance and Jason's answers on the plan (dashboard track, DB-7 to DB-13)

| Decision | IDs |
|---|---|
| Governance gate for D6 mostly settled: Cat has signed off the hosting; the small-cell sign-off stands (O40 closed); the rule for files and public material in `CLAUDE.md` (files to named roles through the secure channel; public and marketing material on the default rule) is confirmed for this project (O43 closed). The two remaining items were settled the same day (DB-12, DB-13); the gate is passed for governance, and D6 now waits only on PD-2 and D5 | DB-7 |
| Richmond's users may save scenarios on the dashboard (DB-OD-3 closed). Advisor default until S7 settles it: a saved scenario stays in Richmond's workspace, marked as saved by the client with its author and date, and enters a published edition only when the analyst publishes it | DB-8 |
| Accounts: named Richmond roles only, as needed, about 3 to 5. Frankel branding | DB-9 |
| Editions: weekly or every two weeks during the cycle; old editions stay visible for the enrollment cycle, at most one year | DB-10 |
| PDF export of a dashboard view is in v1 (client-side, as in the 509 shell; no server rendering, so DB-5's note on Next.js stands). Wireframe format left to the advisor; recommendation: text wireframes in S7 (reviewable and diffable), then a Design artifact of views 2 and 3 for Jason's markup when S7 nears sign-off | DB-11 |
| BR-10 extended (DB-OD-1 closed): Richmond's cell aggregates and the ledger's outputs may be stored in Richmond's own Supabase project and shown on the authenticated dashboard to its named roles. Source files stay on Jason's Mac in `~/client_data/richmond/`; nothing student-level; no web searches, public material or other clients' work (`CLAUDE.md`, Rules) | DB-12 |
| Hosting stays as DB-5 (DB-OD-4 closed): a new Supabase project and Vercel, Frankel domain and branding; no move to Frankel's own AWS account. The D2 spike compares a Vercel Python function with a container service only | DB-13 |

### December 17, 2026 (Jason): dashboard track (DB-1 to DB-6)

| Decision | IDs |
|---|---|
| The dashboard becomes active scope (it had been deferred until after the workbook, Nov 16; roadmap section 4 and phase 4). Views in v1: view 2 (scenario evaluator), view 3 (policy grid with step sizes), the method and lineage panel, and a list of dated editions. Views 1, 4 and 5 need the estimation pipeline and stay later | DB-1 |
| Order: read-only published editions first (option A: each build's interface-contract outputs exported, loaded and shown), then live what-ifs (option C: lever edits sent to a Python service that runs the same `sw/` ledger; seconds are acceptable, not instant). Live what-ifs are part of the current build, later in its sequence. A second implementation of the ledger in the browser (option B) is not built: one evaluator | DB-2 |
| Spec S7 (`Spec_Dashboard_S7_v0.1.md`) is written now by a new advisor session for the dashboard track, in parallel with the workbook track; building starts after `polish-accepted` | DB-3 |
| Scenario 4 may appear on the dashboard: the Nov 18 exception is extended to Richmond's own Supabase project and the authenticated dashboard, for the same named roles (`CLAUDE.md`, Rules) | DB-4 |
| Stack (advisor's recommendation, Jason agreed to reuse unless it has real limits): fork the ABA 509 dashboard shell (React, Vite, Supabase Auth, row-level security, Frankel styles, Vercel) into `dashboard/app/` in this repository, so the compute service can import `sw/`. A separate Supabase project, never the public 509 one. Known gaps: the 509 repository has no test suite (the dashboard needs one, parity included); Supabase edge functions do not run Python, so the compute host is decided by a short spike (a Vercel Python function or a container service; package size, cold start, latency and data access). Next.js would add server rendering, which an authenticated dashboard does not need; revisit only if server-side PDF rendering or heavy server logic becomes necessary | DB-5 |
| Track lanes: the original advisor session keeps the workbook track (spec 0H, `polish-accepted`, PD-2); the new session owns the dashboard track (S7, `dashboard/`, entries tagged DB). Handoff: `Reviews, Audits, and Specs/Handoff_Dashboard_Kickoff_Dec17.md`; plan on the Whiteboard "EFA + FAO dashboard plan" (https://claude.ai/artifact/VnUL4MgqaBTdiFryCfxXih) | DB-6 |

### December 17, 2026 (Jason): final follow-up reviewed; last polish fixes (spec 0H)

| Decision | IDs |
|---|---|
| Final polish follow-up built (`Report_Polish_Final_Build.md`; synthetic build `611d9baad791`; suite 496 passed, 3 skipped with the fixture, 426 and 73 without; mutation 296 of 296 Python, 222 of 222 Excel, 0 timeouts, `--standing` nothing unresolved; formula scan clean; label review v5) and reviewed (`Review_Polish_Final_Build.md`: counts and build id reproduce, with and without `--prepared`; every named range equals the `537a210` build's; one Medium, five Low, five nits). Jason reviewed the workbook in Excel, the PDF and label review v5 and has no further comments. Desktop Excel for Mac on `611d9baad791` (Dec 17): 64,625 formula cells, 0 value mismatches, 0 at -999, 0 formula differences, the Charts sheet's per-scenario series rows included (`output/excel_check/611d9baad791.json`). Not yet accepted: 0H first; the comparison is repeated on the 0H build | 0G |
| FP-01 (Medium): chart gridline labels can misstate their values (a 2.5 step under a one-decimal format, for example $0.25M printed as $0.3M); the step and format must agree, with a test | FP-01 |
| FP-02: pages that continue a section carry the section title with "(continued)"; the date stays in the page header | FP-02 |
| FP-03: a live notice on the Charts page when CK-062 fires (advisor's recommendation, beyond 0G's Checks row) | FP-03 |
| FP-04, FP-05, FP-07 to FP-11 fixed as in spec 0H; FP-09 states the combined variation as a percentage with its meaning. FP-06 kept as built (stable axis across the scenario chosen on Inputs) | FP-04 to FP-11 |

**Next.** Checkpoint commit of the final follow-up; the 0H builder; a focused reviewer; the desktop Excel for Mac comparison on the 0H build; tag `polish-accepted`. Windows Excel before any delivery. PD-2 waits on Richmond (OD-09, OD-18).

### December 10, 2026, later (Jason): labels accepted; PDF notes JL-1 to JL-7 (spec 0G items 12 to 16)

| Decision | IDs |
|---|---|
| Label review v3 and v4 accepted as they stand; no marks | Labels |
| Charts readable: line charts on fitted axes without a forced zero; the class and revenue bar charts become dot-and-whisker charts on fitted axes (advisor's call: a bar's length is its value, so a bar chart that does not start at zero would mislead a reader; Jason can reverse it); larger charts, at most two per page, more pages acceptable | JL-1 |
| The analyst label line leaves client-facing pages. In its place, one plain-language statement per page built from the parts that apply (spec 0G item 13); the technical detail moves to What shapes these figures and Notes on method. This amends the label rule in CLAUDE.md (V27-41): the response assumption is still stated on every response-dependent page, in plain words; "Response based on client-input" stays in code, the Ledger, technical sheets and Notes on method | JL-2 |
| Build id off client pages; "Prepared {date}" on About These Figures, Overview and Summary and in the page header (replacing the repeated title), from `--prepared` (default the build day); "Applications to date as of {date}" when set. Edition-to-edition comparison deferred | JL-3, JL-4, JL-7 |
| "Scenario Descriptions" replaces "Scenarios in words"; Baseline reads "Baseline is the parent scenario from which the others are built." | JL-5, JL-6 |

### December 10, 2026 (Jason): polish fix pass reviewed; desktop Excel; final polish follow-up (spec 0G)

| Decision | IDs |
|---|---|
| Polish fix pass built (`Report_Polish_Fix_Build.md`; synthetic build `067384196fbb`; final runs one at a time: suite 472 passed, 3 skipped with the fixture, 402 and 73 without; mutation 277 of 277 Python and 219 of 219 Excel caught by a failing test, 0 timeouts; label review v4 written) and reviewed (`Review_Polish_Fix_Build.md`: suite 473 and 403 on the final tree; every named range equals the polish checkpoint's apart from the synthetic members label; independent scans clean; About These Figures one page, Overview frozen at B5; the target and plausible-span sentences, the timeout status, the small-cell refusal and the comparison with a local config shown; no Critical, High or Medium finding; ten Low, four nits). Desktop Excel for Mac on `067384196fbb`: 64,564 formula cells including About These Figures, 0 value mismatches, 0 at -999, 0 formula differences (`output/excel_check/067384196fbb.json`). Not yet accepted: PF-01 and PF-02 first | Polish fix pass |
| PF-02: the Checks message for negative continuing revenue (CK-053) prints two config keys to the client, and it fires on Richmond's `all_jd` basis after a What-If tuition edit. Plain wording, and a test that scans every message constant, not only messages that fire in a built workbook | PF-02 |
| PF-01, PF-03, PF-06: the break-even note still wraps to four lines and the pool what-if title still reads out of order; the print rules get tests and mutants so the suite can catch them | PF-01, PF-03, PF-06 |
| PF-04: `--standing` counts every defined mutant, so one never run counts as unresolved; the documentation cites the standing figures | PF-04 |
| PF-05, PF-07, PF-08, PF-09, PF-11 to PF-13: fixed in the follow-up. PF-10 (conservative row heights, choice 14) waits for Jason's PDF read. PF-14 stays (invisible; the spec's function list has no TRIM) | PF-05 to PF-14 |
| Builder's choices 1 to 14 accepted. Choice 9 (the target sentence's placement) is rechecked on the first Richmond render (PD-2) | Fix choices |
| The final polish follow-up (spec 0G) carries the PF items above and Jason's marks on label review v3 (`review note` column, in a copy he names) and v4, and his PDF notes. Then a focused reviewer, the desktop Excel check, tag `polish-accepted` | 0G |

**Next.** Checkpoint commit of the fix pass; Jason's label and PDF marks; the 0G builder; a focused reviewer; the desktop Excel check; `polish-accepted`. PD-2 waits on Richmond (OD-09, OD-18).

### December 9, 2026 (Jason): polish pass reviewed; desktop Excel; polish fix pass (spec 0F)

| Decision | IDs |
|---|---|
| Polish pass built (`Report_Polish_Build.md`; synthetic build `c5ba63146164`; suite 449 passed, 3 skipped with the fixture, 379 and 73 without; LibreOffice parity 0 mismatches) and reviewed (`Review_Polish_Build.md`: every named range in the main, held and reproduce builds equals `pd1-accepted`'s except the N36 wording; independent scans clean; PD11-01 and PD11-02 shown; three Medium and seventeen Low findings, none in a computed figure). Desktop Excel for Mac on `c5ba63146164`: 64,563 formula cells, 0 value mismatches, 0 at -999, 0 formula differences (`output/excel_check/c5ba63146164.json`), covering the rich text, banding, "--" formulas and the What-If rename. The builder's final sentinel was written only by the test suite (`output/phase2/`); a standard `--pdf --sentinel` build reproduced the same id for the check | Polish pass |
| Mutation counts: the harness had counted a timeout as "caught". In the polish Excel run 9 of 210 catches were timeouts on a loaded machine; reruns caught 5 by tests, and the 4 survivors plus E122 were fixed with tests or dead-code removal (none declared equivalent). The run logs back to Phase 2.1 show no other timeouts, so earlier acceptances stand. Decision (Jason): a timeout gets its own status and never counts as caught; the two modes run one after the other on an otherwise idle machine (spec 0F item 4) | PP-14 |
| Builder's choice 9 reversed: the class-target notice returns as a conditional sentence (spec 0F item 2). Choices 2 and 8 accepted as judgment calls; the rest accepted as built | PP-13, choices 1 to 14 |
| PP-17: the plausible-span sentence states the span without pointing at figures: "If the admit plan is not adjusted, classes from 120 to 160 are plausible; the acceptable range is 130 to 148 and the ceiling 150" (client values from config) | PP-17 |
| N47: the Overview's frozen panes held about 35 rows, leaving little room for the table. Option A: a new sheet, About These Figures, before the Overview holds key terms, scenarios and the narrative; the Overview freezes at its table header and column A (spec 0F item 1) | N47 |
| PP-02: the prototype suppresses no small cell. A build refuses any client whose small-cell policy is not `none` until suppression is built; the guides say so. Richmond's policy is `none` (named roles; Nov 5) | PP-02 |
| PP-03: the desktop Excel check takes the local config; without it every Richmond build would be refused | PP-03 |
| Seven document disagreements resolved to the build (advisor, Dec 9): methodology F29 (allocation as PD-1.1 built it); spec 0B's chart-note rule marked superseded by 0E; spec sections 3 and 11 quote the new validity text; spec 0E item 4 F says "left off the printed copy"; spec section 2's target notice points to 0F; spec section 15 item 12 (a flagged range's chances are unavailable to a contract reader); `config/richmond.yaml` header comment defers to BR-10. Phase 5 has no build report; its record is the Nov 21 entry and the Phase 5 commit | Docs |
| All other review findings (PP-01, PP-04 to PP-12, PP-15, PP-16, PP-18 to PP-20) go to the polish fix pass (spec 0F). Jason reviews `client_labels_review_v3.xlsx` and the PDF in parallel; his marks go into the fix pass if in hand, otherwise a short follow-up | PP-01 to PP-20 |

**Next.** Checkpoint commit of the polish pass; the fix-pass builder (spec 0F); a reviewer; the desktop Excel for Mac check; tag `polish-accepted`. PD-2 waits on Richmond (OD-09, OD-18).

### December 8, 2026 (Jason): PD-1 accepted (with PD-1.1); review dispositions; polish pass scope

| Decision | IDs |
|---|---|
| PD-1.1 built (`Report_PD1_1_Build.md`; synthetic build `84323e731d76`; suite 429 passed, 3 skipped with the fixture, 359 and 73 without; mutation 246 of 246 Python, 201 of 201 Excel; LibreOffice parity 0 mismatches; longest quoted piece in any formula 255 characters, from 573, through one splitter, `sw/xltext.py`) and reviewed (`Review_PD1_1_Build.md`: an independent raw-XML scan of nine builds finds nothing over 255 and does find the seven rewrites in PD-1's Excel copy; range edits, Checks rows, segment allocation, path refusals and counts confirmed). Desktop Excel for Mac on `84323e731d76`: 62,243 formula cells, 0 value mismatches, 0 at -999, 0 formula differences (`output/excel_check/84323e731d76.json`). **PD-1 accepted, tag `pd1-accepted`.** Windows Excel still unchecked | PD-1, PD-1.1 |
| PD11-01 (Medium): when every scenario shares one class range at build, 11 label cells keep that range after a user edits one scenario's range on the What-If sheet. Carried to the polish pass, which rewrites those labels: shared labels drop the numbers ("Chance the class lands within the acceptable range") and each scenario's range shows in section A's range rows. Must be fixed before any Richmond delivery | PD11-01 |
| PD11-02 (Low): an out-of-order range gives a chance of about -0.14, printed "under 5%". Polish pass: the chance prints "--" whenever the Checks row flags the range | PD11-02 |
| PD11-03 (Low): README lines 154 and 159 corrected to the two continuing inputs (advisor, Dec 8) | PD11-03 |
| C7: a scenario range whose high end exceeds the cap is flagged on Checks (polish pass). The 120 to 160 plausible span is text only and is not affected | C7 |
| Builder choices accepted: Baseline's range comes from `class.range`; the segment-share warning fires when the two files' residency totals differ by more than 2% of the state file's total. The "(set per scenario)" label wording is superseded by PD11-01 | PD-1.1 C1 to C14 |
| A reviewer test wrote synthetic counts to a temporary folder beside the repository (`~/projects/EFA_FAO_sibling/`) and deleted it; confirmed gone (Dec 8). No client data involved | Process |
| The guide refresh (PD-1 report Appendix A, plus Phase 5, 5.1 and PD-1.1; the guides still describe Nov 20) moves from the advisor to the polish-pass builder, after the What-If rename and label changes, so the guides are rewritten once (spec 0E item 10) | R51-06 |

**Next.** The polish pass (spec 0E, items 1 to 10): builder, then a reviewer; Jason's label sheet (`client_labels_review_v3.xlsx`) and a look at the PDF alongside the review; any fixes; the desktop Excel for Mac check; tag `polish-accepted`. PD-2 waits on Richmond (OD-09, OD-18).

### December 6, 2026 (Jason): PD-1 review, desktop Excel result, and the PD-1.1 fix pass

| Decision | IDs |
|---|---|
| PD-1 built (`Report_PD1_Build.md`; synthetic build `4f167fc5e8e0`; suite 408 passed, 3 skipped with the fixture, 338 and 73 without; mutation 234 Python and 195 Excel, all caught; LibreOffice parity 0 mismatches) and reviewed (`Review_PD1_Build.md`: counts reproduced, hand checks within 4e-9, one Medium and six Low findings). Not yet accepted: the desktop Excel check failed | PD-1 |
| Desktop Excel for Mac on `4f167fc5e8e0`: 62,215 formula cells, 0 value mismatches, 0 cells at -999, **7 formula differences** (Overview A2; Summary A57, A222, A607, A773; Charts A57, H57; `output/excel_check/4f167fc5e8e0.json`). Cause: these label formulas (made live in PD-1 for R51-01) hold quoted text of 401 to 573 characters, and Excel allows at most 255 in a quoted text piece; Excel for Mac rewrote them with `_xlfn._LONGTEXT`. Values agree, but another Excel version may not read the rewritten form, and LibreOffice parity does not catch the limit. Fix in PD-1.1: split every quoted piece longer than 255 characters at build, with a test over every formula and a mutant; then repeat the desktop check on the new build | PD1-XL |
| Report choice C2: a scenario may set its own acceptable class range (`class_range: [lo, hi]`, inherited from its parent, default `class.range`), with editable cells on Levers so a user can move the range to test goals and what-ifs; the chances in and below the range follow the edit in Excel. The trim target is unchanged by it. Checks flags a range that is out of order or outside the supported range (PD1-03) | C2, PD1-03 |
| PD1-01 (Medium): the segment-share tool allocates the state file's segment counts across the out-of-state cells in proportion to each cell's count, so segment totals equal the state file by cohort and stage (BR-8's intent); it reports the gap between the two files' out-of-state totals and warns above 2%; a test with unequal totals | PD1-01 |
| PD1-02 both halves (prep output and `--config-local`): path refusals compare case-insensitively (macOS); PD1-05 names year-to-year variation in the stale message; PD1-07 warns when continuing revenue is negative; PD1-04 dictionary row OUT-045 and README line 39 corrected. All in PD-1.1, since the build changes anyway | PD1-02, PD1-04, PD1-05, PD1-07 |
| PD1-06: data request v3 `fields.csv` now asks for the continuing paying count and award total (BR-4) and the acceptable class range, in place of a fixed continuing figure (advisor edit, Dec 6); regenerate the request | PD1-06 |
| Guide edits proposed in the report's Appendix A are applied by the advisor when PD-1 is accepted (after PD-1.1), with the guide state line | R51-06 |
| Jason, on the desktop charts: they still carry the repeated boilerplate rather than explanations. Confirmed as polish-pass scope (spec 0E items 1 and 5, N17); added N45: the chance chart prints "#N/A" data labels where a figure does not apply (for example the segment goal outside the segment scenario); those points are omitted from the chart | N17, N45 |

| The Levers sheet is renamed "What-If" in the polish pass (spec 0E item 9): every cross-sheet reference quoted (`'What-If'!`), code names, named-range prefixes and the contract unchanged | N46 |
| The data-request tests that failed on Dec 6 failed because the project `.venv` has no `python-docx`, not because of the `fields.csv` edit: the six field-validation tests passed on the edited file, and the generator runs cleanly with `python-docx` (checked in a scratch folder). Regenerate the committed request outputs with the Python the data-request README uses | PD1-06 |

**Order.** PD-1.1 builder, then a focused reviewer, then the desktop Excel for Mac check on the new build id; then `pd1-accepted`. The polish pass (spec 0E) follows.

### December 3, 2026 (Jason): Phase 5.1 accepted; review dispositions; PDF notes (N1 to N44; spec 0D additions and 0E)

| Decision | IDs |
|---|---|
| Phase 5.1 accepted and tagged `phase5-accepted` (commit fd3595b; synthetic build `944f1c404a6a`). Suite 388 passed, 3 skipped with the fixture; 318 passed, 73 skipped without it; mutation 212 of 212 Python and 179 of 179 Excel (E145 retargeted after a format rename and caught on rerun). Desktop Excel for Mac on the saved sentinel: 61,936 formula cells, 0 mismatches, 0 formula differences (`output/excel_check/944f1c404a6a.json`); the first desktop check of any Phase 5 build. Windows Excel still unchecked. The builder's report was lost and rebuilt from the working tree (`Report_Phase5_1_Build.md`); the independent review (`Review_Phase5_1_Build.md`) found no figure wrong at build | Phase 5.1 |
| Review dispositions: R51-01 (variation note static in 15 places: make each a formula on the Summary label) and R51-02 (exact segment status ignores s: compare s, with a mutant) in PD-1; R51-06 (stale Baseline wording in README and Methods reference) and the guide refresh in PD-1; R51-03 to R51-05 and R51-07 to R51-10 in the polish pass (spec 0E). R51-10: "combined" replaces "total" in the variation label. The rebuilt report's two candidate judgment calls: s_base over all cells and history cohorts with weights 1/H² is the 0C formula, not a choice; the law wording of the variation label waits for the first undergraduate client (section 3) | R51-01 to R51-10 |
| Jason's notes on the synthetic Summary PDF, N1 to N44 (`Reviews, Audits, and Specs/PDF_Notes_Dec02.md`): computation, schema and config items join PD-1 (spec 0D, "PD-1 additions, Dec 3"); presentation items form a polish pass after PD-1 (spec 0E, v0.6.7). Order: PD-1 builder and reviewer, then the polish builder and reviewer, ending with a label sheet of every client string added or changed since the Nov 23 approval | N1 to N44 |
| The 90% class range stays computed, never clipped. A note says the ranges and chances assume an admit plan set in the fall and never adjusted, while the office manages the class actively, so they shift through the cycle. Plausible outcomes of 120 to 160 are offered in the definitions and narrative (Richmond's acceptable range stays 130 to 148, ceiling 150; Frankel says in person and in writing that the real constraint is tighter). A chance the class falls below the range floor sits beside the chance it exceeds the cap | N7, N8 |
| The chance of meeting the revenue goal stays as computed; the gap between expected revenue and the goal is shown beside it. (The synthetic goal sits about 19% above Baseline's expected revenue, which is why the synthetic chance is low) | N9 |
| Required labels on a printed page: once per page, in one line under the page header (RESPONSE_LABEL verbatim, the variation label, the fixed-plan note and any segment or client-input label that applies). Chart notes become one-to-two-sentence executive summaries; subsections carry no italic text. Recorded in `CLAUDE.md` | N17, N22 |
| Incentive figures: "would have enrolled anyway" is the parent scenario's expected enrollment in each incentive cell (methodology F21), an expected count that rests on the assumed response; the share and the additional students are shown under the less and more responsive cases too. No incentive prints "--"; under half a student added prints "more than $X"; an invalid comparison prints "--" with "The scenario differs in more than the incentive." | N34 to N36 |
| "Median cushion" becomes "Net margin above median (at t)" and the percentile cushion "Net margin at the q percentile (at t)", with leadership definitions (Jason's draft, made generic and qualified with "about") | N28, N29, N40 |

### November 30, 2026 (Jason): Brandon's Nov 23 reply and the Richmond data (BR-1 to BR-13; spec 0D)

Source: Brandon Metheny's email of Nov 23 and two Richmond files (state counts for the 2024 to 2026 entering classes by state of permanent residency; weekly applications for the 2025-26 and 2026-27 cycles). The email, the files and the PD-0 profile stay in `~/client_data/richmond/`, outside the repository (BR-10). No figure taken from the files is recorded here.

| Decision | IDs |
|---|---|
| Class: cap 150 (the physical ceiling), target 140, acceptable range 130 to 148 (`class.range` replaces the symmetric band of 4); supported and tested from 100 to 150. 140 was a goal, never a hard cap (consistent with 2025's 146). Supersedes the Nov 13 "hard cap 140" and, for Richmond, BM-3's "target equals cap". Brandon asked to confirm that Dean Rooksby agrees | BR-1, OD-11 |
| LSAT targets: median 166 (the goal) and 165, 25th percentile 161 (replaces the 158 placeholder), 10th 158, 75th 167, each one point above the fall 2026 class (Brandon). His limit on the 10th-to-75th spread (10 points or less) is met by the targets and is not a separate metric. The LSAT rows stay held until OD-14 | BR-2, OD-13 |
| Score floor stays 154: a band lower bound, and Brandon's "under 155" falls in the 154 band, which is the grid's resolution. His high-GPA exception is not modeled (one GPA boundary) | BR-3 |
| Revenue goal basis `all_jd`: the goal covers the whole law school; campus sets it at 60% of expenses from a figure Richmond proposes, and it is negotiable. Continuing revenue follows Richmond's rule (3L = this year's 2L; 2L = this year's 1L plus 1; awards fixed in dollars; full rides raised to the new tuition), so it moves with tuition. `continuing_ntr_usd` becomes derived from two client inputs, the paying continuing count and their award total. Holding it fixed would understate a tuition change's revenue effect by roughly two-thirds (order of magnitude from public 509 figures). OD-05 narrows to the discount rate | BR-4, OD-05 |
| Full ride = an award equal to tuition, renewed at the new tuition; no stipend assumed (Brandon asked to confirm). OD-15 closed provisionally | BR-5, OD-15 |
| Projected admit rate (Total projected admits / Total projected applications) per scenario on Summary section A and the Overview; admit rate by cohort on History. A readout only: no constraint, and the optimizer's admit-rate dimension stays deferred | BR-6 |
| Pool growth to date keeps the spec 0A item 6 definition (complete applications at or above `score.pool_threshold`). Richmond's weekly file counts all applications, so `pool_ytd_growth` stays blank until counts at 165 and above arrive. Weeks anchored to the September 1 opening are accepted | BR-7 |
| Segment shares (BM-9): per history cohort and stage (applications, admits, enrolled), NY and PA over all out-of-state rows of the state file, the same share in every score band and GPA class (the residency-level fallback); applicants with no state are not reassigned. Judgment call: stage-specific shares reproduce the observed segment counts, while one application share would give segment cells the out-of-state yield and overstate segment enrolled. The segment yield gap is not distinguishable from zero at these counts, so the label says the counts are allocated from state totals. NY and PA counts by LSAT band would change it. Done in data preparation (`prep/`), outside `sw/` | BR-8, BM-9 |
| Brandon's fall 2026 LSAT percentiles enter the History reconciliation as "client-reported (preliminary)" until the 2026 509 is published; the values go in the local config only | BR-9 |
| Data handling: Richmond files live in `~/client_data/richmond/<date>_<source>/`, outside the repository and outside the advisor chat's reach, and are read only by Claude Code on Jason's Mac; the advisor chat works from Jason's summaries and aggregates. `config/richmond.yaml` (committed) holds Brandon's stated policy settings and public figures; anything taken from Richmond's files, and financial figures, go in a local config outside the repository, merged at build (`--config-local`; paths inside the repository refused). `.gitignore` covers `Richmondlaw_FAO_data/`, `client_data/` and `*.local.yaml` (commit 5a10139). Recorded in `CLAUDE.md` | BR-10 |
| Brandon's question 1 (the step-down below 166): no build. The step-size table measures each step; Richmond writes a smoothed schedule as its own scenario, scored under the Low, Middle and High response; goal-seek and schedule authoring stay deferred | BR-11 |
| Brandon's question 2 (an Early Decision award): not in this pass; OD-17 | BR-12 |
| Brandon's question 3 (admit rate): BR-6 plus a scenario Richmond writes. The admit-rate optimizer dimension and marginal-admit yield stay deferred; Notes on method say admit-rate changes move no yield | BR-13 |
| PD-0 (profile of the two files) accepted: aggregates only, no student-level data, repository unchanged, fixture not opened. The state file's 2026 column is the complete fall 2026 class; the current cycle appears only in the weekly file. Small differences from the public 509 are consistent with applicants who have no state in the file (not verified); nothing adjusted | PD-0 |

**Richmond pre-delivery pass, sequence.** PD-1 (generic code on synthetic data, spec 0D) builds from the `phase5-accepted` tag, followed by a separate reviewer session. PD-2 (the `prep/` step on Richmond's cells and the live Scenario 4 build) waits for OD-18: Richmond's cell-level history, 2026-27 tuition (OD-09), the continuing counts and award totals, and the revenue target; without an answer to OD-14 the LSAT rows stay held. Then an independent pre-delivery review, desktop Excel on Mac and Windows, and Jason's review before anything goes through the secure channel.

### November 23, 2026 (Jason): client label conventions

| Decision | IDs |
|---|---|
| `client_labels_review_v2.xlsx` approved: Total on summed figures; (mean) on counts and dollar figures that vary over likely outcomes, (projected) on applications and admits; averages named (mean, median); (optional) on blank-able inputs; comparisons name their reference; "base-year" throughout. Applied in Phase 5.1 (spec 0C) | P5-1 |
| The Baseline comparison is shown as scenario minus Baseline ("Change in total first-year net tuition revenue compared with Baseline"; positive = more revenue), replacing Baseline minus scenario | P5-1 |
| ABA 509 history 2011 to 2020 added in `aba509data/` (public; committed for reproducibility). O44 closed | O44 |
| O37 rerun on fall 2011 to 2025 (212 schools): s_year for law is **0.11** (plausible 0.10 to 0.12), up from 0.10. 2021 to 2025 was a calm stretch; persistence holds (autocorrelation −0.30); school trends near zero. The outlier rule now compares each year with the median of the school's five nearest years (the old rule removed genuine lasting shifts; both results reported). Report section R | O37 |

### November 21, 2026 (Jason): year-to-year variation, two-part form (O37)

| Decision | IDs |
|---|---|
| s = √(s_year² + s_base²). s_year from public data on the forecast-error basis: law 0.10 (ABA 509, fall 2021 to 2025), undergraduate 0.14 provisional (IPEDS). s_base computed at build from the client's own history admits and yields (the uncertainty in a base built from H cohorts; about 0.045 for a law school with about 600 admits, yield near 0.2 and three cohorts). `shock_source: public`; new plain label; tail display kept. Methodology section 6 and O37 revised; spec 0C; built in Phase 5.1 | O37, option B |
| Phase 5 built (build `2d11a9ffb19e`; with the fixture 372 passed, 3 skipped; mutation 194 Python and 165 Excel, all caught after fixes; LibreOffice parity 0 mismatches). Accepted for a checkpoint commit; acceptance after Jason's label review, Phase 5.1 and the desktop Excel check | Phase 5 |

### November 21, 2026 (Jason): client presentation and shock calibration

| Decision | IDs |
|---|---|
| Client-visible text in plain words, taken from the data dictionary (`client_label`, `client_definition`); code names stay in named ranges, Ledger headers and a grey setting column. Confirms the Nov 21 pre-delivery recommendation | CP-1, CP-2 |
| Order by what matters to the client (class, revenue, academic profile, priority segment, incentive, what-ifs, award distribution, technical detail), with a one-to-two-page Overview first and eight native Excel charts. No computed figure changes. Spec v0.6.4 section 0B; built as Phase 5, before the Richmond pre-delivery pass | CP-3 to CP-6 |
| Calibrate the year-to-year variation s from public ABA 509 data (law; IPEDS as a cross-check for undergraduate) as methodology section 6 specifies. Analysis only; the config value and the label change after Jason reviews the report | O37 |

### November 21, 2026 (advisor, on the data dictionary report): documents aligned with the build

| Change | Source |
|---|---|
| Spec section 6: the evidence label is the Ledger column `evidence`, not a Response-sheet column. Spec section 2 and methodology F22: pool growth to date is against the same week of the prior cycle (0A item A6, Brandon) rather than the mean of the prior two. F25: step sizes are within residency x segment x GPA class, as built. Spec section 3: the pool strip shows the median at every score median threshold (Phase 4.2). The stray `small_cell_suppression` key is removed from the spec (the loader uses `client.small_cell_policy`); its removal from `richmond.yaml` and the dictionary goes with the dictionary commit | Data dictionary report, mismatches 1, 2, 6, 7, 8 |
| Methods reference: step sizes do not depend on the response slope; the evidence share does, through its enrolled weights; test counts updated | Mismatches 3, 4, 9 |
| `client.vertical` (law or ug) and a scenario's `plan_year` are labels in the prototype: shown on Inputs and in the incentive validity list, read by no calculation | Dictionary, purposes not found |

**Moved to Phase 5 (spec 0B, confirmed by Jason Nov 21):** no review or decision IDs in client-visible text (the hold text drops "(OD-14)"; the Checks labels "(P1.1-1)" and "(R3-3)" go), finishing Phase 4.2 item 5; and client labels on the Inputs and Summary sheets in plain words taken from the dictionary's `plain_name`, with the code names kept in named ranges and the dictionary (the Inputs sheet now shows config keys, and about 18 client-safe Summary labels contain `ntr_y1`, `gross_y1` or `all_jd`).

### November 20, 2026 (Jason): Phase 4.2 (fix pass 2) and the hold's scope

| Decision | IDs |
|---|---|
| Phase 4.2 accepted on its report (build `877a03692ad9`; with the fixture 338 passed, 3 skipped; mutation 188 of 188 Python, 149 of 149 Excel), subject to the desktop Excel check and Jason's look at the two Summary PDFs. Phase 4 fix pass 1 (`f45c615`): desktop Excel for Mac parity on `6d46dbd8b55c`, 61,830 formula cells, 0 mismatches (`Review_Phase4_FixPass.md` section 8) | R4-15, F-1 to F-6 |
| When the pool threshold equals a held median threshold (Richmond: 165), the pool strip's working values above the threshold stay visible on a held build. The strip's class figures, which are in the Scenario 4 deliverable, need them, and two printed strip rows give them anyway. The hold keeps unconfirmed figures off the page; it does not try to make them impossible to derive | R4-06 residual |
| The hold should cover LSAT figures only: OD-14 is about the LSAT basis, and the Phase 3 check found Richmond's GPA quartiles, class size and blank-GPA counts agree with the 509. Not now (holding GPA is cautious, not wrong, and the GPA median is outside the Scenario 4 scope); done in the Richmond pre-delivery pass, so the GPA median, GPA margin and GPA-hi count show | R4-06 scope |
| Methodology section 5 and Appendix F item 26, and spec section 3 item 7 and 0A-B5, now state the need-departure rule (R4-07) and the tie caveat (R4-08) | F-6 |

**Richmond pre-delivery pass (before the first Richmond workbook).** Inputs first: 2026-27 tuition (OD-09), Brandon's answers (OD-10, 11, 13, 14, 15, 16), Richmond cell data with state counts, continuing NTR if `all_jd`. Build work: narrow `hold_position_rows` to LSAT figures (or lift it if OD-14 is answered); the remaining Summary cosmetics in `Review_Phase4_FixPass.md` section 7 and the Phase 4.2 report (narratives page prints small; "OK" sits low; long scenario names wrap; "Baseline" close to "incentive"); `mutation_check.py` rerun reports under their own names so they do not overwrite full-run reports; the live Scenario 4 build, an independent pre-delivery review, desktop Excel on Mac and Windows, and Jason's review before anything is sent.

### November 19, 2026 (Jason): Phase 4 review (`Reviews, Audits, and Specs/Review_Phase4_Build.md`)

| Decision | IDs |
|---|---|
| One margin per event on the Summary: the median rows keep the at-or-above-minus-below margin; the percentile block omits q = 0.5 targets and labels its margin "swaps: students below t who could replace students at or above t" | R4-03 |
| A scenario's need departure from `need.total` is a fixed dollar amount, in reproduce and live modes (Scenario 4: the $10,000 need cut mirrors the $10,000 NY/PA specialty); Brandon to confirm (OD-16) | R4-07 |
| Keep the inclusive tie rule (a percentile holds when exactly a share q is below t) and state it on the Summary, README and methodology: the ABA averages the two middle scores, so near a tie the probability can read a few points high (up to about 4 points on synthetic data). The earlier "immaterial" wording is withdrawn | R4-08 |
| `hold_position_rows` (Richmond: true) replaces every median and percentile figure with "held pending confirmation of the LSAT basis (OD-14)" until Brandon answers | R4-06 |
| The Yellow Arrows file never leaves Jason's Mac; any review that needs the fixture runs its tests through Claude Code there. Recorded in `CLAUDE.md` | Fixture handling |
| All other Phase 4 review findings go to the fix pass; LibreOffice 26.8 is the acceptance version | R4-01, R4-02, R4-04, R4-05, R4-09 to R4-17 |

### November 19, 2026 (Jason): Phase 4 build

| Decision | IDs |
|---|---|
| Top-quartile merit share: unscored enrollees rank last (below every score band); the position straddling the quartile line counts in proportion; cells sharing a score band and GPA class are taken together | Phase 4 calls 1, 2 |
| `top_quartile_merit_share` joins the interface contract with its own named range (prefix `DIST`); the other Distribution figures keep their existing Summary ranges (one range per figure, Q-1) | Phase 4 call 3 |
| Summary PDF: fix the three remaining cosmetics (net-tuition line columns cut short, long column-A labels cut off, scenario headers not repeated on continued pages), since the Summary is the client-facing render | Phase 4 |
| Mutant N83 needs a test that checks a value, not only a crash; hand-run Excel comparison reports go to a build-specific file that tests never overwrite | Phase 4 |
| An independent reviewer pass covers Phase 2.2 and Phase 4 before the fix pass; a pre-delivery review and the Windows Excel check precede the first Richmond workbook | Process |

### November 18, 2026 (Jason): spec v0.6.3

Applied as section 0A of `Prototype_Spec_Scenario_Workbook_v0.6.md`: Brandon's points BM-1 to BM-6 as designed in `Reviews, Audits, and Specs/Review_Phase2_2_Plan.md` section 3 (for Phase 2.2), the Phase 3 reproduce rules (R3), and the Scenario 4 deliverable scope. Methodology Appendix F gains item 26 (score percentiles). Phase 2.2 runs from the `phase3-accepted` commit; reproduce-mode need-aid rounding per enrollee is added to it.

### November 18, 2026 (Jason): Phase 3 accepted

Reproduce mode meets its criteria: 57 of 57 derivable criteria pass (3 Baseline criteria not derivable from the file; 2 cells not reproducible from the file, excluded and counted). Desktop Excel parity measured on the reproduce sentinel build `08c50a6fabaf` (Excel for Mac 16): 29,063 formula cells, 0 value mismatches, 0 cells still at -999, 0 formula-text differences; the rounding probe gives 3 in Excel, Python and LibreOffice, so the 15-significant-digit rounding stands (`output/phase3/excel_compare_report.json`). Mutation checks: Python 115 of 115, Excel 75 of 75 (before the sentinel file-name fix, which changed no formula). The History sheet's 509 check confirms the lower-band mismatch (LSAT 25th percentile in 2024 and 2025, median in 2024); OD-14 holds Scenario 4's median and percentile rows.

### November 18, 2026 (Jason): 509 findings and Scenario 4 deliverable scope

| Decision | IDs |
|---|---|
| Scenario 4's first deliverable to Richmond carries class size, NTR, the pool strip and P(class > cap). Its median and percentile rows are held until Brandon says which LSAT the Yellow Arrows grid bands by (OD-14), because the fixture's lower LSAT bands disagree with the 509 and band-level results depend on the basis | R3-4, BM-7 |
| Tuition: the 509 figures stand for 2024 ($55,550) and 2025 ($57,700); 2027 is $63,500 (Brandon, confirmed by Jason Nov 18; Board approval February 2027) | BM-2, OD-09 |
| Percentile placeholder: 25th percentile at LSAT 158 (the nearest band to Richmond's published 158 and 159) until Brandon confirms the target | BM-1, OD-13 |
| The three R3-4 additions are adopted: a 509 reconciliation check on the History sheet (report only), a data-request line asking for bands by highest LSAT, and the LSAT-basis question to Brandon | R3-4 |

### November 18, 2026 (Jason): Phase 3 reproduce mode (`Reviews, Audits, and Specs/Review_Phase3_Build.md`)

| Decision | IDs |
|---|---|
| Reproduce mode counts unscored and blank-GPA enrollees the "excluded" way, as the fixture does (18 of 18 groups) and as the ABA 509 does; one rule in live and reproduce modes. O41's basis question is closed; the 509's exact percentile convention is unknown and can move a probability by a few points near a tie (R4-08, Nov 19) | R3 decision 1, O41 |
| Applications are rounded after the pool multiplier in reproduce mode only (`reproduce.round_apps_after_pool`) | R3 decision 2 |
| Cells whose base applications cannot be recovered consistently from the file are marked "not reproducible from the file", excluded from the criteria on both sides and counted; never invented. History shows unknown applications as blank | R3 decision 3 |
| Ledger rounding at 15 significant digits kept; confirmed in LibreOffice, to be confirmed in desktop Excel on the reproduce sentinel copy | R3 decision 4, R3-3 |
| Richmond's public ABA 509 figures for 2024 and 2025 entered in `config/richmond.yaml` for the History sheet's 509 reconciliation (report only) | R3-4 |

### November 18, 2026 (Jason): Scenario 4 in a Richmond deliverable (`Reviews, Audits, and Specs/Review_Phase3_Build.md` R3-2)

| Decision | IDs |
|---|---|
| Exception to the fixture rule: Scenario 4's levers from the Yellow Arrows workbook may be entered in a live build on Richmond's own cell data, and that workbook may go to Richmond's named roles through the secure channel, because it is Richmond's own scenario returned to Richmond. The Scenario 4 scenario file is generated at run time into a git-ignored path, never committed. All other fixture limits stand (no git, Supabase, dashboard, public or marketing use, or other clients' work); Scenarios 1 to 3 are not covered. Recorded in `CLAUDE.md` (rules). | BM-7, R3-2 |

### November 17, 2026 (Jason): Brandon Metheny's reply (`Reviews, Audits, and Specs/Review_Points_Brandon_Nov17.md`)

| Decision | IDs |
|---|---|
| Shrink path: NY/PA (segment) cells are protected only at or above `score.floor` (154); segment cells below 154 are trimmed in normal order (`trim.protect_segment: above_floor`) | BM-5 |
| The transform from Brandon's state counts to segment shares per cell is handled as the data arrives, outside this pass | BM-9 |
| BM-1 to BM-4, BM-6 to BM-8 and BM-10 go to a reviewer session for the v0.6.3 amendment and a Phase 2.2 plan | BM-1 to BM-10 |

### November 17, 2026 (Jason): Phase 2 accepted

Desktop Excel parity measured: the sentinel build (every cached value -999), recalculated and saved by desktop Excel, matched Python on every formula cell of every sheet with 0 mismatches (`tests/compare_excel_saved.py`). Phase 2 is accepted. Re-run after the P21 follow-up on build `a5d46aca1735` (synthetic world 101), saved by Microsoft Excel 16 for Mac: all 57,483 formula cells match Python, none still holds -999, and no formula differs from the build (`output/phase2/excel_compare_report.json`). Windows Excel is not yet checked; check it before the first workbook goes to Richmond.

### November 17, 2026 (Jason): Phase 2 review (`Reviews, Audits, and Specs/Review_Phase2_Build.md`)

Applied as spec v0.6.2 (tags **[v0.6.2, P2-n]** and **[v0.6.2, Q-n]**). Fixes P2-01 to P2-07 go to the Phase 2.1 fix pass.

| Decision | IDs |
|---|---|
| Test 3 adds an edge workbook that reaches every branch; desktop Excel parity is measured by comparing an Excel-saved copy with Python | P2-01 |
| Canonical range names are prefix + name in upper case, no aliases; `p_segment_goal_exact` added to the contract from Python; `award_matrix` is the resolved award on Levers | Q-1, Q-2, Q-3 |
| An "entered" award on a full-tuition cell is one that differs from the inherited award; it is counted and marked separately, not as a change | Q-4, P2-03 |
| Scaled net-tuition example: base-cycle lever award below base-cycle tuition, cells without the full-tuition flag | Q-5 |
| Narrative NTR range slot; Baseline line "no parent scenario" | Q-6 |
| Trim order stays fixed at build; Checks flags "rebuild needed" and a stale exact segment probability | Q-7, P2-06 |
| Budget check compares total aid by default, merit only by setting; Brandon to say which (OD-10) | Q-8e |
| Optional inputs `bonus_pool_usd` and `merit_actual_by_cohort` | Q-8d, Q-8f |
| Blank segment on Levers defaults to the only configured segment; the empty-segment scope error is a Check | P2-07 |
| Phase 2.1 review (`Reviews, Audits, and Specs/Review_Phase2_1_Fix_Pass.md`): the Excel comparison runs on the sentinel build and refuses anything else; the build id includes a hash of the generator code; one edge scenario sets a non-zero global shift with an in-state override; builder calls 1 to 4 and 6 accepted, call 5 changed | P21-01 to P21-03 |

### November 17, 2026 (Jason): Phase 1 review (`Reviews, Audits, and Specs/Review_Phase1_Build.md`)

Applied as spec v0.6.1 (tags **[v0.6.1, R-n]** and **[v0.6.1, OP-n]** for the builder's open points).

| Decision | IDs |
|---|---|
| Excel computes yield from the same formula as Python, in one Ledger column; the Response rung table is display only; both switch to rung interpolation together when the pipeline supplies a rung table (option A) | R-01, OP-2 |
| Phase 1.1 fix pass before Phase 2: Python tests for every interface-contract output (test 19) and an on-demand mutation check (test 20); shrink path leaves uncut cells' rates unchanged; scaled net-tuition example uses base-cycle awards | R-02 to R-05, R-07 |
| Spec records the code's unstated choices: double clip, 90% ranges clipped at zero, pooling fallback chain, fractional admits | R-08, OP-7a, OP-7b |
| Full-tuition flag per cell (Levers column, inherited from the parent); `segment` scenario field; GPA median threshold equals the class boundary | OP-1, OP-5, OP-7d |
| Class-band probability asserted at expected class 50 or more; segment "approximate" flag below 30 expected; rho applies to the median in test 4 | OP-3, OP-4 |
| Test 5 is a calibration check of the stopgap generator; its confounding row is reported, not asserted, until W0L | R-06, OP-6 |
| Richmond tuition stays null in config until Richmond's published figures and OD-09 arrive; needed before Phase 3 | OP-8 |
| Phase 1.1 follow-ups: the full-tuition flag wins over an award typed into the cell, and Checks lists the conflict; `plan_year` is a label (tuition comes from the scenario's increase, inherited by children); the scaled-line example uses cells without the full-tuition flag; step sizes group by residency x segment x GPA; the band check runs on a second toy grid at class 50 or more | P1.1-1 to P1.1-5 |

### November 16, 2026 (Jason): Session B design audit accepted in full

Source: `Reviews, Audits, and Specs/Audit_Session_B_Design_Report.md`. Applied in `Prototype_Spec_Scenario_Workbook_v0.6.md`, `02_methodology_v2.8.md`, `Reviews, Audits, and Specs/S1_Requirements_and_User_Stories.md` v1.3, `03_technical_roadmap_v2.8.md`, `01_executive_read_v2.8.md`, `Handoff_Prototype_Phase1.md`, `CLAUDE.md` and the data request v3 source. Tags: **[v0.6, Bn-m]**, **[v2.8, Bn-m]**, **[v1.3, Bn-m]**.

| Decision | Finding IDs |
|---|---|
| All fixes in Parts B1 to B5 adopted as proposed | B1-1 to B1-25, B2-1 to B2-11, B3-1 to B3-13, B4-1 to B4-9, B5-1 to B5-6 |
| Metric definitions adopted (methodology Appendix F), including two named NTRs (`ntr_y1`, `ntr_horizon`) and `discount_entering_y1` | B3, B3-1, B3-2 |
| Three simplifications: (1) workbook first, dashboard views 2 and 3 as an add-on after the core computation; goal-seek and the schedule deferred; (2) pool strip in place of tripwires, two net-tuition lines in place of the net-price block, simulation sheet removed (tests keep simulation); (3) general priority segment and generic score and year names before Phase 1 | B7 ranks 1 to 10 |
| Base yield: partial pooling (k = 20), re-centered at the latest award | B4-5, B1-15 |
| Shrink path protects segment cells below the median threshold only | B1-16 |
| Median basis: unscored excluded by default, pending the 509 instructions (O41) | B3-3 |
| Year shock calibrated from public 509 and IPEDS data; world W22 | B4-1 |
| Cross-client empirical prior removed | B5-5 |
| Richmond's first award decisions are for the class entering fall 2027; Must list by February 2027 | B6 |
| Richmond data handling is Jason's and outside the spec | B6 |

### November 16, 2026 (Jason): Session A follow-ups
- Richmond counts are application, admit and **deposit** counts for the last three cycles; pacing against the prior two cycles at the same week (A1-12).
- The five-year plan and undergraduate tuition gap are deferred (A1-13).
- Data request generator bug fixed; pitch-deck small-cell wording "by default; each client sets its own policy for named, authenticated staff".

### November 13, 2026 (Jason): Dean Rooksby's priorities (V27A-01 to V27A-07; spec v0.5 C1 to C29, D13 to D17)
- One combined target-state group (NY, PA), part of the foundational cell schema (generalized to a priority segment on Nov 16).
- Class target under a hard cap (140 this cycle), supported 100 to 140; glide path toward 100 to 115 over five years, Brandon to confirm.
- Shrink order: lowest LSAT band first, then GPA, target cells last (refined Nov 16, B1-16).
- Application lift for the target group included, default 0.
- Richmond planning tuition 5.5%, unconfirmed; reproduce mode 6.0%. **Superseded Nov 18:** 2027 tuition is $63,500 in dollars (BM-2).
- Data request additions: state-level counts, pacing, tuition path, class path.
- Client facts from Dean Rooksby's note stay confidential to Richmond.

### November 4 and 5, 2026 (Jason): Richmond scenario workbook review (V27-01 to V27-43; A1 to A6)
- The 5% per-cell guardrail is removed (constraint, flag, report); a step-size table replaces it; segment floors stay.
- The threshold freeze is dropped for client-declared bands; changes logged at cycle boundaries.
- Policy of record is the client's fine matrix; the optimizer works on a decision layer of at most floor(admits / 30) parameters.
- Small cells: per-client `small_cell_policy`; Richmond's named roles (enrollment team, leadership, aid office) see small cells; Cat and Richmond staff signed off.
- A scenario evaluator is a deliverable in every evidence state, labeled "Response based on client-input"; one ledger feeds every rendering.
- Levers: tuition migration by year, class size, out-of-state incentive, yield shift.
- The YA workbook may be used as a validation fixture and for shape parameters (ranges only); it stays out of git, Supabase and deliverables.
- The scenario-workbook prototype may be built under `prototypes/scenario_workbook/`.
- Dashboard views 2 and 3 in the first delivery (A5): **superseded Nov 16** (workbook first).

## 2. Closed decisions (stay closed unless Jason reopens them)
- No third-party applicant-reported timing data.
- No per-student optimization; the policy grid and lookup replace it.
- No grid-tier price estimation (deferred, not specified).
- Protected attributes (race, ethnicity, gender) never enter a model, grid or target.
- No individual-level consumer credit data. The consumer ZIP layer follows methodology v2.6 rules (G1 to G4, P1 blocking, L1 and counsel before first grid use).
- Student-level data never goes to Supabase or a hosted dashboard.
- No price level change without design-based evidence; the evaluator recommends nothing.
- No mixing of one client's confidential information into another client's work, including pooled priors.

## 3. Deferred (decided not now; do not build or spec as active scope)
Edition-to-edition comparison of workbooks (Dec 10); undergraduate wording of the year-to-year variation label (IPEDS source, keyed to `client.vertical`; first undergraduate client; Dec 3); net-price yield response; goal-seek helper and schedule authoring layer; dashboard views (active since Dec 17, DB-1); `MultiYear`, `Trajectory`, `ntr_horizon` in the evaluator, `discount_all`; the simulation sheet; per-state segments, MSAs and ZIP3 below the single segment; USNWR planner feed; Slate-based pool pacing; admit-rate dimension in the optimizer; marginal-admit yield; methodology sections frozen in v2.8 (price-test design and screen re-run, moderator discovery, increases-only evaluation, batch scoring, consumer ZIP module, boosted challenger, worlds W12 to W15 and W19 to W21L).

## 4. Open decisions and questions
| ID | Question | Who |
|---|---|---|
| OD-05 / O42 | Which discount rate Dean Rooksby means (entering class or all JD; fees); whether it is a hard constraint. The revenue-goal basis is settled (`all_jd`, BR-4, Nov 30) | Brandon |
| OD-08 | The class target path toward 100 to 115 | Brandon |
| OD-09 | 2027 settled at $63,500 (Nov 18); the 2026-27 base-cycle tuition for `tuition_base` and the path after 2027 remain open. Blocks the live build (the loader requires `tuition_base` and `tuition_by_cohort`); asked Nov 23; Richmond's published cost page or the 2026 509 would also settle it | Brandon / Jason |
| OD-10 | Whether Richmond's budget figure covers total aid (merit, need, specialty) or merit only | Brandon |
| OD-11 | Closed Nov 30 (BR-1): 140 is a goal; 150 is the physical ceiling | Closed |
| OD-13 | Closed Nov 30 (BR-2): 10th 158, 25th 161, median 166, 75th 167 | Closed |
| OD-14 | Which LSAT the Yellow Arrows grid bands students by (highest, most recent or average); holds Scenario 4's median and percentile rows | Brandon |
| OD-15 | Closed provisionally Nov 30 (BR-5): full tuition, renewed at the new tuition; no stipend still to confirm | Brandon |
| OD-16 | Whether Scenario 4's $10,000 need cut is a fixed amount (as built) or a lower per-student rate | Brandon |
| OD-17 | Early Decision award (Brandon's example: the same award for every ED admit): its design (flat, the greater of flat or the grid award, an LSAT minimum) and whether to model ED as a committed block outside the grid. Needs ED applications, admits and enrolled by LSAT band for three cycles. Not in the pre-delivery pass (BR-12) | Brandon / Jason |
| OD-18 | Richmond data still to come (asked Nov 23): cell-level history 2024 to 2026 (applications, admits, award dollars, enrolled by residency x LSAT band x GPA class); NY and PA by LSAT band; weekly complete applications at LSAT 165 and above for both cycles; count and residency coding of applicants with no state; continuing counts and award totals for this year's 1L and 2L classes; the revenue target and what it covers (JD only, other programs, fees); Dean Rooksby's agreement with BR-1 | Brandon |
| O41 | Basis closed Nov 18 (509 excludes unscored students, as the fixture does). Still open: the 509's exact percentile convention (it can move a probability by a few points near a tie; R4-08) and how deferrals enter 509 yield | Jason (509 instructions) |
| O43 | Closed Dec 17 (DB-7): the `CLAUDE.md` rule for files and public material is confirmed | Closed |
| O36 | Screen re-run without the guardrail (frozen until a client considers a price test) | Later |
| O37 | Year-shock calibration from public data | Phase 2 or before the live build |
| O40 | Closed Dec 17 (DB-7): small-cell sign-off confirmed | Closed |
| O45 | 509 dashboard: at 45 schools the scraped 2025 `enrollees_from_pool` is higher than the ABA's published rates imply; check the scraper before the yield and conversion pages are relied on | Jason (509 project) |
| DB-OD-1 | Closed Dec 17 (DB-12): BR-10 extended to Richmond's own Supabase project and the authenticated dashboard | Closed |
| DB-OD-2 | Compute host for live what-ifs: Vercel Python function or a container service (decided by the D2 spike) | Dashboard track |
| DB-OD-3 | Closed Dec 17 (DB-8): Richmond's users may save scenarios | Closed |
| DB-OD-4 | Closed Dec 17 (DB-13): Supabase and Vercel as in DB-5 | Closed |
| DB-OD-5 | Closed Dec 17 (DB-14): contract gaps by route B for figures and checks, A for keys and metadata | Closed |
| DB-OD-6 | Closed Dec 17 (DB-15): DB-12 covers the ledger inputs in `edition_inputs` | Closed |
| DB-OD-7 | Closed Dec 17 (DB-16): client-saved scenarios enter an edition only when an analyst adopts them | Closed |
| DB-OD-8 | Closed Dec 17 (DB-17): one app and one compute deployment per client project | Closed |
| DB-OD-9 | Closed Dec 17 (DB-18): deletion 30 days after visibility ends | Closed |
| DB-OD-10 | Closed Dec 17 (DB-19): all three client roles may run and save what-ifs | Closed |
| DB-OD-11 | Closed Dec 17 (DB-20): edition comparison side by side, no differences | Closed |
| DB-OD-12 | Closed Dec 17 (DB-21): `dashboard_text.csv` for dashboard-only text | Closed |
| DB-OD-13 | Closed Dec 17 (DB-22): normal-form segment goal chance | Closed |
