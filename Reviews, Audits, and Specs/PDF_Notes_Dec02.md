# Jason's notes on the Phase 5.1 Summary PDF (running log)

**Source PDF:** `prototypes/scenario_workbook/output/phase4/Summary_render.pdf`, synthetic build `944f1c404a6a` (seed 101; synthetic data, not Richmond's). **Started:** December 3, 2026, by dictation, one note per section. **Status:** complete (end of notes, Dec 3); consolidated below and recorded in `DECISIONS.md` (Dec 3), spec 0D (PD-1 additions) and spec 0E (polish pass).

Tags: [S] structural (section order, Overview content, rows printed, charts); [P] polish (wording, layout, format); [Q] needs a decision or answer. Advisor flags in italics.

## Overview, page 1 (Dec 3, dictation 1)

- **N1 [P] Title.** "Overview: Scenarios at a Glance". Drop "(middle case)" from the title; the middle case is explained in the narrative (N2).
- **N2 [S] Subheader.** Replace the italic subheader text entirely with: (a) a short bulleted set of definitions written for leadership, not technical or operations staff; (b) a narrative overview of the scenarios and their key factors, stating that the middle case assumes the expected aid responsiveness, what the tolerances on responsiveness are in plain language (the low and high cases), and the critical inputs and factors behind the figures, both client inputs and calculated inputs from the Summary.
- **N3 [P] Column headers.** Sentence case ("Figure", capital F); headers centered.
- **N4 [S] Scenario definitions.** Each scenario (synthetic build: Baseline, Out-of-state incentive, Segment incentive, Larger pool, Softer yield, Smaller class scaled awards) gets a brief leadership-oriented definition in the subheader above the table. *Advisor: for a client build these must come from the scenario file (a per-scenario description written with the client), not from code; dictation said "4 scenarios" and listed six; assumed every scenario gets one.*
- **N5 [P] Banded rows.** Alternating grayscale row backgrounds so rows read clearly down each column.
- **N6 [P] "Expected class (mean students)" definition.** Add "of aid responsiveness": "... In the middle case of aid responsiveness."
- **N7 [S][Q] "Class size, likely range (90%)".** Baseline reads 99 to 159 (similar across the row); too wide. Jason: the feasible range for Richmond is 120 to 160; tighten the likely range to conform to possible class sizes. *Advisor flags: (1) these are synthetic figures; (2) the range is computed from enrollment chance and year-to-year variation for an admit plan held fixed all cycle, so clipping it to 120 to 160 would misstate the uncertainty; (3) 160 is above Brandon's 150 ceiling (BR-1). Options to settle at consolidation.*
- **N8 [S][Q] "Chance the class lands within the target band".** 16% to 20% (10% for Smaller class scaled awards) reads as a model that cannot place the class. Jason: improve the chance, or add a note that it is a point-in-time figure that sharpens as the cycle proceeds (more admits, deposits and denials known, more applications in hand); either way, frame it so it does not read as imprecision. *Advisor flags: the synthetic band is plus or minus 4 (9 students); PD-1's class range (BR-1, 130 to 148, 19 students) roughly doubles this figure by itself; a real in-cycle sharpening needs an input for admits and deposits already committed. Options at consolidation.*

## Jason's answer on N7 and N8 (Dec 3, dictation 2)

- **N7/N8 resolution [S].** Add a note: the ranges and chances assume the admit plan is set in the fall and never touched again; in practice the office manages the class actively, so ranges and likelihoods shift as the cycle progresses. Offering plausible outcomes of 120 to 160 is acceptable even though 130 and 150 are the acceptable floor and ceiling, because it lets the workbook show what a miss looks like on either side; Frankel will say in person and in writing that the real constraint is tighter. Carry this into the definitions and the narrative overview. *Advisor: reading taken at consolidation; the computed range is not clipped.*

## Overview, page 1, section B (Dec 3, dictation 2)

- **N9 [S][Q] "Chance total first-year net tuition revenue meets the goal".** 10%, 13%, 12% and so on are far too low; the model should show a much higher chance of meeting the goal. *Advisor: synthetic build; the invented goal ($4.30M, `config/synthetic.yaml`) sits about 19% above the Baseline mean ($3.61M), so a low chance is the correct answer for that goal. Options at consolidation.*

## Overview, page 1, section C (Dec 3, dictation 2)

- **N10 [P] Section title.** "C. Academic profile (LSAT score and GPA)".
- **N11 [P] "LSAT" before "score"** in every row of the section.
- **N12 [P] Bold the measure and threshold** in each row title, for example: Chance the median **LSAT score is 166 or higher**; the same for the GPA row and the LSAT percentile rows. *Advisor: needs a bold markup in `dictionary.csv` labels rendered as Excel rich text.*

## Overview, page 2, section D (Dec 3, dictation 2)

- **N13 [S] Segment named and described.** In a client build the section and row titles name the segment (Richmond: New York and Pennsylvania) and say what it is made of. *Advisor: from config (`members_label`, residency), generic in the dictionary.*
- **N14 [P] "Students enrolled from the priority segment (mean)" definition** states what the segment is.
- **N15 [P] Universal: no blanks for excluded values.** Every cell left empty on purpose (for example "Chance the priority segment goal is met" outside the Segment incentive scenario) shows "--" or "n/a".

## Charts, page 3 (Dec 3, dictation 2)

- **N16 [P] Title.** Drop "(middle case)" from the charts title.
- **N17 [S][Q] Universal: chart notes.** Remove all boilerplate grey text under the charts header and under each chart. Each chart gets a one-to-two-sentence executive summary: what it is, what it shows, how to read it; it may point to the Overview or Summary rows. *Advisor: conflicts with the rule that every response-dependent output carries "Response based on client-input" (CLAUDE.md; spec CP-5, test 7). Options at consolidation.*
- **N18 [P] Universal: axis titles.** Every chart has explicit X and Y axis titles; units stated on the axes, not in subheaders. (The first chart has no Y axis title.)
- **N19 [P] "What does a smaller class cost?"** Add the Y axis title; X axis title reads "Class size" only (now "Class size the row trims to (students)").

End of Overview and Charts notes (dictation 2). Summary notes next.

## Closed by Jason (Dec 3, dictation 3)

- **N9 closed [S].** Show the gap beside the revenue chance (for example "$690K below the goal at the mean"); the chance itself stays as computed.
- **N17 closed [S].** Chart notes become one-to-two-sentence executive summaries; the required labels ("Response based on client-input" and the variation label) appear once per chart page in a single short line, not under every chart.
- **N7 closed [S].** Add "Chance the class falls below the range floor (130)" beside "Chance the class exceeds the cap (150)"; the computed 90% range is not clipped; the fixed-admit-plan note and the 120 to 160 framing go in the definitions and the narrative overview.

## Summary, pages 6 to 8 (Dec 3, dictation 3)

- **N20 [P] Header.** "Summary of the Proposed Scenarios" only (now "Summary: scenario evaluator (scores the scenarios written on Levers; recommends nothing)").
- **N21 [P] Universal: page-level subheader** under the main header is an executive summary, without the redundant technical text, as on the Overview.
- **N22 [P] Universal: no subsection subheaders.** "A. Class size" and "B. Revenue and aid" (and later subsections) have no italic text; the figures follow the title directly. *Advisor: the section notes carry the required labels today (test 7); they move to one line under the page header, as in N17.*
- **N23 [P] Universal: column headers** as on the Overview (N3, N5: sentence case, centered, banded rows).
- **N24 [config] Class cap.** 150 in the production build; already BR-1 (`config/richmond.yaml` in PD-1). The synthetic build keeps its own value.
- **N25 [P] Universal: bold the case.** In every row ending "if admitted students respond less (more) to aid", the clause after the comma is bold (class, revenue, median and percentile rows).
- **N26 [Q, answered] Revenue by response case.** Baseline: $3,726,083 if students respond less to aid, $3,612,654 middle, $3,499,226 if they respond more. Why does less responsiveness give more revenue? *Advisor answer in chat (Dec 3); the definition of the two rows says it in plain words (consolidation).*
- **N27 [P] Section C title.** "C. Academic profile (LSAT score and GPA)" (as N10).
- **N28 [S] "Median cushion" renamed** everywhere to "Net margin above median (at 166)"; likewise at 165 and for GPA (at 3.83). Leadership definition, Jason's draft: "The net headcount buffer protecting our target median of 166. It equals the number of students at or above 166 minus those below 166. A positive number (+12) means we have a surplus: we can enroll up to 12 additional students below 166 without pulling our overall median down. A negative number (-5) means we have a deficit: we must enroll at least 5 more students at or above 166 to hit our target median." *Advisor: wording to be tightened for the tie rule and the mean at consolidation; dictionary text stays generic ("the target median").*
- **N29 [S] Percentile "cushion ... students who could be swapped" renamed** to a net margin at the percentile threshold (for example "Net margin at the 25th percentile (at 161)"), with a definition in the same style.
- **N30 [P] Percentile bands.** "158 to below 161" becomes "158-160" (lower bound, dash, upper bound minus one); the top band reads "170 or higher".

Subsection D notes next.

## Summary, section D, priority segment (Dec 3, dictation 4)

- **N31 [S] Segment name.** The section title (now "D. Priority segment: synthetic priority segment") and the "Priority segment in this scenario" row (now "priority" in every column) show the client's segment: "New York and Pennsylvania" for Richmond. *Advisor: confirmed; both read the config. Richmond's `members_label` changes from "NY, PA" to "New York and Pennsylvania" (PD-1 config).*
- **N32 [P] No subheader** (N22).
- **N33 [S] Row order.** (1) Students enrolled from the priority segment (mean); (2) likely range (90%) low end; (3) high end; (4) priority segment goal (optional, students); (5) chance the priority segment goal is met, with "--" or "n/a" where excluded (N15); (6) priority segment in this scenario.

## Summary, section E, incentive (Dec 3, dictation 4)

- **N34 [S][Q, answered] "Would have enrolled anyway".** How is it determined, where is it defined, and what are the assumptions and probabilities? Critical for the client, who will want to minimize these dollars. *Advisor: methodology Appendix F item 21: in each cell receiving the incentive, the parent scenario's expected enrollment counts as "would have enrolled anyway"; the incentive dollars paid to that many enrollees are the paid-anyway dollars. An expected count, not identified students; it depends entirely on the assumed response. Proposed: plain definition, and the share shown under the less and more responsive cases (consolidation).*
- **N35 [P][Q] "Change under half a student".** Replace with a figure in the row's unit (Jason: "<$35,000" or similar). *Advisor: where the scenario has no incentive (Smaller class, scaled awards) the row shows "--" (N15); where an incentive adds fewer than half a student, cost per additional student is very large, so the figure is "more than $X" (twice the aid change), not "under".*
- **N36 [P] "Not valid: the parent scenario differs in more than the incentive"** becomes "The scenario differs in more than the incentive." *Advisor: where the comparison is not valid, the comparison figures above it should also show "--" (Larger pool, softer yield shows 1.4 students, $69,965 and 94.7% beside "not valid"); consolidation.*
- **N37 [P][Q, answered] "Number of applicant groups offered the incentive".** What are the groups and how are they determined? Clarify the label. *Advisor: a group is a cell of the admission grid (residency, priority segment, LSAT band, GPA group); the count is the cells inside the incentive's scope and above its score floor. Proposed label: "Number of grid cells (LSAT band by GPA group) offered the incentive"; candidate for the technical section.*

Section F notes next.

## Summary, section F, what-if tables (Dec 3, dictation 5)

- **N38 [P] Universal: scenario blocks.** Where scenarios run down the rows (Baseline, Out-of-state incentive, Segment incentive, Larger pool softer yield, Smaller class scaled awards), each scenario's block of rows has a rule above and below it so it reads as a group; every table with this layout.
- **N39 [S] "What does a smaller class cost?": cut the column "Expected class after trimming (mean)"** (OUT-117) and its values.
- **N40 [P] "Median cushion" columns** renamed to net margin, as N28.
- **N41 [P] Column "Class size the row trims to (students)"** reads "Class size (students)".
- **N42 [S][Q, answered] "Admitted students cut compared with the scenario, {band}" columns.** The 170, 167, 166, 165 and 161 columns are all zero; drop them and keep 158 and 154, unless Richmond's data would show cuts there. *Advisor: trimming cuts the lowest bands first, so which bands are reached depends on the client and the class-size range; for Richmond (from about 140 down to 100) the 161 band may be reached. Proposed generic rule: print only the band columns with a cut somewhere in the build; the other columns stay in the workbook, hidden, and Checks flags an edit that makes a hidden column non-zero.*
- **N43 [S] Cut the column "Can trimming reach this class size?"** (OUT-128) from the client view. *Advisor: rows trimming cannot reach then show "--" with one footnote, so no figure is printed for an unreachable class size.*

## Summary, section H (Dec 3, dictation 5)

- **N44 [S][Q, answered] "Yield what-if: groups where a yield bound would bind"** (page 29; all zeros). What is it for? *Advisor: each cell's yield is held between a floor (3%) and a cap (60%); the yield what-if table shifts yields by up to 3 points and ignores those bounds; this table counts cells where the largest shift would pass a bound, so zero means the what-if figures are exact. Proposed: drop the table from the client print and make it one Checks line that reads OK at zero and names the count otherwise (low-yield high-LSAT cells at Richmond could hit the 3% floor).*

End of notes (Dec 3, dictation 5).

## Consolidation (advisor, Dec 3; recorded in DECISIONS.md, Dec 3)

**Built in PD-1 (computation, schema or config; spec 0D, "PD-1 additions, Dec 3"):** N4 (scenario `description` field), N7 (chance the class falls below the range floor; optional `class.plausible_range`), N9 (gap to the revenue goal beside the chance), N24 and N31 (Richmond config), N34 (incentive figures under the less and more responsive cases), and R51-01, R51-02, R51-06 from the Phase 5.1 review.

**Built in the polish pass after PD-1 (presentation; spec 0E):** N1 to N3, N5, N6, N8 (framing note), N10 to N23, N25 to N30, N32, N33, N35 to N44, and R51-03 to R51-05, R51-07 to R51-10.

**Conflicts with recorded rules, resolved:**
| Note | Rule | Resolution |
|---|---|---|
| N7 | Ranges are computed, never clipped (methodology section 6) | Range not clipped; fixed-admit-plan note, the 120 to 160 framing as text, and a below-floor chance (Jason, Dec 3) |
| N9 | Probabilities are calibrated, not tuned | Chance unchanged; the gap to the goal shown beside it (Jason, Dec 3) |
| N17, N22 | Every response-dependent output carries "Response based on client-input" (CLAUDE.md; CP-5; test 7) | Labels once per printed page, in one line under the page header; executive summaries replace the repeated notes (Jason, Dec 3) |
| N35 | Figures must not understate a cost | "--" where there is no incentive; "more than $X" where an incentive adds under half a student |
| N36 | Comparisons are valid only against a parent that differs by the incentive alone | Invalid comparisons print "--", with the shortened note |

**Judgment calls (advisor):** "--" rather than "n/a", with a one-line legend; the Overview may run to three printed pages (CP-4 said two) to fit the key terms, scenario lines and narrative; band-cut columns print only where non-zero in the build, the rest stay hidden with a Checks row; the net-margin definitions say "about" (means, and the ABA tie rule) and stay generic ("the target median").

## Added Dec 6

- **N45 [P] Chance chart.** A chance that does not apply is left out of the chart, not shown as "#N/A" (desktop Excel screenshots, Dec 6). Spec 0E item 5.
- **N46 [P] Sheet name.** The Levers sheet becomes "What-If". Spec 0E item 9.

## Added Dec 9

- **N47 [S] Overview navigation.** The frozen area above the table is too tall to scroll the table comfortably. Decision (Jason, option A): a separate About These Figures sheet before the Overview; the Overview freezes at its table header and column A. Spec 0F item 1.

## Jason's notes on build 067384196fbb (Dec 10)

Labels: Jason reviewed label review v3 and v4 and accepts both as they stand; no marks.

- **JL-1 [S] Charts readable.** Y axes are too compressed to show differences between scenarios. Charts need not start at zero where that is honest; give the value axis enough granularity to separate scenarios, and render charts larger, across more pages if needed. Applies to every chart. Spec 0G item 12.
- **JL-2 [S] The label line.** Remove the analyst boilerplate ("Response based on client-input. Year-to-year variation included: 0.11 ...") here and everywhere; where a statement must stay, write it for leadership. Spec 0G item 13 (amends the CLAUDE.md label rule).
- **JL-3 [P] Build id.** An internal reference; keep it off client-facing pages. Spec 0G item 14.
- **JL-4 [S] Date.** A date line on the Overview and Summary so editions (about every two weeks) can be referred to by date and compared over time. Spec 0G item 14.
- **JL-5 [P] "Scenarios in words"** becomes "Scenario Descriptions". Spec 0G item 15.
- **JL-6 [P] Baseline description** reads "Baseline is the parent scenario from which the others are built." Spec 0G item 15.
- **JL-7 [P] (advisor, from the screenshots)** The printed page header repeats the page title ("Summary of the Proposed Scenarios" twice); the page header carries the preparation date instead. Spec 0G item 14.
