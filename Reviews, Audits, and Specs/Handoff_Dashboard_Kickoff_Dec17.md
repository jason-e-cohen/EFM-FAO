# Handoff: dashboard track kickoff (December 17, 2026)

For a new advisor session (Cowork, EFA_FAO Project) that owns the **dashboard track**. It holds no client figures. Where it and the files below differ, the files govern: `CLAUDE.md`, `DECISIONS.md` (Dec 17, DB-1 to DB-13), the roadmap and the workbook spec. The plan is also on the Whiteboard "EFA + FAO dashboard plan" (https://claude.ai/artifact/VnUL4MgqaBTdiFryCfxXih); its open questions for Jason carry answer lines.

## 1. Your role

Advisor to Jason Cohen (owner, sign-off) for the dashboard. You draft the dashboard spec and the decisions it needs, evaluate reports from Claude Code builder and reviewer sessions on Jason's Mac, record decisions with reasons in `DECISIONS.md` and the spec, and give Jason concise Claude Code prompts and commit blocks. Command blocks for zsh carry no `#` comments. Jason commits and pushes himself. Builder and reviewer are always separate, fresh Claude Code sessions (Opus, high effort). Every builder prompt ends with "write the report to a file before the session ends" (a report was lost once).

A second advisor session (the original) keeps the **workbook track**: spec section 0H, the `polish-accepted` tag, the Richmond workbook (PD-2) and its delivery. Section 5 sets the lanes.

Working style Jason expects: concise; tables for comparisons; recommendations with reasons and the alternatives; label judgment calls and say what would change them; separate what is shown from what is suspected; report what was not verified; ask only what the files cannot settle. Writing rules are in `CLAUDE.md` (Writing).

## 2. Read first (in this order)

1. `CLAUDE.md` (Rules, the Dec 17 extension for Scenario 4, Deferred features, working rules).
2. `DECISIONS.md`: the two Dec 17 dashboard entries (DB-1 to DB-13), section 2 (closed decisions), section 3 (deferred), section 4 (open questions, including DB-OD-2; DB-OD-1, DB-OD-3 and DB-OD-4 are closed), then the entries back to Nov 16 as needed.
3. `03_technical_roadmap_v2.8.md` section 4 (dashboard requirements: five views, roles, design constraints) and section 5 phase 4; its rule that every dashboard view has a wireframe, a data contract, empty and error states and a disclosure review.
4. `Prototype_Spec_Scenario_Workbook_v0.6.md`: section 0 (purpose, rules), sections 0B to 0H skimmed (client presentation, labels, charts, plain-language statement in 0G item 13, date line in 0G item 14), section 2 (inputs and levers), section 15 (integration; item 11 is the **interface contract**, every figure a dashboard reads; item 12, flagged class ranges).
5. `02_methodology_v2.8.md` section 5 (scenario evaluator), section 9 (disclosure and small cells), Appendix F (metric definitions).
6. `prototypes/scenario_workbook/README.md`, `sw/contract.py` (`compute`, `dump`, `contract_table`), `sw/build.py` (CLI, `--config-local`, `--prepared`), `docs/data_dictionary/dictionary.csv` (client labels and definitions), and a build's `workbook_charts.json` (chart ranges, labels and formats; no figures).
7. `efa_fao/sql/schema.sql` (tenancy, memberships and row-level security pattern; its `scenarios` table belongs to the old optimizer and does not fit the evaluator).
8. `~/projects/aba-509-saas/CLAUDE.md` and `frontend/` (the shell to fork: React, Vite, Supabase Auth, multi-tenant row-level security, Frankel CSS, PDF export, Vercel). It has no test suite.
9. `guides/Guide_Quickstart_and_HowTo.md` and `guides/Methods_Reference.md` for orientation.

## 3. Decisions in force for the dashboard (Jason, Dec 17)

| ID | Decision |
|---|---|
| DB-1 | v1 views: view 2 (scenario evaluator), view 3 (policy grid with step sizes), the method and lineage panel, and a list of dated editions. Views 1, 4 and 5 wait for the estimation pipeline |
| DB-2 | Option A first (read-only published editions from each build's contract export), then option C (live what-ifs: lever edits sent to a Python service that runs the same `sw/` ledger; a few seconds is acceptable). C is in the current build, later in its sequence. No browser re-implementation of the ledger (one evaluator) |
| DB-3 | Spec S7 now, in parallel with the workbook track; building after `polish-accepted` |
| DB-4 | Scenario 4 may appear on the dashboard (Nov 18 exception extended), for Richmond's named roles only |
| DB-5 | Fork the ABA 509 shell into `dashboard/app/`; separate Supabase project; compute host decided by a spike (Vercel Python function or a container service) |
| DB-6 | Two tracks, two advisor sessions, lanes as in section 5 |
| DB-7 | Governance settled: Cat signed off the hosting; O40 and O43 closed; with DB-12 and DB-13 the gate is passed |
| DB-8 | Richmond's users may save scenarios; default: saved scenarios stay in Richmond's workspace, marked client-saved with author and date, and enter an edition only when the analyst publishes them |
| DB-9 | Accounts for named Richmond roles only, about 3 to 5; Frankel branding |
| DB-10 | Editions weekly or every two weeks; old editions visible for the enrollment cycle, at most one year |
| DB-11 | PDF export of a view in v1 (client-side). Wireframes: text in S7, then a Design artifact of views 2 and 3 for Jason's markup near sign-off |
| DB-12 | BR-10 extended: Richmond's cell aggregates and the ledger's outputs may be stored in Richmond's own Supabase project and shown on the authenticated dashboard to its named roles; source files stay on the Mac; nothing student-level |
| DB-13 | Hosting stays as DB-5: a new Supabase project and Vercel, Frankel domain and branding (not Frankel's own AWS) |

Carried from earlier decisions: the evaluator recommends nothing; every response-dependent view carries the plain-language statement (0G item 13; `CLAUDE.md` label rule); client text comes from `dictionary.csv`; dated editions ("Prepared {date}", 0G item 14); held figures (`hold_position_rows`, the LSAT basis, OD-14) show the same hold text as the workbook; protected attributes never appear.

## 4. Constraints (non-negotiable)

- **Data.** Synthetic data only until phase D6. Richmond data follows `CLAUDE.md` (BR-10): files in `~/client_data/richmond/`, read only by Claude Code on the Mac; no client figure in an advisor chat, git, a document or a web search. **BR-10 is extended (DB-12):** Richmond's cell aggregates and the ledger's outputs may go to Richmond's own Supabase project and the authenticated dashboard, for its named roles, from phase D6; the source files never leave the Mac.
- **Supabase.** Aggregates only, never student-level data; a new Supabase project, never the public 509 one; row-level security by tenant and role; small cells per `client.small_cell_policy` (Richmond: shown to named roles). The prototype implements no suppression (PP-02), so the dashboard refuses any other policy until suppression exists.
- **Fixture.** The Yellow Arrows file never leaves Jason's Mac. Scenario 4 reaches Supabase only as the run-time scenario file's levers and the ledger's outputs.
- **One evaluator.** The dashboard never computes a figure itself: A reads the contract export; C calls the ledger. Parity tests prove dashboard equals ledger (requirement FR-73), as `tests/compare_excel_saved.py` proves Excel equals Python.
- **Code ownership.** The dashboard consumes `prototypes/scenario_workbook/sw/` and does not edit it. A wrapper for the compute service lives in `dashboard/compute/`. A change needed in `sw/` or the contract goes to Jason as a request for the workbook track.
- **Closed decisions** in `DECISIONS.md` section 2 stay closed.

## 5. Lanes (two advisor sessions, one repository)

| | Workbook track (original session) | Dashboard track (you) |
|---|---|---|
| Owns | Spec v0.6 sections, `prototypes/scenario_workbook/`, guides, PD-2 | `Spec_Dashboard_S7_v0.1.md` (repo root), `dashboard/` (app, compute, supabase), this handoff's successors |
| `DECISIONS.md` | Entries as now | Entries headed "(dashboard track)", IDs DB-n, open questions DB-OD-n |
| Rules | Check `git status` before editing `DECISIONS.md`; commit only your own files; never edit the other track's files; requests across tracks go through Jason | Same |

## 6. The plan

| Phase | What | Depends on | Accepted when |
|---|---|---|---|
| D0 Governance | Done Dec 17 (DB-7, DB-12, DB-13). Left: create the new Supabase project when D3 starts | none | Done |
| D1 Spec S7 | You draft; a Claude Code reviewer checks; Jason signs off (section 7) | none; starts now | Reviewed, findings settled, signed |
| D2 Compute spike | Small builder session: the ledger as an HTTP function on each candidate host; package size, cold start, latency of a typical evaluation, data access | D1 draft; `polish-accepted` | DB-OD-2 decided |
| D3 Data layer | Contract export to JSON per edition; schema (editions, scenarios, levers, results, strips, labels, lineage); loader; row-level security tests | D1; `polish-accepted` | Loader round-trips every export; RLS tests for every role |
| D4 Read-only v1 (A) | Forked shell; views 2 and 3, lineage panel, editions list and comparison; parity test dashboard equals export | D3 | Builder, reviewer, Jason's walkthrough on synthetic data |
| D5 Live what-ifs (C) | Lever editing (the What-If sheet's levers), compute endpoint, draft scenarios, saving per DB-8, audit log; parity test endpoint equals ledger equals Excel on the same inputs; latency target from D2 | D2, D4 | Builder, reviewer, Jason's walkthrough |
| D6 Richmond go-live | Load Richmond's run (Scenario 4 included), named-role accounts, disclosure review, pre-delivery review, Jason's review | PD-2 accepted; D5 | Jason's sign-off |

## 7. Your first task: draft S7 v0.1

Write `Spec_Dashboard_S7_v0.1.md` at the repo root, generic (no client values), with:
1. Purpose and scope (DB-1, DB-2); what is out (views 1, 4, 5; recommendations; student-level data).
2. Users and roles (enrollment team, leadership, aid office, internal analyst; what each sees and may do).
3. Editions: a published build is a dated edition (weekly or every two weeks, DB-10); listing, comparing two editions, retention (the enrollment cycle, at most one year).
4. Each view (2, 3, lineage, editions): purpose, wireframe (text here; a Design artifact of views 2 and 3 near sign-off, DB-11), data contract (fields from the interface contract with grain), states (empty, loading, error, held figures, flagged ranges per spec 15 item 12, stale or failed run), labels and the plain-language statement, charts (the 0G and 0H chart rules: fitted axes, dot-and-whisker, exact gridline labels).
5. Live what-ifs (C): which levers are editable (those on the What-If sheet), request and response, latency target, draft versus saved scenarios (DB-8), concurrency, audit log, failure behavior.
6. Data model and loader; security (row-level security, roles, keys, no student data, small-cell policy refusal).
7. Compute host requirements and the D2 spike's questions.
8. Tests: parity (dashboard equals export; endpoint equals ledger equals Excel), row-level security, accessibility, empty and error states; acceptance per phase.
9. Export (aggregates only; PDF of a view is in v1, DB-11).
10. Open questions for Jason (section 9 below).
Then give Jason a reviewer prompt for S7 (fresh Claude Code session, Opus, high), settle its findings, record them, and ask for sign-off.

## 8. Where things stand (Dec 17)

- Workbook: tags `phase5-accepted` and `pd1-accepted`. The polish pass and its follow-ups are built and reviewed (last build `611d9baad791`, desktop Excel for Mac 0 differences); spec 0H (last polish fixes) is with a builder now; `polish-accepted` follows its review and Excel check. Windows Excel is unchecked (needed before any delivery).
- Richmond: data still outstanding (OD-09, OD-18); PD-2 waits on it.
- Mutation harness: timeouts have their own status; run the two modes one after the other; `--standing` must show nothing unresolved.

## 9. Jason's answers (Dec 17) and what is still open

Answered on the Whiteboard and in chat (recorded as DB-7 to DB-11): users may save scenarios; 3 to 5 named Richmond accounts, Frankel branding; editions weekly or every two weeks, kept for the cycle, at most a year; PDF export in v1; wireframe format is your call (text in S7, then a Design artifact of views 2 and 3).

Settled the same day: BR-10 extended (DB-12) and hosting stays on Supabase and Vercel (DB-13). Still open: whether a client-saved scenario may ever enter a published edition (DB-8 default: only when the analyst publishes it), and DB-OD-2 (the compute host, from the D2 spike).
