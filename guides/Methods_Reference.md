# EFA + FAO scenario evaluator: methods reference

**For:** a statistician, econometrician or data scientist who needs to understand, audit or defend what the scenario workbook computes. It assumes probability, regression and some causal inference; it assumes nothing about admissions.
**State described:** December 10, 2026: polish fix pass (spec 0F) built on synthetic data, not yet reviewed or committed; polish pass (spec 0E) reviewed and committed as a checkpoint (`d0a5b3a`); last accepted: PD-1 with its fix pass PD-1.1 (tag `pd1-accepted`, build `84323e731d76`). Spec `Prototype_Spec_Scenario_Workbook_v0.6.md` v0.6.8 (amendments 0A to 0F; the latest governs where they differ), methodology `02_methodology_v2.8.md` (with its BR and N amendments), decisions to Dec 9 in `DECISIONS.md`.
**Companion:** `guides/Guide_Quickstart_and_HowTo.md` (how to run it). This document says what is computed, under what assumptions, and how we know the code computes it.

**Authority.** This reference explains; it does not define. Where it and the spec or methodology differ, the spec (its latest amendment first) and methodology Appendix F win, and this reference has a bug.

**State lines.**

| Phase | Date | What it changed in the computation or its evidence | State | Build | Report |
|---|---|---|---|---|---|
| Phase 4.2 | Nov 20 | Hold covers working values; q = 0.5 percentile entries removed from strips and contract | Accepted, tag `phase4-accepted` | `877a03692ad9` | `Review_Phase4_FixPass.md` (repository root) |
| Phase 5 | Nov 21 | Presentation only (client text, Overview, charts); no computed figure changed (spec 0B) | Accepted with 5.1 | `2d11a9ffb19e` | No separate report in the repository; `DECISIONS.md` Nov 21 |
| Phase 5.1 | Nov 23 to 30 | Two-part s = √(s_year² + s_base²) in every variance (spec 0C); Baseline comparison as scenario minus Baseline | Accepted Dec 3, tag `phase5-accepted` | `944f1c404a6a` | `Report_Phase5_1_Build.md`, `Review_Phase5_1_Build.md` |
| PD-1 | Dec 3 | Acceptable class range and P(class < lo); continuing revenue derived from two inputs at each scenario's tuition; projected admit rate; gap to the revenue goal; incentive figures under every case; client-reported percentiles; hold narrowed to LSAT figures (spec 0D) | Accepted with PD-1.1 | `4f167fc5e8e0` | `Report_PD1_Build.md`, `Review_PD1_Build.md` |
| PD-1.1 | Dec 6 | Per-scenario acceptable range; segment allocation that reproduces the state file's counts; quoted text in formulas split at 255 characters (no figure changed) | Accepted Dec 8, tag `pd1-accepted` | `84323e731d76` | `Report_PD1_1_Build.md`, `Review_PD1_1_Build.md` |
| Polish pass | Dec 8 | Presentation (spec 0E); no computed figure changed. Display rules: "--" for figures left out on purpose (including chances on a flagged range), labels once per printed page; new Checks rows CK-054 to CK-056 and the cap condition on the range check | Checkpoint commit `d0a5b3a`; reviewed (PP-01 to PP-20), not accepted | `c5ba63146164` | `Report_Polish_Build.md`, `Review_Polish_Build.md` |
| Polish fix pass | Dec 10 | Presentation and assurance (spec 0F); no computed figure changed. About These Figures sheet; a sentence naming a class target outside the supported range; the plausible-span sentence only when set; small-cell policies other than `none` refused; mutation timeouts never counted as caught | Checkpoint commit `fc561f0`; reviewed (PF-01 to PF-14), not accepted; desktop Excel for Mac 0 differences | `067384196fbb` | `Report_Polish_Fix_Build.md` |
| Final polish follow-up | Dec 11 | Presentation and assurance (spec 0G); no computed figure changed. The plain-language response statement on client pages; the date line in place of the build id; fitted chart axes and a Checks row per chart; dot-and-whisker class and revenue charts; at most two charts per page; Scenario Descriptions; print fixes; `--standing` counts every defined mutant | Built, not reviewed, not committed; desktop Excel not yet run | `611d9baad791` | `Report_Polish_Final_Build.md` |
| Last polish fixes | Dec 17 | Presentation (spec 0H); no computed figure changed. Gridline labels print their exact values; section titles on every printed page; a live Charts notice for CK-062; reference lines in the legend; taller paired charts; tuition x axis on the grid's steps; the date line on one line; the variation as a percentage; the statement at the left margin | Built, not reviewed, not committed; desktop Excel not run | `720ffde6679a` | `Report_Polish_Last_Build.md` |

Reports are in `Reviews, Audits, and Specs/` unless marked.

---

## Contents and reading paths

| Part | Section | Question it answers |
|---|---|---|
| I. Frame | 1. The problem and the estimand gap | What decision is this for, and why can we not just regress yield on aid? |
| | 2. Architecture: evaluator now, estimator later | What is built, what is specified, and how they connect |
| II. Model | 3. Notation and data | What a cell is; every symbol used below |
| | 4. The deterministic ledger | How a scenario becomes expected counts and dollars |
| | 5. The response placeholder | Where yield comes from when there is no causal estimate |
| | 6. The stochastic model and closed forms | How expected counts become probabilities and ranges |
| | 7. Strips, tables and decompositions | The what-if readouts and why each is exact or approximate |
| III. Outputs | 8. Metric register: primary, derived, display | Which numbers carry the analysis and which follow from them |
| IV. Assurance | 9. Verification: how we know the code is right | Tests 0 to 35, mutation checks, Excel parity, reproduce mode |
| | 10. Assumption register | Every assumption, where it bites, how it could be checked |
| | 11. Known limitations and open questions | What we do not claim |
| V. Beyond the evaluator | 12. The estimation pipeline and optimizer (specified, not built) | How the placeholder gets replaced |
| Appendices | A. Symbol index; B. Formula cross-reference; C. Auditor's checklist | Lookup |

**Reading paths.**
- *Auditing the probabilities:* 3, then 6, then 9 (tests 2, 4, 22, 30), then 10 (A6 to A10).
- *Auditing the revenue figures:* 3, then 4, then 8, then 9 (tests 1, 8, 19, 25).
- *Challenging the causal claims:* 1, then 5, then 10 (A1 to A5), then 12.
- *Reviewing a build:* Appendix C.

---

# Part I. Frame

## 1. The problem and the estimand gap

A school chooses, for each cell of its applicant pool, an **admit rate** and a **merit award**. These jointly determine the entering class size, its score distribution and first-year net tuition revenue. The decision is made once a year under uncertainty about how many admits will enroll.

Two kinds of uncertainty matter, and the design keeps them separate throughout:

1. **Outcome uncertainty given the response.** Even if each admit's enrollment probability were known, enrollment is random (binomial noise) and years differ (a common shock to all yields). This is what the workbook's **probabilities and 90% ranges** describe.
2. **Uncertainty about the response itself.** How much does yield move per $1,000 of award? This is a causal quantity. Historical cell data do not identify it: staff give more aid where they expect weaker interest, so the cross-sectional association between award and yield is biased toward zero or negative. In the project's synthetic world the legacy-style regression recovers about 0 points per $1,000 against a true effect of about +1.3 (methodology section 4, "The problem"). On the client fixture the raw cross-sectional slope is slightly negative (spec section 10, confounding row). This is what the **Low, Middle and High cases** describe.

The workbook never combines the two (spec section 4, "Range kinds"). A 90% range is always within one response case.

**Consequence for design.** Until a school has design-based evidence on the response (a randomized aid test or a qualifying discontinuity; section 12), the workbook evaluates scenarios the client writes, using a response slope the client chooses, and recommends nothing. Every output that depends on that slope carries the label "Response based on client-input" (rule in `CLAUDE.md`, V27-41); on a client page it is stated once, in plain words, in the statement line under the page header (spec 0G item 13; CLAUDE.md amended Dec 10), and the analyst wording stays in Notes on method, the Ledger and the technical sheets.

*Transition.* Section 2 shows where the evaluator sits in the larger design; Part II then builds it up from data to probabilities.

## 2. Architecture: evaluator now, estimator later

| Component | Status | What it does | Defined in |
|---|---|---|---|
| Scenario evaluator (the workbook) | **Built** (Phases 1 to 5.1, PD-1 and PD-1.1 accepted; polish pass built) on synthetic data; no client cell data yet (OD-18) | Client-written scenario to expected outcomes, probabilities, what-ifs | Spec v0.6.7 (0A to 0E); methodology 5, "Scenario evaluator" |
| Segment preparation | Built (`prep/segment_shares.py`), run on synthetic files only | Splits cells into segment and non-segment cells from client state counts | Spec 0D BR-8, PD1-01; methodology F29 |
| Reproduce mode | Built, accepted | Runs the client consultant's own scenarios through our ledger to prove arithmetic equivalence | Spec 0A-B, 9 |
| Response estimation (S4) | Specified | Randomized bonus test and discontinuity designs to estimate the slope θ | Methodology 4 |
| Policy-grid optimizer (S5) | Specified | Chooses award grids under a two-sided robustness rule | Methodology 5 |
| Monitoring, dashboard | Specified / deferred | In-cycle tracking; hosted aggregates | Methodology 7; roadmap |

**The interface.** The evaluator consumes a response as a function `yield(cell, award, case)`. Today it is the placeholder of section 5. When the pipeline supplies an estimated response, it arrives as a rung table per cell and case, and one Ledger column switches from formula to interpolation (spec section 4, "Yield method"; section 15 item 3). Nothing else in the evaluator changes; the label changes from "client-input" to the evidence status.

**Python is the definition; Excel mirrors it.** Every figure is computed in Python (`sw/`) and written to Excel as a live formula. Tests require the two to agree on every formula cell (section 9). This lets the client change levers in Excel while we keep a tested reference implementation.

---

# Part II. Model

*Where you are:* the next four sections build the model in the order data flows: cells (3), deterministic expectations (4), the yield input (5), randomness (6), then the derived what-if readouts (7).

## 3. Notation and data

### 3.1 Cells
A **cell** c is a group of admits sharing:
- residency r_c in {in, out};
- segment membership (optional; a client-listed subset of one residency, e.g. Richmond's NY and PA applicants within out-of-state);
- score band with lower bound `score_lo_c` (blank for unscored applicants);
- GPA class in {hi, lo, blank}.

Per cell and historical cohort the data are applications, admits, award (dollars) and enrolled. The schema admits no other column, and the loader refuses student identifiers; protected attributes cannot enter (test 7). All modeling is on cells; there is no student-level data in the workbook.

### 3.2 Indices and symbols

| Symbol | Meaning |
|---|---|
| s | Scenario (Baseline, or a child that names a parent and changes some levers) |
| c | Cell |
| k | Response case: L, M, H (Low, Middle, High slope) |
| T_s | First-year tuition in scenario s |
| A_c | Admits in cell c (scenario implied) |
| a_c | Award in cell c, after incentive and cap |
| y_c | Yield in cell c (case implicit) |
| μ_c = A_c y_c | Expected enrolled |
| v_c = A_c y_c (1 − y_c) | Binomial variance of enrolled |
| s (in risk formulas) | SD of the common year shock: s = √(s_year² + s_base²); s_year = `common_shock_sd` (law 0.11, public), s_base from the client's history |
| ρ | Correlation of shocks between cells at/above and below a threshold |
| Φ | Standard normal CDF |
| t, q | Score threshold; percentile share (median q = 0.5) |
| G₊, G₋ | Expected scored enrolled at or above / below t |
| lo_s, hi_s | Acceptable class range of scenario s (default `class.range`) |
| P_c, W_c | Paying continuing students; their award total (under `all_jd`) |

Full index: Appendix A. Every variable in the build, with its workbook label, purpose and what it feeds, is in `prototypes/scenario_workbook/docs/data_dictionary/Data_Dictionary.md`.

### 3.3 Inputs at three levels
| Level | Examples | Where |
|---|---|---|
| Client constants | Score bands, pool threshold, floor, class cap, target and acceptable range, need total and reference class, percentile targets, revenue goal and its basis, continuing counts, risk settings | `config/<client>.yaml` (committed: policy settings and public figures) merged with a local config outside the repository (client-file and financial figures; `--config-local`, spec 0D BR-10) |
| Scenario levers | Admit rates and awards per cell, pool multiplier, tuition change, bonus and scope, yield shifts, segment lift, specialty aid, class target, acceptable class range | `config/scenarios_<client>.yaml`; editable on the What-If sheet (named "Levers" before the polish pass) |
| History | Cell counts by cohort | Data file |

Build-time constants that a user edits in Excel trigger a "rebuild needed" check rather than silently recomputing (spec section 7). Inputs that are live in Excel (levers, the acceptable range, s_year, History counts, continuing inputs) move every figure that reads them; tests 26, 30, 32 and 33 edit them in LibreOffice and compare with Python.

## 4. The deterministic ledger

*Purpose:* map a scenario to expected counts and dollars per cell and case. Everything here is an expectation; randomness enters in section 6. Source: spec section 3, items 1 to 8.

### 4.1 Tuition
T_s = round_to(T_base × (1 + p_s), $50), where p_s is the tuition increase. If the client gives a plan-year dollar figure (`tuition_by_year_usd`), p_s is the implied increase, stored unrounded so rounding returns the dollar figure exactly (0A-A2; test 21 checks 200 random bases).

### 4.2 Applications and admits
apps_sc = apps_c,base × m_sc × (1 + λ_s · 1[c ∈ segment]), with m_sc = pool multiplier if score_lo_c ≥ pool threshold, else 1. The segment lift λ applies at all scores, after the pool multiplier.
A_sc = apps_sc × rate_sc (rounded only when integer admits are configured, as in reproduce mode).

### 4.3 Awards and the incentive
- award_base: if the cell is flagged full tuition, T_s; else the lever award, scaled by (1 + p_s) if awards scale with tuition; capped at T_s.
- award a_sc = min(award_base + bonus_s × eligible_sc, T_s), with eligibility by scope (out-of-state, segment or none) and an optional minimum score.
- incentive_sc = a_sc − award_base_sc ≥ 0; less than the bonus where the tuition cap binds.

### 4.4 Yield
y_sck = clip( clip(response(c, a_sc, k)) + shift_sc/100 , floor, cap ) with floor 0.03 and cap 0.60 (Richmond config). The response is clipped, the shift added, and the result clipped again. Shift precedence: segment override, else residency override, else global; overrides replace rather than add.

**Two structural assumptions sit here** (register A2, A3):
- **D1: yield does not depend on the admit rate.** Admitting more of a cell admits more students with the same enrollment probability (no marginal-admit decline).
- **D10: sticker price does not move applications or yield.** Yield responds to the award in dollars; tuition changes affect revenue only, unless the analyst adds a shift.

### 4.5 Enrollment and money
- e_sck = A_sc × y_sck; class_sk = Σ_c e_sck.
- merit = Σ e × a; incentive cost = Σ e × incentive (included in merit).
- need = need_rate × class, with need_rate = need.total / reference_class. A scenario's departure from the client's need total is a fixed dollar amount (R4-07, Nov 19), not a rate change.
- gross_y1 = class × T; aid = merit + need + specialty; **ntr_y1 = gross_y1 − aid**; **discount_entering_y1 = aid / gross_y1**.
- **Continuing revenue** (under `ntr_goal_basis: all_jd`; methodology F27, spec 0D BR-4): C_s = P_c × T_s − W_c, with P_c the paying continuing students (without a full-tuition award) and W_c their award total, fixed in dollars. Continuing students with a full-tuition award contribute zero at any tuition (their award is renewed at the new tuition). JD net tuition = C_s + ntr_y1. A config that sets a fixed `continuing_ntr_usd` is rejected. Checks warns when C_s is negative (CK-053).
- **Projected admit rate** (F28): Σ A_c / Σ apps_c over all cells, per scenario; a readout, not a constraint. Changing admit rates moves no yield (D1).

**Ratios of expectations.** Discount rate, average aid, shares and the barbell index are E[X]/E[Y], not E[X/Y] (spec section 3, "Ratios"). This is a definitional choice: it makes every ratio a closed-form function of the Ledger and keeps Excel and Python identical. The difference from E[X/Y] is second order in the coefficient of variation of the denominator (small at class sizes above 100).

### 4.6 Score-distribution quantities
For threshold t:
- **Margin at t** (client label "Net margin above median (at t)", spec 0E item 4): expected enrolled with score ≥ t minus expected enrolled with score < t. Unscored enrollees are in neither term (the ABA 509 rule; O41 closed) and are reported as a count.
- **Share at or above t:** expected at or above t ÷ expected enrolled with a score.
- **Percentile target {q, t}:** "at most a share q of scored enrollees score below t". Margin in swaps (client label "Net margin at the q percentile (at t)"): margin_q_t = q × N_scored − G₋ (the number of below-t enrollees that could replace at-or-above-t enrollees at the same class size; one swap moves it by 1). For q = 0.5 the Summary shows the at-or-above-minus-below margin instead, so each event has one margin on the page (R4-03). The q = 0.5 percentile entries are removed everywhere, including the pool strip and the interface contract, so each figure has one name (Phase 4.2).

*Transition.* Every quantity above is linear in e_c, which is linear in y_c. Section 5 says where y_c comes from; section 6 uses the linearity to get closed-form probabilities.

## 5. The response placeholder

*Purpose:* supply yield as a function of award, per cell and case, without a causal estimate. Source: spec section 4.

### 5.1 Base yield by partial pooling
For each cell, history gives ȳ_c (admits-weighted yield), ā_c (admits-weighted award) and n_c (total admits). The cell's latest award is a0_c. With slope b_k in points per $1,000:

y0_ck = [ n_c ( ȳ_c + (b_k/100)(a0_c − ā_c)/1000 ) + κ · ypool_c ] / (n_c + κ),  κ = 20

The cell mean is first moved from its historical average award to the current award along the assumed slope, then shrunk toward a pool mean. Pools fall back in order: (residency, segment, score group) if it has at least 30 admits; else (residency, score group); else score group; else all cells. A cell with no admits takes the pool value.

*Why shrink.* Cells are small (median about 8 to 12 admits per active cell in the fixture shape; spec section 10). Raw cell yields would put most of their variance into noise. κ = 20 means a cell with 20 admits gets half its own mean. This is an empirical-Bayes-style choice with a fixed, not estimated, κ (register A5).

### 5.2 Yield at a candidate award
yield(a) = clip( y0_ck + (b_k/100)(a − a0_c)/1000, 0.03, 0.60 ).
Slopes b_L, b_M, b_H = 0.5, 1.0, 1.5 points per $1,000 (Richmond config). These are client-input placeholders, chosen to bracket plausible values; they are not estimates (register A1).

**Linear, not logit.** The placeholder is linear in dollars with clipping. The pipeline's response model is a logit with one slope (section 12); the linear form is a deliberate simplification for a placeholder that is labeled as such, so that every downstream formula stays a `SUMPRODUCT`.

### 5.3 Evidence label
A cell's yield is **observed** if its award lies within the cell's historical award range ± $2,500, else **extrapolated**. The Summary reports the share of expected enrolled in extrapolated cells. The label describes how well yield is known at that award; it never limits the award (no per-cell guardrail; V27-01).

### 5.4 What the slope does and does not touch
| Depends on b_k | Does not |
|---|---|
| Yield wherever the award differs from a0_c (incentives, award changes, tuition scaling) | Baseline yield at current awards (b enters y0 only through the history-to-current adjustment) |
| Everything downstream of those yields | Pool multiplier, shift, admit-rate changes (D1) |

So the Low/Middle/High spread is near zero for a scenario that changes only admit rates and pool size, and large for incentive scenarios. Readers should not read a narrow case spread as low risk; it may mean the scenario does not touch awards.

## 6. The stochastic model and closed forms

*Purpose:* turn expected counts into probabilities and ranges. Source: spec section 5 and 0A-A1.

### 6.1 The model
Given admits A_c and yields y_c:
- each cell's enrolled count is binomial, independent across cells given a common year shock;
- the shock is multiplicative on yield: e ~ N(1, s²), cell yield = clip(e · y_c, 0, 1);
- for score-threshold events, cells at or above t and below t may receive shocks with correlation ρ (default 1, sensitivity at 0.5).

s is the most influential single number behind the probabilities: at a class of 140, the shock contributes about s·M ≈ 16 students of SD against about √Σv ≈ 10 from binomial noise. It has two parts (methodology section 6; O37, calibrated Nov 21 and 23; Phase 5.1). **s_year** is the error of a forecast built from a mean of recent cohorts, beyond binomial noise, from public ABA 509 data for fall 2011 to 2025 (212 schools): law 0.11, plausible 0.10 to 0.12. It is a forecast error rather than a pure year shock because yield shocks persist (autocorrelation of yield changes −0.30, against −0.5 if they reverted), so a base averaged over past cohorts is stale by the plan year. **s_base** is the binomial uncertainty of the client's own base, s_base² = (1/H²) Σ_h (1 − y_h)/(A_h y_h) over its H history cohorts (about 0.045 at about 600 admits, yield 0.2, three cohorts). Both enter as one multiplicative shock. ρ and cell-level shocks cannot be calibrated from public data, so values beyond 5% / 95% still display as "under 5%" / "over 95%" (`Report_O37_Shock_Calibration.md`).

*Where s lives.* Python computes s_base in `sw/risk.py` (`shock_parts`) and uses the total s in every variance: class, median, percentile, NTR, segment (including the exact probability), the strips, the class-size table and the simulation. A history cohort with no admits or no enrolled stops the build. In Excel, s_year, `in_s_base` (a formula on the History Total row) and `in_s` sit on Inputs, every variance formula reads `in_s`, and an edit to History moves them (test 30). Since the polish pass an edited History class with no admitted or enrolled students makes s_base and s read "not computed" with a message, and Checks names the class (CK-056, R51-08), instead of an error value. The label under `shock_source: public` reads "Year-to-year variation included: {s_year} from public ABA data on law school yields (fall 2011 to 2025 entering classes) plus {s_base} for the uncertainty in a starting point built from {H} of your past classes; combined {s}." ("combined" replaced "total" in the polish pass, R51-10). Its source cell is `in_shock_label` on Inputs, and every printed copy is a formula on it (R51-01). The wording names law data; undergraduate wording is deferred to the first undergraduate client.

### 6.2 Class
M = Σ μ_c, V = Σ v_c + s² M².
- P(class > cap) = 1 − Φ((cap + 0.5 − M)/√V)
- P(lo_s ≤ class ≤ hi_s) = Φ((hi_s + 0.5 − M)/√V) − Φ((lo_s − 0.5 − M)/√V) (methodology F7; spec 0D BR-1)
- P(class < lo_s) = Φ((lo_s − 0.5 − M)/√V), printed beside P(class > cap) (N7)
- 90% range M ± 1.645 √V, lower end clipped at 0. The range is computed, never clipped to the cap (DECISIONS Dec 3, N7, N8).

The acceptable range [lo_s, hi_s] is per scenario (PD-1.1, C2): a scenario may set `class_range`, children inherit it, Baseline takes `class.range`. It is two editable cells per scenario on the What-If sheet, and every chance within or below the range (Summary, Overview, strips, class-size table) reads them; the trim target does not. The loader requires lo ≤ target ≤ hi ≤ cap for `class.range` and refuses lo > hi in a scenario file. Checks (CK-052) flags a scenario range that is out of order, outside `supported_range`, above the cap (C7, polish pass) or not holding the class target; where it flags one, that scenario's two range chances print "--" (PD11-02), because an out-of-order range gives a negative "probability". `class.plausible_range` is display text only; no calculation reads it.

The s²M² term is the variance of a mean-one multiplicative shock applied to M, by the law of total variance. Relative to the simulation model it overstates by s² Σ A_c y_c² (the binomial variance given the shock is slightly smaller when yields scale up), which is small.

### 6.3 Median
g_c = +1 if score_lo ≥ t, −1 if below, 0 if unscored. m = Σ g_c μ_c (the margin).
V_m = Σ_{g≠0} v_c + s² (G₊² + G₋² − 2ρ G₊ G₋).
P(median ≥ t) = 1 − Φ((−0.5 − m)/√V_m).

At ρ = 1 the shock term is s² m²: a common shock scales both groups, so the margin moves in proportion. At ρ < 1 the groups move differently and variance rises, which is the Summary's ρ = 0.5 sensitivity line ("if high-score and other admits' yields move differently year to year").

**Tie rule.** The median holds when at least half of the scored class is at or above t (inclusive). The ABA averages the two middle scores, so at an exact tie the published median can fall between bands. Near a tie, our probability can read a few points high (up to about 4 points on synthetic data). Kept deliberately and stated on the Summary, README and methodology (R4-08).

### 6.4 Percentiles (generalizes 6.3)
For target {q, t}, with g = +q at or above t, −(1 − q) below, 0 unscored:
- E[M_q] = Σ g_c μ_c
- V_q = q² Σ_above v + (1 − q)² Σ_below v + s² (q² G₊² + (1 − q)² G₋² − 2ρ q(1 − q) G₊ G₋)
- P(percentile q at or above t) = 1 − Φ( (−1/(2n) − E[M_q]) / √V_q ), with q = m/n in lowest terms.

The −1/(2n) is the continuity correction for a lattice of step 1/n. At q = 0.5 (n = 2) the expression equals the median probability exactly (test 22, to 1e-12). Where fewer than 20 enrollees are expected below t the normal is weak and the figure carries PCT_APPROX_LABEL. For q = 0.25 and 0.75 the Summary shows a "band, not a score": the band the percentile most likely falls in.

### 6.5 Net tuition revenue
w_c = T − a_c − need_rate (net dollars per enrollee in cell c).
mean = Σ w_c μ_c − specialty − D_s; V_n = Σ w_c² v_c + s² (Σ w_c μ_c)², with D_s a scenario's `need_total` departure from `need.total`, a fixed dollar amount that does not scale with class (R4-07; `sw/ledger.py` `ntr_const`). D_s and specialty are constants, so they move the mean only.
P(ntr_y1 ≥ target) = 1 − Φ((target − mean)/√V_n).
Under `ntr_goal_basis: all_jd`, the goal covers the whole school and the target for the entering class is goal − C_s, with C_s the continuing revenue of 4.5 at scenario s's tuition. The effective target is therefore per scenario, and the tuition what-if moves C_s by P_c × the tuition change (spec 0D BR-4; register A11). C_s carries no variance: continuing counts are client inputs. The **gap to the goal** (N9) is mean − (goal − C_s), equal to expected JD net tuition minus the goal; "--" when no goal is set.

### 6.6 Segment enrolled
Python computes P(E_S ≥ goal) exactly: the convolution of the segment cells' binomials, mixed over the shock with 20-node Gauss-Hermite quadrature. Excel uses the normal form with a continuity correction, and flags it "approximate (fewer than 30 students expected)" when M_S < 30. The Summary shows Python's exact value as a static copy (section H) with a status row that turns stale when the segment's expected enrollment, goal or cells change, or when s differs from its value at build (R51-02, PD-1).

### 6.7 Why closed forms, and how good they are
Closed forms keep every probability a live Excel formula over Ledger columns, so a client's lever change updates the risk figures without code. The cost is a normal approximation. Section 9 gives the evidence: closed forms within 0.01 of exact convolutions on toy grids (test 2), and within 0.02 of 200,000-draw simulation on 20 synthetic worlds for class, median at ρ 1 and 0.5, percentiles and NTR (test 4).

*Transition.* Section 7 reuses these formulas across grids of one lever at a time. Because every figure is linear (means) or quadratic (variances) in quantities the Ledger already holds, the strips are exact functions of the lever, not re-runs.

## 7. Strips, tables and decompositions

| Readout | Varies | Holds fixed | Exact or approximate | Source |
|---|---|---|---|---|
| Tuition what-if | Tuition increase p over a grid | Class and mix; awards recomputed with the cap | Exact arithmetic; no demand effect ("Sticker-price demand effect not modeled"). Under `all_jd`, two columns give continuing revenue and the JD total at each tuition | Spec 3; 0D BR-4 |
| Yield strip | Uniform shift d on top of scenario shift | Admits | Exact in d while no cell clips; break-evens labeled "straight-line estimate" (`labels.LINEAR_APPROX`). The count of cells a bound would clip at the largest shift is a Checks row (CK-055) since the polish pass, not a printed table | Spec 3; 0E item 4 |
| Pool strip | Pool multiplier m (replaces scenario value) | Yields | Exact: every quantity splits into a below-threshold part and an above-threshold part linear in m | Spec 3; 0A-A6 |
| Class-size table | Class target N | Response | Exact given the deterministic shrink path. Printed without the expected class and status columns; an unreachable row prints "--" with one footnote; band-cut columns print only for bands cut somewhere in the build, and Checks (CK-054) flags an edit that makes a left-out column non-zero | Spec 3 (shrink path); 0E item 4 |
| Incentive block | Scenario vs its parent | Everything except the bonus | Exact identities, under every response case (N34); validity flag if anything else differs | Spec 3; 0D N34 |

The yield and pool strips and the class-size table carry P(class < lo_s) beside P(class > cap) (N7); the tuition what-if holds the class fixed and carries neither. Since the polish pass section F prints display copies of these tables; the contract tables they copy, with their named ranges unchanged, sit below the print area.

**Yield strip algebra.** With A_c admits and y_c yields: M(d) = Σ A_c (y_c + d); Σ A_c (y_c + d)(1 − y_c − d) = Σ A_c y_c(1 − y_c) + d Σ A_c(1 − 2y_c) − d² Σ A_c. So each row is three `SUMPRODUCT`s. Break-even shifts: (target − M)/Σ A_c for class; (NTR target − mean)/Σ w_c A_c for revenue.

**Pool strip algebra.** Split the Ledger at m = 1 into lo (cells below the pool threshold) and hi (at or above). Then M(m) = M_lo + m M_hi, V(m) = V_lo + m V_hi + s² M(m)², and for score events both G₊ and G₋ split, because cells below t can sit above the pool threshold (at Richmond the 165 band is below t = 166 but scales with the pool). Break-evens: m_class = (target − M_lo)/M_hi and m_q = −E[M_q]_lo / E[M_q]_hi, labeled "application multiple (versus the base year) at which the expected class meets the target or the mean net margin reaches zero; not a chance" (`labels.POOL_BREAKEVEN_LABEL`). A marker row shows where client-reported growth to date falls.

**Shrink path.** To reach a smaller class N < M, cut admits in a fixed order: ascending score (unscored first), then GPA class (blank, lo, hi), with segment cells at or above the floor protected until non-segment cells below the threshold are exhausted (Richmond: `above_floor`). Removable enrollment per cell rm_k = A_k y_k (r_k − floor_rate)/r_k; the walk removes rm_k in order until M − N is reached; a shortfall is reported if it cannot. Cells not cut keep their rates exactly. This is a **policy rule, not an optimizer**: it writes admit rates the analyst may overwrite. The unscored-first order has access implications, and the README says so (register A13).

**Incentive decomposition.** Over cells receiving an incentive, against a parent identical except for the bonus:
- cost C = Σ e_s × incentive;
- paid-anyway C_any = Σ min(e_p, e_s) × incentive, share C_any / C;
- additional enrollees dE = Σ (e_s − e_p); dSpend = Σ (e_s a_s − e_p a_p); aid per additional enrollee dSpend/dE when |dE| ≥ 0.5.
Identity checked in test 13: dSpend = Σ e_s(a_s − a_p) + Σ (e_s − e_p) a_p. All of it is what the assumed slope implies; none of it is an estimate of what an incentive causes. "Would have enrolled anyway" is the parent's expected enrollment in each incentive cell (methodology F21), an expected count that rests on the assumed response, not identified students. Display (spec 0E item 4, N34 to N36): no incentive prints "--"; an incentive adding under half a student prints the cost per additional student as "more than $X", X twice the aid change; an invalid comparison prints "--" in every comparison row and "The scenario differs in more than the incentive."

---

# Part III. Outputs

## 8. Metric register: primary, derived, display

*How to read this.* **Primary** figures carry the analysis: they come directly from the ledger and risk model and are the ones to audit first. **Derived** figures are deterministic functions of primaries; if the primaries are right they are right, and tests check the identities. **Display** figures are presentation (labels, flags, held rows). Definitions: methodology Appendix F (item numbers in brackets).

| Metric | Class | Formula (section) | Depends on slope? | Depends on s, ρ? |
|---|---|---|---|---|
| Expected class M [F4] | Primary | Σ μ_c (4.5) | Where awards change | No |
| P(class > cap), class 90% range | Primary | 6.2 | Yes | Yes |
| P(lo ≤ class ≤ hi), P(class < lo) [F7] | Primary (per-scenario range) | 6.2 | Yes | Yes |
| Margin at t [F9]; P(median holds) | Primary | 4.6, 6.3 | Yes | Yes |
| Percentile margin (swaps), P(percentile holds) [F26] | Primary | 4.6, 6.4 | Yes | Yes |
| ntr_y1 [F14]; P(ntr_y1 ≥ target); NTR range | Primary | 4.5, 6.5 | Yes | Yes |
| Segment enrolled E_S [F18]; P(E_S ≥ goal) | Primary | 4.5, 6.6 | Yes | Yes |
| Applications, admits | Primary | 4.2 | No | No |
| Projected admit rate [F28] | Derived (ratio of expectations) | 4.5 | No | No |
| Continuing revenue, JD net tuition [F27] | Derived (client inputs at the scenario's tuition) | 4.5 | Continuing: no; JD total: yes | No |
| Gap to the revenue goal (N9) | Derived | 6.5 | Yes | No |
| gross_y1 [F11], merit, need, specialty [F12] | Derived | 4.5 | Merit: yes | No |
| discount_entering_y1 [F13], average aid | Derived (ratio of expectations) | 4.5 | Yes | No |
| Share at or above t [F10] | Derived | 4.6 | Yes | No |
| Full-tuition, no-merit-award counts; barbell index | Derived | Spec 3 | Yes | No |
| Change in revenue compared with Baseline (scenario ntr_y1 − Baseline ntr_y1; positive = more revenue; `SUM_NTR_CHANGE_VS_BASELINE`) | Derived | Spec 0C P5-1 (spec 3's "price of the target" is read as this figure) | Yes | No |
| Incentive cost, paid-anyway share, aid per additional enrollee [F19 to F21], each under every response case (N34) | Derived | 7 | Yes | No |
| Top-quartile merit share | Derived (Distribution sheet) | Spec Phase 4 | Yes | No |
| Step sizes [F25] | Derived (Distribution sheet; award differences, no enrollment) | Spec 6 | No | No |
| Strips, class-size table, break-evens | Derived (exact functions of primaries) | 7 | Yes | Probabilities: yes |
| Evidence share [F24] | Derived | 5.3 | Yes (through the enrolled weights; the observed/extrapolated label itself does not) | No |
| History 509 reconciliation; client-reported percentiles (BR-9, "client-reported (preliminary)") | Data check (report only) | Spec 0A-B7; 0D BR-9 | No | No |
| Labels, statement line, held rows, "under 5%", "--" | Display | Spec 4; R4-06; 0E items 1 and 3; 0G item 13 | — | — |

**Held figures.** For Richmond, `hold_position_rows: true` replaces every LSAT median and percentile figure with "held until the LSAT basis is confirmed", on the printed Summary and in the working values below it, because the History 509 reconciliation found the client workbook's lower LSAT bands disagree with the published 509 percentiles (OD-14). Since PD-1 the hold covers LSAT figures only: the GPA median, GPA margin, GPA strip columns, the narrative's GPA clause, the chance chart's GPA bar and the GPA-hi count show, since Richmond's GPA quartiles agree with the 509 (DECISIONS, Nov 20). One exception is deliberate: the pool strip's expected class above the pool threshold stays visible even when that threshold is a held median threshold, because the strip's class figures need it.

**Display rules (polish pass, spec 0E; no computed figure changed).** A figure left out on purpose prints "--" (legend "-- not applicable to this scenario"): no incentive, no goal, an unreachable class size, a range chance where Checks flags the range. The required labels print once per printed page, in a grey label line under the page header, with the labels that apply to that page (`Report_Polish_Build.md` section 4, choice 2). The interface-contract tables below the print area keep their named ranges (`Report_Polish_Build.md` section 4, choice 4).

**Polish fix pass (spec 0F; no computed figure changed).** About These Figures, before the Overview, holds Key terms, Scenarios (one line per scenario) and What shapes these figures. Two of its sentences are conditional formulas: one per scenario whose class target lies outside `class.supported_range` (the figures are computed but untested at that size; PP-13), and the plausible-span sentence, only when `class.plausible_range` is set (PP-17). A one-point score band prints its single score. The prototype shows every cell: it builds only under `client.small_cell_policy: none`, and material for anyone outside the client's named roles needs the default suppression (cells under 10, complementary suppression) applied outside it (methodology section 9; PP-02).

**Final polish follow-up (spec 0G; no computed figure changed).** Client pages (About These Figures, the Overview, Charts, the Summary and its Scenario Descriptions) print one plain-language statement in place of the analyst label line; its wording is in the dictionary (OUT-374 to OUT-378) and follows 0G item 13. The analyst labels ("Response based on client-input", the variation label with s_year, s_base and their sources, the case slopes) stay in code, the Ledger, the technical sheets and Notes on method, which adds a row for the three response cases. What shapes these figures gives the combined variation s in one sentence. A date line ("Prepared {date}", from `--prepared`; not part of the build id) replaces the build id on client pages and the repeated title in the printed page header. Chart value axes are fitted at build to every scenario's plotted values (zero not forced, except the merit bars; chances 0 to 100%), with a Checks row per chart that flags a value outside its axis after a What-If edit (CK-062); the class and revenue charts are dot-and-whisker charts.

**Last polish fixes (spec 0H; no computed figure changed).** Each chart value axis's number format carries as many decimals as its minimum, maximum and gridline step need, so a printed gridline label always equals its value; count axes (class, applications) use whole steps, and the tuition chart's x axis steps on the tuition grid itself. The class, revenue and yield-shift charts name their reference lines (cap, target, revenue goal) in the legend instead of labelling them on the plot. A live notice on the Charts sheet repeats CK-062: after a What-If edit that carries a plotted value outside its fitted axis, it asks for a rebuild, because the axes are fixed at build. What shapes these figures states the combined year-to-year variation s as a percentage, "yields that typically move about {s, as %} up or down from one year to the next, beyond enrollment chance" (OUT-379), live on `in_s`. In the PDF every printed page carries its section title, "(continued)" after the first (FP-02).

---

# Part IV. Assurance

## 9. Verification: how we know the code is right

*Logic of the evidence.* Four independent layers, each answering a different question:

| Layer | Question | Evidence |
|---|---|---|
| Unit identities | Does each formula equal its definition at hand-checkable points? | Tests 1, 19, 22, 25, 30 |
| Statistical approximation | Are the closed forms close enough to the model they approximate? | Tests 2, 4, 13 |
| Implementation parity | Does Excel compute what Python computes, cell by cell, and does it keep our formulas? | Tests 3, 18, 26, 30, 32, 33; desktop Excel check |
| Test strength | Would the tests notice a wrong formula? | Mutation check (test 20) |
| External equivalence | Does the ledger reproduce an independent client workbook? | Reproduce mode (test 6) |

### 9.1 Test catalogue
Full one-line descriptions: `prototypes/scenario_workbook/README.md`, "What each test proves". Grouped:

| Group | Tests | What they establish |
|---|---|---|
| Ledger identities | 1, 8, 12, 19, 25 | Every section 4 identity on a hand-computed toy grid; lever semantics (zero bonus equals parent; shift 0 equals parent; overrides replace); incentive scope; every interface-contract figure at a point where its formula can fail; the revenue-goal basis and continuing revenue derived from the two inputs, moving with tuition (BR-4) and the gap to the goal (N9) |
| Risk approximations | 2, 4, 13, 22, 30 | Closed forms vs exact convolution (≤ 0.01) and simulation (≤ 0.005 on toy; ≤ 0.02 on 20 synthetic worlds), including P(lo ≤ class ≤ hi) and P(class < lo); percentile closed form at q 0.10 to 0.75, ρ 1 and 0.5; exact segment probability vs simulation; incentive figures under every case (N34); s_base by hand and every variance at the total s (test 30) |
| Readouts | 14, 15, 16, 23, 24 | Shrink path hits N, keeps order, monotone share; pool strip equals the ledger at each m; class targets 100 to 140 with a scenario range [T − 8, T + 8] read by the range chances (C2); segment protection order; pool break-evens zero the margin to 1e-9 |
| Robustness | 11, 17, 21, 32, 33 | Splitting cells into segment / non-segment changes no total; empty segment produces no division error; loader rejects malformed configs (including a fixed `continuing_ntr_usd`); the class-range loader; the evaluator from 100 to 150 on a Richmond-shaped synthetic config; the local-config merge and the in-repository refusals (letter case and links); `prep/segment_shares.py` reproduces the state file's segment counts and warns above a 2% gap |
| Parity | 3, 9, 18, 26, 30, 32, 33 | Every formula cell, every sheet, after forced LibreOffice recalculation (integers exact, floats 1e-6 relative), on main, edge, edge-below, hold, Richmond-shaped and reproduce workbooks; every contract range equals the Python dump; live edits (History, s_year, continuing inputs, a scenario's range on the What-If sheet) move exactly the figures and label copies that should move; no quoted text piece over 255 characters and no formula over 8,192 in any build (test 33) |
| Guardrails | 7 | No protected-attribute or student-level fields; no hidden content or external links; required labels present; chart titles and notes free of guardrail vocabulary |
| Data dictionary | 28 | Every config key, lever, Ledger column, contract name and label has a dictionary row; links between rows agree; client-safe rows carry no review IDs, config keys or fixture numbers; every printed label equals the dictionary |
| Calibration of synthetic data | 5 | The generator meets its asserted shape targets in ≥ 90% of 20 seeds (calibration, not realism) |
| Reproduce | 6 | 57 of 57 derivable criteria against the client workbook (Phase 3, Nov 18) |
| Display rules and rendering | 10, 27, 29, 31, 34, 35, 36, 37 | Summary layout checks (scale, repeated headers, no text overrunning its cell) and the PDF for human review; the hold replaces every LSAT median and percentile figure, printed or in the working values, and changes nothing else; each chart's series read from the intended range (test 29); the Phase 5.1 cleanup items (test 31); the polish pass's display rules (test 34); the fix pass's About sheet, conditional sentences, one-point band, footnotes, "--" alignment, footers, bold runs, citation scan, small-cell refusal, Excel-check local config and harness statuses (test 35); the final polish follow-up's date line, statement, fitted chart axes and chart pages, and print fixes (test 36); the last polish fixes' gridline labels, page titles, Charts notice, legend lines, tuition axis, date line, variation sentence and merged note (test 37) |

Counts at the last accepted build (PD-1.1, `Report_PD1_1_Build.md`): with the fixture 429 passed and 3 skipped; without it 359 passed and 73 skipped. After the polish pass (`Report_Polish_Build.md` section 3): with the fixture 449 passed and 3 skipped; without it 379 passed and 73 skipped. After the polish fix pass: `Report_Polish_Fix_Build.md`, which also lists the tests it changed and test 35. After the final polish follow-up (`Report_Polish_Final_Build.md` section 2): with the fixture 496 passed and 3 skipped; without it 426 passed and 73 skipped; it changed tests 7, 10, 18, 19, 22 and 27 to 35 and added test 36 (the date line and page headers; the statement once per printed page; fitted chart axes, chart pages and dot series; PF-01, PF-03, PF-05 and PF-07; and, in LibreOffice, the chart-axis Checks row, the What-If class-target checks and the empty members label). After the last polish fixes (`Report_Polish_Last_Build.md` section 2): with the fixture 519 passed and 3 skipped; without it 449 passed and 73 skipped; it changed tests 10, 30, 31 and 36 and added test 37 (gridline labels, page titles and page sheets, the Charts notice, reference lines in the legend, the tuition axis, the date line, the variation sentence, the merged note row, and the figure-column wrap rule on a small sheet). The pass changed tests 0, 3, 7, 10, 18 and 26 to 33 for the 0E behavior and added test 34 (every printed page carries the label line once; no intentional blank in a client table; bold runs; the left-out band-cut columns and their Checks row; the new Checks rows; the render's padding and hold-width rules).

### 9.2 Excel parity, and why the sentinel matters
A workbook written by Python stores cached values. A naïve test that opens it and reads values would read Python's own numbers back. So:
1. LibreOffice is run headless with a profile forcing full recalculation on load (`OOXMLRecalcMode = 0`);
2. a **sentinel** build sets every cached value to −999, so any cell not recalculated is detectable;
3. for desktop Excel, the analyst opens the sentinel in Excel, saves a copy, and `compare_excel_saved.py` compares every formula cell to Python and every formula string to the rebuild, refusing files that are not a recalculated sentinel of the current build id.

**Why formula text is compared too.** Values can agree while Excel has rewritten a formula. On PD-1's build `4f167fc5e8e0`, Excel for Mac matched every value but rewrote seven label formulas whose quoted text ran to 401 to 573 characters, past Excel's 255-character limit on a quoted piece, with `_xlfn._LONGTEXT`; LibreOffice accepts such pieces, so only the desktop check showed it (DECISIONS, Dec 6). Since PD-1.1 every formula passes through `sw/xltext.py`, which splits a longer piece into pieces of at most 255 joined with `&`, and test 33 scans every formula, conditional format, validation and defined name of every build.

Desktop results (Excel for Mac; `output/excel_check/<build_id>.json`):

| Build | Phase | Formula cells | Result |
|---|---|---|---|
| `08c50a6fabaf` | Phase 3 (reproduce) | 29,063 | 0 mismatches (DECISIONS, Nov 18) |
| `944f1c404a6a` | Phase 5.1 | 61,936 | 0 mismatches, 0 formula differences (DECISIONS, Dec 3) |
| `4f167fc5e8e0` | PD-1 | 62,215 | 0 value mismatches, 0 at −999, 7 formula differences (the 255 limit) (DECISIONS, Dec 6) |
| `84323e731d76` | PD-1.1 (accepted) | 62,243 | 0 value mismatches, 0 at −999, 0 formula differences (DECISIONS, Dec 8) |
| `c5ba63146164` | Polish pass (checkpoint) | Not recorded here | 0 differences (checkpoint commit `d0a5b3a`) |
| `067384196fbb` | Polish fix pass (checkpoint) | Not recorded here | 0 value mismatches, 0 formula differences (checkpoint commit `fc561f0`) |
| Final polish follow-up | | | Not yet run |

Windows Excel has not checked any build; it precedes the first client delivery. One deliberate rounding probe (`ROUND(0.35/0.14, 0)`) shows engine dependence: 3 in Python, Excel for Mac and LibreOffice 26.8; 2 in LibreOffice 24.2 (R4-17).

### 9.3 Mutation checking
`tests/mutation_check.py` applies each listed mutant (a deliberate formula error) to a scratch copy and runs the suite. Acceptance: every mutant caught by a failing test, except those recorded as unable to change any result on valid input (none so far). A suite run that reaches the time limit is `timeout`, never `caught` (spec 0F, PP-14; before the fix pass the harness counted it as caught, which is why the polish pass row below needed reruns): it stays unresolved until a rerun with `--only` catches it, and `--standing` combines the full run with its later reruns. The two modes run one after the other on an otherwise idle machine. Where a pass rewrites the text an earlier mutant targets, the mutant is retargeted with the same intent and listed in that pass's file (`tests/mutants_pd1.py`, `mutants_pd11.py`, `mutants_polish.py`, `mutants_polish_fix.py`). This is the main evidence that the tests in 9.1 have power, not just coverage.

| Pass | Python mutants caught | Excel-formula mutants caught | Source |
|---|---|---|---|
| Phase 3 | 115 of 115 | 75 of 75 | DECISIONS, Nov 18 |
| Phase 4.2 | 188 of 188 | 149 of 149 | DECISIONS, Nov 20 |
| Phase 5 | 194 of 194 | 165 of 165 | DECISIONS, Nov 21 for the counts; the reruns (N111, N119, N120, E92 and E141 retargeted and caught) are in the rerun reports under `output/mutation/`, not in DECISIONS |
| Phase 5.1 | 212 of 212 | 179 of 179 (E145 retargeted, caught on rerun) | DECISIONS, Dec 3 |
| PD-1 | 234 of 234 | 195 of 195 | `Report_PD1_Build.md` |
| PD-1.1 | 246 of 246 | 201 of 201 | `Report_PD1_1_Build.md` |
| Polish pass | 257 of 257 (N113, N140, N173 caught on rerun after new tests) | 211 of 211 (nine full-run timeouts and E122 rerun; E122, E172, E183, E199, E203 retargeted or given tests, caught on rerun) | `Report_Polish_Build.md` section 3, heads-up note: the harness then reported a timeout as caught |
| Polish fix pass | 277 of 277 (N195, N204 caught on rerun after test fixes; N199 redesigned, equivalent as first written; N213, N214 added after the full run, caught on rerun) | 219 of 219 (no timeouts) | `Report_Polish_Fix_Build.md` section 3 |
| Final polish follow-up | 296 of 296 (no timeouts; N215 to N233 new; N21, N136, N139, N176, N194, N204 retargeted) | 222 of 222 (no timeouts; E213 to E215 new; E59, E146, E147, E204, E208, E211 retargeted) | `Report_Polish_Final_Build.md` section 2 |
| Last polish fixes | 310 of 310 (no timeouts; N234 to N247 new; N225, N228 retargeted; N107 and N223 survived the full run and were caught on rerun after a test and a render fix) | 226 of 226 (no timeouts; E216 to E219 new; E156, E211 retargeted) | `Report_Polish_Last_Build.md` section 2 |

### 9.4 Reproduce mode as external validation
The client's consultant built an independent scenario workbook. Loading its admit rates, awards and yields into our ledger, with its counting conventions, reproduces its class, merit, NTR (to the dollar after need rounding), threshold counts, full-tuition and no-award counts, and margins: 57 of 57 derivable criteria; 2 cells not reproducible from the file, excluded and counted (Phase 3). Reproduce mode validates **arithmetic and conventions**, not the response or the risk model; the client workbook has no probabilities.

## 10. Assumption register

Each assumption, where it enters, how much it matters, and what would test it. "Bites" means which outputs move if it is wrong.

| ID | Assumption | Enters | Bites | How it could be checked or relaxed |
|---|---|---|---|---|
| A1 | Yield responds linearly to award at slopes 0.5 / 1.0 / 1.5 pts per $1,000 (client-input) | 5.2 | Every scenario that changes awards | Randomized bonus test or discontinuity (12); labeled "Response based on client-input" |
| A2 | Yield is independent of admit rate (D1; no marginal-admit decline) | 4.4 | Pool and admit-rate scenarios overstate yield of added admits | Deferred until an estimate exists (`CLAUDE.md`, deferred features) |
| A3 | Sticker price does not move applications or yield (D10) | 4.4 | Tuition what-if overstates revenue gain from increases | Net-price response deferred; analyst can add a shift (ASSUMPTION_LABEL) |
| A4 | One slope for all cells | 5.2 | Heterogeneous response by score or residency is averaged | Moderator discovery in the pipeline (methodology 4) |
| A5 | Base yield shrinks toward pool with fixed κ = 20; pools need ≥ 30 admits | 5.1 | Small cells' base yields | Cross-validate κ on more cohorts; test 11 checks the pooling arithmetic |
| A6 | Common multiplicative, normal shock with s = √(s_year² + s_base²); s_year 0.11 (law) from public 509 forecast errors, s_base from the client's history | 6.1 | Every probability and range | Calibrated (O37, 2011 to 2025); replace with the client's own out-of-time errors after five cycles; synthetic world W22 |
| A7 | ρ = 1 between high- and low-score shocks | 6.3 | Median and percentile probabilities | ρ = 0.5 sensitivity line shown |
| A8 | Cell enrollments independent given the shock | 6.1 | Variance (understated if peer effects or cross-admit correlation) | Compare predicted vs realized ranges over cycles (annual cycle, roadmap 5B) |
| A9 | Normal approximation with continuity correction | 6.2 to 6.5 | Small expected counts | Tests 2, 4, 22; approximation flags below 20 or 30 expected |
| A10 | Inclusive tie rule for medians and percentiles | 6.3 | Can read a few points high near a tie | Stated on Summary (R4-08) |
| A11 | Need aid is a fixed rate per enrollee; departures fixed in dollars. Under `all_jd`, continuing revenue follows the client's counts and award totals at the scenario's tuition (full-tuition awards renewed at the new tuition; attrition and transfers as the client supplies them) and carries no variance | 4.5, 6.5 | NTR when class or mix changes; the revenue goal's effective target | Client need model; OD-16 to confirm; continuing inputs from the client (OD-18); Checks warns on negative continuing revenue |
| A12 | Unscored enrollees excluded from score events (ABA 509 rule) | 4.6 | Margins and percentiles | O41 closed; 509 reconciliation |
| A13 | Shrink order: lowest score first, unscored first, segment protected above floor | 7 | Class-size table composition | Client policy; overwrite rates by hand |
| A14 | Score bands reflect each student's highest LSAT (509 basis) | Data | All score events | Held for Richmond (OD-14); data request asks for highest-LSAT bands |
| A15 | Ratios are ratios of expectations | 4.5 | Discount, shares | Definitional; second-order difference |
| A16 | Fractional admits treated as Binomial(floor) + Bernoulli(frac) | 6.1 | Negligible variance difference | Stated in spec 5 |
| A17 | The admit plan is set at the start of the cycle and not adjusted | 6 | Every range and chance: the office manages the class in practice, so they shift through the cycle | Stated on every printed page with chances or ranges (the fixed-plan note, spec 0E item 2); compare with realized outcomes after census |
| A18 | Segment cells from state counts: one share per cohort and stage, the same in every score band and GPA class; applicants with no state stay in the non-segment cells | Data (5.4 of the quickstart) | Segment enrolled and its goal probability; segment protection in the shrink path | Band-level segment counts replace the share where supplied; the gap between the two files' totals is reported and warned above 2% (PD1-01, PD-1.1 C11) |

## 11. Known limitations and open questions

**What the workbook does not claim.**
- It does not estimate the effect of aid on enrollment. Scenario differences that involve awards are consequences of A1.
- Probabilities are model-based under A6 to A9. The shock is calibrated to public data across law schools, not to the client, and ρ is not calibrated; read probabilities as comparative (scenario against scenario) first.
- It does not optimize. The shrink path is a rule; the incentive block is accounting.
- It models one entering class for one year. Continuing revenue under `all_jd` is client input at the plan year's tuition, not a projection; multi-year revenue (`ntr_horizon`, persistence, renewals) is a year-2 build.
- Changing admit rates moves no yield (A2); the projected admit rate is a readout, not a constraint.

**Open items that change numbers** (`DECISIONS.md`, open table): OD-14 LSAT basis (holds Richmond's score rows); OD-16 need departure rule; OD-09 base-year tuition (blocks the live Richmond build); OD-05 which discount rate the Dean means; OD-18 Richmond data still to come (cell history, segment counts by band, weekly complete applications at the pool threshold, continuing counts and award totals, the revenue target); OD-17 an Early Decision award (not modeled). OD-13 (percentile targets) and OD-11 (cap and target) closed Nov 30.

---

# Part V. Beyond the evaluator

## 12. The estimation pipeline and optimizer (specified, not built)

This is how the placeholder in section 5 is meant to be replaced. Source: methodology sections 4 and 5. Brief, because none of it runs yet.

**Estimand.** θ: the average over eligible admits of the change in enrollment probability from +$1,000 of gift aid at status-quo awards, in points per $1,000 (methodology 4, "Estimand"). Under a one-slope logit, b = θ / (100 × mean p(1 − p)).

**Identification.**
1. A randomized, positive-only bonus-aid test (arms $0, D/2, D at 40/20/40, stratified), analyzed intent-to-treat with the effect evaluated at dose 0.
2. A regression discontinuity at an award threshold, or a qualifying policy change.
Each is converted to a logit slope at status-quo awards; they are pooled by inverse variance with the discontinuity's weight capped at 30%, and a disagreement flag at |z| > 1.5.

**Response model.** p_i(a) = expit( logit p*_i + b (a − r_c) ), with p* from a recalibrated forecast model that contains no aid fields and no protected attributes, and r_c the cell's status-quo reference award.

**Optimizer and choice rule.** Cases b_L = max(0, b̂ − 1.2816 s), b_M, b_H = b̂ + 1.2816 s. A grid is feasible only if every constraint holds in all three; the choice maximizes NTR at b_M subject to a non-negative gain over the status quo at both b_L and b_H. With weak or no evidence, the output is the documented status-quo grid. No price-level change without design-based evidence.

**Connection back.** When this runs, the evaluator's yield column reads the estimated response and the Low/Middle/High cases become the estimate's interval rather than placeholders.

---

# Appendices

## A. Symbol index

| Symbol | Meaning | Section |
|---|---|---|
| a_c, a0_c, ā_c | Award; current award; historical admits-weighted award | 4.3, 5.1 |
| A_c | Admits | 4.2 |
| b_k | Placeholder slope (pts per $1,000) for case k | 5.2 |
| e_c, μ_c | Expected enrolled | 4.5, 6 |
| v_c | Binomial variance A y (1 − y) | 6 |
| M, V | Expected class; its variance | 6.2 |
| m, V_m | Median margin; its variance | 6.3 |
| E[M_q], V_q | Percentile margin; its variance | 6.4 |
| G₊, G₋ | Expected scored enrolled at or above / below t | 6.3 |
| w_c | Net dollars per enrollee | 6.5 |
| s, s_year, s_base | Year-shock SD: total; public part; client-base part | 6.1 |
| lo_s, hi_s | Acceptable class range of scenario s | 6.2 |
| P_c, W_c, C_s | Paying continuing students; their award total; continuing revenue at scenario s's tuition | 4.5, 6.5 |
| ρ | Shock correlation across a threshold | 6.3 |
| κ | Pooling strength (20) | 5.1 |
| m (pool) | Pool multiplier | 4.2, 7 |
| d | Uniform yield shift (strip) | 7 |
| rm_k, R_k | Removable enrollment; cumulative | 7 |
| θ | Causal estimand, pts per $1,000 | 12 |

## B. Formula cross-reference

| Figure | This guide | Spec | Methodology | Code | Test |
|---|---|---|---|---|---|
| Ledger identities | 4 | 3 | F11 to F14 | `sw/ledger.py` | 1, 19 |
| Base yield, response | 5 | 4 | 4 (pipeline form) | `sw/response.py` | 11, 19 |
| Class, median, NTR risk | 6.2, 6.3, 6.5 | 5 | 6 | `sw/risk.py` | 2, 4 |
| Year-to-year variation s = √(s_year² + s_base²) | 6.1 | 0C | 6 | `sw/risk.py` (`shock_parts`, `total_s`) | 30 |
| Acceptable class range, P(class < lo), range check | 6.2 | 0D BR-1, N7, PD-1.1 C2; 0E item 10 | F7 | `sw/config.py` (`scenario_class_range`, `check_class_range`), `sw/risk.py` | 2, 4, 16, 32, 33 |
| Continuing revenue, effective target, gap to goal | 4.5, 6.5 | 0D BR-4, N9 | F27 | `sw/config.py` (`continuing_ntr`), `sw/risk.py`, `sw/strip.py` | 21, 25, 33 |
| Projected admit rate | 4.5 | 0D BR-6 | F28 | `sw/ledger.py` | 32 |
| Percentiles | 6.4 | 0A-A1 | F26 | `sw/risk.py` | 2, 22 |
| Segment exact | 6.6 | 3 | F18 | `sw/risk.py` | 13 |
| Segment cells from state counts | 10 (A18) | 0D BR-8, PD-1.1 PD1-01 | F29 | `prep/segment_shares.py` | 32 |
| Strips | 7 | 3 | — | `sw/strip.py` | 15, 24, 8 |
| Shrink path | 7 | 3 | — | `sw/trim.py` | 14, 23 |
| Excel mirror | 2, 9.2 | 6; 0E item 9 (What-If sheet) | — | `sw/workbook.py`, `sw/xltext.py` (255-character split) | 3, 18, 33 |
| Client text (labels, definitions, bold runs) | 8 | 0B CP-1, 0E items 3 and 7, 0F item 9 | — | `sw/dictionary.py`, `docs/data_dictionary/` | 28, 35 |
| About These Figures, conditional sentences | 8 | 0F items 1 to 3 | — | `sw/workbook.py` (`w_about`, `target_outside_fv`), `sw/lo.py` | 10, 28, 35 |
| Simulation | 6.7 | 5 | — | `sw/mc.py` | 2, 4 |

## C. Auditor's checklist

1. Read the spec's amendments (0A to 0F; the latest governs) and the open-decisions table in `DECISIONS.md`.
2. Run the suite; confirm counts against 9.1. Run the mutation check (Python, then Excel, nothing else running); `--standing` must print "unresolved: none" for each mode.
3. Pick one scenario. Recompute class, ntr_y1 and P(class > cap) by hand from the Ledger columns using sections 4 and 6.2.
4. Check one median probability at ρ = 1 and ρ = 0.5 against 6.3.
5. Open the sentinel build in desktop Excel; run `compare_excel_saved.py`; expect 0 value mismatches and 0 formula differences.
6. Vary s_year on Inputs from 0.05 to 0.15 in a copy and note how the probabilities and every copy of the variation label move (A6 is the largest lever on them).
7. Move one scenario's acceptable range on the What-If sheet; confirm its two range chances, the section A range rows and the Checks row (CK-052) follow, and that the trim target does not.
8. Confirm every printed client page carries the plain-language statement once (spec 0G item 13), with the swings-and-admit-plan sentence on every page with a probability or range, and that Notes on method carries "Response based on client-input" and the variation label with its sources.
9. Read the History 509 reconciliation; confirm LSAT rows are held where the score basis is unconfirmed and GPA rows show.
10. Record findings with severity and confidence, separating what is shown from what is suspected.
