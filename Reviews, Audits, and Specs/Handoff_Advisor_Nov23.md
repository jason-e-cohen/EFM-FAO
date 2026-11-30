# Handoff: advisor session, November 23, 2026

For a fresh advisor chat in the EFA_FAO Project. It holds no client figures. The record is in the files below; read them rather than relying on this note where they differ.

## Role
Advisor to Jason (owner, sign-off). Evaluate builder and reviewer reports from Claude Code sessions on Jason's Mac, resolve decisions with reasons, record them (`DECISIONS.md`, spec, methodology), and write concise Claude Code prompts and commit blocks. Jason commits and pushes himself. Builder and reviewer are always separate, fresh sessions (Opus, high effort). Command blocks for zsh carry no `#` comments.

## Where the state lives
| File | What |
|---|---|
| `CLAUDE.md` | Rules, file map, deferred features, working rules |
| `DECISIONS.md` | Every decision by date (newest first) and the open-questions table (section 4) |
| `Prototype_Spec_Scenario_Workbook_v0.6.md` | Build spec; sections 0A (v0.6.3), 0B (v0.6.4, client presentation), 0C (v0.6.5, two-part s and Phase 5.1) govern |
| `02_methodology_v2.8.md` | Method; section 6 (two-part s), Appendix F (metric definitions) |
| `guides/` | Quickstart and how-to; methods reference for a statistician |
| `prototypes/scenario_workbook/README.md` | Commands, tests, current counts |
| `prototypes/scenario_workbook/docs/data_dictionary/` | Every variable; `dictionary.csv` is the source of client labels |
| `Report_O37_Shock_Calibration.md` | Year-to-year variation calibration (section R: 2011 to 2025 rerun) |
| `Reviews, Audits, and Specs/` | Phase reviews, audits, S1 requirements, Richmond call notes |

## Status
- Accepted and tagged: Phases 1 to 4 (`phase4-accepted`), data dictionary (test 28), Phase 5 built (client labels, Overview, charts; committed, not yet tagged).
- In flight: **Phase 5.1** (spec 0C): two-part s (s_year 0.11 law from public ABA 509 2011 to 2025, plus s_base from the client's history), the approved label conventions (`output/client_labels_review_v2.xlsx`; Total, (mean), (projected), (optional), explicit comparisons; Baseline change shown as scenario minus Baseline), and render cleanup. After its report: Jason's look at the PDFs, desktop Excel check on the new build (`tests/compare_excel_saved.py`), commit, tag `phase5-accepted`.
- Next: the **Richmond pre-delivery pass** (DECISIONS, Nov 20): needs 2026-27 tuition (OD-09), Brandon's answers (OD-10, 11, 13, 14, 15, 16), Richmond cell data with state counts, continuing NTR if `all_jd`; narrow `hold_position_rows` to LSAT figures (or lift it if OD-14 is answered); the live Scenario 4 build; an independent pre-delivery review; desktop Excel on Mac and Windows; Jason's review before anything is sent.
- Other open items: O45 (509 dashboard: scraped 2025 enrollees at 45 schools), O36, O40, O41, O43, OD-05, OD-08.

## Client data handling (to settle at the start of the new chat)
- Rules in force: `CLAUDE.md` (synthetic and public data, with the Yellow Arrows exception and the Nov 18 Scenario 4 exception for Richmond's own cell data); the Yellow Arrows file never leaves Jason's Mac; client facts stay confidential to Richmond.
- Proposed for the new Richmond material: data files live in a git-ignored folder on the Mac (for example `client_data/richmond/`, added to `.gitignore` before anything is copied in) and are read only by Claude Code sessions there; the advisor chat receives Brandon's answers and the aggregate figures a decision needs, not student-level or cell-level files; anything built from them stays out of git, Supabase and other clients' work.
