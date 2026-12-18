# Scenario-workbook data dictionary

Generated from `dictionary.csv` by `build_dictionary.py`; do not edit by hand. One entry per variable, grouped by layer. Client labels with `{braces}` are templates: the workbook fills in the score measure, a threshold t, a share q, a case or a year from the config. Spec v0.6.4 section 0B: the client label is the plain text the workbook prints, with a one-sentence client definition, a section (A to H), an order and a tier; *drafted* marks a label written in Phase 5 for review. A label marked *proposed* is not shown in the workbook. Test 28 checks this file against the code, the configs and a fresh synthetic build.

Columns: `role` follows Methods_Reference section 8 (primary, derived, display; plus input and internal). `response` and `shock` say whether the figure depends on the placeholder response slopes and on the year-shock settings (s, rho). `client-safe` Y means the label, name and description carry no review IDs, config key names or internals. Client-facing work still needs human review before it is sent.

## Contents

| Layer | Rows | Core | Supporting | Internal |
|---|---:|---:|---:|---:|
| [Inputs: client config](#layer-input-config) | 95 | 56 | 37 | 2 |
| [Inputs: scenario levers](#layer-input-scenario) | 28 | 24 | 4 | 0 |
| [Inputs: cell data](#layer-input-data) | 10 | 10 | 0 | 0 |
| [Inputs: other workbook cells](#layer-input-workbook) | 11 | 0 | 11 | 0 |
| [Ledger columns](#layer-ledger) | 40 | 18 | 20 | 2 |
| [Outputs](#layer-output) | 375 | 121 | 234 | 20 |
| [Checks](#layer-check) | 63 | 0 | 63 | 0 |
| [Internals](#layer-internal) | 65 | 0 | 1 | 64 |
| Total | 687 | 229 | 370 | 88 |

- [Index by analyst name](#index-by-analyst-name)

<a id="layer-input-config"></a>

## Inputs: client config

Keys of config/<client>.yaml that the loader names or the configs carry.

<a id="IN-001"></a>

#### IN-001 `client.id`: Client identifier

Short identifier of the client. Names the output folder and appears on RunLog; no figure reads it.

- Client label: "Client identifier" (drafted, for review)
- Client definition: Short identifier of the client.
- Section H, order 1000, tier technical
- Excel: Inputs!B6 (in_client_id)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; sw/config.py REQUIRED; sw/build.py build; tests: 0; 21

<a id="IN-002"></a>

#### IN-002 `client.name`: Client name

Client name shown on Inputs for reference. No figure reads it.

- Client label: "Client name" (drafted, for review)
- Client definition: Name of the client.
- Section H, order 1001, tier technical
- Excel: Inputs!B7 (in_client_name)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 2; sw/config.py REQUIRED; tests: 0; 21

<a id="IN-003"></a>

#### IN-003 `client.vertical`: Vertical

Label: law or ug. Shown on Inputs; no calculation reads it.

- Client label: "Program type (law or undergraduate)" (drafted, for review)
- Client definition: Law or undergraduate; it sets the wording, not the calculations.
- Section H, order 1002, tier technical
- Excel: Inputs!B8 (in_vertical)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 2; sw/config.py REQUIRED; tests: 0; 21

<a id="IN-004"></a>

#### IN-004 `client.small_cell_policy`: Small-cell policy

Disclosure rule for small cells (none for a client with named, authenticated roles). Shown on Inputs and in the README handling note; the prototype suppresses nothing.

- Client label: "Small-cell disclosure rule" (drafted, for review)
- Client definition: The rule for showing small counts.
- Section H, order 1003, tier technical
- Excel: Inputs!B9 (in_small_cell_policy)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 2; methodology section 9; sw/workbook.py w_readme; tests: 0; 21

<a id="IN-005"></a>

#### IN-005 `cycle.base_cycle`: Base cycle

The latest history cohort. Every base quantity (base applications, latest award, base-year tuition) is read at this cohort. Build-time.

- Client label: "Base year (latest cohort)" (drafted, for review)
- Client definition: The latest year of history.
- Section H, order 1004, tier technical
- Excel: Inputs!B15 (in_base_cycle)
- Unit: year; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-022](#LG-022), [INT-004](#INT-004)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py validate; tests: 0; 21

<a id="IN-006"></a>

#### IN-006 `cycle.plan_cycle`: Plan cycle

The entering class the scenarios plan for. Sets Baseline's plan year and which tuition increase applies. Build-time.

- Client label: "Plan year (entering class)" (drafted, for review)
- Client definition: The entering class the scenarios plan for.
- Section H, order 1005, tier technical
- Excel: Inputs!B16 (in_plan_cycle)
- Unit: year; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-092](#IN-092), [INT-021](#INT-021)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py plan_increase_pct; tests: 21

<a id="IN-007"></a>

#### IN-007 `cycle.history`: History cohorts

Cohorts in the cell data. Base yield pools over them; History shows one panel column per cohort. Build-time.

- Client label: "History years" (drafted, for review)
- Client definition: Years in the data.
- Section H, order 1006, tier technical
- Excel: Inputs!B17:D17 (in_history)
- Unit: year; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [INT-002](#INT-002), [INT-064](#INT-064)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/response.py base_yield; tests: 21

<a id="IN-008"></a>

#### IN-008 `tuition_by_cohort`: Tuition by cohort

Published first-year tuition for each history cohort, fees excluded. Feeds base-year tuition, the History award-percent panel and the Checks test that the tuition formula reproduces each history step.

- Client label: "Published first-year tuition per student, by year ($; fees excluded)" (drafted, for review)
- Client definition: Tuition in each history year.
- Section B, order 1007, tier standard
- Excel: Inputs!B18:D18 (in_tuition_by_cohort)
- Unit: USD; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-138](#OUT-138), [OUT-141](#OUT-141), [CK-025](#CK-025)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; App F 11; sw/config.py validate; tests: 0; 3; 21

<a id="IN-009"></a>

#### IN-009 `tuition_base`: Base-cycle tuition

Tuition in the base year; the loader requires it to equal tuition by cohort at the base year, and Inputs computes it from that list. Every scenario tuition starts from it.

- Client label: "Base-year tuition per student ($)" (drafted, for review)
- Client definition: Tuition in the base year.
- Section B, order 1008, tier standard
- Excel: Inputs!B19 (in_tuition_base; a formula on Inputs)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-002](#LG-002), [LG-038](#LG-038), [OUT-083](#OUT-083), [OUT-084](#OUT-084), [OUT-085](#OUT-085), [INT-021](#INT-021)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 1; sw/config.py scenario_tuition; tests: 0; 1; 21

<a id="IN-010"></a>

#### IN-010 `tuition_increase_by_year`: Planned tuition increase by year

Percent increase over the prior year for each plan year. Baseline's tuition increase reads it unless a dollar tuition is given for that year.

- Client label: "Planned tuition increase over the prior year (optional, %)" (drafted, for review)
- Client definition: Planned increase in published tuition over the prior year; blank when not given.
- Section B, order 1009, tier standard
- Excel: Inputs!B21 (in_tuition_increase_pct); years in Inputs!B20 (in_tuition_increase_years, label 'tuition plan year')
- Unit: percent; dimensions: plan year
- Formula: input
- Fed by: none
- Feeds: [INT-021](#INT-021)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 0A A2; sw/config.py plan_increase_pct; tests: 21

<a id="IN-011"></a>

#### IN-011 `tuition_by_year_usd`: Planned tuition in dollars by year

Tuition in dollars for a plan year. Takes precedence over the percent increase; Baseline's increase becomes the implied percent, stored unrounded so rounding returns the dollar figure exactly.

- Client label: "Planned tuition per student in dollars (optional; replaces the increase when given)" (drafted, for review)
- Client definition: Planned tuition in dollars for a year.
- Section B, order 1010, tier standard
- Excel: Inputs!B22 (in_tuition_by_year_usd)
- Unit: USD; dimensions: plan year
- Formula: input
- Fed by: none
- Feeds: [INT-021](#INT-021)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0A A2; sw/config.py plan_increase_pct; tests: 21; 26

<a id="IN-012"></a>

#### IN-012 `tuition_rounding_usd`: Tuition rounding unit

Scenario tuition is rounded to a multiple of this amount. Feeds every scenario tuition, the tuition what-if grid and the history-step check.

- Client label: "Tuition rounding unit ($)" (drafted, for review)
- Client definition: Tuition is rounded to a multiple of this amount.
- Section B, order 1011, tier standard
- Excel: Inputs!B23 (in_tuition_rounding_usd)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-002](#LG-002), [LG-038](#LG-038), [CK-025](#CK-025)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py round_to; tests: 0; 1; 21

<a id="IN-013"></a>

#### IN-013 `score.measure`: Score measure name

Name of the test score (for example LSAT). Text only: it appears in Summary labels and the narratives.

- Client label: "Score measure" (drafted, for review)
- Client definition: Name of the test score.
- Section C, order 1012, tier standard
- Excel: Inputs!B27 (in_score_measure)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-131](#OUT-131)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; tests: 3; 18

<a id="IN-014"></a>

#### IN-014 `score.bands`: Score band lower bounds

Lower bounds of the score bands, highest first. Defines the cell grid's score dimension; every threshold must be one of them; the spread band and admits-cut columns read them. Build-time.

- Client label: "Score band lower bounds" (drafted, for review)
- Client definition: The lowest score in each score band used to group applicants.
- Section C, order 1013, tier standard
- Excel: Inputs!B28:J28 (in_score_bands)
- Unit: score; dimensions: band
- Formula: input
- Fed by: none
- Feeds: [OUT-027](#OUT-027), [CK-042](#CK-042)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py validate; tests: 21; 22

<a id="IN-015"></a>

#### IN-015 `score.pool_threshold`: Pool score threshold

Cells at or above this band form the upper score group: the pool multiplier scales their applications, they pool base yield separately and take the upper yield floor and cap. Also splits the pool strip.

- Client label: "Top score group starts at (score)" (drafted, for review)
- Client definition: Score at which the top score group begins; application growth in the what-if table applies to this group.
- Section C, order 1014, tier standard
- Excel: Inputs!B29 (in_pool_threshold)
- Unit: score; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-001](#INT-001), [INT-023](#INT-023)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; App F 22; sw/response.py score_group_upper; tests: 1; 15; 19

<a id="IN-016"></a>

#### IN-016 `score.floor`: Score floor

Score below which enrolled students are counted on the Summary and in the narrative. Under above_floor segment protection it also bounds the protected segment cells in the trim order (Checks flags a change).

- Client label: "Score floor" (drafted, for review)
- Client definition: Students below this score are counted separately.
- Section C, order 1015, tier standard
- Excel: Inputs!B30 (in_score_floor)
- Unit: score; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-015](#OUT-015), [INT-023](#INT-023), [INT-024](#INT-024), [INT-052](#INT-052), [CK-040](#CK-040)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 0A A5; sw/trim.py trim_order; tests: 1; 23

<a id="IN-017"></a>

#### IN-017 `score.percentile_targets`: Percentile targets

List of targets {q, t}: at most a share q of scored enrollees below band bound t. q = 0.5 targets are the medians; the others feed the percentile rows, strips, class-size table and break-evens. q is build-time; t is live.

- Client label: "score.percentile_targets: q (share below t at most q) / t (a band lower bound)"
- Client definition: none
- Section C, order 1016, tier standard
- Excel: q: Inputs!B32:E32 (in_pct_q); t: Inputs!B33:E33 (in_pct_t)
- Unit: list; dimensions: target
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0A A1; App F 26; sw/config.py _percentile_targets; tests: 2; 4; 21; 22

<a id="IN-018"></a>

#### IN-018 `score.percentile_targets.q`: Percentile share q

The share of scored enrollees allowed below t, strictly between 0 and 1 with at most two decimals. Sets the margin weights and the continuity correction. Build-time (Checks flags a change).

- Client label: "Percentile target: share allowed below the score" (drafted, for review)
- Client definition: Share of students allowed below the target.
- Section C, order 1017, tier standard
- Excel: Inputs!B32:E32 (in_pct_q)
- Unit: rate; dimensions: target
- Formula: input
- Fed by: none
- Feeds: [OUT-022](#OUT-022), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [INT-022](#INT-022), [INT-032](#INT-032), [INT-033](#INT-033), [CK-043](#CK-043)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0A A1; sw/config.py _percentile_targets; tests: 21; 22; 23

<a id="IN-019"></a>

#### IN-019 `score.percentile_targets.t`: Percentile threshold t

The score threshold of a percentile target; must be a band lower bound. A q = 0.5 target reads its median threshold on Inputs. Feeds the percentile sign columns.

- Client label: "Percentile target: score" (drafted, for review)
- Client definition: The target score; it must be the lowest score of a band.
- Section C, order 1018, tier standard
- Excel: Inputs!B33:E33 (in_pct_t)
- Unit: score; dimensions: target
- Formula: input
- Fed by: none
- Feeds: [LG-015](#LG-015), [INT-024](#INT-024), [CK-042](#CK-042)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0A A1; sw/config.py _percentile_targets; tests: 21; 22; 23

<a id="IN-020"></a>

#### IN-020 `score.median_thresholds`: Median thresholds

The q = 0.5 percentile thresholds, derived by the loader (a legacy config may give this list instead). Feed the median rows, the median sign columns and the pool strip; the first one sets the trim order.

- Client label: "Median targets (score)" (drafted, for review)
- Client definition: Scores the median should reach.
- Section C, order 1019, tier standard
- Excel: Inputs!B31:C31 (in_median_thresholds)
- Unit: score; dimensions: threshold
- Formula: input
- Fed by: none
- Feeds: [LG-014](#LG-014), [INT-023](#INT-023), [INT-024](#INT-024), [INT-052](#INT-052), [CK-037](#CK-037)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 0A A1; sw/config.py _percentile_targets; tests: 2; 14; 21

<a id="IN-021"></a>

#### IN-021 `gpa.measure`: GPA measure name

Name of the GPA measure. Text only.

- Client label: "GPA measure" (drafted, for review)
- Client definition: Name of the GPA measure.
- Section C, order 1020, tier standard
- Excel: Inputs!B35 (in_gpa_measure)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; tests: 21

<a id="IN-022"></a>

#### IN-022 `gpa.hi_at_or_above`: GPA class boundary

GPA at or above which a cell's GPA class is hi. The cell data carry the class; this value labels it. Build-time.

- Client label: "Higher GPA group starts at" (drafted, for review)
- Client definition: GPA at which the higher GPA group begins.
- Section C, order 1021, tier standard
- Excel: Inputs!B36 (in_gpa_hi_at_or_above)
- Unit: GPA; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-024](#INT-024)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py validate; tests: 21

<a id="IN-023"></a>

#### IN-023 `gpa.classes`: GPA classes

The three GPA classes of the cell schema; the loader requires exactly hi, lo, blank. Sets cell order and the GPA sign of each cell.

- Client label: "GPA classes (hi, lo, blank)" (proposed)
- Client definition: none
- Section H, order 1022, tier technical
- Excel: Python only
- Unit: list; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-014](#LG-014)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; sw/config.py validate; tests: 21

<a id="IN-024"></a>

#### IN-024 `gpa.median_threshold`: GPA median threshold

Threshold of the GPA median row; must equal the GPA class boundary because the cell schema has one GPA boundary.

- Client label: "Median target (GPA; equals the group boundary)" (drafted, for review)
- Client definition: GPA the median should reach.
- Section C, order 1023, tier standard
- Excel: Inputs!B37 (in_gpa_median_threshold)
- Unit: GPA; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-014](#LG-014)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; sw/config.py validate; tests: 21

<a id="IN-025"></a>

#### IN-025 `unscored_in_median`: Unscored in median rule

excluded (default; the ABA 509 basis): unscored and blank-GPA enrollees leave both sides of the margins and are reported as a count. below: they count below t. Feeds every sign column.

- Client label: "Students without a score in the median (excluded or below)" (drafted, for review)
- Client definition: Whether students without a score are left out or counted below.
- Section C, order 1024, tier standard
- Excel: Inputs!B38 (in_unscored_in_median)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-014](#LG-014), [LG-015](#LG-015), [OUT-027](#OUT-027)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 0A B1; App F 8; sw/risk.py median_signs; tests: 2; 3; 22

<a id="IN-026"></a>

#### IN-026 `class.cap`: Class cap

Hard upper bound on the entering class. Baseline's class cap reads it; feeds P(class above cap).

- Client label: "Class cap (students)" (drafted, for review)
- Client definition: The largest class the school will enroll this cycle.
- Section A, order 1025, tier standard
- Excel: Inputs!B41 (in_class_cap)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-099](#IN-099)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; App F 7; tests: 16; 19

<a id="IN-027"></a>

#### IN-027 `class.target`: Class target

The planned class, at most the cap. Baseline's class target reads it; feeds the target band probability, the class break-evens and the shrink path.

- Client label: "Class target (students)" (drafted, for review)
- Client definition: The class size planned for.
- Section A, order 1026, tier standard
- Excel: Inputs!B42 (in_class_target)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-098](#IN-098)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; App F 7; tests: 8; 16; 24

<a id="IN-028"></a>

#### IN-028 `class.range`: Acceptable class range

[lo, hi], the client's acceptable class (BR-1); a legacy class.band loads as [target - band, target + band]. The loader requires lo <= target <= hi <= cap. Live: the chance within the range and the chance below its floor read it.

- Client label: "Acceptable class range (students, low and high)" (drafted, for review)
- Client definition: The class sizes the school counts as acceptable, low and high; the chance the class lands within them is in section A.
- Section A, order 1027, tier standard
- Excel: Inputs (in_class_range; cells in_class_range_lo, in_class_range_hi)
- Unit: count; dimensions: pair
- Formula: input
- Fed by: none
- Feeds: [OUT-012](#OUT-012), [CK-026](#CK-026), [OUT-301](#OUT-301), [IN-144](#IN-144), [IN-145](#IN-145)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D BR-1; App F 7; sw/config.py _class_range; tests: 16; 21; 32

<a id="IN-136"></a>

#### IN-136 `class.plausible_range`: Plausible class outcomes

Optional [lo, hi] read only by text (definitions and the 0E narrative); no calculation reads it (N7).

- Client label: "Plausible class outcomes (optional; display only)" (drafted, for review)
- Client definition: Class sizes offered as plausible outcomes in the text; no figure reads them.
- Section A, order 1027.5, tier standard
- Excel: Inputs (in_class_plausible_range)
- Unit: count; dimensions: pair
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: display only
- References: spec 0D item 4 (N7); sw/config.py _class_range; tests: 21; 32

<a id="IN-029"></a>

#### IN-029 `class.what_if`: Class sizes for the class-size table

Class sizes N for which the shrink path writes admit rates; one class-size table row and one Trim block per N.

- Client label: "Class sizes for the class-size table (students)" (drafted, for review)
- Client definition: Class sizes the table trims to.
- Section F, order 1028, tier standard
- Excel: Inputs!B44:J44 (in_class_what_if)
- Unit: count; dimensions: N
- Formula: input
- Fed by: none
- Feeds: [OUT-115](#OUT-115), [OUT-129](#OUT-129), [INT-056](#INT-056)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 class-size table; tests: 14; 16

<a id="IN-030"></a>

#### IN-030 `class.supported_range`: Supported class range

Class targets inside this range are tested; outside it a target carries the class-target notice. Default 0.7 x cap to cap.

- Client label: "Tested class-target range (low, high)" (drafted, for review)
- Client definition: Class targets inside this range have been tested; outside it, figures are computed but carry a notice.
- Section A, order 1029, tier standard
- Excel: Inputs!B45:C45 (in_supported_range)
- Unit: count; dimensions: pair
- Formula: input
- Fed by: none
- Feeds: [CK-028](#CK-028), [CK-052](#CK-052)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; sw/config.py check_class_target; tests: 16

<a id="IN-031"></a>

#### IN-031 `class.reject_range`: Rejected class range

A class target outside this range is an error when scenarios are built. Default 0.6 x cap to 1.1 x cap.

- Client label: "Allowed class-target range (low, high)" (drafted, for review)
- Client definition: Class targets outside this range are refused.
- Section A, order 1030, tier standard
- Excel: Inputs!B46:C46 (in_reject_range)
- Unit: count; dimensions: pair
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; sw/config.py check_class_target; tests: 16

<a id="IN-032"></a>

#### IN-032 `need.total`: Need aid total

Need aid at the reference class. Sets the need rate per enrollee; Baseline's need total reads it; a scenario's departure from it is a fixed amount.

- Client label: "Total need-based aid at the reference class size ($)" (drafted, for review)
- Client definition: Need-based aid at the reference class size.
- Section B, order 1031, tier standard
- Excel: Inputs!B49 (in_need_total)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-097](#IN-097), [LG-004](#LG-004), [LG-005](#LG-005), [INT-019](#INT-019)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 7; App F 12; tests: 1; 8; 19

<a id="IN-033"></a>

#### IN-033 `need.reference_class`: Need reference class

Class size at which need aid equals the need total; divides it to give the need rate.

- Client label: "Reference class size for need-based aid" (drafted, for review)
- Client definition: Class size at which need-based aid equals the total.
- Section B, order 1032, tier standard
- Excel: Inputs!B50 (in_need_reference_class)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-004](#LG-004), [INT-019](#INT-019)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 1; 8

<a id="IN-034"></a>

#### IN-034 `ntr_target`: Net tuition revenue target

Revenue goal. Under entering_y1 it is the entering-class first-year goal; under all_jd the total JD goal, from which continuing revenue is subtracted. Feeds the effective target.

- Client label: "Revenue goal (optional, $; whole JD program when chosen below)" (drafted, for review)
- Client definition: The net tuition revenue goal.
- Section B, order 1033, tier standard
- Excel: Inputs!B55 (in_ntr_target)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-041](#OUT-041), [OUT-042](#OUT-042)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 0A A4; sw/config.py ntr_target_effective; tests: 19; 25

<a id="IN-035"></a>

#### IN-035 `ntr_goal_basis`: Revenue goal basis

entering_y1 (default) or all_jd. Chooses whether the effective target subtracts continuing-student revenue and whether the JD rows show figures.

- Client label: "Revenue goal covers (entering class or whole JD program)" (drafted, for review)
- Client definition: Whether the goal is for the entering class or the whole JD program.
- Section B, order 1034, tier standard
- Excel: Inputs!B56 (in_ntr_goal_basis)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-044](#OUT-044), [OUT-045](#OUT-045), [OUT-046](#OUT-046), [OUT-082](#OUT-082), [CK-030](#CK-030), [OUT-042](#OUT-042), [CK-053](#CK-053)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0A A4; tests: 21; 25; 26

<a id="IN-036"></a>

#### IN-036 `continuing.paying_count`: Paying continuing students

Continuing students in the plan year without a full-tuition award, full-pay included (BR-4). Continuing revenue = paying count x the scenario's tuition - their awards; full-tuition awards are renewed at the new tuition and contribute zero.

- Client label: "Continuing students without a full-tuition award, plan year (optional; needed only for a whole-program goal)" (drafted, for review)
- Client definition: Continuing students in the plan year who pay some tuition (full-pay included), as the school supplies them.
- Section B, order 1035, tier standard
- Excel: Inputs (in_continuing_paying_count)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-044](#OUT-044), [OUT-045](#OUT-045), [CK-030](#CK-030), [OUT-310](#OUT-310), [OUT-042](#OUT-042), [CK-053](#CK-053)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D BR-4; App F 27; sw/config.py continuing_ntr; tests: 21; 25; 26; 32

<a id="IN-137"></a>

#### IN-137 `continuing.awards_usd`: Continuing students' awards

Total institutional awards of the paying continuing students for the plan year, fixed in dollars (BR-4).

- Client label: "Total awards to those continuing students, plan year (optional; $)" (drafted, for review)
- Client definition: Their total institutional awards for the plan year, fixed in dollars, as the school supplies them.
- Section B, order 1035.5, tier standard
- Excel: Inputs (in_continuing_awards_usd)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-042](#OUT-042), [OUT-044](#OUT-044), [OUT-310](#OUT-310), [CK-053](#CK-053), [OUT-045](#OUT-045)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D BR-4; App F 27; sw/config.py continuing_ntr; tests: 21; 25; 26; 32

<a id="IN-138"></a>

#### IN-138 `continuing`: Continuing-student inputs

Block of the two continuing inputs (BR-4); required under ntr_goal_basis all_jd. A config that sets continuing_ntr_usd is rejected.

- Client label: "Continuing-student inputs" (drafted, for review)
- Client definition: none
- Section H, order 1035.6, tier technical
- Excel: Python only
- Unit: list; dimensions: pair
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D BR-4; App F 27; sw/config.py continuing_ntr; tests: 21; 25; 26; 32

<a id="IN-037"></a>

#### IN-037 `discount_target`: Discount rate target

Optional discount-rate target. Baseline's discount target reads it; feeds the margin to discount target row.

- Client label: "Discount rate target (optional)" (drafted, for review)
- Client definition: An optional discount-rate target.
- Section B, order 1036, tier standard
- Excel: Inputs!B59 (in_discount_target)
- Unit: ratio; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-111](#IN-111)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 2; spec 3 discount row; tests: 3; 19

<a id="IN-038"></a>

#### IN-038 `budget_total`: Aid budget

Optional aid budget. Checks compares Middle-case spend with it.

- Client label: "Aid budget (optional, $)" (drafted, for review)
- Client definition: An optional budget for total aid or merit aid, as chosen below.
- Section B, order 1037, tier standard
- Excel: Inputs!B60 (in_budget_total)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [CK-029](#CK-029)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 7; tests: 19

<a id="IN-039"></a>

#### IN-039 `budget_basis`: Budget basis

total_aid (merit + need + specialty, default) or merit: what the budget check compares.

- Client label: "Budget covers (total aid or merit aid only)" (drafted, for review)
- Client definition: What the budget check compares.
- Section B, order 1038, tier standard
- Excel: Inputs!B61 (in_budget_basis)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [CK-029](#CK-029)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 7; tests: 19

<a id="IN-040"></a>

#### IN-040 `merit_actual_by_cohort`: Reported merit by cohort

Optional reported merit dollars per history cohort. Checks compares the grid-implied merit with it (percent gap).

- Client label: "Reported total merit aid by year (optional, $)" (drafted, for review)
- Client definition: Total merit aid the school reported for each year, if given.
- Section B, order 1039, tier standard
- Excel: Inputs!B62:D62 (in_merit_actual_by_cohort)
- Unit: USD; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [CK-031](#CK-031)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 7; sw/ledger.py history_reconciliation; tests: 19

<a id="IN-041"></a>

#### IN-041 `risk.common_shock_sd`: Year-shock standard deviation, public part (s_year)

s_year: the public part of the common multiplicative year shock on yield (methodology section 6; ABA 509, fall 2011 to 2025, Nov 23). Combined with s_base into s = sqrt(s_year^2 + s_base^2), which enters every variance.

- Client label: "Year-to-year variation in yield: public part" (drafted, for review)
- Client definition: The part of the year-to-year swing in yield measured from public law school data.
- Section H, order 1040, tier technical
- Excel: Inputs!B65 (in_common_shock_sd)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-065](#INT-065)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0C; spec 5; methodology 6; MR 6.1; tests: 2; 4; 30

<a id="IN-042"></a>

#### IN-042 `risk.shock_source`: Shock source

illustrative, public or client. While illustrative, probabilities beyond 5% and 95% display as text and the year-to-year label applies.

- Client label: "Source of the year-to-year variation" (drafted, for review)
- Client definition: Illustrative, public or client.
- Section H, order 1041, tier technical
- Excel: Inputs!B66 (in_shock_source)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-011](#OUT-011), [OUT-012](#OUT-012), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-043](#OUT-043), [OUT-046](#OUT-046), [OUT-061](#OUT-061)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 4; sw/labels.py fmt_prob; tests: 7; 19

<a id="IN-043"></a>

#### IN-043 `risk.shock_corr_above_below`: Shock correlation across a threshold

Correlation rho of the shocks of cells at or above and below a threshold. Enters the median and percentile variances; the rho 0.5 rows are a fixed sensitivity.

- Client label: "How closely high- and lower-scoring yields move together" (drafted, for review)
- Client definition: A value from 0 to 1.
- Section H, order 1042, tier technical
- Excel: Inputs!B67 (in_shock_corr)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-020](#OUT-020), [OUT-023](#OUT-023), [INT-031](#INT-031), [INT-033](#INT-033)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 5; MR 6.3; tests: 2; 4

<a id="IN-044"></a>

#### IN-044 `risk.sensitivity_slopes.low`: Placeholder slope, Low case

Client-input yield response in points per $1,000 of award for the Low case. Enters base yield re-centering and the Ledger_Low yield column.

- Client label: "Yield response, less responsive case (points per $1,000)" (drafted, for review)
- Client definition: Placeholder response.
- Section H, order 1043, tier technical
- Excel: Inputs!B68 (in_slope_low)
- Unit: points per $1,000; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-032](#LG-032), [INT-013](#INT-013)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 4; MR 5.2; tests: 1; 11; 19

<a id="IN-045"></a>

#### IN-045 `risk.sensitivity_slopes.middle`: Placeholder slope, Middle case

Client-input yield response in points per $1,000 of award for the Middle case. Enters base yield re-centering and the Ledger_Middle yield column.

- Client label: "Yield response, middle case (points per $1,000)" (drafted, for review)
- Client definition: Placeholder response.
- Section H, order 1044, tier technical
- Excel: Inputs!B69 (in_slope_middle)
- Unit: points per $1,000; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-032](#LG-032), [INT-013](#INT-013)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 4; MR 5.2; tests: 1; 11; 19

<a id="IN-046"></a>

#### IN-046 `risk.sensitivity_slopes.high`: Placeholder slope, High case

Client-input yield response in points per $1,000 of award for the High case. Enters base yield re-centering and the Ledger_High yield column.

- Client label: "Yield response, more responsive case (points per $1,000)" (drafted, for review)
- Client definition: Placeholder response.
- Section H, order 1045, tier technical
- Excel: Inputs!B70 (in_slope_high)
- Unit: points per $1,000; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-032](#LG-032), [INT-013](#INT-013)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 4; MR 5.2; tests: 1; 11; 19

<a id="IN-047"></a>

#### IN-047 `risk.yield_floor.upper`: Yield floor, upper score group

Lowest yield allowed for upper-group cells; the yield formula clips at it twice.

- Client label: "Lowest yield allowed, top score group" (drafted, for review)
- Client definition: No top-score group's yield is allowed to fall below this value.
- Section H, order 1046, tier technical
- Excel: Inputs!B71 (in_yield_floor_upper)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-014](#INT-014)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; spec 4; tests: 1; 19

<a id="IN-048"></a>

#### IN-048 `risk.yield_cap.upper`: Yield cap, upper score group

Highest yield allowed for upper-group cells; the yield formula clips at it twice.

- Client label: "Highest yield allowed, top score group" (drafted, for review)
- Client definition: No top-score group's yield is allowed to rise above this value.
- Section H, order 1047, tier technical
- Excel: Inputs!B72 (in_yield_cap_upper)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-015](#INT-015)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; spec 4; tests: 1; 19

<a id="IN-049"></a>

#### IN-049 `risk.yield_floor.lower`: Yield floor, lower score group

Lowest yield allowed for lower-group cells; the yield formula clips at it twice.

- Client label: "Lowest yield allowed, other groups" (drafted, for review)
- Client definition: No other group's yield is allowed to fall below this value.
- Section H, order 1048, tier technical
- Excel: Inputs!B73 (in_yield_floor_lower)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-014](#INT-014)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; spec 4; tests: 1; 19

<a id="IN-050"></a>

#### IN-050 `risk.yield_cap.lower`: Yield cap, lower score group

Highest yield allowed for lower-group cells; the yield formula clips at it twice.

- Client label: "Highest yield allowed, other groups" (drafted, for review)
- Client definition: No other group's yield is allowed to rise above this value.
- Section H, order 1049, tier technical
- Excel: Inputs!B74 (in_yield_cap_lower)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-015](#INT-015)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; spec 4; tests: 1; 19

<a id="IN-051"></a>

#### IN-051 `risk.yield_shift_grid`: Yield shift grid

Shifts d (points) for the yield what-if strip rows; the largest and smallest set the clip count.

- Client label: "Yield changes for the what-if table (percentage points, compared with the scenario)" (drafted, for review)
- Client definition: The yield changes the what-if table shows, each added to every group's yield.
- Section F, order 1050, tier standard
- Excel: Inputs!B75:H75 (in_yield_shift_grid)
- Unit: points; dimensions: grid value
- Formula: input
- Fed by: none
- Feeds: [OUT-087](#OUT-087), [OUT-095](#OUT-095), [OUT-096](#OUT-096)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 yield strip; tests: 15; 19

<a id="IN-052"></a>

#### IN-052 `risk.pool_grid`: Pool multiplier grid

Pool multipliers m for the pool strip rows; strictly ascending. Bounds the break-even notes and places the growth-to-date marker.

- Client label: "Application multiples for the what-if table (versus the base year)" (drafted, for review)
- Client definition: The top-score application levels the what-if table shows.
- Section F, order 1051, tier standard
- Excel: Inputs!B76:J76 (in_pool_grid)
- Unit: multiplier; dimensions: grid value
- Formula: input
- Fed by: none
- Feeds: [OUT-099](#OUT-099), [OUT-109](#OUT-109), [OUT-111](#OUT-111), [INT-050](#INT-050), [INT-051](#INT-051)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; tests: 15; 24; 26

<a id="IN-053"></a>

#### IN-053 `risk.tuition_grid`: Tuition what-if grid

Tuition increases p for the tuition what-if rows and the award-at-T(p) Ledger columns.

- Client label: "Tuition increases for the what-if table (%, over the base year)" (drafted, for review)
- Client definition: The tuition increases the what-if table shows.
- Section F, order 1052, tier standard
- Excel: Inputs!B77:E77 (in_tuition_grid)
- Unit: percent; dimensions: grid value
- Formula: input
- Fed by: none
- Feeds: [LG-038](#LG-038), [OUT-076](#OUT-076), [OUT-081](#OUT-081)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 tuition what-if; tests: 8; 15; 19

<a id="IN-054"></a>

#### IN-054 `pooling_k`: Pooling weight

Prior weight, in admits, of the pool yield in each cell's base yield (k in the partial pooling formula).

- Client label: "Pooling weight (admitted students)" (drafted, for review)
- Client definition: How much weight, in admitted students, the wider group's mean yield gets when each group's starting yield is estimated from a few cycles.
- Section H, order 1053, tier technical
- Excel: Inputs!B78 (in_pooling_k)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-013](#INT-013)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 4; MR 5.1; tests: 11; 19

<a id="IN-055"></a>

#### IN-055 `pooling_min_admits`: Minimum admits for the segment pool

Product rule (default 30): the (residency, segment, score group) pool is used only with at least this many history admits; otherwise base yield falls back to a wider pool.

- Client label: "Minimum admitted students for the segment pool" (drafted, for review)
- Client definition: A priority-segment pool needs at least this many admitted students in the history to be used.
- Section H, order 1054, tier technical
- Excel: Inputs!B79 (in_pooling_min_admits)
- Unit: count; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-011](#INT-011)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 4; sw/config.py DEFAULTS; tests: 11; 19

<a id="IN-056"></a>

#### IN-056 `integer_admits`: Round admits

Rounds admits to whole numbers when set. True in reproduce builds only; a live build refuses it.

- Client label: "Round admitted students (1 = yes)" (drafted, for review)
- Client definition: When set, admitted students are whole numbers.
- Section H, order 1055, tier technical
- Excel: Inputs!B82 (in_integer_admits)
- Unit: flag; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-027](#LG-027), [LG-039](#LG-039), [INT-059](#INT-059)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 3; tests: 3; 6; 14

<a id="IN-057"></a>

#### IN-057 `integer_enrolled`: Round enrolled

Rounds enrolled to whole numbers when set. True in reproduce builds only.

- Client label: "Round enrolled students (1 = yes)" (drafted, for review)
- Client definition: When set, enrolled students are whole numbers.
- Section H, order 1056, tier technical
- Excel: Inputs!B83 (in_integer_enrolled)
- Unit: flag; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-035](#LG-035)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 6; tests: 3; 6

<a id="IN-058"></a>

#### IN-058 `evidence_tolerance_usd`: Evidence tolerance

Dollars added on each side of a cell's observed award range when labeling a yield observed or extrapolated.

- Client label: "Evidence tolerance ($)" (drafted, for review)
- Client definition: Awards within this amount of a group's past award range count as observed rather than extrapolated.
- Section H, order 1057, tier technical
- Excel: Inputs!B80 (in_evidence_tolerance_usd)
- Unit: USD; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-033](#LG-033)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 4; App F 24; tests: 19

<a id="IN-059"></a>

#### IN-059 `marginal_admit_yield_slope`: Marginal-admit yield slope

Read and ignored: marginal-admit yield is not modeled. A non-zero value adds a notice.

- Client label: "Marginal-admit yield slope (read and ignored)" (drafted, for review)
- Client definition: Not used in this version; any value is read and ignored.
- Section H, order 1058, tier technical
- Excel: Inputs!B81 (in_marginal_admit_yield_slope)
- Unit: points; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-240](#OUT-240)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 4; CLAUDE.md deferred features; tests: 21

<a id="IN-060"></a>

#### IN-060 `segments`: Configured segments

List of priority segments (at most one active per scenario); each names the cells within one residency that form it. An empty list is allowed.

- Client label: "Priority segment" (drafted, for review)
- Client definition: A client-defined group of applicants within one residency, such as applicants from target states.
- Section D, order 1059, tier standard
- Excel: Inputs!A86:E87
- Unit: list; dimensions: segment
- Formula: input
- Fed by: none
- Feeds: [CK-036](#CK-036)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; App F 17; tests: 11; 17; 21

<a id="IN-061"></a>

#### IN-061 `segments.name`: Segment name

Name of a segment; cells carry it in the segment column. The scenario's active segment resolves to it.

- Client label: "Segment name" (drafted, for review)
- Client definition: The name shown for the priority segment.
- Section D, order 1060, tier standard
- Excel: Inputs!B87 (in_seg_names)
- Unit: text; dimensions: segment
- Formula: input
- Fed by: none
- Feeds: [LG-006](#LG-006)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 11; 13; 17

<a id="IN-062"></a>

#### IN-062 `segments.within.residency`: Segment residency

The residency (in or out) the segment lies within. Checks confirms every segment cell has it.

- Client label: "Residency the segment sits within (in-state or out-of-state)" (drafted, for review)
- Client definition: The residency group the priority segment belongs to.
- Section D, order 1061, tier standard
- Excel: Inputs!C87 (in_seg_within)
- Unit: text; dimensions: segment
- Formula: input
- Fed by: none
- Feeds: [CK-034](#CK-034)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 11; 21

<a id="IN-063"></a>

#### IN-063 `segments.members_label`: Segment members label

Text naming the segment's members (for example states). A label only; the cell data carry membership.

- Client label: "Members (for example, the states included)" (drafted, for review)
- Client definition: What places an applicant in the segment.
- Section D, order 1062, tier standard
- Excel: Inputs!D87 (in_seg_members)
- Unit: text; dimensions: segment
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 2; tests: 21

<a id="IN-064"></a>

#### IN-064 `segments.share_source`: Segment share source

client_counts or assumed. When assumed, every segment figure carries the segment-share label.

- Client label: "Source of the segment's share of applicants (school data or assumed)" (drafted, for review)
- Client definition: Whether the segment's size comes from the school's counts or is assumed.
- Section D, order 1063, tier standard
- Excel: Inputs!E87 (in_seg_share_source)
- Unit: text; dimensions: segment
- Formula: input
- Fed by: none
- Feeds: [OUT-055](#OUT-055)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 segment block; tests: 7; 21

<a id="IN-065"></a>

#### IN-065 `trim.protect_segment`: Segment protection in the shrink path

Where segment cells go in the trim order: below_threshold, above_floor or none. Build-time (sets the Trim order; Checks flags a change).

- Client label: "Priority segment protection when trimming" (drafted, for review)
- Client definition: Whether priority-segment groups are trimmed later than other groups when the class is made smaller.
- Section F, order 1064, tier standard
- Excel: Inputs!B90 (in_protect_segment)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-052](#INT-052), [CK-038](#CK-038), [CK-040](#CK-040)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 shrink path; spec 0A A5; tests: 14; 23

<a id="IN-066"></a>

#### IN-066 `trim.floor_rate`: Trim floor rate

Lowest admit rate the shrink path may cut a cell to. Feeds removable enrollment and trimmed rates.

- Client label: "Lowest admit rate trimming may reach" (drafted, for review)
- Client definition: Trimming never lowers a group's admit rate below this rate.
- Section F, order 1065, tier standard
- Excel: Inputs!B91 (in_trim_floor_rate)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [INT-053](#INT-053), [INT-057](#INT-057)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 shrink path; tests: 14

<a id="IN-067"></a>

#### IN-067 `trim.exempt_cells`: Cells exempt from trimming

Cell ids the shrink path never cuts. Build-time (Checks flags a change).

- Client label: "Groups never trimmed (optional)" (drafted, for review)
- Client definition: Applicant groups whose admit rates trimming leaves unchanged.
- Section F, order 1066, tier standard
- Excel: Inputs!B92 (in_exempt_cells)
- Unit: list; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [INT-053](#INT-053), [CK-039](#CK-039)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3 shrink path; tests: 14

<a id="IN-068"></a>

#### IN-068 `pool_ytd_growth`: Pool growth to date

Client-reported growth in complete applications at or above the pool threshold against the same week of the prior cycle. Display only: it marks the nearest pool-strip row; no other figure reads it. BR-7: growth in all applications is not this figure; the input stays blank until counts at or above the threshold arrive.

- Client label: "Top-score application growth to date (optional; marks the what-if row)" (drafted, for review)
- Client definition: Growth in complete top-score applications against the same week of the prior cycle; display only. A series of all applications does not fill it.
- Section F, order 1067, tier standard
- Excel: Inputs!B95 (in_pool_ytd_growth)
- Unit: rate; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-108](#OUT-108), [OUT-110](#OUT-110), [INT-051](#INT-051)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: display only
- References: spec 0A A6; App F 22; tests: 24; 26

<a id="IN-069"></a>

#### IN-069 `pool_ytd_as_of`: Growth to date as-of date

Date of the growth figure; text in the marker.

- Client label: "Date of the growth figure (optional)" (drafted, for review)
- Client definition: The date the growth to date was measured.
- Section F, order 1068, tier standard
- Excel: Inputs!B96 (in_pool_ytd_as_of)
- Unit: date; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-108](#OUT-108), [OUT-110](#OUT-110)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 0A A6; tests: 21

<a id="IN-070"></a>

#### IN-070 `mode`: Mode

live or reproduce; set by the reproduce build, not by hand. On Inputs it is a switch: in a reproduce build Reproduce makes the Ledgers read the loaded yields and tuition.

- Client label: "Mode (Live or Reproduce)" (drafted, for review)
- Client definition: Live uses the response; Reproduce uses values loaded from a file.
- Section H, order 1069, tier technical
- Excel: Inputs!B12 (in_mode)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-002](#LG-002), [LG-004](#LG-004), [LG-032](#LG-032), [OUT-170](#OUT-170), [CK-015](#CK-015), [CK-016](#CK-016)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 9; spec 0A B; tests: 3; 6; 21

<a id="IN-071"></a>

#### IN-071 `reproduce`: Reproduce settings block

Settings used only by reproduce builds: the fixture's tuition increase, counting rule and application rounding.

- Client label: "reproduce settings" (proposed)
- Client definition: none
- Section H, order 1070, tier technical
- Excel: Python only
- Unit: list; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 0A B; DECISIONS Nov 18; tests: 6; 21

<a id="IN-072"></a>

#### IN-072 `reproduce.tuition_increase_pct`: Reproduce tuition increase

Tuition increase used in reproduce mode, where the dollar figure is dropped.

- Client label: "reproduce tuition increase" (proposed)
- Client definition: none
- Section H, order 1071, tier technical
- Excel: Python only
- Unit: percent; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [IN-093](#IN-093)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 0A B; sw/reproduce.py reproduce_config; tests: 6; 21

<a id="IN-073"></a>

#### IN-073 `reproduce.unscored_in_median`: Reproduce counting rule

Counting rule for unscored enrollees in reproduce mode (excluded, as the fixture counts them).

- Client label: "reproduce counting rule" (proposed)
- Client definition: none
- Section H, order 1072, tier technical
- Excel: Python only
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-014](#LG-014)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 0A B1; sw/reproduce.py reproduce_config; tests: 6

<a id="IN-074"></a>

#### IN-074 `reproduce.round_apps_after_pool`: Round applications after the pool multiplier

In reproduce mode only, rounds applications to whole numbers after the pool multiplier, as the fixture does. Live mode never rounds them.

- Client label: "Round applications after the multiple (1 = yes; Reproduce only)" (drafted, for review)
- Client definition: Validation mode only: rounds applications to whole numbers after the application multiple, as the validation file does.
- Section H, order 1073, tier technical
- Excel: Inputs (reproduce builds): in_round_apps_after_pool
- Unit: flag; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [LG-025](#LG-025)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: reproduce only
- References: spec 0A B2; sw/config.py round_apps_after_pool; tests: 3; 6

<a id="IN-075"></a>

#### IN-075 `aba_509_by_cohort`: Public ABA 509 figures

Optional public ABA 509 figures per history cohort. Feed the report-only History 509 check.

- Client label: "ABA 509 figures by cohort" (proposed)
- Client definition: none
- Section H, order 1074, tier technical
- Excel: Python only
- Unit: list; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="IN-076"></a>

#### IN-076 `aba_509_by_cohort.first_year_class`: ABA 509 first-year class

Published ABA 509 count (first-year class) for one history cohort; compared with the cell data.

- Client label: "first-year class" (proposed)
- Client definition: none
- Section H, order 1075, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: count; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-142](#OUT-142)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-077"></a>

#### IN-077 `aba_509_by_cohort.without_score`: ABA 509 matriculants without a score

Published ABA 509 count (matriculants without a score) for one history cohort; compared with the cell data.

- Client label: "matriculants without a score" (proposed)
- Client definition: none
- Section H, order 1076, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: count; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-143](#OUT-143)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-078"></a>

#### IN-078 `aba_509_by_cohort.without_gpa`: ABA 509 matriculants without a GPA

Published ABA 509 count (matriculants without a GPA) for one history cohort; compared with the cell data.

- Client label: "matriculants without a GPA" (proposed)
- Client definition: none
- Section H, order 1077, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: count; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-144](#OUT-144)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-079"></a>

#### IN-079 `aba_509_by_cohort.score_p25`: ABA 509 score 25th percentile

Published 25th percentile of the score for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "score 25th percentile" (proposed)
- Client definition: none
- Section H, order 1078, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-145](#OUT-145)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-080"></a>

#### IN-080 `aba_509_by_cohort.score_p50`: ABA 509 score 50th percentile

Published 50th percentile of the score for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "score 50th percentile" (proposed)
- Client definition: none
- Section H, order 1079, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-146](#OUT-146)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-081"></a>

#### IN-081 `aba_509_by_cohort.score_p75`: ABA 509 score 75th percentile

Published 75th percentile of the score for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "score 75th percentile" (proposed)
- Client definition: none
- Section H, order 1080, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-147](#OUT-147)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-082"></a>

#### IN-082 `aba_509_by_cohort.gpa_p25`: ABA 509 GPA 25th percentile

Published 25th percentile of the GPA for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "gpa 25th percentile" (proposed)
- Client definition: none
- Section H, order 1081, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: GPA; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-148](#OUT-148)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-083"></a>

#### IN-083 `aba_509_by_cohort.gpa_p50`: ABA 509 GPA 50th percentile

Published 50th percentile of the GPA for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "gpa 50th percentile" (proposed)
- Client definition: none
- Section H, order 1082, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: GPA; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-149](#OUT-149)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-084"></a>

#### IN-084 `aba_509_by_cohort.gpa_p75`: ABA 509 GPA 75th percentile

Published 75th percentile of the GPA for one history cohort; the check asks whether it lies in the range the band shares allow.

- Client label: "gpa 75th percentile" (proposed)
- Client definition: none
- Section H, order 1083, tier technical
- Excel: History 509 block, column '<year> 509'
- Unit: GPA; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [OUT-150](#OUT-150)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0A B7; sw/config.py ABA_509_KEYS; tests: 3; 9

<a id="IN-085"></a>

#### IN-085 `hold_position_rows`: Hold median and percentile figures

Build setting. When true, every median and percentile figure on the Summary reads the hold text until the score basis is confirmed. Reproduce builds are never held.

- Client label: "hold_position_rows"
- Client definition: none
- Section H, order 1084, tier technical
- Excel: RunLog 'hold_position_rows'; not an Inputs cell
- Unit: flag; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-174](#OUT-174), [INT-024](#INT-024)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: R4-06; F-1; sw/contract.py is_held; tests: 10; 21; 27

<a id="IN-087"></a>

#### IN-087 `generator`: Synthetic generator parameters

Block in the synthetic config only: parameters of the stopgap cell-level generator (seeds, shares, logits, award shares, yield targets). Feeds synthetic cell data; provenance in docs/shape_targets.md.

- Client label: "synthetic generator parameters" (proposed)
- Client definition: none
- Section H, order 1085, tier technical
- Excel: Python only
- Unit: list; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 10; sw/synth_cells.py generate; docs/shape_targets.md; tests: 5

<a id="IN-088"></a>

#### IN-088 `test4`: Test 4 scenario ranges

Block in the synthetic config only: ranges from which test 4 draws one scenario per world, the draw count and the tolerance.

- Client label: "test 4 draw ranges" (proposed)
- Client definition: none
- Section H, order 1086, tier technical
- Excel: Python only
- Unit: list; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 11; sw/synth_cells.py scenario_draws; tests: 4

<a id="IN-139"></a>

#### IN-139 `client_reported_by_cohort`: Client-reported percentiles

Optional client-reported LSAT percentiles per history cohort (score_p10, p25, p50, p75, any subset), labeled client-reported (preliminary); report only, checked against the cell data as the 509 figures are (BR-9). Richmond's values go in the local config.

- Client label: "Client-reported percentiles by cohort" (proposed)
- Client definition: none
- Section H, order 1074.5, tier technical
- Excel: Python only
- Unit: list; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: [CK-048](#CK-048)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-9; sw/ledger.py client_reported_reconciliation; tests: 21; 32

<a id="IN-140"></a>

#### IN-140 `client_reported_by_cohort.score_p10`: Client-reported score 10th percentile

Client-reported 10th percentile of the score for one history cohort (preliminary); the check asks whether it lies in the range the band shares allow.

- Client label: "score 10th percentile, client-reported" (proposed)
- Client definition: none
- Section H, order 1078, tier technical
- Excel: History client-reported block, column '<year> reported'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-9; sw/config.py CLIENT_REPORTED_KEYS; tests: 21; 32

<a id="IN-141"></a>

#### IN-141 `client_reported_by_cohort.score_p25`: Client-reported score 25th percentile

Client-reported 25th percentile of the score for one history cohort (preliminary); the check asks whether it lies in the range the band shares allow.

- Client label: "score 25th percentile, client-reported" (proposed)
- Client definition: none
- Section H, order 1078, tier technical
- Excel: History client-reported block, column '<year> reported'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-9; sw/config.py CLIENT_REPORTED_KEYS; tests: 21; 32

<a id="IN-142"></a>

#### IN-142 `client_reported_by_cohort.score_p50`: Client-reported score 50th percentile

Client-reported 50th percentile of the score for one history cohort (preliminary); the check asks whether it lies in the range the band shares allow.

- Client label: "score 50th percentile, client-reported" (proposed)
- Client definition: none
- Section H, order 1078, tier technical
- Excel: History client-reported block, column '<year> reported'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-9; sw/config.py CLIENT_REPORTED_KEYS; tests: 21; 32

<a id="IN-143"></a>

#### IN-143 `client_reported_by_cohort.score_p75`: Client-reported score 75th percentile

Client-reported 75th percentile of the score for one history cohort (preliminary); the check asks whether it lies in the range the band shares allow.

- Client label: "score 75th percentile, client-reported" (proposed)
- Client definition: none
- Section H, order 1078, tier technical
- Excel: History client-reported block, column '<year> reported'
- Unit: score; dimensions: cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-9; sw/config.py CLIENT_REPORTED_KEYS; tests: 21; 32

<a id="layer-input-scenario"></a>

## Inputs: scenario levers

Fields of the scenario file and the Levers sheet.

<a id="IN-089"></a>

#### IN-089 `name`: Scenario name

Name of the scenario; Baseline is first. Heads every Ledger block and Summary column.

- Client label: "Scenario"
- Client definition: Name of the scenario; Baseline is first.
- Section H, order 1087, tier technical
- Excel: 'What-If'!A4 row, one column per scenario
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-001](#LG-001)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 scenario file; tests: 3; 9

<a id="IN-090"></a>

#### IN-090 `parent`: Parent scenario

Scenario a child inherits its levers from; Baseline has none. The incentive block and change counts compare with it. Echoed on Summary row 'parent'.

- Client label: "Built from (parent scenario)" (drafted, for review)
- Client definition: The scenario this one starts from; it inherits every setting it does not change.
- Section A, order 110, tier standard
- Excel: 'What-If'!A5 row, one column per scenario; echoed on Summary main block row 'parent'
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: [IN-134](#IN-134)
- Feeds: [OUT-065](#OUT-065), [OUT-067](#OUT-067), [OUT-068](#OUT-068), [OUT-069](#OUT-069), [OUT-074](#OUT-074), [OUT-132](#OUT-132), [OUT-133](#OUT-133), [OUT-134](#OUT-134)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 scenario file; tests: 8; 13

<a id="IN-091"></a>

#### IN-091 `description`: Scenario description

Optional short description of the scenario, one line of plain text with a length limit set in the build; shown on What-If and used by the Overview. A client build's descriptions are written with the client.

- Client label: "Description (optional; one line of plain text)" (drafted, for review)
- Client definition: A short plain description of the scenario, written with the client.
- Section H, order 1089, tier technical
- Excel: 'What-If'!A6 row, one column per scenario
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: Y; status: display only
- References: spec 0D item 7 (N4); sw/build.py check_description; tests: 8; 19; 32

<a id="IN-092"></a>

#### IN-092 `plan_year`: Plan year

Label. Shown on What-If and checked in the incentive validity list (a scenario that differs from its parent in plan year is not a valid incentive comparison); no calculation reads it. The Baseline tuition increase is set from cycle.plan_cycle at build time.

- Client label: "Plan year (label)" (drafted, for review)
- Client definition: The plan year the scenario is labeled with; no figure reads it.
- Section H, order 1090, tier technical
- Excel: 'What-If'!A7 row, one column per scenario
- Unit: year; dimensions: scenario
- Formula: input
- Fed by: [IN-006](#IN-006)
- Feeds: [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 2 scenario file; tests: 8; 19

<a id="IN-093"></a>

#### IN-093 `tuition_increase_pct`: Tuition increase

Percent increase from base-year tuition to the scenario's tuition. Baseline reads it from Inputs; a child inherits it. Echoed on Summary row 'Tuition increase'.

- Client label: "Tuition increase over the base year (%)" (drafted, for review)
- Client definition: Percent change from the base year's published tuition to the plan year's tuition.
- Section B, order 120, tier standard
- Excel: 'What-If'!A8 row, one column per scenario; echoed on Summary main block row 'Tuition increase'
- Unit: percent; dimensions: scenario
- Formula: input
- Fed by: [INT-021](#INT-021), [IN-072](#IN-072)
- Feeds: [LG-002](#LG-002), [LG-003](#LG-003), [OUT-074](#OUT-074), [CK-047](#CK-047)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 1; tests: 1; 8; 19

<a id="IN-094"></a>

#### IN-094 `award_scale_with_tuition`: Awards scale with tuition

When set, lever awards scale by 1 + p; otherwise they stay fixed in dollars (the full-tuition rung follows tuition either way).

- Client label: "Awards rise with tuition (1 = yes)" (drafted, for review)
- Client definition: When set, typed awards rise in step with tuition; otherwise they stay fixed in dollars.
- Section B, order 1092, tier standard
- Excel: 'What-If'!A9 row, one column per scenario
- Unit: flag; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-028](#LG-028), [LG-038](#LG-038), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 4; tests: 1; 19

<a id="IN-095"></a>

#### IN-095 `pool_multiplier`: Pool multiplier

Final complete applications at or above the pool threshold over the base year's. Scales upper-group applications; the pool strip replaces it with m.

- Client label: "Top-score applications as a multiple of the base year (1.0 = same as the base year)" (drafted, for review)
- Client definition: Final top-score applications as a multiple of the base year's.
- Section F, order 1093, tier standard
- Excel: 'What-If'!A10 row, one column per scenario
- Unit: multiplier; dimensions: scenario
- Formula: input
- Fed by: [IN-130](#IN-130)
- Feeds: [LG-025](#LG-025), [OUT-074](#OUT-074), [OUT-130](#OUT-130), [CK-046](#CK-046)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 2; App F 22; tests: 1; 15; 19

<a id="IN-096"></a>

#### IN-096 `specialty_usd`: Specialty aid

Lump-sum specialty aid for the scenario. Enters aid and ntr_y1.

- Client label: "Total specialty aid ($)" (drafted, for review)
- Client definition: Specialty aid for the scenario, as one total for the entering class.
- Section B, order 1094, tier standard
- Excel: 'What-If'!A11 row, one column per scenario
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: [IN-131](#IN-131)
- Feeds: [OUT-036](#OUT-036), [OUT-074](#OUT-074), [INT-034](#INT-034)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 8; App F 12; tests: 1; 19

<a id="IN-097"></a>

#### IN-097 `need_total`: Scenario need total

Scenario's need total; Baseline reads Inputs. A departure from the configured need total is a fixed dollar amount added to need aid.

- Client label: "Total need-based aid for this scenario (optional, $; blank = the Inputs total)" (drafted, for review)
- Client definition: Total need-based aid for the scenario; a change from the Inputs total is a fixed dollar amount that does not grow or shrink with the class.
- Section B, order 1095, tier standard
- Excel: 'What-If'!A12 row, one column per scenario
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: [IN-032](#IN-032), [IN-132](#IN-132)
- Feeds: [LG-005](#LG-005), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 7; R4-07; tests: 1; 19

<a id="IN-098"></a>

#### IN-098 `class_target`: Scenario class target

Class target for the scenario; Baseline reads Inputs. Feeds the band probability, break-evens and the class Checks rows. Echoed on Summary row 'Class target'.

- Client label: "Class target (students)" (drafted, for review)
- Client definition: The class size the scenario plans for.
- Section A, order 120, tier standard
- Excel: 'What-If'!A13 row, one column per scenario; echoed on Summary main block row 'Class target'
- Unit: count; dimensions: scenario
- Formula: input
- Fed by: [IN-027](#IN-027)
- Feeds: [OUT-012](#OUT-012), [OUT-074](#OUT-074), [OUT-097](#OUT-097), [OUT-111](#OUT-111), [CK-026](#CK-026), [CK-027](#CK-027), [CK-028](#CK-028), [CK-052](#CK-052)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 8; 16; 24

<a id="IN-099"></a>

#### IN-099 `class_cap`: Scenario class cap

Hard cap for the scenario; Baseline reads Inputs. Feeds P(class above cap) and the class-size table rows above the cap. Echoed on Summary row 'Class cap'.

- Client label: "Class cap (students)" (drafted, for review)
- Client definition: The largest class the school will enroll this cycle.
- Section A, order 130, tier standard
- Excel: 'What-If'!A14 row, one column per scenario; echoed on Summary main block row 'Class cap'
- Unit: count; dimensions: scenario
- Formula: input
- Fed by: [IN-026](#IN-026)
- Feeds: [OUT-011](#OUT-011), [OUT-074](#OUT-074), [CK-026](#CK-026), [CK-027](#CK-027)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 16; 19

<a id="IN-100"></a>

#### IN-100 `bonus_usd`: Incentive amount

Additional award dollars for eligible cells, capped at tuition. Creates the incentive column.

- Client label: "Incentive per eligible admitted student ($)" (drafted, for review)
- Client definition: Extra award dollars for each eligible admitted student.
- Section E, order 1098, tier standard
- Excel: 'What-If'!A17 row, one column per scenario
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-030](#LG-030), [LG-038](#LG-038), [CK-035](#CK-035)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 4; tests: 1; 12; 13

<a id="IN-101"></a>

#### IN-101 `bonus_scope`: Incentive scope

residency_out, segment or none: which cells are eligible for the incentive.

- Client label: "Who receives the incentive" (drafted, for review)
- Client definition: Out-of-state admits, the priority segment, or no one.
- Section E, order 1099, tier standard
- Excel: 'What-If'!A18 row, one column per scenario
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-024](#LG-024), [CK-035](#CK-035)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 4; tests: 12

<a id="IN-102"></a>

#### IN-102 `bonus_min_score`: Incentive minimum score

Optional score below which cells are not eligible; unscored cells are not eligible when it is set.

- Client label: "Incentive minimum score (optional)" (drafted, for review)
- Client definition: Applicants below this score do not receive the incentive.
- Section E, order 1100, tier standard
- Excel: 'What-If'!A19 row, one column per scenario
- Unit: score; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-024](#LG-024)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 4; tests: 12

<a id="IN-103"></a>

#### IN-103 `bonus_pool_usd`: Incentive dollar pool

Optional dollar pool. Only the informational 'bonus implied by a dollar pool' row reads it.

- Client label: "Incentive dollar pool (optional, informational, $)" (drafted, for review)
- Client definition: An optional dollar pool; only the informational per-student figure reads it.
- Section E, order 1101, tier standard
- Excel: 'What-If'!A20 row, one column per scenario
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [OUT-075](#OUT-075)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 3 incentive block; tests: 19

<a id="IN-104"></a>

#### IN-104 `segment`: Active segment

Segment active in the scenario; blank means the only configured segment. Sets which cells are in segment.

- Client label: "Priority segment for this scenario (optional; blank = the only one defined)" (drafted, for review)
- Client definition: The segment the scenario aims at.
- Section D, order 1102, tier standard
- Excel: 'What-If'!A21 row, one column per scenario
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-006](#LG-006), [OUT-074](#OUT-074), [CK-036](#CK-036), [CK-041](#CK-041)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; tests: 13; 17

<a id="IN-105"></a>

#### IN-105 `segment_pool_lift_pct`: Segment application lift

Percent lift in segment applications at all scores, after the pool multiplier.

- Client label: "Priority segment application growth over the base year (optional, %)" (drafted, for review)
- Client definition: Percent growth in priority-segment applications over the base year.
- Section D, order 1103, tier standard
- Excel: 'What-If'!A22 row, one column per scenario
- Unit: percent; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-025](#LG-025), [LG-039](#LG-039), [OUT-074](#OUT-074), [CK-035](#CK-035)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 2; tests: 1; 19

<a id="IN-106"></a>

#### IN-106 `segment_goal`: Segment goal

Optional goal for segment enrolled, rounded up; feeds P(segment enrolled at or above goal).

- Client label: "Priority segment goal (optional, students)" (drafted, for review)
- Client definition: The number of segment students aimed for.
- Section D, order 1104, tier standard
- Excel: 'What-If'!A23 row, one column per scenario
- Unit: count; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [OUT-060](#OUT-060), [OUT-063](#OUT-063), [CK-035](#CK-035)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 segment block; tests: 13

<a id="IN-107"></a>

#### IN-107 `yield_shift_pts`: Yield shift

Independent yield shift in points for every cell, unless an override applies.

- Client label: "Change in yield added to every group (percentage points)" (drafted, for review)
- Client definition: Percentage points added to every group's yield from the response assumption; a client-input assumption.
- Section F, order 1105, tier standard
- Excel: 'What-If'!A24 row, one column per scenario
- Unit: points; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-031](#LG-031), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; tests: 1; 8

<a id="IN-108"></a>

#### IN-108 `yield_shift_pts_in`: Yield shift, in-state

Replaces the global shift for in-state cells when set.

- Client label: "Change in yield, in-state (optional, percentage points; blank = the all-groups change)" (drafted, for review)
- Client definition: Replaces the change for in-state groups.
- Section F, order 1106, tier standard
- Excel: 'What-If'!A25 row, one column per scenario
- Unit: points; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-031](#LG-031), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; tests: 3; 8

<a id="IN-109"></a>

#### IN-109 `yield_shift_pts_out`: Yield shift, out-of-state

Replaces the global shift for out-of-state cells when set.

- Client label: "Change in yield, out-of-state (optional, percentage points; blank = the all-groups change)" (drafted, for review)
- Client definition: Replaces the change for out-of-state groups.
- Section F, order 1107, tier standard
- Excel: 'What-If'!A26 row, one column per scenario
- Unit: points; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-031](#LG-031), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; tests: 3; 8

<a id="IN-110"></a>

#### IN-110 `yield_shift_pts_segment`: Yield shift, segment

Replaces any other shift for segment cells when set.

- Client label: "Change in yield, priority segment (optional, percentage points; blank = the all-groups change)" (drafted, for review)
- Client definition: Replaces the change for priority-segment groups.
- Section F, order 1108, tier standard
- Excel: 'What-If'!A27 row, one column per scenario
- Unit: points; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-031](#LG-031), [OUT-074](#OUT-074)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 item 5; tests: 8; 19

<a id="IN-111"></a>

#### IN-111 `discount_target`: Scenario discount target

Optional discount-rate target for the scenario; Baseline reads Inputs. Echoed on Summary row 'Discount target'.

- Client label: "Discount rate target (optional)" (drafted, for review)
- Client definition: An optional discount-rate target for the scenario.
- Section B, order 250, tier standard
- Excel: 'What-If'!A28 row, one column per scenario; echoed on Summary main block row 'Discount target'
- Unit: ratio; dimensions: scenario
- Formula: input
- Fed by: [IN-037](#IN-037)
- Feeds: [OUT-050](#OUT-050)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3 discount row; tests: 19

<a id="IN-112"></a>

#### IN-112 `admit_rate`: Admit rate (lever)

Per-cell admit rate. Baseline takes the latest cohort's; a child inherits by formula unless overridden (scenario file: overrides.admit_rate). Multiplies applications into admits.

- Client label: "Admit rate" (drafted, for review)
- Client definition: Share of a group's applicants admitted.
- Section A, order 1110, tier standard
- Excel: What-If column 'admit_rate' (G, K, O, ...) from row 33
- Unit: rate; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [LG-026](#LG-026), [OUT-074](#OUT-074), [OUT-133](#OUT-133), [OUT-134](#OUT-134), [CK-046](#CK-046)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 3; App F 3; tests: 1; 8; 14

<a id="IN-113"></a>

#### IN-113 `award_usd`: Award (lever)

Per-cell lever award in dollars. Baseline takes the latest cohort's; a child inherits unless overridden (overrides.award_usd). Ignored while the full-tuition flag is set.

- Client label: "Award per admitted student in the group ($)" (drafted, for review)
- Client definition: The award every admitted student in this group receives in the scenario (one award per group).
- Section B, order 1111, tier standard
- Excel: What-If column 'award_usd' (H, L, P, ...) from row 33
- Unit: USD; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [LG-028](#LG-028), [LG-038](#LG-038), [OUT-074](#OUT-074), [OUT-084](#OUT-084), [OUT-132](#OUT-132), [OUT-134](#OUT-134), [OUT-135](#OUT-135), [CK-045](#CK-045)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 4; tests: 1; 18; 19

<a id="IN-114"></a>

#### IN-114 `full_tuition`: Full-tuition flag

Per-cell flag: while set the award equals the scenario tuition. Baseline sets it where the latest award is at or above base-year tuition; overrides.full_tuition changes it.

- Client label: "Full tuition (1 = yes)" (drafted, for review)
- Client definition: When set, the group's award is full tuition.
- Section B, order 1112, tier standard
- Excel: What-If column 'full_tuition (1/0)' (I, M, Q, ...) from row 33
- Unit: flag; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [LG-028](#LG-028), [LG-038](#LG-038), [OUT-074](#OUT-074), [OUT-084](#OUT-084), [OUT-132](#OUT-132), [OUT-134](#OUT-134), [OUT-135](#OUT-135), [CK-045](#CK-045)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2; spec 3 item 4; tests: 1; 18; 19

<a id="IN-144"></a>

#### IN-144 `class_range_lo`: Scenario acceptable class range, low end

Low end of the scenario's acceptable class range: the scenario file's class_range [lo, hi], inherited from the parent; Baseline reads Inputs (class.range). Live: the chances within and below the range read it (Summary, strips, class-size table, Checks); the trim target does not. Checks flags a range out of order, outside supported_range or not holding the class target (C2, PD1-03).

- Client label: "Lowest acceptable class (students)" (drafted, for review)
- Client definition: The smallest class the school counts as acceptable in this scenario; the chance the class lands within the range reads it.
- Section A, order 131, tier standard
- Excel: 'What-If'!A15 row, one column per scenario; echoed on Summary section A
- Unit: count; dimensions: scenario
- Formula: input
- Fed by: [IN-028](#IN-028)
- Feeds: [OUT-012](#OUT-012), [OUT-301](#OUT-301), [OUT-090](#OUT-090), [OUT-312](#OUT-312), [OUT-313](#OUT-313), [OUT-314](#OUT-314), [CK-026](#CK-026), [CK-052](#CK-052)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 32; 33

<a id="IN-145"></a>

#### IN-145 `class_range_hi`: Scenario acceptable class range, high end

High end of the scenario's acceptable class range: the scenario file's class_range [lo, hi], inherited from the parent; Baseline reads Inputs (class.range). Live: the chances within the range read it (Summary, strips, class-size table, Checks); the trim target does not. Checks flags a range out of order, outside supported_range or not holding the class target (C2, PD1-03).

- Client label: "Highest acceptable class (students)" (drafted, for review)
- Client definition: The largest class the school counts as acceptable in this scenario; the chance the class lands within the range reads it.
- Section A, order 132, tier standard
- Excel: 'What-If'!A16 row, one column per scenario; echoed on Summary section A
- Unit: count; dimensions: scenario
- Formula: input
- Fed by: [IN-028](#IN-028)
- Feeds: [OUT-012](#OUT-012), [OUT-090](#OUT-090), [CK-026](#CK-026), [CK-052](#CK-052)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 32; 33

<a id="layer-input-data"></a>

## Inputs: cell data

Columns of the cell data (cells.csv).

<a id="IN-115"></a>

#### IN-115 `cell_id`: Cell identifier

Unique id of a cell (residency, segment, score band, GPA class). Keys every per-cell row and the scenario overrides.

- Client label: "cell_id"
- Client definition: none
- Section H, order 1113, tier technical
- Excel: History!A (and every per-cell sheet, column A)
- Unit: text; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [LG-007](#LG-007)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-116"></a>

#### IN-116 `residency`: Residency

in or out, from the permanent address at application. Sets incentive scope, the residency totals and shift overrides.

- Client label: "residency"
- Client definition: none
- Section H, order 1114, tier technical
- Excel: History!B
- Unit: text; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [LG-008](#LG-008), [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [OUT-140](#OUT-140), [INT-052](#INT-052), [CK-034](#CK-034)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-117"></a>

#### IN-117 `segment`: Cell segment

Blank or the name of a configured segment within its residency. Marks segment membership.

- Client label: "segment"
- Client definition: none
- Section H, order 1115, tier technical
- Excel: History!C
- Unit: text; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [LG-009](#LG-009), [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [OUT-140](#OUT-140), [CK-034](#CK-034)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-118"></a>

#### IN-118 `score_lo`: Score band lower bound

Lower bound of the cell's score band; blank for unscored applicants. Sets score group, signs, trim order and positions.

- Client label: "score_lo (blank = unscored)"
- Client definition: none
- Section H, order 1116, tier technical
- Excel: History!D
- Unit: score; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [LG-010](#LG-010), [LG-012](#LG-012), [LG-014](#LG-014), [LG-015](#LG-015), [INT-001](#INT-001), [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144), [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [INT-052](#INT-052), [INT-060](#INT-060)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-119"></a>

#### IN-119 `gpa_class`: GPA class

hi, lo or blank. Sets the GPA sign, cell order and trim order.

- Client label: "gpa_class"
- Client definition: none
- Section H, order 1117, tier technical
- Excel: History!F
- Unit: text; dimensions: cell
- Formula: input
- Fed by: none
- Feeds: [LG-011](#LG-011), [LG-014](#LG-014), [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150), [INT-052](#INT-052), [INT-060](#INT-060)
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-120"></a>

#### IN-120 `cohort`: Cohort

Entering cohort of the row's counts; one of the history cohorts.

- Client label: "cohort (year)"
- Client definition: none
- Section H, order 1118, tier technical
- Excel: History panel column headers (one per history cohort)
- Unit: year; dimensions: cell x cohort
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-121"></a>

#### IN-121 `apps`: Applications

Complete applications in the cell and cohort. Base-cycle applications start the ledger.

- Client label: "Applications"
- Client definition: Complete applications by group and year.
- Section H, order 1119, tier technical
- Excel: History panel 'Applications' (H:J)
- Unit: count; dimensions: cell x cohort
- Formula: input
- Fed by: none
- Feeds: [LG-022](#LG-022), [OUT-137](#OUT-137), [OUT-140](#OUT-140)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-122"></a>

#### IN-122 `admits`: Admits

Offers of admission, waitlist admits included, counted in the cohort applied to. Give the latest admit rate and the pooling weights.

- Client label: "Admits"
- Client definition: Offers of admission by group and year.
- Section H, order 1120, tier technical
- Excel: History panel 'Admits' (L:N)
- Unit: count; dimensions: cell x cohort
- Formula: input
- Fed by: none
- Feeds: [INT-002](#INT-002), [INT-006](#INT-006), [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [INT-016](#INT-016), [INT-017](#INT-017), [OUT-137](#OUT-137), [OUT-139](#OUT-139), [OUT-140](#OUT-140), [INT-064](#INT-064), [CK-056](#CK-056)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-123"></a>

#### IN-123 `award_usd`: Award (history)

Average award in dollars in the cell and cohort. The latest is Baseline's award and a0; history awards give the observed range and the admits-weighted award.

- Client label: "Mean award per admitted student ($)"
- Client definition: Mean award per admitted student, by group and year.
- Section H, order 1121, tier technical
- Excel: History panel 'Award $' (T:V)
- Unit: USD; dimensions: cell x cohort
- Formula: input
- Fed by: none
- Feeds: [INT-004](#INT-004), [INT-006](#INT-006), [INT-016](#INT-016), [INT-017](#INT-017), [OUT-138](#OUT-138), [OUT-140](#OUT-140), [CK-031](#CK-031)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="IN-124"></a>

#### IN-124 `enrolled`: Enrolled (history)

Census enrollment in the cell and cohort. Gives the history yields that base yield pools.

- Client label: "Enrolled"
- Client definition: Enrolled students by group and year.
- Section H, order 1122, tier technical
- Excel: History panel 'Enrolled' (AF:AH)
- Unit: count; dimensions: cell x cohort
- Formula: input
- Fed by: none
- Feeds: [INT-003](#INT-003), [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [OUT-139](#OUT-139), [OUT-140](#OUT-140), [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144), [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150), [CK-031](#CK-031), [INT-064](#INT-064), [CK-056](#CK-056)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 2 cell data; App F 1 to 5; MR 3.1; sw/cells.py COLUMNS; tests: 1; 3; 11

<a id="layer-input-workbook"></a>

## Inputs: other workbook cells

Editable workbook cells that are not config keys or levers (the case selector and the Reproduce sheet).

<a id="IN-125"></a>

#### IN-125 `in_case_selector`: Case selector

Chooses which price-response case the Summary's 'Selected case' block shows. Display only.

- Client label: "Response case shown in the 'case chosen' rows (Low, Middle, High)" (drafted, for review)
- Client definition: Which of the three assumptions about how strongly admitted students respond to aid the 'case chosen on Inputs' rows display.
- Section A, order 1123, tier standard
- Excel: Inputs!B99 (in_case_selector)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: [OUT-001](#OUT-001)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: display only
- References: spec 6 Inputs; tests: 3

<a id="IN-126"></a>

#### IN-126 `loaded.yield`: Loaded yield

Yield loaded from the validation file for each cell and scenario. With the mode at Reproduce every Ledger's yield reads it (no response, shift, floor or cap).

- Client label: "yield"
- Client definition: none
- Section H, order 1124, tier technical
- Excel: Reproduce column 'yield' from row 13
- Unit: rate; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [LG-032](#LG-032)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-127"></a>

#### IN-127 `loaded.tuition`: Loaded tuition

Plan-year tuition loaded from the validation file. With the mode at Reproduce the Ledger tuition reads it.

- Client label: "tuition (loaded, plan year)"
- Client definition: none
- Section H, order 1125, tier technical
- Excel: Reproduce row 'tuition (loaded, plan year)'
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [LG-002](#LG-002), [CK-047](#CK-047)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-128"></a>

#### IN-128 `loaded.admit_rate`: Loaded admit rate

Admit rate loaded from the validation file; Checks compares the What-If admit rates with it.

- Client label: "admit_rate"
- Client definition: none
- Section H, order 1126, tier technical
- Excel: Reproduce column 'admit_rate' from row 13
- Unit: rate; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [CK-046](#CK-046)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-129"></a>

#### IN-129 `loaded.award_usd`: Loaded award

Award loaded from the validation file; Checks compares the resolved Middle awards with it.

- Client label: "award_usd"
- Client definition: none
- Section H, order 1127, tier technical
- Excel: Reproduce column 'award_usd' from row 13
- Unit: USD; dimensions: scenario x cell
- Formula: input
- Fed by: none
- Feeds: [CK-046](#CK-046)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-130"></a>

#### IN-130 `loaded.pool_multiplier`: Loaded pool multiplier

Pool multiplier read from the scenario description; Checks compares the What-If value with it.

- Client label: "pool multiplier"
- Client definition: none
- Section H, order 1128, tier technical
- Excel: Reproduce row 'pool multiplier'
- Unit: multiplier; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [IN-095](#IN-095), [CK-046](#CK-046)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-131"></a>

#### IN-131 `loaded.specialty_usd`: Loaded specialty aid

Specialty lump sum read from the validation file; becomes the scenario's specialty aid.

- Client label: "specialty_usd"
- Client definition: none
- Section H, order 1129, tier technical
- Excel: Reproduce row 'specialty_usd'
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [IN-096](#IN-096)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-132"></a>

#### IN-132 `loaded.need_total`: Loaded need total

Need total from config less any departure the file's need row shows; becomes the scenario's need total.

- Client label: "need_total"
- Client definition: none
- Section H, order 1130, tier technical
- Excel: Reproduce row 'need_total'
- Unit: USD; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [IN-097](#IN-097)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-133"></a>

#### IN-133 `loaded.sources`: Loaded-value source notes

Where each loaded scenario value came from (description, inheritance, need rule).

- Client label: "source notes"
- Client definition: none
- Section H, order 1131, tier technical
- Excel: Reproduce row 'source notes'
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-134"></a>

#### IN-134 `loaded.parent`: Loaded lineage

Parent scenario read from the description, or the previous scenario when none is named.

- Client label: "parent (loaded lineage)"
- Client definition: none
- Section H, order 1132, tier technical
- Excel: Reproduce row 'parent (loaded lineage)'
- Unit: text; dimensions: scenario
- Formula: input
- Fed by: none
- Feeds: [IN-090](#IN-090)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: reproduce only
- References: spec 9; spec 0A B; sw/reproduce.py loaded_specs, synthetic_loaded; tests: 3; 6

<a id="IN-135"></a>

#### IN-135 `in_chart_scenario`: Class-size chart scenario

Picks the scenario whose class-size table the class-size chart shows. Display only.

- Client label: "Scenario shown in the class-size chart" (drafted, for review)
- Client definition: Picks the scenario the class-size chart shows.
- Section F, order 905, tier standard
- Excel: Inputs (Display) (in_chart_scenario)
- Unit: text; dimensions: scalar
- Formula: input
- Fed by: none
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: Y; status: display only
- References: spec 0B CP-5 chart 5; tests: 3; 28

<a id="layer-ledger"></a>

## Ledger columns

Columns of Ledger_Low, Ledger_Middle and Ledger_High (one row per header; the three sheets share them).

<a id="LG-001"></a>

#### LG-001 `Scenario`: Scenario name (block header)

Name of the scenario whose columns follow, read from What-If.

- Client label: "Scenario"
- Client definition: Scenario named at the head of each block.
- Section H, order 1133, tier technical
- Excel: Ledger_Low/Middle/High row 3, first column of each scenario block
- Unit: text; dimensions: scenario x case
- Formula: = What-If scenario name
- Fed by: [IN-089](#IN-089)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-002"></a>

#### LG-002 `tuition`: Scenario tuition

First-year tuition T_s in the plan year. Caps every award, sets the full-tuition award and gross tuition, and enters the net tuition weight. Echoed on Summary row 'Tuition (plan year)'.

- Client label: "Tuition per student ($)"
- Client definition: Plan-year tuition the block uses.
- Section H, order 1134, tier technical
- Excel: Ledger_Low/Middle/High row 4 of each scenario block; echoed on Summary main block row 'Tuition (plan year)'
- Unit: USD; dimensions: scenario
- Formula: round_to(tuition_base x (1 + p_s / 100), tuition_rounding_usd); reproduce mode: loaded tuition
- Fed by: [IN-009](#IN-009), [IN-093](#IN-093), [IN-012](#IN-012), [IN-127](#IN-127), [IN-070](#IN-070)
- Feeds: [LG-028](#LG-028), [LG-030](#LG-030), [LG-037](#LG-037), [INT-018](#INT-018), [OUT-029](#OUT-029), [OUT-032](#OUT-032), [OUT-083](#OUT-083), [OUT-131](#OUT-131), [CK-023](#CK-023)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 0; 1; 3; 21

<a id="LG-003"></a>

#### LG-003 `increase %`: Tuition increase (block copy)

The scenario's tuition increase, copied for the award scaling and the tuition formula.

- Client label: "Tuition increase over the base year (%)"
- Client definition: Tuition increase the block uses.
- Section H, order 1135, tier technical
- Excel: Ledger_Low/Middle/High row 5 of each scenario block
- Unit: percent; dimensions: scenario
- Formula: = What-If tuition_increase_pct
- Fed by: [IN-093](#IN-093)
- Feeds: [LG-028](#LG-028), [OUT-085](#OUT-085)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-004"></a>

#### LG-004 `need rate`: Need rate per enrollee

Need aid per enrolled student; need aid scales with the class at this rate. Enters need aid and the net tuition weight.

- Client label: "Need-based aid per student ($)"
- Client definition: Need-based aid per student.
- Section H, order 1136, tier technical
- Excel: Ledger_Low/Middle/High row 6 of each scenario block
- Unit: USD; dimensions: scenario
- Formula: need.total / need.reference_class (reproduce mode: rounded to whole dollars)
- Fed by: [IN-032](#IN-032), [IN-033](#IN-033), [IN-070](#IN-070)
- Feeds: [LG-037](#LG-037), [OUT-035](#OUT-035), [OUT-076](#OUT-076)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 19

<a id="LG-005"></a>

#### LG-005 `need departure`: Need departure (fixed amount)

The scenario's need total minus the configured need total: a fixed dollar amount added to need aid, which does not scale with the class.

- Client label: "Change to total need-based aid (fixed $)"
- Client definition: A scenario's fixed change to total need-based aid.
- Section H, order 1137, tier technical
- Excel: Ledger_Low/Middle/High row 6, third column of each scenario block
- Unit: USD; dimensions: scenario
- Formula: need_total_s - need.total (0 when blank)
- Fed by: [IN-097](#IN-097), [IN-032](#IN-032)
- Feeds: [OUT-035](#OUT-035), [INT-034](#INT-034)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 19

<a id="LG-006"></a>

#### LG-006 `segment`: Active segment (block)

The scenario's active segment name; a blank lever means the only configured segment. The in-segment column compares each cell with it.

- Client label: "Priority segment"
- Client definition: The segment active in the block.
- Section H, order 1138, tier technical
- Excel: Ledger_Low/Middle/High row 7 of each scenario block
- Unit: text; dimensions: scenario
- Formula: IF(What-If segment blank, first configured segment, lever)
- Fed by: [IN-104](#IN-104), [IN-061](#IN-061)
- Feeds: [LG-023](#LG-023), [OUT-052](#OUT-052)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-007"></a>

#### LG-007 `cell_id`: Cell identifier

Cell id, in cell order. Copied from the cell data; the per-cell formulas read it.

- Client label: "cell_id"
- Client definition: none
- Section H, order 1139, tier technical
- Excel: Ledger_Low/Middle/High column A
- Unit: text; dimensions: cell
- Formula: copy of cell data
- Fed by: [IN-115](#IN-115)
- Feeds: none
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="LG-008"></a>

#### LG-008 `residency`: Residency

Cell residency. Copied from the cell data; the per-cell formulas read it.

- Client label: "residency"
- Client definition: none
- Section H, order 1140, tier technical
- Excel: Ledger_Low/Middle/High column B
- Unit: text; dimensions: cell
- Formula: copy of cell data
- Fed by: [IN-116](#IN-116)
- Feeds: [LG-024](#LG-024), [LG-031](#LG-031), [OUT-003](#OUT-003), [OUT-004](#OUT-004), [OUT-006](#OUT-006), [OUT-007](#OUT-007)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="LG-009"></a>

#### LG-009 `segment`: Cell segment

Cell segment ('(none)' outside every segment). Copied from the cell data; the per-cell formulas read it.

- Client label: "segment"
- Client definition: none
- Section H, order 1141, tier technical
- Excel: Ledger_Low/Middle/High column C
- Unit: text; dimensions: cell
- Formula: copy of cell data
- Fed by: [IN-117](#IN-117)
- Feeds: [LG-023](#LG-023)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="LG-010"></a>

#### LG-010 `score_lo (blank = unscored)`: Score band lower bound

Score band lower bound; blank when unscored. Copied from the cell data; the per-cell formulas read it.

- Client label: "score_lo (blank = unscored)"
- Client definition: none
- Section H, order 1142, tier technical
- Excel: Ledger_Low/Middle/High column D
- Unit: score; dimensions: cell
- Formula: copy of cell data
- Fed by: [IN-118](#IN-118)
- Feeds: [LG-024](#LG-024), [OUT-013](#OUT-013), [OUT-015](#OUT-015), [OUT-027](#OUT-027)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="LG-011"></a>

#### LG-011 `gpa_class`: GPA class

GPA class (hi, lo, blank). Copied from the cell data; the per-cell formulas read it.

- Client label: "gpa_class"
- Client definition: none
- Section H, order 1143, tier technical
- Excel: Ledger_Low/Middle/High column F
- Unit: text; dimensions: cell
- Formula: copy of cell data
- Fed by: [IN-119](#IN-119)
- Feeds: [OUT-016](#OUT-016), [OUT-018](#OUT-018)
- Role: input; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="LG-012"></a>

#### LG-012 `scored (1/0)`: Scored flag

1 when the cell has a score band, 0 when unscored. Unscored cells take sign 0 or -1 by the counting rule and are counted separately.

- Client label: "scored (1/0)"
- Client definition: none
- Section H, order 1144, tier technical
- Excel: Ledger_Low/Middle/High column E
- Unit: flag; dimensions: cell
- Formula: 1 if score_lo given, else 0
- Fed by: [IN-118](#IN-118)
- Feeds: [OUT-013](#OUT-013), [OUT-014](#OUT-014), [OUT-017](#OUT-017), [OUT-027](#OUT-027)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3; 22

<a id="LG-013"></a>

#### LG-013 `upper group (1/0)`: Upper score group flag

1 when the cell is at or above the pool threshold. Applies the pool multiplier and splits the pool strip.

- Client label: "upper group (1/0)"
- Client definition: none
- Section H, order 1145, tier technical
- Excel: Ledger_Low/Middle/High column G
- Unit: flag; dimensions: cell
- Formula: score_lo >= score.pool_threshold (unscored: 0)
- Fed by: [INT-001](#INT-001)
- Feeds: [LG-025](#LG-025), [INT-042](#INT-042), [INT-043](#INT-043), [INT-044](#INT-044), [INT-045](#INT-045), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048), [INT-049](#INT-049)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 15

<a id="LG-014"></a>

#### LG-014 `median sign {measure} {t}`: Median sign

Sign g of the cell for one median target: +1 at or above t, -1 below, 0 (or -1 under 'below') for unscored or blank-GPA cells. Every median margin and probability is a SUMPRODUCT over it.

- Client label: "median sign {measure} {t}"
- Client definition: none
- Section H, order 1146, tier technical
- Excel: Ledger_Low/Middle/High columns H onward, one per median target (score thresholds, then the GPA median)
- Unit: flag; dimensions: cell x target
- Formula: score: +1 if score_lo >= t, -1 if below; GPA: +1 hi, -1 lo; unscored or blank: 0 (excluded) or -1 (below)
- Fed by: [IN-118](#IN-118), [IN-119](#IN-119), [IN-020](#IN-020), [IN-024](#IN-024), [IN-025](#IN-025), [IN-023](#IN-023), [IN-073](#IN-073)
- Feeds: [OUT-019](#OUT-019), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [INT-028](#INT-028), [INT-029](#INT-029), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; sw/risk.py median_signs; tests: 2; 3; 22

<a id="LG-015"></a>

#### LG-015 `percentile sign q {q}, t {t}`: Percentile sign

Sign of the cell for one percentile target, as for the median at that target's t. Weighted q and -(1 - q) in the percentile margin and probability.

- Client label: "percentile sign q {q}, t {t}"
- Client definition: none
- Section H, order 1147, tier technical
- Excel: Ledger_Low/Middle/High columns after the median signs, one per percentile target
- Unit: flag; dimensions: cell x target
- Formula: +1 if score_lo >= t, -1 if below, unscored 0
- Fed by: [IN-118](#IN-118), [IN-019](#IN-019), [IN-025](#IN-025)
- Feeds: [OUT-022](#OUT-022), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [INT-028](#INT-028), [INT-029](#INT-029), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048), [INT-049](#INT-049)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0A A1; sw/risk.py median_signs; tests: 3; 22

<a id="LG-016"></a>

#### LG-016 `yield floor`: Yield floor (cell)

The cell's yield floor (upper or lower group value). The yield column clips at it.

- Client label: "yield floor"
- Client definition: none
- Section H, order 1148, tier technical
- Excel: Ledger_Low/Middle/High column after the signs
- Unit: rate; dimensions: cell
- Formula: = Response yield floor
- Fed by: [INT-014](#INT-014)
- Feeds: [LG-032](#LG-032), [OUT-096](#OUT-096)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-017"></a>

#### LG-017 `yield cap`: Yield cap (cell)

The cell's yield cap (upper or lower group value). The yield column clips at it; the yield strip counts cells where it would bind.

- Client label: "yield cap"
- Client definition: none
- Section H, order 1149, tier technical
- Excel: Ledger_Low/Middle/High column after yield floor
- Unit: rate; dimensions: cell
- Formula: = Response yield cap
- Fed by: [INT-015](#INT-015)
- Feeds: [LG-032](#LG-032), [OUT-096](#OUT-096)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-018"></a>

#### LG-018 `a0`: Base award (a0)

The cell's latest-cohort award, the point at which base yield is centered. The yield formula measures award changes from it.

- Client label: "a0"
- Client definition: none
- Section H, order 1150, tier technical
- Excel: Ledger_Low/Middle/High column after yield cap
- Unit: USD; dimensions: cell
- Formula: = Response a0
- Fed by: [INT-004](#INT-004)
- Feeds: [LG-032](#LG-032)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-019"></a>

#### LG-019 `y0 {case}`: Base yield (case)

The cell's base yield for the sheet's case, from partial pooling. Starting point of the yield formula.

- Client label: "y0 {case}"
- Client definition: none
- Section H, order 1151, tier technical
- Excel: Ledger_Low/Middle/High column after a0
- Unit: rate; dimensions: cell x case
- Formula: = Response y0 for the case
- Fed by: [INT-013](#INT-013)
- Feeds: [LG-032](#LG-032)
- Role: internal; response: Y; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-020"></a>

#### LG-020 `award low (observed)`: Observed award low

Lowest history award in the cell (cohorts with admits). Lower end of the observed range for the evidence label.

- Client label: "award low (observed)"
- Client definition: none
- Section H, order 1152, tier technical
- Excel: Ledger_Low/Middle/High column after y0
- Unit: USD; dimensions: cell
- Formula: = Response observed award low
- Fed by: [INT-016](#INT-016)
- Feeds: [LG-033](#LG-033)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-021"></a>

#### LG-021 `award high (observed)`: Observed award high

Highest history award in the cell. Upper end of the observed range for the evidence label.

- Client label: "award high (observed)"
- Client definition: none
- Section H, order 1153, tier technical
- Excel: Ledger_Low/Middle/High column after award low
- Unit: USD; dimensions: cell
- Formula: = Response observed award high
- Fed by: [INT-017](#INT-017)
- Feeds: [LG-033](#LG-033)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-022"></a>

#### LG-022 `applications (base cycle)`: Base-cycle applications

The cell's applications in the base year; the start of every scenario's applications.

- Client label: "Applications, base year"
- Client definition: Applications in the base year.
- Section H, order 1154, tier technical
- Excel: Ledger_Low/Middle/High column U
- Unit: count; dimensions: cell
- Formula: = History applications at base_cycle
- Fed by: [IN-121](#IN-121), [IN-005](#IN-005)
- Feeds: [LG-025](#LG-025), [LG-039](#LG-039)
- Role: input; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-023"></a>

#### LG-023 `in segment`: In active segment

1 when the cell belongs to the scenario's active segment. Applies the segment lift, segment incentive scope and segment shift, and selects the segment block's cells.

- Client label: "in segment"
- Client definition: none
- Section H, order 1155, tier technical
- Excel: Ledger_Low/Middle/High block column 1
- Unit: flag; dimensions: scenario x cell
- Formula: 1 if cell segment = active segment
- Fed by: [LG-009](#LG-009), [LG-006](#LG-006)
- Feeds: [LG-024](#LG-024), [LG-025](#LG-025), [LG-031](#LG-031), [LG-039](#LG-039), [OUT-053](#OUT-053), [OUT-054](#OUT-054), [OUT-055](#OUT-055), [OUT-057](#OUT-057), [OUT-058](#OUT-058), [OUT-059](#OUT-059), [OUT-061](#OUT-061), [OUT-062](#OUT-062), [OUT-063](#OUT-063), [INT-036](#INT-036), [INT-052](#INT-052), [CK-035](#CK-035)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 11; 17

<a id="LG-024"></a>

#### LG-024 `incentive eligible`: Incentive eligible

1 when the cell is in the incentive's scope and meets the minimum score. Only eligible cells receive the incentive.

- Client label: "incentive eligible"
- Client definition: none
- Section H, order 1156, tier technical
- Excel: Ledger_Low/Middle/High block column 2
- Unit: flag; dimensions: scenario x cell
- Formula: in scope (out-of-state, segment or none) x (score_lo >= bonus_min_score when set)
- Fed by: [IN-101](#IN-101), [IN-102](#IN-102), [LG-008](#LG-008), [LG-023](#LG-023), [LG-010](#LG-010)
- Feeds: [LG-030](#LG-030), [LG-038](#LG-038), [OUT-075](#OUT-075)
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 12

<a id="LG-025"></a>

#### LG-025 `applications`: Applications (scenario)

Scenario applications: base applications times the pool multiplier for upper-group cells, times the segment lift for segment cells. Multiplied by the admit rate to give admits.

- Client label: "Applications (projected)"
- Client definition: Applications under the scenario.
- Section H, order 1157, tier technical
- Excel: Ledger_Low/Middle/High block column 3
- Unit: count; dimensions: scenario x cell
- Formula: apps_base x (pool_multiplier if upper) x (1 + segment_pool_lift_pct / 100 x in_seg); reproduce: rounded when round_apps_after_pool
- Fed by: [LG-022](#LG-022), [LG-013](#LG-013), [IN-095](#IN-095), [IN-105](#IN-105), [LG-023](#LG-023), [IN-074](#IN-074)
- Feeds: [LG-027](#LG-027), [LG-040](#LG-040), [OUT-002](#OUT-002), [OUT-003](#OUT-003), [OUT-004](#OUT-004), [OUT-053](#OUT-053), [INT-057](#INT-057), [CK-021](#CK-021)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 6; 19

<a id="LG-026"></a>

#### LG-026 `admit rate`: Admit rate (scenario)

The scenario's admit rate for the cell, read from What-If.

- Client label: "Admit rate"
- Client definition: Share of applicants admitted.
- Section H, order 1158, tier technical
- Excel: Ledger_Low/Middle/High block column 4
- Unit: rate; dimensions: scenario x cell
- Formula: = What-If admit_rate
- Fed by: [IN-112](#IN-112)
- Feeds: [LG-027](#LG-027), [LG-039](#LG-039), [INT-053](#INT-053), [INT-057](#INT-057)
- Role: input; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-027"></a>

#### LG-027 `admits`: Admits (scenario)

Applications times admit rate (rounded when integer admits are set). Multiplied by yield to give expected enrolled; the yield strip and shrink path work on it.

- Client label: "Admitted students (projected)"
- Client definition: Offers of admission.
- Section H, order 1159, tier technical
- Excel: Ledger_Low/Middle/High block column 5
- Unit: count; dimensions: scenario x cell
- Formula: applications x admit rate (ROUND when integer_admits)
- Fed by: [LG-025](#LG-025), [LG-026](#LG-026), [IN-056](#IN-056)
- Feeds: [LG-034](#LG-034), [LG-040](#LG-040), [OUT-005](#OUT-005), [OUT-006](#OUT-006), [OUT-007](#OUT-007), [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-054](#OUT-054), [OUT-087](#OUT-087), [OUT-096](#OUT-096), [OUT-097](#OUT-097), [OUT-098](#OUT-098), [INT-025](#INT-025), [INT-037](#INT-037), [INT-053](#INT-053), [CK-021](#CK-021), [CK-022](#CK-022)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 6

<a id="LG-028"></a>

#### LG-028 `award base`: Award before incentive

Award before any incentive: tuition on a full-tuition cell, otherwise the lever award (scaled by 1 + p when awards scale), capped at tuition.

- Client label: "Award per student before the incentive ($)"
- Client definition: Award before any incentive.
- Section H, order 1160, tier technical
- Excel: Ledger_Low/Middle/High block column 6
- Unit: USD; dimensions: scenario x cell
- Formula: IF(full_tuition, T_s, MIN(award_usd x (1 + p if scaled), T_s))
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [IN-094](#IN-094), [LG-002](#LG-002), [LG-003](#LG-003)
- Feeds: [LG-029](#LG-029), [LG-030](#LG-030)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 19

<a id="LG-029"></a>

#### LG-029 `incentive`: Incentive (per enrollee)

Award after incentive minus award before it: the incentive actually paid per enrollee, less than the bonus where the tuition cap binds. Feeds incentive cost and the incentive block.

- Client label: "Incentive per student ($)"
- Client definition: Incentive added to the award.
- Section H, order 1161, tier technical
- Excel: Ledger_Low/Middle/High block column 7
- Unit: USD; dimensions: scenario x cell
- Formula: award - award base
- Fed by: [LG-030](#LG-030), [LG-028](#LG-028)
- Feeds: [LG-040](#LG-040), [OUT-034](#OUT-034), [OUT-065](#OUT-065), [OUT-067](#OUT-067), [OUT-068](#OUT-068), [OUT-069](#OUT-069), [OUT-073](#OUT-073)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 13; 19

<a id="LG-030"></a>

#### LG-030 `award`: Award (resolved)

The award the cell's students receive: award before incentive plus the bonus where eligible, capped at tuition. Feeds yield, merit, the net tuition weight and the award matrix.

- Client label: "Award per student after the incentive ($)"
- Client definition: Award after the incentive and the full-tuition flag.
- Section H, order 1162, tier technical
- Excel: Ledger_Low/Middle/High block column 8
- Unit: USD; dimensions: scenario x cell
- Formula: MIN(award base + bonus_usd x eligible, T_s)
- Fed by: [LG-028](#LG-028), [IN-100](#IN-100), [LG-024](#LG-024), [LG-002](#LG-002)
- Feeds: [LG-029](#LG-029), [LG-032](#LG-032), [LG-033](#LG-033), [LG-036](#LG-036), [LG-037](#LG-037), [OUT-029](#OUT-029), [OUT-030](#OUT-030), [OUT-057](#OUT-057), [OUT-065](#OUT-065), [OUT-067](#OUT-067), [OUT-068](#OUT-068), [OUT-069](#OUT-069), [OUT-136](#OUT-136), [OUT-154](#OUT-154), [CK-023](#CK-023), [CK-046](#CK-046)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 9; 19

<a id="LG-031"></a>

#### LG-031 `yield shift (pts)`: Yield shift applied

The yield shift that applies to the cell: segment override, else residency override, else the global shift. Overrides replace, not add.

- Client label: "Change in yield (percentage points)"
- Client definition: Change in yield, in points.
- Section H, order 1163, tier technical
- Excel: Ledger_Low/Middle/High block column 9
- Unit: points; dimensions: scenario x cell
- Formula: IF(in_seg and segment override set, segment, IF(residency override set, residency, global))
- Fed by: [IN-107](#IN-107), [IN-108](#IN-108), [IN-109](#IN-109), [IN-110](#IN-110), [LG-023](#LG-023), [LG-008](#LG-008)
- Feeds: [LG-032](#LG-032)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 8

<a id="LG-032"></a>

#### LG-032 `yield`: Yield

Enrollment probability per admit: base yield moved along the placeholder slope by the award change, clipped, shifted, clipped again. In reproduce mode, the loaded yield. Feeds expected enrolled and every variance.

- Client label: "Yield"
- Client definition: Share of admitted students who enroll.
- Section H, order 1164, tier technical
- Excel: Ledger_Low/Middle/High block column 10
- Unit: rate; dimensions: scenario x case x cell
- Formula: clip(clip(y0 + b/100 x (award - a0)/1000, floor, cap) + shift/100, floor, cap)
- Fed by: [LG-019](#LG-019), [IN-044](#IN-044), [IN-045](#IN-045), [IN-046](#IN-046), [LG-030](#LG-030), [LG-018](#LG-018), [LG-031](#LG-031), [LG-016](#LG-016), [LG-017](#LG-017), [IN-126](#IN-126), [IN-070](#IN-070)
- Feeds: [LG-034](#LG-034), [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-087](#OUT-087), [OUT-096](#OUT-096), [OUT-097](#OUT-097), [OUT-098](#OUT-098), [INT-025](#INT-025), [INT-037](#INT-037), [INT-042](#INT-042), [INT-043](#INT-043), [INT-044](#INT-044), [INT-045](#INT-045), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048), [INT-049](#INT-049), [INT-053](#INT-053), [CK-024](#CK-024)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 5; spec 4; MR 4.4, 5.2; sw/response.py yield_at; tests: 1; 3; 6; 19

<a id="LG-033"></a>

#### LG-033 `evidence`: Evidence label (cell)

observed when the award lies within the cell's observed award range plus the tolerance, else extrapolated. Describes how well the yield is known, never the award. Feeds the extrapolated share.

- Client label: "Evidence (observed or extrapolated)"
- Client definition: Whether the award lies within past awards.
- Section H, order 1165, tier technical
- Excel: Ledger_Low/Middle/High block column 11
- Unit: text; dimensions: scenario x cell
- Formula: observed if award_lo - tol <= award <= award_hi + tol, else extrapolated
- Fed by: [LG-030](#LG-030), [LG-020](#LG-020), [LG-021](#LG-021), [IN-058](#IN-058)
- Feeds: [OUT-051](#OUT-051)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 4; App F 24; sw/response.py evidence_labels; tests: 3; 19

<a id="LG-034"></a>

#### LG-034 `expected enrolled`: Expected enrolled (mu)

Admits times yield, unrounded: mu_c. Sums to the expected class; every closed-form mean and variance reads it.

- Client label: "Expected enrolled (mean)"
- Client definition: Admitted students times yield.
- Section H, order 1166, tier technical
- Excel: Ledger_Low/Middle/High block column 12
- Unit: count; dimensions: scenario x case x cell
- Formula: mu = admits x yield
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032)
- Feeds: [LG-035](#LG-035), [LG-040](#LG-040), [OUT-008](#OUT-008), [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-043](#OUT-043), [OUT-051](#OUT-051), [OUT-058](#OUT-058), [OUT-059](#OUT-059), [OUT-061](#OUT-061), [OUT-063](#OUT-063), [OUT-115](#OUT-115), [INT-026](#INT-026), [INT-028](#INT-028), [INT-029](#INT-029), [INT-035](#INT-035), [INT-036](#INT-036), [INT-055](#INT-055)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 6; spec 5; MR 3.2; tests: 1; 2; 3

<a id="LG-035"></a>

#### LG-035 `enrolled`: Enrolled

Expected enrolled, rounded when integer enrolled is set. Counts, money, margins and shares read it.

- Client label: "Enrolled (as counted)"
- Client definition: Students counted as enrolled.
- Section H, order 1167, tier technical
- Excel: Ledger_Low/Middle/High block column 13
- Unit: count; dimensions: scenario x case x cell
- Formula: mu (ROUND when integer_enrolled)
- Fed by: [LG-034](#LG-034), [IN-057](#IN-057)
- Feeds: [LG-036](#LG-036), [LG-040](#LG-040), [OUT-013](#OUT-013), [OUT-014](#OUT-014), [OUT-015](#OUT-015), [OUT-016](#OUT-016), [OUT-017](#OUT-017), [OUT-018](#OUT-018), [OUT-019](#OUT-019), [OUT-022](#OUT-022), [OUT-027](#OUT-027), [OUT-029](#OUT-029), [OUT-030](#OUT-030), [OUT-031](#OUT-031), [OUT-032](#OUT-032), [OUT-034](#OUT-034), [OUT-035](#OUT-035), [OUT-048](#OUT-048), [OUT-055](#OUT-055), [OUT-056](#OUT-056), [OUT-057](#OUT-057), [OUT-065](#OUT-065), [OUT-067](#OUT-067), [OUT-068](#OUT-068), [OUT-069](#OUT-069), [OUT-075](#OUT-075), [OUT-076](#OUT-076), [OUT-084](#OUT-084), [INT-060](#INT-060), [INT-062](#INT-062), [CK-020](#CK-020), [CK-022](#CK-022)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3; 6

<a id="LG-036"></a>

#### LG-036 `merit $`: Merit dollars (cell)

Enrolled times award: merit dollars in the cell. Sums to merit.

- Client label: "Total merit aid ($)"
- Client definition: Enrolled students times the award.
- Section H, order 1168, tier technical
- Excel: Ledger_Low/Middle/High block column 14
- Unit: USD; dimensions: scenario x case x cell
- Formula: enrolled x award
- Fed by: [LG-035](#LG-035), [LG-030](#LG-030)
- Feeds: [LG-040](#LG-040), [OUT-033](#OUT-033), [OUT-152](#OUT-152), [INT-060](#INT-060), [OUT-289](#OUT-289)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 1; 3

<a id="LG-037"></a>

#### LG-037 `net tuition weight`: Net tuition weight (w)

Net dollars per enrollee in the cell: tuition minus award minus the need rate. The NTR mean and variance, the incentive's NTR change and the pool strip's NTR read it.

- Client label: "net tuition weight"
- Client definition: none
- Section H, order 1169, tier technical
- Excel: Ledger_Low/Middle/High block column 15
- Unit: USD; dimensions: scenario x cell
- Formula: w_c = T_s - award - need_rate
- Fed by: [LG-002](#LG-002), [LG-030](#LG-030), [LG-004](#LG-004)
- Feeds: [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-043](#OUT-043), [OUT-065](#OUT-065), [OUT-067](#OUT-067), [OUT-068](#OUT-068), [OUT-069](#OUT-069), [OUT-087](#OUT-087), [OUT-098](#OUT-098), [INT-035](#INT-035), [INT-044](#INT-044), [INT-045](#INT-045)
- Role: internal; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 5 NTR; MR 6.5; tests: 1; 3; 19

<a id="LG-038"></a>

#### LG-038 `award at T(p)`: Award at what-if tuition

The award recomputed at tuition T(p) for each tuition grid value under the scenario's award rule. Feeds the tuition what-if.

- Client label: "award at T(p)"
- Client definition: none
- Section H, order 1170, tier technical
- Excel: Ledger_Middle block columns after net tuition weight, one per tuition grid value (rows 4 and 5 hold T(p) and p)
- Unit: USD; dimensions: scenario x cell x grid value
- Formula: MIN(IF(full_tuition, T(p), MIN(award_usd x (1 + p if scaled), T(p))) + bonus x eligible, T(p))
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [IN-094](#IN-094), [IN-053](#IN-053), [IN-100](#IN-100), [LG-024](#LG-024), [IN-009](#IN-009), [IN-012](#IN-012)
- Feeds: [OUT-076](#OUT-076)
- Role: internal; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 tuition what-if; sw/strip.py tuition; tests: 3; 15; 19

<a id="LG-039"></a>

#### LG-039 `admits at pool multiplier 1`: Admits at pool multiplier 1

Admits with every lever applied except the pool multiplier, which is set to 1. The pool strip splits these into below- and above-threshold parts.

- Client label: "admits at pool multiplier 1"
- Client definition: none
- Section H, order 1171, tier technical
- Excel: Ledger_Middle block, last column
- Unit: count; dimensions: scenario x cell
- Formula: apps_base x (1 + lift x in_seg) x admit rate
- Fed by: [LG-022](#LG-022), [IN-105](#IN-105), [LG-023](#LG-023), [LG-026](#LG-026), [IN-056](#IN-056)
- Feeds: [INT-042](#INT-042), [INT-043](#INT-043), [INT-044](#INT-044), [INT-045](#INT-045), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048), [INT-049](#INT-049)
- Role: internal; response: N; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 pool strip; sw/strip.py pool_strip; tests: 3; 15

<a id="LG-040"></a>

#### LG-040 `Total`: Ledger totals row

Sums of applications, admits, expected enrolled, enrolled and merit dollars, and the incentive cost, per scenario block. Checks compares it with the cell rows and the Summary.

- Client label: "Total"
- Client definition: Sum over the groups.
- Section H, order 1172, tier technical
- Excel: Ledger_Low/Middle/High totals row below the cells
- Unit: count; dimensions: scenario x case
- Formula: SUM over cells (incentive: SUMPRODUCT(enrolled, incentive))
- Fed by: [LG-025](#LG-025), [LG-027](#LG-027), [LG-034](#LG-034), [LG-035](#LG-035), [LG-036](#LG-036), [LG-029](#LG-029)
- Feeds: [CK-020](#CK-020), [CK-033](#CK-033)
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3; MR 4; sw/ledger.py evaluate; sw/workbook.py _ledger_block; tests: 3

<a id="layer-output"></a>

## Outputs

Summary figures and contract ranges, strips, class-size table, segment and incentive blocks, narratives, History, Levers counts, Distribution, RunLog and the label constants.

<a id="OUT-001"></a>

#### OUT-001 `q_selected`: Selected-case block

Expected class, ntr_y1 and P(median holds) at the first score threshold for the case chosen on Inputs, so a reader can flip between Low, Middle and High.

- Client label: "Results for the case chosen on Inputs" (drafted, for review)
- Client definition: Expected class, revenue and the first median chance for the case picked on the Inputs sheet.
- Section H, order 30, tier technical
- Excel: Summary rows 5 to 10 ('Selected case (Inputs case selector)'); figures 'Expected class', 'ntr_y1', 'P(median holds) {measure} {t}'
- Unit: count; dimensions: scenario
- Formula: INDEX of the class, ntr_y1 and median ranges by the case selector
- Fed by: [IN-125](#IN-125), [OUT-008](#OUT-008), [OUT-038](#OUT-038), [OUT-020](#OUT-020)
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 Inputs; sw/workbook.py sw_selected; tests: 3; 10

<a id="OUT-002"></a>

#### OUT-002 `apps_total`: Applications (total)

Scenario applications summed over cells. Shown on the Summary; nothing reads it.

- Client label: "Total applications (projected)"
- Client definition: Total complete applications the scenario projects, all applicants.
- Section A, order 140, tier standard
- Excel: Summary main block (Middle case) row 'Applications'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-025](#LG-025)
- Feeds: [OUT-302](#OUT-302)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-003"></a>

#### OUT-003 `apps_in`: Applications, in-state

Scenario applications from in-state cells. Shown on the Summary; nothing reads it.

- Client label: "Total applications, in-state (projected)"
- Client definition: Total complete applications the scenario projects from in-state applicants.
- Section A, order 150, tier standard
- Excel: Summary main block (Middle case) row 'Applications, in-state'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-025](#LG-025), [LG-008](#LG-008)
- Feeds: none
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-004"></a>

#### OUT-004 `apps_out`: Applications, out-of-state

Scenario applications from out-of-state cells. Shown on the Summary; nothing reads it.

- Client label: "Total applications, out-of-state (projected)"
- Client definition: Total complete applications the scenario projects from out-of-state applicants.
- Section A, order 160, tier standard
- Excel: Summary main block (Middle case) row 'Applications, out-of-state'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-025](#LG-025), [LG-008](#LG-008)
- Feeds: none
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-005"></a>

#### OUT-005 `admits_total`: Admits (total)

Scenario admits summed over cells. Shown on the Summary; nothing reads it.

- Client label: "Total admitted students (projected)" (drafted, for review)
- Client definition: Total offers of admission: projected applications times the scenario's admit rates.
- Section A, order 170, tier standard
- Excel: Summary main block (Middle case) row 'Admits'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-027](#LG-027)
- Feeds: [OUT-302](#OUT-302)
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-006"></a>

#### OUT-006 `admits_in`: Admits, in-state

Scenario admits from in-state cells. Shown on the Summary; nothing reads it.

- Client label: "Total admitted students, in-state (projected)" (drafted, for review)
- Client definition: Total offers of admission to in-state applicants.
- Section A, order 180, tier standard
- Excel: Summary main block (Middle case) row 'Admits, in-state'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-027](#LG-027), [LG-008](#LG-008)
- Feeds: none
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-007"></a>

#### OUT-007 `admits_out`: Admits, out-of-state

Scenario admits from out-of-state cells. Shown on the Summary; nothing reads it.

- Client label: "Total admitted students, out-of-state (projected)" (drafted, for review)
- Client definition: Total offers of admission to out-of-state applicants.
- Section A, order 190, tier standard
- Excel: Summary main block (Middle case) row 'Admits, out-of-state'
- Unit: count; dimensions: scenario x case
- Formula: SUM (or SUMPRODUCT by residency) of the Ledger column
- Fed by: [LG-027](#LG-027), [LG-008](#LG-008)
- Feeds: none
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 19

<a id="OUT-008"></a>

#### OUT-008 `class_mean`: Expected class

Expected entering class M: the sum of expected enrolled over cells. The center of every class probability and range, the class break-evens and the shrink path.

- Client label: "Expected class (mean, students)" (drafted, for review)
- Client definition: The mean number of entering students the scenario enrolls, averaged over enrollment chance and year-to-year variation, in the middle case of aid responsiveness.
- Section A, order 10, tier headline
- Excel: Summary main block (Middle case) row 'Expected class'; Low and High rows in the 'Low and High price-response cases' block; named range SUM_CLASS_MEAN
- Unit: count; dimensions: scenario x case
- Formula: M = sum_c mu_c
- Fed by: [LG-034](#LG-034)
- Feeds: [OUT-001](#OUT-001), [OUT-011](#OUT-011), [OUT-012](#OUT-012), [OUT-131](#OUT-131), [CK-026](#CK-026), [CK-033](#CK-033)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 5; App F 4; MR 6.2; sw/risk.py class_dist; tests: 1; 2; 3; 9

<a id="OUT-009"></a>

#### OUT-009 `class_lo90`: Class, 90% range low

Lower end of the 90% outcome range for the class (enrollment noise and year-level variation), clipped at zero.

- Client label: "Class size, likely range (90%): low end" (drafted, for review)
- Client definition: The class is larger than this number in about nine years in ten.
- Section A, order 20, tier headline
- Excel: Summary main block (Middle case) row 'Class, 90% outcome range: low'; named range SUM_CLASS_LO90
- Unit: count; dimensions: scenario x case
- Formula: MAX(0, M - 1.645 sqrt(V))
- Fed by: [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [INT-026](#INT-026), [INT-038](#INT-038)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5; MR 6.2; sw/risk.py class_dist; tests: 2; 3; 9; 19

<a id="OUT-010"></a>

#### OUT-010 `class_hi90`: Class, 90% range high

Upper end of the 90% outcome range for the class.

- Client label: "Class size, likely range (90%): high end" (drafted, for review)
- Client definition: The class is smaller than this number in about nine years in ten.
- Section A, order 30, tier headline
- Excel: Summary main block (Middle case) row 'Class, 90% outcome range: high'; named range SUM_CLASS_HI90
- Unit: count; dimensions: scenario x case
- Formula: M + 1.645 sqrt(V)
- Fed by: [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [INT-026](#INT-026), [INT-038](#INT-038)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5; MR 6.2; sw/risk.py class_dist; tests: 2; 3; 9; 19

<a id="OUT-011"></a>

#### OUT-011 `p_class_over_cap`: Probability the class exceeds the cap

Probability the enrolled class is above the cap, by the normal approximation with a continuity correction.

- Client label: "Chance the class exceeds the cap" (drafted, for review)
- Client definition: How likely the entering class is to be larger than the class cap.
- Section A, order 40, tier headline
- Excel: Summary main block (Middle case) row 'P(class above cap)'; named range SUM_P_CLASS_OVER_CAP
- Unit: probability; dimensions: scenario x case
- Formula: 1 - Phi((cap + 0.5 - M) / sqrt(V))
- Fed by: [OUT-008](#OUT-008), [INT-026](#INT-026), [IN-099](#IN-099), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5; MR 6.2; sw/risk.py class_probs; tests: 2; 3; 4; 9

<a id="OUT-012"></a>

#### OUT-012 `p_class_in_band`: Probability the class lands in the target band

P(lo <= class <= hi) over the scenario's acceptable range (its What-If cells; Baseline reads the configured range), continuity-corrected; the named range keeps its name. The label shows the range when every scenario has the same one at build, else 'set per scenario'.

- Client label: "Chance the class lands within the acceptable range" (drafted, for review)
- Client definition: How likely the entering class is to fall within the scenario's acceptable class range (Inputs for Baseline; each scenario may set its own on the What-If sheet).
- Section A, order 50, tier headline
- Excel: Summary section A (Middle case); named range SUM_P_CLASS_IN_BAND (rows cases, columns scenarios)
- Unit: probability; dimensions: scenario x case
- Formula: NORMSDIST((hi + 0.5 - M)/sd) - NORMSDIST((lo - 0.5 - M)/sd)
- Fed by: [OUT-008](#OUT-008), [INT-026](#INT-026), [IN-098](#IN-098), [IN-028](#IN-028), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177), [IN-144](#IN-144), [IN-145](#IN-145)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 0D BR-1; App F 7; sw/risk.py cf_class; spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 2; 3; 9; 34

<a id="OUT-301"></a>

#### OUT-301 `p_class_below_range`: P(class below the range floor)

P(class < lo) = NORMSDIST((lo - 0.5 - M)/sd), beside P(class > cap) wherever it appears (N7).

- Client label: "Chance the class falls below the acceptable range" (drafted, for review)
- Client definition: How likely the entering class is to be smaller than the low end of the scenario's acceptable range.
- Section A, order 45, tier headline
- Excel: Summary section A (Middle case); named range SUM_P_CLASS_BELOW_RANGE (rows cases, columns scenarios)
- Unit: probability; dimensions: scenario x case
- Formula: NORMSDIST((lo - 0.5 - M)/sd)
- Fed by: [IN-028](#IN-028), [IN-144](#IN-144)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 0D item 4 (N7); App F 7; sw/risk.py cf_class; spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 9; 32; 34

<a id="OUT-302"></a>

#### OUT-302 `admit_rate_projected`: Projected admit rate

Total projected admits / total projected applications, all cells, per scenario (a ratio of expected values). No constraint and no Check. Standard on Summary, headline on the Overview.

- Client label: "Projected admit rate (total projected admitted students / total projected applications)" (drafted, for review)
- Client definition: Total projected admitted students divided by total projected applications, all groups; a readout, not a limit.
- Section A, order 70, tier standard
- Excel: Summary section A (Middle case); Overview; named range SUM_ADMIT_RATE_PROJECTED (rows cases, columns scenarios)
- Unit: ratio; dimensions: scenario x case
- Formula: SUM(admits) / SUM(apps)
- Fed by: [OUT-002](#OUT-002), [OUT-005](#OUT-005)
- Feeds: none
- Role: primary; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0D BR-6; App F 28; sw/ledger.py kpis; tests: 3; 9; 32

<a id="OUT-013"></a>

#### OUT-013 `enrolled_at_or_above`: Enrolled at or above a score

Expected enrolled with a score at or above each threshold (every median threshold, the pool threshold and the floor). Held when t is a median or percentile threshold and the hold is on.

- Client label: "Students enrolled with {measure} {t} or higher (mean)" (drafted, for review)
- Client definition: Mean number of entering students with a score at or above this value.
- Section C, order 130, tier standard
- Excel: Summary main block (Middle case) rows 'Enrolled at or above {measure} {t}'
- Unit: count; dimensions: scenario x case x threshold
- Formula: SUMPRODUCT((scored)*(score_lo >= t)*enrolled)
- Fed by: [LG-035](#LG-035), [LG-010](#LG-010), [LG-012](#LG-012), [INT-023](#INT-023), [INT-024](#INT-024)
- Feeds: [OUT-014](#OUT-014)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 KPIs; sw/ledger.py kpis; tests: 3; 6; 27

<a id="OUT-014"></a>

#### OUT-014 `share_at_or_above_t`: Share at or above a score

Expected enrolled at or above t over expected enrolled with a score (a ratio of expected values).

- Client label: "Share of scored students at {measure} {t} or higher" (drafted, for review)
- Client definition: Expected students at or above this score as a share of expected students who have a score.
- Section C, order 140, tier standard
- Excel: Summary main block (Middle case) rows 'Share at or above {measure} {t} (of enrolled with a score)'; named range SUM_SHARE_AT_OR_ABOVE_T
- Unit: ratio; dimensions: scenario x case x threshold
- Formula: enrolled at or above t / enrolled with a score
- Fed by: [OUT-013](#OUT-013), [LG-035](#LG-035), [LG-012](#LG-012), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 KPIs; App F 10; MR 4.6; sw/ledger.py kpis; tests: 3; 9; 14; 27

<a id="OUT-015"></a>

#### OUT-015 `enrolled_below_floor`: Enrolled below the score floor

Expected enrolled with a score below the floor. Also in the projected-outcome narrative. Held when the floor is a held threshold.

- Client label: "Students enrolled below the score floor, {measure} {t} (mean)" (drafted, for review)
- Client definition: Mean number of entering students with a score below the score floor set on Inputs.
- Section C, order 160, tier standard
- Excel: Summary main block (Middle case) row 'Enrolled below {measure} floor'
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((scored)*(score_lo < floor)*enrolled)
- Fed by: [LG-035](#LG-035), [LG-010](#LG-010), [IN-016](#IN-016), [INT-024](#INT-024)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 KPIs; F-1; sw/ledger.py kpis; tests: 3; 6; 27

<a id="OUT-016"></a>

#### OUT-016 `enrolled_gpa_hi`: Enrolled with high GPA

Expected enrolled in cells with GPA class hi. Held when the GPA boundary is the GPA median threshold and the hold is on.

- Client label: "Students enrolled with a GPA of {gpa} or higher (mean)" (drafted, for review)
- Client definition: Mean number of entering students in the higher GPA group.
- Section C, order 150, tier standard
- Excel: Summary main block (Middle case) row 'Enrolled with GPA class hi'
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((gpa_class = hi)*enrolled)
- Fed by: [LG-035](#LG-035), [LG-011](#LG-011), [INT-024](#INT-024)
- Feeds: none
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 KPIs; F-1; sw/ledger.py kpis; tests: 3; 6; 27

<a id="OUT-017"></a>

#### OUT-017 `unscored_count`: Unscored enrolled

Expected enrolled without a score. Under the default counting rule they are outside both sides of every score margin and reported here instead.

- Client label: "Students enrolled with no {measure} (mean)" (drafted, for review)
- Client definition: Mean number of entering students with no score; they are left out of the score figures and counted here.
- Section C, order 170, tier standard
- Excel: Summary main block (Middle case) row 'Unscored enrolled (outside the score margins)'; named range SUM_UNSCORED_COUNT
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((scored = 0)*enrolled)
- Fed by: [LG-035](#LG-035), [LG-012](#LG-012)
- Feeds: none
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; App F 8; sw/ledger.py kpis; tests: 3; 9

<a id="OUT-018"></a>

#### OUT-018 `gpa_blank_count`: Blank-GPA enrolled

Expected enrolled without a GPA; outside the GPA margin under the default counting rule.

- Client label: "Students enrolled without a GPA (mean)" (drafted, for review)
- Client definition: Mean number of entering students with no GPA; they are left out of the GPA figures and counted here.
- Section C, order 180, tier standard
- Excel: Summary main block (Middle case) row 'Blank-GPA enrolled (outside the GPA margin)'
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((gpa_class = blank)*enrolled)
- Fed by: [LG-035](#LG-035), [LG-011](#LG-011)
- Feeds: none
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; sw/ledger.py kpis; tests: 3

<a id="OUT-019"></a>

#### OUT-019 `margin_t`: Net margin above median

Enrolled with a score at or above t minus enrolled below t (unscored in neither term). The median holds while it is zero or more. One row per median target, score and GPA.

- Client label: "Net margin above median (at {t})" (drafted, for review)
- Client definition: The headcount buffer protecting a median {measure} of {t}: students at or above {t} minus students below it, as a mean over likely outcomes. A positive figure such as +12 means the class could take about 12 more students below {t} and keep a median of {t}; a negative figure such as -5 means it needs about 5 more students at or above {t}, or 5 fewer below it.
- Section C, order 110, tier standard
- Excel: Summary main block (Middle case) rows 'Median margin, {measure} {t}'; named range SUM_MARGIN_T
- Unit: count; dimensions: scenario x case x threshold
- Formula: m = sum_c g_c x enrolled_c
- Fed by: [LG-014](#LG-014), [LG-035](#LG-035), [INT-024](#INT-024)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 5; App F 9; MR 4.6, 6.3; sw/risk.py median; tests: 1; 3; 9; 22; 27

<a id="OUT-020"></a>

#### OUT-020 `p_median_t`: Probability the median holds

Probability the median of scored enrollees is at or above t (inclusive tie rule), by the normal approximation with the shock correlation from Inputs.

- Client label: "Chance the median **{measure} is {t} or higher**" (drafted, for review)
- Client definition: How likely the entering class's median {measure} (the middle {measure} of students who have one) is to be at or above {t}.
- Section C, order 10, tier headline
- Excel: Summary main block (Middle case) rows 'P(median holds), {measure} {t}'; Low and High rows in the 'Low and High price-response cases' block; named range SUM_P_MEDIAN_T
- Unit: probability; dimensions: scenario x case x threshold
- Formula: 1 - Phi((-0.5 - (G+ - G-)) / sqrt(V_m))
- Fed by: [LG-014](#LG-014), [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [INT-028](#INT-028), [INT-029](#INT-029), [INT-031](#INT-031), [IN-043](#IN-043), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177), [INT-024](#INT-024)
- Feeds: [OUT-001](#OUT-001), [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 5; App F 9; MR 6.3; sw/risk.py median; tests: 2; 3; 4; 9; 27

<a id="OUT-021"></a>

#### OUT-021 `p_median_t_rho05`: Probability the median holds, rho 0.5

The same probability with the shock correlation fixed at 0.5: a sensitivity line for high-score and other admits' yields moving differently.

- Client label: "Chance the median **{measure} is {t} or higher**, if high- and lower-scoring admits' yields move differently (sensitivity)" (drafted, for review)
- Client definition: The same chance when the yields of students above and below the target vary less in step from year to year.
- Section C, order 310, tier technical
- Excel: Summary main block (Middle case) rows 'P(median holds), {measure} {t}, rho 0.5: ...'; named range SUM_P_MEDIAN_T_RHO05
- Unit: probability; dimensions: scenario x case x threshold
- Formula: as p_median_t with rho = 0.5
- Fed by: [LG-014](#LG-014), [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [INT-028](#INT-028), [INT-029](#INT-029), [INT-031](#INT-031), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177), [INT-024](#INT-024)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 5; MR 6.3; sw/risk.py median; tests: 2; 3; 4; 9; 19; 27

<a id="OUT-022"></a>

#### OUT-022 `margin_q_t`: Net margin at the percentile

q times scored enrollees minus enrollees below t: how many below-t enrollees could replace at-or-above-t enrollees at the same class size. Percentile targets other than the median only.

- Client label: "Net margin at the {ordinal} percentile (at {t})" (drafted, for review)
- Client definition: How many more students below {t} the class could take, in place of students at or above {t}, before its {ordinal} percentile {measure} falls below {t} (mean over likely outcomes); a negative figure is how many would have to be replaced.
- Section C, order 120, tier standard
- Excel: Summary main block (Middle case) rows '{ordinal} percentile (q {q}) at or above {measure} {t}: margin (swaps: ...)'; named range SUM_MARGIN_Q_T
- Unit: count; dimensions: scenario x case x target
- Formula: q x N_scored - G- = q x sum_above enrolled - (1 - q) x sum_below enrolled
- Fed by: [LG-015](#LG-015), [LG-035](#LG-035), [IN-018](#IN-018), [INT-024](#INT-024)
- Feeds: none
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; App F 26; MR 4.6; sw/risk.py pct; tests: 3; 9; 22; 27

<a id="OUT-023"></a>

#### OUT-023 `p_pct_q_t`: Probability the percentile target holds

Probability that at most a share q of scored enrollees score below t, by the normal approximation with the lattice continuity correction.

- Client label: "Chance the {ordinal} percentile **{measure} is {t} or higher**" (drafted, for review)
- Client definition: How likely the percentile target is to hold: no more than the target share of students with a {measure} fall below {t}.
- Section C, order 20, tier headline
- Excel: Summary main block (Middle case) rows 'P({ordinal} percentile (q {q}) at or above {measure} {t})'; Low and High rows in the 'Low and High price-response cases' block; named range SUM_P_PCT_Q_T
- Unit: probability; dimensions: scenario x case x target
- Formula: 1 - Phi((-1/(2n) - E[M_q]) / sqrt(V_q))
- Fed by: [LG-015](#LG-015), [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [IN-018](#IN-018), [INT-032](#INT-032), [INT-033](#INT-033), [INT-022](#INT-022), [IN-043](#IN-043), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177), [INT-024](#INT-024)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; App F 26; MR 6.4; sw/risk.py pct; tests: 2; 3; 4; 9; 22; 27

<a id="OUT-024"></a>

#### OUT-024 `p_pct_q_t_rho05`: Probability the percentile target holds, rho 0.5

The percentile probability with the shock correlation fixed at 0.5.

- Client label: "Chance the {ordinal} percentile **{measure} is {t} or higher**, if high- and lower-scoring admits' yields move differently (sensitivity)" (drafted, for review)
- Client definition: The same chance when the yields of students above and below the target vary less in step from year to year.
- Section C, order 320, tier technical
- Excel: Summary main block (Middle case) rows 'P(...), rho 0.5: ...'; named range SUM_P_PCT_Q_T_RHO05
- Unit: probability; dimensions: scenario x case x target
- Formula: as p_pct_q_t with rho = 0.5
- Fed by: [LG-015](#LG-015), [LG-034](#LG-034), [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065), [IN-018](#IN-018), [INT-032](#INT-032), [INT-033](#INT-033), [INT-022](#INT-022), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177), [INT-024](#INT-024)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; MR 6.4; sw/risk.py pct; tests: 2; 3; 9; 22; 27

<a id="OUT-025"></a>

#### OUT-025 `pct_expected_below`: Expected enrolled below a percentile threshold

Expected scored enrollees below t (G-). Fewer than 20 marks the percentile probability approximate.

- Client label: "{ordinal} percentile target at {measure} {t}: expected students below the target score" (drafted, for review)
- Client definition: Mean number of students with a score below the target score.
- Section C, order 330, tier technical
- Excel: Summary main block (Middle case) rows '...: expected enrolled below t'
- Unit: count; dimensions: scenario x case x target
- Formula: G- = SUMPRODUCT((sign = -1) x mu)
- Fed by: [INT-029](#INT-029), [INT-024](#INT-024)
- Feeds: [OUT-026](#OUT-026)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; sw/risk.py pct; tests: 3; 22; 27

<a id="OUT-026"></a>

#### OUT-026 `pct_approximate`: Percentile approximation flag

Shows the approximation text when fewer than 20 enrollees are expected below t; blank otherwise.

- Client label: "{ordinal} percentile target at {measure} {t}: approximation flag" (drafted, for review)
- Client definition: Marks a target with so few students below it that the chance is approximate.
- Section C, order 340, tier technical
- Excel: Summary main block (Middle case) rows '...: approximation flag'
- Unit: text; dimensions: scenario x case x target
- Formula: IF(G- < 20, approximation text, blank)
- Fed by: [OUT-025](#OUT-025), [INT-039](#INT-039), [OUT-194](#OUT-194), [INT-024](#INT-024)
- Feeds: none
- Role: display; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; sw/risk.py PCT_APPROX_BELOW; tests: 3; 22; 27

<a id="OUT-027"></a>

#### OUT-027 `pct_band_q`: Spread band lower bound

For q = 0.25 and 0.75 (Middle case), the largest band lower bound with at most a share q of scored enrollees below it: the band the percentile most likely falls in, not a score.

- Client label: "Band where the {ordinal} percentile {measure} is likely to fall: lower bound" (drafted, for review)
- Client definition: The lower bound of that band, as a number.
- Section C, order 350, tier technical
- Excel: Summary rows 'Spread: {ordinal} percentile band, lower bound (band, not a score)'; named range SUM_PCT_BAND_Q
- Unit: score; dimensions: scenario x q
- Formula: MAX over bands b of (b if share below b <= q)
- Fed by: [LG-035](#LG-035), [LG-010](#LG-010), [LG-012](#LG-012), [IN-014](#IN-014), [INT-041](#INT-041), [IN-025](#IN-025), [INT-024](#INT-024)
- Feeds: [OUT-028](#OUT-028)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; MR 6.4; sw/risk.py pct_band; tests: 3; 9; 22; 27

<a id="OUT-028"></a>

#### OUT-028 `_range_text`: Spread band (text)

The spread band as text: 'low-high' for a middle band, the single score for a band one point wide, 'low or higher' for the top band, 'below next' for the lowest band.

- Client label: "Band where the {ordinal} percentile {measure} is likely to fall" (drafted, for review)
- Client definition: The score band that holds the class's percentile in the middle case, printed from its lowest to its highest score, or as that single score when the band is one point wide.
- Section C, order 190, tier standard
- Excel: Summary rows 'Spread: {ordinal} percentile band (band, not a score)'
- Unit: text; dimensions: scenario x q
- Formula: text from the band lower bound and the next band up
- Fed by: [OUT-027](#OUT-027), [OUT-214](#OUT-214), [INT-024](#INT-024)
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A1; sw/workbook.py sw_percentiles; spec 0G item 8 (PF-11); tests: 3; 22; 27

<a id="OUT-029"></a>

#### OUT-029 `full_tuition_n`: Full-tuition enrolled

Expected enrolled whose award is at or above tuition.

- Client label: "Students on a full-tuition award (mean)" (drafted, for review)
- Client definition: Mean number of entering students whose award covers full tuition.
- Section G, order 10, tier standard
- Excel: Summary main block (Middle case) row 'Full-tuition enrolled (award at or above tuition)'; Distribution counts; named range SUM_FULL_TUITION_N
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((award >= T_s) x enrolled)
- Fed by: [LG-030](#LG-030), [LG-002](#LG-002), [LG-035](#LG-035)
- Feeds: [OUT-031](#OUT-031), [OUT-131](#OUT-131)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; MR 8; sw/ledger.py kpis; tests: 3; 6; 9

<a id="OUT-030"></a>

#### OUT-030 `no_merit_award_n`: No-merit-award enrolled

Expected enrolled with an award of zero (need aid is not assigned to cells).

- Client label: "Students with no merit award (mean)" (drafted, for review)
- Client definition: Mean number of entering students with no merit award.
- Section G, order 20, tier standard
- Excel: Summary main block (Middle case) row 'No-merit-award enrolled (award zero)'; Distribution counts; named range SUM_NO_MERIT_AWARD_N
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT((award = 0) x enrolled)
- Fed by: [LG-030](#LG-030), [LG-035](#LG-035)
- Feeds: [OUT-031](#OUT-031), [OUT-131](#OUT-131)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; sw/ledger.py kpis; tests: 3; 6; 9

<a id="OUT-031"></a>

#### OUT-031 `barbell`: Barbell index

Full-tuition plus no-merit-award enrolled over the class: the share of the class at the two ends of the award range.

- Client label: "Share of the class at full tuition or with no merit award" (drafted, for review)
- Client definition: Students on a full-tuition award plus students with no merit award, as a share of the class; higher means awards are concentrated at the two ends.
- Section G, order 30, tier standard
- Excel: Summary main block (Middle case) row 'Barbell index'; Distribution; named range SUM_BARBELL
- Unit: ratio; dimensions: scenario x case
- Formula: (full_tuition_n + no_merit_award_n) / class
- Fed by: [OUT-029](#OUT-029), [OUT-030](#OUT-030), [LG-035](#LG-035)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 KPIs; sw/ledger.py kpis; tests: 3; 9

<a id="OUT-032"></a>

#### OUT-032 `gross_y1`: Gross first-year tuition

Enrolled class times published first-year tuition, fees excluded.

- Client label: "Total first-year tuition before aid, entering class ($)" (drafted, for review)
- Client definition: Published first-year tuition times the expected class, before any aid; fees are not included.
- Section B, order 130, tier standard
- Excel: Summary main block (Middle case) row 'gross_y1'; named range SUM_GROSS_Y1
- Unit: USD; dimensions: scenario x case
- Formula: class x T_s
- Fed by: [LG-035](#LG-035), [LG-002](#LG-002)
- Feeds: [OUT-038](#OUT-038), [OUT-047](#OUT-047)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; App F 11; sw/ledger.py money; tests: 1; 3; 9

<a id="OUT-033"></a>

#### OUT-033 `merit`: Merit aid

Merit dollars to the entering class in its first year: enrolled times award summed over cells, incentive included.

- Client label: "Total merit aid ($)" (drafted, for review)
- Client definition: Total merit awards paid to the expected entering class in its first year.
- Section B, order 140, tier standard
- Excel: Summary main block (Middle case) row 'Merit'; named range SUM_MERIT
- Unit: USD; dimensions: scenario x case
- Formula: sum_c enrolled x award
- Fed by: [LG-036](#LG-036)
- Feeds: [OUT-037](#OUT-037), [CK-029](#CK-029)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 7; App F 12; sw/ledger.py money; tests: 1; 3; 6; 9

<a id="OUT-034"></a>

#### OUT-034 `incentive_cost`: Incentive cost

Enrolled times incentive per enrollee, over cells with an incentive. Part of merit.

- Client label: "of which: total incentive dollars ($)" (drafted, for review)
- Client definition: The part of total merit aid that is the scenario's incentive.
- Section B, order 150, tier standard
- Excel: Summary main block (Middle case) row 'of which incentive cost'; Summary incentive block row 'Incentive cost (C)'; named range INC_INCENTIVE_COST
- Unit: USD; dimensions: scenario x case
- Formula: C = sum_c enrolled x incentive
- Fed by: [LG-035](#LG-035), [LG-029](#LG-029)
- Feeds: [OUT-066](#OUT-066)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 7, incentive block; App F 19; sw/ledger.py incentive; tests: 1; 3; 9; 13

<a id="OUT-035"></a>

#### OUT-035 `need`: Need aid

Need rate times the class, plus the scenario's fixed need departure.

- Client label: "Total need-based aid ($)" (drafted, for review)
- Client definition: Total need-based aid for the entering class; it grows or shrinks with the class at a fixed amount per student.
- Section B, order 160, tier standard
- Excel: Summary main block (Middle case) row 'Need aid'; named range SUM_NEED
- Unit: USD; dimensions: scenario x case
- Formula: need_rate x class + need departure
- Fed by: [LG-004](#LG-004), [LG-035](#LG-035), [LG-005](#LG-005)
- Feeds: [OUT-037](#OUT-037)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 7; R4-07; sw/ledger.py money; tests: 1; 3; 9; 19

<a id="OUT-036"></a>

#### OUT-036 `specialty`: Specialty aid

The scenario's specialty lump sum.

- Client label: "Total specialty aid ($)" (drafted, for review)
- Client definition: Specialty aid set for the scenario, as one total for the entering class.
- Section B, order 170, tier standard
- Excel: Summary main block (Middle case) row 'Specialty'; named range SUM_SPECIALTY
- Unit: USD; dimensions: scenario x case
- Formula: = specialty_usd
- Fed by: [IN-096](#IN-096)
- Feeds: [OUT-037](#OUT-037)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; sw/ledger.py money; tests: 1; 3; 9

<a id="OUT-037"></a>

#### OUT-037 `aid`: Total aid

Merit plus need plus specialty.

- Client label: "Total aid: merit, need-based and specialty ($)" (drafted, for review)
- Client definition: Total merit, need-based and specialty aid together.
- Section B, order 180, tier standard
- Excel: Summary main block (Middle case) row 'Aid (merit + need + specialty)'; named range SUM_AID
- Unit: USD; dimensions: scenario x case
- Formula: merit + need + specialty
- Fed by: [OUT-033](#OUT-033), [OUT-035](#OUT-035), [OUT-036](#OUT-036)
- Feeds: [OUT-038](#OUT-038), [OUT-047](#OUT-047), [OUT-048](#OUT-048), [CK-029](#CK-029)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; sw/ledger.py money; tests: 1; 3; 9

<a id="OUT-038"></a>

#### OUT-038 `ntr_y1`: First-year net tuition revenue

Gross first-year tuition minus merit, need and specialty for the entering class. The revenue figure every NTR probability, strip and break-even is about.

- Client label: "Total first-year net tuition revenue, entering class (mean, $)" (drafted, for review)
- Client definition: Total tuition the entering class pays in its first year after merit, need-based and specialty aid; the mean over likely outcomes, middle case.
- Section B, order 10, tier headline
- Excel: Summary main block (Middle case) row 'ntr_y1 (first-year net tuition revenue, entering class)'; Low and High rows in the 'Low and High price-response cases' block; named range SUM_NTR_Y1
- Unit: USD; dimensions: scenario x case
- Formula: gross_y1 - aid
- Fed by: [OUT-032](#OUT-032), [OUT-037](#OUT-037)
- Feeds: [OUT-001](#OUT-001), [OUT-045](#OUT-045), [OUT-049](#OUT-049), [OUT-131](#OUT-131), [OUT-303](#OUT-303)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; App F 14; MR 4.5; sw/ledger.py money; tests: 1; 3; 6; 9

<a id="OUT-039"></a>

#### OUT-039 `ntr_lo90`: First-year NTR, 90% range low

Lower end of the 90% outcome range for ntr_y1 (not clipped).

- Client label: "Total first-year net tuition revenue, likely range (90%): low end ($)" (drafted, for review)
- Client definition: Revenue is above this amount in about nine years in ten.
- Section B, order 20, tier headline
- Excel: Summary main block (Middle case) row 'ntr_y1, 90% outcome range: low'
- Unit: USD; dimensions: scenario x case
- Formula: sum w mu - K - 1.645 sqrt(V_n)
- Fed by: [LG-037](#LG-037), [LG-034](#LG-034), [INT-034](#INT-034), [INT-035](#INT-035), [INT-038](#INT-038)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5 NTR; MR 6.5; sw/risk.py cf_ntr; tests: 3; 19

<a id="OUT-040"></a>

#### OUT-040 `ntr_hi90`: First-year NTR, 90% range high

Upper end of the 90% outcome range for ntr_y1.

- Client label: "Total first-year net tuition revenue, likely range (90%): high end ($)" (drafted, for review)
- Client definition: Revenue is below this amount in about nine years in ten.
- Section B, order 30, tier headline
- Excel: Summary main block (Middle case) row 'ntr_y1, 90% outcome range: high'
- Unit: USD; dimensions: scenario x case
- Formula: sum w mu - K + 1.645 sqrt(V_n)
- Fed by: [LG-037](#LG-037), [LG-034](#LG-034), [INT-034](#INT-034), [INT-035](#INT-035), [INT-038](#INT-038)
- Feeds: [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5 NTR; MR 6.5; sw/risk.py cf_ntr; tests: 3; 19

<a id="OUT-041"></a>

#### OUT-041 `ntr_target`: Revenue target (echo)

The revenue target from Inputs, or 'none'.

- Client label: "Revenue goal (optional, $)" (drafted, for review)
- Client definition: The net tuition revenue goal entered on Inputs, if any; when the goal covers the whole JD program it is the program total.
- Section B, order 200, tier standard
- Excel: Summary main block (Middle case) row 'ntr_target (Inputs; under all_jd the total JD goal)'
- Unit: USD; dimensions: scenario
- Formula: = in_ntr_target
- Fed by: [IN-034](#IN-034)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: R4-12; sw/workbook.py sw_main; tests: 27

<a id="OUT-042"></a>

#### OUT-042 `ntr_target_effective`: Effective entering target (echo)

Per scenario (BR-4): continuing revenue moves with the scenario's plan-year tuition.

- Client label: "Revenue goal for the entering class ($)" (drafted, for review)
- Client definition: The goal the entering class's revenue is compared with: the revenue goal, less continuing-student revenue at this scenario's tuition when the goal covers the whole JD program.
- Section B, order 210, tier standard
- Excel: Summary section B (Middle case), per scenario
- Unit: USD; dimensions: scenario
- Formula: IF(all_jd, ntr_target - (paying_count x T - awards_usd), ntr_target)
- Fed by: [IN-034](#IN-034), [IN-035](#IN-035), [IN-036](#IN-036), [IN-137](#IN-137)
- Feeds: [OUT-303](#OUT-303)
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: R4-12; sw/config.py ntr_target_effective; tests: 25; 27; 32

<a id="OUT-043"></a>

#### OUT-043 `p_ntr_y1_ge_target`: Probability first-year NTR meets the target

Probability ntr_y1 is at or above the effective target, by the normal approximation. Blank with no target.

- Client label: "Chance total first-year net tuition revenue meets the goal" (drafted, for review)
- Client definition: How likely the entering class's first-year net tuition revenue is to reach the revenue goal for the entering class.
- Section B, order 40, tier headline
- Excel: Summary main block (Middle case) row 'P(ntr_y1 at or above the effective entering target)'; named range SUM_P_NTR_Y1_GE_TARGET
- Unit: probability; dimensions: scenario x case
- Formula: 1 - Phi((target_eff - (sum w mu - K)) / sqrt(V_n))
- Fed by: [LG-037](#LG-037), [LG-034](#LG-034), [INT-034](#INT-034), [INT-035](#INT-035), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177)
- Feeds: [OUT-046](#OUT-046)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 5 NTR; spec 0A A4; MR 6.5; sw/risk.py ntr; tests: 2; 3; 4; 9; 25

<a id="OUT-303"></a>

#### OUT-303 `ntr_gap_to_goal`: Gap to the revenue goal

Expected first-year net tuition revenue minus the goal (under all_jd: expected JD net tuition minus the goal, the same as ntr_y1 minus the effective target); labels.NO_GOAL when no goal is set (N9).

- Client label: "Gap between expected revenue and the goal, expected minus goal ($)" (drafted, for review)
- Client definition: Mean revenue minus the revenue goal; a negative figure is a shortfall. When the goal covers the whole JD program, whole-program revenue minus the goal. -- when no goal is set.
- Section B, order 45, tier headline
- Excel: Summary section B (Middle case); Overview; named range SUM_NTR_GAP_TO_GOAL (rows cases, columns scenarios)
- Unit: USD; dimensions: scenario x case
- Formula: ntr mean - effective target
- Fed by: [OUT-042](#OUT-042), [OUT-038](#OUT-038)
- Feeds: none
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0D item 5 (N9); sw/contract.py compute; tests: 3; 9; 25; 32

<a id="OUT-044"></a>

#### OUT-044 `continuing_ntr`: Continuing-student net tuition (echo)

Derived continuing-student net tuition at the scenario's rounded plan-year tuition (BR-4).

- Client label: "Total net tuition from continuing students at this scenario's tuition ($)" (drafted, for review)
- Client definition: Continuing students without a full-tuition award, times this scenario's tuition, less their awards. Shown only when the goal covers the whole JD program.
- Section B, order 220, tier standard
- Excel: Summary section B (Middle case), per scenario
- Unit: USD; dimensions: scenario
- Formula: IF(all_jd, paying_count x T - awards_usd, not used)
- Fed by: [IN-035](#IN-035), [IN-036](#IN-036), [IN-137](#IN-137), [OUT-196](#OUT-196), [OUT-211](#OUT-211)
- Feeds: [OUT-045](#OUT-045)
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0D BR-4; App F 27; sw/config.py continuing_ntr; tests: 25; 27; 32

<a id="OUT-045"></a>

#### OUT-045 `jd_ntr`: Projected JD net tuition

Continuing-student revenue, derived at the scenario's plan-year tuition T (paying count x T less their award total), plus ntr_y1 under all_jd; 'not used (entering_y1)' otherwise.

- Client label: "Projected total net tuition, whole JD program ($)" (drafted, for review)
- Client definition: Total net tuition from continuing students plus the entering class's total first-year net tuition revenue. Shown only when the goal covers the whole JD program.
- Section B, order 230, tier standard
- Excel: Summary main block (Middle case) row 'Projected total net tuition, whole JD program' (continuing revenue, derived, + ntr_y1)
- Unit: USD; dimensions: scenario
- Formula: continuing.paying_count x T - continuing.awards_usd + ntr_y1
- Fed by: [IN-036](#IN-036), [OUT-038](#OUT-038), [IN-035](#IN-035), [IN-137](#IN-137), [OUT-044](#OUT-044)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0A A4; sw/contract.py compute; spec 0D PD-1.1 item 5 (PD1-04); tests: 25; 27

<a id="OUT-046"></a>

#### OUT-046 `p_jd_ntr_ge_goal`: Probability the JD revenue goal is met

Under all_jd, the probability continuing revenue plus ntr_y1 reaches the target: the same event as the first-year probability at the effective target. Blank under entering_y1.

- Client label: "Chance whole-program net tuition meets the goal" (drafted, for review)
- Client definition: How likely the whole JD program's net tuition is to reach the revenue goal. Shown only when the goal covers the whole JD program.
- Section B, order 240, tier standard
- Excel: Summary main block (Middle case) row 'P(continuing + ntr_y1 at or above ntr_target), all_jd'; named range SUM_P_JD_NTR_GE_GOAL
- Unit: probability; dimensions: scenario x case
- Formula: = p_ntr_y1_ge_target under all_jd
- Fed by: [OUT-043](#OUT-043), [IN-035](#IN-035), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: N; status: live
- References: spec 0A A4; sw/contract.py compute; tests: 3; 9; 25

<a id="OUT-047"></a>

#### OUT-047 `discount_entering_y1`: Discount rate

Aid over gross first-year tuition for the entering class (ratio of expected values).

- Client label: "Discount rate (entering class, first year)"
- Client definition: Total aid (merit, need-based and specialty) as a share of total first-year tuition before aid, for the entering class.
- Section B, order 50, tier headline
- Excel: Summary main block (Middle case) row 'Discount rate (entering class, first year)'; named range SUM_DISCOUNT_ENTERING_Y1
- Unit: ratio; dimensions: scenario x case
- Formula: aid / gross_y1
- Fed by: [OUT-037](#OUT-037), [OUT-032](#OUT-032)
- Feeds: [OUT-050](#OUT-050), [OUT-131](#OUT-131)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; App F 13; sw/ledger.py money; tests: 1; 3; 9

<a id="OUT-048"></a>

#### OUT-048 `avg_aid`: Average aid per enrollee

Aid over the class.

- Client label: "Mean aid per student ($)" (drafted, for review)
- Client definition: Total aid divided by the expected class: the mean across all entering students, including students with no award.
- Section B, order 190, tier standard
- Excel: Summary main block (Middle case) row 'Average aid per enrollee'; named range SUM_AVG_AID
- Unit: USD; dimensions: scenario x case
- Formula: aid / class
- Fed by: [OUT-037](#OUT-037), [LG-035](#LG-035)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 item 8; sw/ledger.py money; tests: 1; 3; 9

<a id="OUT-049"></a>

#### OUT-049 `ntr_change_vs_baseline`: Change in first-year net tuition revenue compared with Baseline

The scenario's first-year net tuition revenue minus Baseline's (positive = more revenue than Baseline), case by case; the spec's price of the target is read as this figure.

- Client label: "Change in total first-year net tuition revenue compared with Baseline ($)" (drafted, for review)
- Client definition: This scenario's total first-year net tuition revenue minus Baseline's; a positive figure means more revenue than Baseline.
- Section B, order 60, tier headline
- Excel: Summary section B (Middle case) row; named range SUM_NTR_CHANGE_VS_BASELINE (rows cases, columns scenarios)
- Unit: USD; dimensions: scenario
- Formula: ntr_y1(s) - ntr_y1(Baseline)
- Fed by: [OUT-038](#OUT-038)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0C P5-1; spec 3 KPIs; MR 8; sw/ledger.py ntr_change_vs_baseline; tests: 3; 19; 31

<a id="OUT-050"></a>

#### OUT-050 `margin_to_target`: Margin to discount target

Discount target minus the discount rate; blank without a target.

- Client label: "Room below the discount rate target (target minus rate, percentage points)" (drafted, for review)
- Client definition: The discount rate target minus the scenario's discount rate; negative when the rate is above the target.
- Section B, order 260, tier standard
- Excel: Summary main block (Middle case) row 'Margin to discount target (target minus rate)'
- Unit: ratio; dimensions: scenario
- Formula: discount_target - discount_entering_y1
- Fed by: [IN-111](#IN-111), [OUT-047](#OUT-047)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 discount row; sw/ledger.py discount_row; tests: 3; 19

<a id="OUT-051"></a>

#### OUT-051 `evidence_extrapolated_share`: Evidence share

Expected enrolled in cells whose award lies outside the observed range, over the expected class. Says how much of the class rests on extrapolated yields. The response slope enters through the enrolled weights: the observed or extrapolated label does not depend on it, but each cell's expected enrolled does.

- Client label: "Share of expected students in groups where the yield is extrapolated beyond past awards" (drafted, for review)
- Client definition: Students in groups whose award lies outside the awards seen in past cycles; their yield rests more on the assumed response.
- Section H, order 10, tier technical
- Excel: Summary main block (Middle case) row 'Share of enrolled in cells where the yield is extrapolated'; named range SUM_EVIDENCE_EXTRAPOLATED_SHARE
- Unit: ratio; dimensions: scenario x case
- Formula: SUMPRODUCT((evidence = extrapolated) x mu) / M
- Fed by: [LG-033](#LG-033), [LG-034](#LG-034)
- Feeds: [OUT-131](#OUT-131)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 4; App F 24; MR 5.3; sw/response.py evidence; tests: 3; 9; 19

<a id="OUT-052"></a>

#### OUT-052 `active_segment`: Active segment (echo)

The scenario's active segment name.

- Client label: "Priority segment in this scenario" (drafted, for review)
- Client definition: The segment the scenario aims at ({residency} applicants from {segment}).
- Section D, order 60, tier standard
- Excel: Summary segment block row 'Active segment'
- Unit: text; dimensions: scenario
- Formula: = Ledger block segment
- Fed by: [LG-006](#LG-006)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py active_segment; tests: 3; 18

<a id="OUT-053"></a>

#### OUT-053 `segment_apps`: Segment applications

Scenario applications in segment cells.

- Client label: "Total priority segment applications (projected)" (drafted, for review)
- Client definition: Total complete applications the scenario projects from the priority segment.
- Section D, order 120, tier standard
- Excel: Summary segment block row 'Segment applications'
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT(in_seg, applications)
- Fed by: [LG-023](#LG-023), [LG-025](#LG-025)
- Feeds: none
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 18

<a id="OUT-054"></a>

#### OUT-054 `segment_admits`: Segment admits

Scenario admits in segment cells.

- Client label: "Total priority segment admitted students (projected)" (drafted, for review)
- Client definition: Total offers of admission to the priority segment.
- Section D, order 130, tier standard
- Excel: Summary segment block row 'Segment admits'
- Unit: count; dimensions: scenario x case
- Formula: SUMPRODUCT(in_seg, admits)
- Fed by: [LG-023](#LG-023), [LG-027](#LG-027)
- Feeds: none
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 18

<a id="OUT-055"></a>

#### OUT-055 `segment_enrolled`: Segment enrolled

Expected enrolled in segment cells (E_S). Shows 'no segment cells in the data' when the segment is empty.

- Client label: "Students enrolled from the priority segment (mean)" (drafted, for review)
- Client definition: Mean number of entering students from the priority segment ({residency} applicants from {segment}).
- Section D, order 10, tier headline
- Excel: Summary segment block row 'Segment enrolled (E_S)'; class-size table column; named range SEG_SEGMENT_ENROLLED
- Unit: count; dimensions: scenario x case
- Formula: E_S = SUMPRODUCT(in_seg, enrolled)
- Fed by: [LG-023](#LG-023), [LG-035](#LG-035), [IN-064](#IN-064)
- Feeds: [OUT-056](#OUT-056), [OUT-131](#OUT-131)
- Role: primary; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; App F 18; MR 6.6; sw/ledger.py segment; tests: 3; 9; 11; 17; 18

<a id="OUT-056"></a>

#### OUT-056 `segment_share`: Segment share of class

Segment enrolled over the class.

- Client label: "Priority segment share of the class (mean)" (drafted, for review)
- Client definition: Mean priority-segment students as a share of the expected class.
- Section D, order 140, tier standard
- Excel: Summary segment block row 'Segment share of class'; named range SEG_SEGMENT_SHARE
- Unit: ratio; dimensions: scenario x case
- Formula: E_S / class
- Fed by: [OUT-055](#OUT-055), [LG-035](#LG-035)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 9; 18

<a id="OUT-057"></a>

#### OUT-057 `segment_merit`: Segment merit dollars

Merit dollars to segment enrollees.

- Client label: "Total merit aid to the priority segment ($)" (drafted, for review)
- Client definition: Total merit awards paid to expected priority-segment students.
- Section D, order 150, tier standard
- Excel: Summary segment block row 'Segment merit dollars'
- Unit: USD; dimensions: scenario x case
- Formula: SUMPRODUCT(in_seg, enrolled, award)
- Fed by: [LG-023](#LG-023), [LG-035](#LG-035), [LG-030](#LG-030)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 18

<a id="OUT-058"></a>

#### OUT-058 `segment_lo90`: Segment enrolled, 90% range low

Lower end of the 90% outcome range for segment enrolled, clipped at zero.

- Client label: "Priority segment students, likely range (90%): low end" (drafted, for review)
- Client definition: Priority-segment enrollment is above this number in about nine years in ten.
- Section D, order 20, tier standard
- Excel: Summary segment block row 'Segment enrolled, 90% outcome range: low'; named range SEG_SEGMENT_LO90
- Unit: count; dimensions: scenario x case
- Formula: MAX(0, M_S - 1.645 sqrt(V_S))
- Fed by: [INT-036](#INT-036), [LG-023](#LG-023), [LG-034](#LG-034), [INT-038](#INT-038)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 9; 18

<a id="OUT-059"></a>

#### OUT-059 `segment_hi90`: Segment enrolled, 90% range high

Upper end of the 90% outcome range for segment enrolled.

- Client label: "Priority segment students, likely range (90%): high end" (drafted, for review)
- Client definition: Priority-segment enrollment is below this number in about nine years in ten.
- Section D, order 30, tier standard
- Excel: Summary segment block row 'Segment enrolled, 90% outcome range: high'; named range SEG_SEGMENT_HI90
- Unit: count; dimensions: scenario x case
- Formula: M_S + 1.645 sqrt(V_S)
- Fed by: [INT-036](#INT-036), [LG-023](#LG-023), [LG-034](#LG-034), [INT-038](#INT-038)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 3; 9; 18

<a id="OUT-060"></a>

#### OUT-060 `segment_goal`: Segment goal (rounded up)

The scenario's segment goal rounded up to a whole student.

- Client label: "Priority segment goal (optional, students)" (drafted, for review)
- Client definition: The number of priority-segment students the scenario aims for.
- Section D, order 40, tier standard
- Excel: Summary segment block row 'Segment goal (rounded up)'
- Unit: count; dimensions: scenario
- Formula: CEILING(segment_goal)
- Fed by: [IN-106](#IN-106)
- Feeds: [OUT-061](#OUT-061), [OUT-062](#OUT-062)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 segment block; tests: 3; 13

<a id="OUT-061"></a>

#### OUT-061 `p_segment_goal`: Probability segment enrolled meets the goal (normal form)

Probability segment enrolled reaches the goal, by the normal form the workbook can recalculate.

- Client label: "Chance the priority segment goal is met" (drafted, for review)
- Client definition: How likely the number of priority-segment students ({residency} applicants from {segment}) is to reach the segment goal.
- Section D, order 50, tier headline
- Excel: Summary segment block row 'P(segment enrolled at or above goal), normal form'; named range SEG_P_SEGMENT_GOAL
- Unit: probability; dimensions: scenario x case
- Formula: 1 - Phi((goal - 0.5 - M_S) / sqrt(V_S))
- Fed by: [INT-036](#INT-036), [OUT-060](#OUT-060), [LG-023](#LG-023), [LG-034](#LG-034), [IN-042](#IN-042), [OUT-183](#OUT-183), [OUT-184](#OUT-184), [OUT-177](#OUT-177)
- Feeds: none
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 segment block; App F 18; sw/risk.py segment_normal; tests: 3; 9; 13; 18

<a id="OUT-062"></a>

#### OUT-062 `p_segment_goal_exact`: Probability segment enrolled meets the goal (exact)

The exact probability (convolution of the cell binomials mixed over the shock), computed in Python at build and shown as a static value.

- Client label: "Chance the priority segment goal is met, exact calculation at build" (drafted, for review)
- Client definition: The same chance computed exactly when the workbook was built; it does not update when levers change.
- Section D, order 310, tier technical
- Excel: Summary segment block row 'P(segment enrolled at or above goal), exact (static, from the build)'; Python dump only (no range)
- Unit: probability; dimensions: scenario x case
- Formula: exact convolution, 20-node Gauss-Hermite over the shock
- Fed by: [INT-037](#INT-037), [OUT-060](#OUT-060), [LG-023](#LG-023)
- Feeds: [OUT-063](#OUT-063)
- Role: primary; response: Y; shock: Y; detail: core; client-safe: Y; status: display only
- References: spec 3 segment block; MR 6.6; sw/risk.py segment_exact; tests: 9; 13; 18

<a id="OUT-063"></a>

#### OUT-063 `exact_status_row`: Exact value status

'current' until the segment's expected enrollment, goal or cells change after the build; then 'stale'.

- Client label: "Exact calculation is current" (drafted, for review)
- Client definition: Whether the exact chance still matches the segment's expected enrollment and goal; rebuild if it is stale.
- Section D, order 320, tier technical
- Excel: Summary segment block row 'Exact value status (static value against the current segment enrollment and goal)'
- Unit: text; dimensions: scenario
- Formula: IF(M_S, goal and segment equal their build values, current, stale)
- Fed by: [OUT-062](#OUT-062), [LG-023](#LG-023), [LG-034](#LG-034), [IN-106](#IN-106), [OUT-235](#OUT-235), [OUT-236](#OUT-236)
- Feeds: [CK-044](#CK-044)
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: P2-06; sw/workbook.py sw_segment; tests: 18

<a id="OUT-064"></a>

#### OUT-064 `segment_approximate`: Segment approximation flag

Shows the approximation text when fewer than 30 segment enrollees are expected.

- Client label: "Priority segment approximation flag" (drafted, for review)
- Client definition: Marks a segment so small that the chance is approximate.
- Section D, order 330, tier technical
- Excel: Summary segment block row 'Approximation flag'
- Unit: text; dimensions: scenario x case
- Formula: IF(M_S < 30, approximation text, blank)
- Fed by: [INT-036](#INT-036), [INT-040](#INT-040), [OUT-222](#OUT-222)
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 segment block; sw/ledger.py SEGMENT_APPROX_BELOW; tests: 3; 13

<a id="OUT-065"></a>

#### OUT-065 `incentive_paid_anyway`: Incentive paid anyway

Incentive paid to students the parent scenario would have enrolled anyway: the smaller of parent and scenario enrolled times incentive, over cells with an incentive.

- Client label: "Total incentive dollars paid to students who would have enrolled anyway ($)" (drafted, for review)
- Client definition: Total incentive paid to students who would have enrolled anyway. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 120, tier standard
- Excel: Summary incentive block row 'of which paid to students the parent already enrolled (C_any)'; named range INC_INCENTIVE_PAID_ANYWAY
- Unit: USD; dimensions: scenario x case
- Formula: C_any = sum min(e_parent, e_s) x incentive
- Fed by: [LG-029](#LG-029), [LG-035](#LG-035), [LG-030](#LG-030), [LG-037](#LG-037), [IN-090](#IN-090)
- Feeds: [OUT-066](#OUT-066)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; App F 21; MR 7; sw/ledger.py incentive; tests: 3; 9; 13; 19

<a id="OUT-066"></a>

#### OUT-066 `incentive_paid_anyway_share`: Paid-anyway share

Share of the incentive cost paid to students enrolled anyway.

- Client label: "Share of incentive dollars paid to students who would have enrolled anyway" (drafted, for review)
- Client definition: The dollars above as a share of the total incentive cost. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 130, tier standard
- Excel: Summary incentive block row 'Paid-anyway share (C_any / C)'; named range INC_INCENTIVE_PAID_ANYWAY_SHARE
- Unit: ratio; dimensions: scenario x case
- Formula: C_any / C
- Fed by: [OUT-065](#OUT-065), [OUT-034](#OUT-034)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; App F 21; tests: 3; 9; 13

<a id="OUT-067"></a>

#### OUT-067 `additional_enrollees`: Additional enrollees

Change in expected enrolled against the parent over cells with an incentive.

- Client label: "Additional students enrolled because of the incentive, compared with the parent scenario (mean)" (drafted, for review)
- Client definition: Mean students in the incentive's groups beyond those the parent scenario enrolls there.
- Section E, order 10, tier headline
- Excel: Summary incentive block row 'Additional enrollees (dE)'; named range INC_ADDITIONAL_ENROLLEES
- Unit: count; dimensions: scenario x case
- Formula: dE = sum (e_s - e_parent)
- Fed by: [LG-029](#LG-029), [LG-035](#LG-035), [LG-030](#LG-030), [LG-037](#LG-037), [IN-090](#IN-090)
- Feeds: [OUT-070](#OUT-070), [OUT-071](#OUT-071), [OUT-072](#OUT-072)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; MR 7; tests: 3; 9; 13

<a id="OUT-304"></a>

#### OUT-304 `additional_enrollees_low`: Additional students enrolled because of the incentive (mean), if admitted students respond less to aid

additional_enrollees under the Low price-response case (N34); a contract cell of INC_ADDITIONAL_ENROLLEES.

- Client label: "Additional students enrolled because of the incentive (mean), **if admitted students respond less to aid**" (drafted, for review)
- Client definition: The same figure when admitted students respond less to award changes than in the middle case.
- Section E, order 300, tier standard
- Excel: Summary section E
- Unit: count; dimensions: s
- Formula: a contract cell of additional_enrollees (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-305"></a>

#### OUT-305 `additional_enrollees_high`: Additional students enrolled because of the incentive (mean), if admitted students respond more to aid

additional_enrollees under the High price-response case (N34); a contract cell of INC_ADDITIONAL_ENROLLEES.

- Client label: "Additional students enrolled because of the incentive (mean), **if admitted students respond more to aid**" (drafted, for review)
- Client definition: The same figure when admitted students respond more to award changes than in the middle case.
- Section E, order 310, tier standard
- Excel: Summary section E
- Unit: count; dimensions: s
- Formula: a contract cell of additional_enrollees (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-306"></a>

#### OUT-306 `incentive_paid_anyway_low`: Total incentive dollars paid to students who would have enrolled anyway, if admitted students respond less to aid

incentive_paid_anyway under the Low price-response case (N34); a contract cell of INC_INCENTIVE_PAID_ANYWAY.

- Client label: "Total incentive dollars paid to students who would have enrolled anyway, **if admitted students respond less to aid** ($)" (drafted, for review)
- Client definition: The same figure when admitted students respond less to award changes than in the middle case. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 320, tier standard
- Excel: Summary section E
- Unit: USD; dimensions: s
- Formula: a contract cell of incentive_paid_anyway (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-307"></a>

#### OUT-307 `incentive_paid_anyway_high`: Total incentive dollars paid to students who would have enrolled anyway, if admitted students respond more to aid

incentive_paid_anyway under the High price-response case (N34); a contract cell of INC_INCENTIVE_PAID_ANYWAY.

- Client label: "Total incentive dollars paid to students who would have enrolled anyway, **if admitted students respond more to aid** ($)" (drafted, for review)
- Client definition: The same figure when admitted students respond more to award changes than in the middle case. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 330, tier standard
- Excel: Summary section E
- Unit: USD; dimensions: s
- Formula: a contract cell of incentive_paid_anyway (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-308"></a>

#### OUT-308 `incentive_paid_anyway_share_low`: Share of incentive dollars paid to students who would have enrolled anyway, if admitted students respond less to aid

incentive_paid_anyway_share under the Low price-response case (N34); a contract cell of INC_INCENTIVE_PAID_ANYWAY_SHARE.

- Client label: "Share of incentive dollars paid to students who would have enrolled anyway, **if admitted students respond less to aid**" (drafted, for review)
- Client definition: The same figure when admitted students respond less to award changes than in the middle case. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 340, tier standard
- Excel: Summary section E
- Unit: ratio; dimensions: s
- Formula: a contract cell of incentive_paid_anyway_share (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-309"></a>

#### OUT-309 `incentive_paid_anyway_share_high`: Share of incentive dollars paid to students who would have enrolled anyway, if admitted students respond more to aid

incentive_paid_anyway_share under the High price-response case (N34); a contract cell of INC_INCENTIVE_PAID_ANYWAY_SHARE.

- Client label: "Share of incentive dollars paid to students who would have enrolled anyway, **if admitted students respond more to aid**" (drafted, for review)
- Client definition: The same figure when admitted students respond more to award changes than in the middle case. 'Would have enrolled anyway': in each group offered the incentive, the parent scenario's expected enrollment; an expected count, not identified students, that rests on the assumed response.
- Section E, order 350, tier standard
- Excel: Summary section E
- Unit: ratio; dimensions: s
- Formula: a contract cell of incentive_paid_anyway_share (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D item 6 (N34); App F 21; tests: 13; 32

<a id="OUT-068"></a>

#### OUT-068 `merit_change`: Change in merit dollars

Change in merit dollars against the parent over cells with an incentive.

- Client label: "Change in total merit aid compared with the parent scenario ($)" (drafted, for review)
- Client definition: Total merit aid in the incentive's groups minus the parent scenario's in the same groups.
- Section E, order 140, tier standard
- Excel: Summary incentive block row 'Change in merit dollars (dSpend)'
- Unit: USD; dimensions: scenario x case
- Formula: dSpend = sum (e_s a_s - e_parent a_parent)
- Fed by: [LG-029](#LG-029), [LG-035](#LG-035), [LG-030](#LG-030), [LG-037](#LG-037), [IN-090](#IN-090)
- Feeds: [OUT-070](#OUT-070)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; MR 7; tests: 3; 13

<a id="OUT-069"></a>

#### OUT-069 `ntr_change`: Change in first-year NTR

Change in net tuition against the parent over the same cells.

- Client label: "Change in total first-year net tuition revenue in the incentive's groups, compared with the parent scenario ($)" (drafted, for review)
- Client definition: Total net tuition revenue in the incentive's groups minus the parent scenario's in the same groups.
- Section E, order 150, tier standard
- Excel: Summary incentive block row 'Change in ntr_y1 over the same cells (dNTR)'
- Unit: USD; dimensions: scenario x case
- Formula: dNTR = sum (e_s w_s - e_parent w_parent)
- Fed by: [LG-029](#LG-029), [LG-035](#LG-035), [LG-030](#LG-030), [LG-037](#LG-037), [IN-090](#IN-090)
- Feeds: [OUT-072](#OUT-072)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; tests: 3; 13

<a id="OUT-070"></a>

#### OUT-070 `aid_per_additional`: Aid per additional enrollee

Change in merit dollars per additional enrollee when the change is at least half a student either way; otherwise text.

- Client label: "Incentive aid cost per additional student, compared with the parent scenario ($)" (drafted, for review)
- Client definition: Change in total merit aid divided by the additional students. When the incentive loses students instead, the figure is savings per student lost; the next line says which. When it adds under half a student, the figure reads 'more than' twice the aid change.
- Section E, order 20, tier headline
- Excel: Summary incentive block row 'Aid per additional enrollee (dSpend / dE)'; named range INC_AID_PER_ADDITIONAL
- Unit: USD; dimensions: scenario x case
- Formula: dSpend / dE if \|dE\| >= 0.5
- Fed by: [OUT-068](#OUT-068), [OUT-067](#OUT-067)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; App F 20; tests: 3; 9; 13

<a id="OUT-071"></a>

#### OUT-071 `aid_per_additional_kind`: Reading of aid per additional enrollee

Says how to read the figure above: aid per additional enrollee, savings per enrollee lost, or change under half a student.

- Client label: "How to read the cost per additional student" (drafted, for review)
- Client definition: Says whether the figure is aid per student gained, savings per student lost, or too small a change to divide.
- Section E, order 170, tier standard
- Excel: Summary incentive block row '  reading'
- Unit: text; dimensions: scenario x case
- Formula: by the sign and size of dE
- Fed by: [OUT-067](#OUT-067), [OUT-225](#OUT-225), [OUT-226](#OUT-226), [OUT-227](#OUT-227)
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 incentive block; tests: 3; 13

<a id="OUT-072"></a>

#### OUT-072 `ntr_per_additional`: NTR change per additional enrollee

Change in net tuition per additional enrollee, on the same rule.

- Client label: "Change in first-year net tuition revenue per additional student, compared with the parent scenario ($)" (drafted, for review)
- Client definition: The revenue change above divided by the additional students.
- Section E, order 160, tier standard
- Excel: Summary incentive block row 'ntr_y1 change per additional enrollee (dNTR / dE)'; named range INC_NTR_PER_ADDITIONAL
- Unit: USD; dimensions: scenario x case
- Formula: dNTR / dE if \|dE\| >= 0.5
- Fed by: [OUT-069](#OUT-069), [OUT-067](#OUT-067)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; tests: 3; 9; 13

<a id="OUT-073"></a>

#### OUT-073 `incentive_cells`: Cells with an incentive

Number of cells receiving an incentive in the scenario.

- Client label: "Number of grid cells ({measure} band by GPA group) offered the incentive" (drafted, for review)
- Client definition: Number of cells of the admission grid (residency, priority segment, score band and GPA group) inside the incentive's scope and above its score floor.
- Section E, order 180, tier technical
- Excel: Summary incentive block row 'Cells with an incentive'
- Unit: count; dimensions: scenario x case
- Formula: count of cells with incentive > 0
- Fed by: [LG-029](#LG-029)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: sw/ledger.py incentive; tests: 3

<a id="OUT-074"></a>

#### OUT-074 `incentive_valid`: Incentive decomposition validity

'valid' when the scenario differs from its parent only in the incentive levers; otherwise the not-valid text.

- Client label: "Comparison with the parent scenario is valid" (drafted, for review)
- Client definition: Valid when the scenario differs from its parent only in the incentive, so the figures above measure the incentive alone.
- Section E, order 190, tier standard
- Excel: Summary incentive block row 'Validity'; named range INC_INCENTIVE_VALID
- Unit: text; dimensions: scenario x case
- Formula: every validity lever and per-cell lever equals the parent's
- Fed by: [IN-095](#IN-095), [IN-096](#IN-096), [IN-097](#IN-097), [IN-093](#IN-093), [IN-094](#IN-094), [IN-098](#IN-098), [IN-099](#IN-099), [IN-105](#IN-105), [IN-107](#IN-107), [IN-108](#IN-108), [IN-109](#IN-109), [IN-110](#IN-110), [IN-092](#IN-092), [IN-104](#IN-104), [IN-112](#IN-112), [IN-113](#IN-113), [IN-114](#IN-114), [OUT-223](#OUT-223), [OUT-224](#OUT-224), [IN-090](#IN-090)
- Feeds: none
- Role: display; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 incentive block; sw/ledger.py VALIDITY_FIELDS; tests: 3; 9; 13

<a id="OUT-075"></a>

#### OUT-075 `bonus_implied_by_pool`: Bonus implied by a dollar pool

The dollar pool divided by Baseline's expected enrolled in the incentive's scope. Informational.

- Client label: "Incentive per student implied by a dollar pool (optional, informational, $)" (drafted, for review)
- Client definition: A dollar pool divided by Baseline's expected students in the incentive's scope.
- Section E, order 200, tier standard
- Excel: Summary incentive block row 'Bonus implied by a dollar pool (pool / Baseline enrolled in scope; informational)'
- Unit: USD; dimensions: scenario
- Formula: bonus_pool_usd / SUMPRODUCT(Baseline enrolled, eligible)
- Fed by: [IN-103](#IN-103), [LG-035](#LG-035), [LG-024](#LG-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 incentive block; sw/ledger.py bonus_implied_by_pool; tests: 3; 19

<a id="OUT-076"></a>

#### OUT-076 `tuition_whatif`: Tuition what-if table

For each tuition increase on the grid, revenue with the scenario's class and mix held fixed and awards recomputed at the new tuition. No demand effect.

- Client label: "What if tuition rises more or less? Results at other tuition increases over the base year (class and mix held fixed)" (drafted, for review)
- Client definition: First-year revenue at other tuition increases, with the class and its mix held where the scenario puts them.
- Section F, order 10, tier standard
- Excel: Summary 'Tuition what-if' table; named range TW_TUITION_WHATIF (rows: scenario x grid value; columns: tuition, ntr_y1, net tuition per student, discount)
- Unit: USD; dimensions: scenario x grid value
- Formula: NTR(p) = sum_c e_c (T(p) - award_c(p)) - need - specialty
- Fed by: [LG-038](#LG-038), [LG-035](#LG-035), [LG-004](#LG-004), [INT-034](#INT-034), [IN-053](#IN-053)
- Feeds: [OUT-077](#OUT-077), [OUT-078](#OUT-078), [OUT-079](#OUT-079), [OUT-080](#OUT-080)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if; MR 7; sw/strip.py tuition; tests: 3; 8; 9; 15; 19

<a id="OUT-077"></a>

#### OUT-077 `tuition_whatif[tuition]`: What-if tuition

Tuition at the grid increase, rounded. One row per scenario and grid value.

- Client label: "Tuition per student at that increase ($)" (drafted, for review)
- Client definition: Plan-year published tuition per student at that increase.
- Section F, order 12, tier standard
- Excel: Summary tuition what-if column 'tuition T(p)' (TW_TUITION_WHATIF)
- Unit: USD; dimensions: scenario x grid value
- Formula: round_to(tuition_base x (1 + p/100), unit)
- Fed by: [OUT-076](#OUT-076)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 19

<a id="OUT-078"></a>

#### OUT-078 `tuition_whatif[ntr_y1]`: What-if first-year NTR

First-year net tuition at the grid tuition. One row per scenario and grid value.

- Client label: "Total first-year net tuition revenue at that tuition (mean, $)" (drafted, for review)
- Client definition: Total first-year net tuition revenue at that tuition, with the class held fixed.
- Section F, order 13, tier standard
- Excel: Summary tuition what-if column 'ntr_y1' (TW_TUITION_WHATIF)
- Unit: USD; dimensions: scenario x grid value
- Formula: sum_c e_c (T(p) - award_c(p)) - need - K
- Fed by: [OUT-076](#OUT-076)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 19

<a id="OUT-079"></a>

#### OUT-079 `tuition_whatif[net_tuition_per_student]`: What-if net tuition per student

What-if ntr_y1 over the class. One row per scenario and grid value.

- Client label: "Mean net tuition per student ($)" (drafted, for review)
- Client definition: Total first-year net tuition revenue divided by the expected class.
- Section F, order 14, tier standard
- Excel: Summary tuition what-if column 'net tuition per student' (TW_TUITION_WHATIF)
- Unit: USD; dimensions: scenario x grid value
- Formula: NTR(p) / class
- Fed by: [OUT-076](#OUT-076)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 19

<a id="OUT-080"></a>

#### OUT-080 `tuition_whatif[discount_entering_y1]`: What-if discount rate

What-if aid over what-if gross tuition. One row per scenario and grid value.

- Client label: "Discount rate at that tuition" (drafted, for review)
- Client definition: Total aid as a share of tuition before aid, at that tuition.
- Section F, order 15, tier standard
- Excel: Summary tuition what-if column 'Discount rate (entering class, first year)' (TW_TUITION_WHATIF)
- Unit: ratio; dimensions: scenario x grid value
- Formula: (gross(p) - NTR(p)) / gross(p)
- Fed by: [OUT-076](#OUT-076)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 19

<a id="OUT-310"></a>

#### OUT-310 `tuition_whatif[continuing_ntr]`: Continuing revenue at T(p)

Tuition what-if column: paying continuing students x the tuition at that row, less their awards, when the goal covers the whole JD program; not used otherwise.

- Client label: "Total net tuition from continuing students at that tuition ($)" (drafted, for review)
- Client definition: Continuing students without a full-tuition award, times that tuition, less their awards; shown only when the goal covers the whole JD program.
- Section F, order 14.5, tier standard
- Excel: Summary tuition what-if column (TW_TUITION_WHATIF)
- Unit: USD; dimensions: scenario x grid value
- Formula: paying_count x T(p) - awards_usd
- Fed by: [IN-137](#IN-137), [IN-036](#IN-036)
- Feeds: [OUT-311](#OUT-311)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0D BR-4; tests: 3; 9; 25; 32

<a id="OUT-311"></a>

#### OUT-311 `tuition_whatif[jd_ntr]`: JD net tuition at T(p)

Tuition what-if column: continuing revenue at T(p) + ntr_y1 at T(p) under all_jd.

- Client label: "Projected total net tuition, whole JD program, at that tuition ($)" (drafted, for review)
- Client definition: Continuing revenue at that tuition plus the entering class's first-year net tuition revenue; shown only when the goal covers the whole JD program.
- Section F, order 14.6, tier standard
- Excel: Summary tuition what-if column (TW_TUITION_WHATIF)
- Unit: USD; dimensions: scenario x grid value
- Formula: continuing(T(p)) + ntr_y1(T(p))
- Fed by: [OUT-310](#OUT-310)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0D BR-4; tests: 3; 9; 25; 32

<a id="OUT-081"></a>

#### OUT-081 `tuition_increase_pct`: What-if tuition increase

The tuition grid value of each what-if row.

- Client label: "Tuition increase over the base year (%)" (drafted, for review)
- Client definition: The tuition increase the row assumes.
- Section F, order 11, tier standard
- Excel: Summary tuition what-if column 'increase %'
- Unit: percent; dimensions: scenario x grid value
- Formula: = tuition grid
- Fed by: [IN-053](#IN-053)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 tuition what-if; tests: 3

<a id="OUT-082"></a>

#### OUT-082 `continuing_note`: Continuing revenue note

Tuition what-if note under all_jd: continuing revenue moves with tuition.

- Client label: "Continuing-student revenue at each tuition" (drafted, for review)
- Client definition: Shown when the goal covers the whole JD program: continuing revenue is recalculated at each tuition in the table.
- Section F, order 16, tier standard
- Excel: Summary tuition what-if row 'Continuing revenue (all_jd)'
- Unit: text; dimensions: scalar
- Formula: IF(all_jd, held text, not used)
- Fed by: [IN-035](#IN-035), [OUT-197](#OUT-197), [OUT-211](#OUT-211)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A A4; sw/strip.py tuition; tests: 25; 27

<a id="OUT-083"></a>

#### OUT-083 `net_tuition_line_fixed`: Fixed-dollar net-tuition line

With awards fixed in dollars, every student below full tuition pays this much more than at base-year tuition.

- Client label: "Added cost per student compared with base-year tuition, if awards stay fixed in dollars ($)" (drafted, for review)
- Client definition: How much more a student below full tuition pays than at base-year tuition when awards do not change.
- Section F, order 22, tier standard
- Excel: Summary net-tuition lines column 'fixed-dollar line (T_s - T_base)'; named range TW_NET_TUITION_LINE_FIXED; text line below
- Unit: USD; dimensions: scenario
- Formula: T_s - T_base
- Fed by: [LG-002](#LG-002), [IN-009](#IN-009)
- Feeds: [OUT-086](#OUT-086)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if lines; sw/strip.py tuition; tests: 3; 9; 18; 19

<a id="OUT-084"></a>

#### OUT-084 `example_award`: Example award for the scaled line

Enrolled-weighted mean base-year lever award over enrollees below base-year tuition without the full-tuition flag, zero awards included, rounded to $1,000. The example in the scaled line.

- Client label: "Example award: mean base-year award of students below full tuition ($)" (drafted, for review)
- Client definition: The mean base-year award among enrolled students below full tuition, rounded to $1,000, used to illustrate the line below.
- Section F, order 23, tier standard
- Excel: Summary net-tuition lines column 'example award A'
- Unit: USD; dimensions: scenario
- Formula: ROUND(sum e x award_usd / sum e over qualifying cells, -3)
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [LG-035](#LG-035), [IN-009](#IN-009)
- Feeds: [OUT-085](#OUT-085)
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 tuition what-if lines (Q-5); sw/strip.py tuition; tests: 3; 18; 19

<a id="OUT-085"></a>

#### OUT-085 `net_tuition_line_scaled`: Scaled net-tuition line

With awards scaled with tuition, the extra amount a student with the example award pays.

- Client label: "Added cost per student at the example award, compared with base-year tuition, if awards rise with tuition ($)" (drafted, for review)
- Client definition: How much more a student at the example award pays when awards rise in step with tuition.
- Section F, order 24, tier standard
- Excel: Summary net-tuition lines column 'scaled line p (T_base - A)'; named range TW_NET_TUITION_LINE_SCALED; text line below
- Unit: USD; dimensions: scenario
- Formula: p x (T_base - A)
- Fed by: [LG-003](#LG-003), [IN-009](#IN-009), [OUT-084](#OUT-084)
- Feeds: [OUT-086](#OUT-086)
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 tuition what-if lines; sw/strip.py tuition; tests: 3; 9; 18; 19

<a id="OUT-086"></a>

#### OUT-086 `net_tuition_line_fixed_text`: Net-tuition lines (text)

The two net-tuition lines as sentences.

- Client label: "Awards fixed in dollars: every student below full tuition pays {diff} more than at base-year tuition. / Awards scaled with tuition: ..."
- Client definition: The two lines above as sentences, one per scenario.
- Section F, order 25, tier standard
- Excel: Summary net-tuition lines, two text rows per scenario
- Unit: text; dimensions: scenario
- Formula: text from the two line values
- Fed by: [OUT-083](#OUT-083), [OUT-085](#OUT-085), [OUT-188](#OUT-188), [OUT-189](#OUT-189)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 tuition what-if lines; tests: 3; 18

<a id="OUT-087"></a>

#### OUT-087 `yield_strip`: Yield what-if strip

For each uniform yield shift on the grid (added to the scenario's own), the class, revenue and median figures in closed form over the Ledger columns. Ignores the yield floor and cap.

- Client label: "What if more or fewer admitted students enroll? Results at other yields, compared with the scenario" (drafted, for review)
- Client definition: Results when every group's yield moves up or down by the same number of points, on top of the scenario's own change.
- Section F, order 30, tier standard
- Excel: Summary 'Yield what-if strip' table; named range YS_YIELD_STRIP (rows: scenario x shift)
- Unit: count; dimensions: scenario x grid value
- Formula: M(d) = sum A (y + d); V(d) = sum A (y + d)(1 - y - d) + s^2 M(d)^2
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [LG-037](#LG-037), [INT-034](#INT-034), [INT-065](#INT-065), [IN-051](#IN-051)
- Feeds: [OUT-088](#OUT-088), [OUT-089](#OUT-089), [OUT-090](#OUT-090), [OUT-091](#OUT-091), [OUT-092](#OUT-092), [OUT-093](#OUT-093), [OUT-094](#OUT-094), [OUT-312](#OUT-312), [CK-055](#CK-055)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; MR 7; sw/strip.py yield_strip; tests: 3; 8; 9; 15; 19

<a id="OUT-088"></a>

#### OUT-088 `yield_strip[class_mean]`: Strip expected class

Yield-strip column: expected class at each shift d.

- Client label: "Expected class at that yield (mean)" (drafted, for review)
- Client definition: The average class at that yield change.
- Section F, order 32, tier standard
- Excel: Summary yield strip column 'expected class' (YS_YIELD_STRIP)
- Unit: count; dimensions: scenario x grid value
- Formula: M(d)
- Fed by: [OUT-087](#OUT-087)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15

<a id="OUT-089"></a>

#### OUT-089 `yield_strip[p_class_over_cap]`: Strip P(class above cap)

Yield-strip column: p(class above cap) at each shift d.

- Client label: "Chance the class exceeds the cap" (drafted, for review)
- Client definition: How likely the class is to be larger than the cap.
- Section F, order 33, tier standard
- Excel: Summary yield strip column 'P(class above cap)' (YS_YIELD_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: 1 - Phi((cap + 0.5 - M(d)) / sqrt(V(d)))
- Fed by: [OUT-087](#OUT-087)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15

<a id="OUT-312"></a>

#### OUT-312 `yield_strip[p_class_below_range]`: Strip P(class below the range floor)

Yield-strip column: P(class < lo) at each shift d (N7).

- Client label: "Chance the class falls below the acceptable range" (drafted, for review)
- Client definition: How likely the class is to be smaller than the low end of the acceptable range.
- Section F, order 33.5, tier standard
- Excel: Summary yield strip column (YS_YIELD_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: 1 - Phi((cap + 0.5 - M(d)) / sqrt(V(d)))
- Fed by: [OUT-087](#OUT-087), [IN-144](#IN-144)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 0D item 4 (N7); spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 9; 32

<a id="OUT-090"></a>

#### OUT-090 `yield_strip[p_class_in_band]`: Strip P(class within band)

Yield-strip column: P(lo <= class <= hi) at each shift d.

- Client label: "Chance within the acceptable range" (drafted, for review)
- Client definition: How likely the class is to fall within the acceptable range.
- Section F, order 34, tier standard
- Excel: Summary yield strip column 'P(class within band)' (YS_YIELD_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: band probability at M(d), V(d)
- Fed by: [OUT-087](#OUT-087), [IN-144](#IN-144), [IN-145](#IN-145)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; sw/contract.py strip_columns; spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 8; 9; 15

<a id="OUT-091"></a>

#### OUT-091 `yield_strip[ntr_mean]`: Strip mean ntr_y1

Yield-strip column: mean ntr_y1 at each shift d.

- Client label: "Total first-year net tuition revenue at that yield (mean, $)" (drafted, for review)
- Client definition: Average revenue at that yield change.
- Section F, order 35, tier standard
- Excel: Summary yield strip column 'mean ntr_y1' (YS_YIELD_STRIP)
- Unit: USD; dimensions: scenario x grid value
- Formula: sum w A (y + d) - K
- Fed by: [OUT-087](#OUT-087)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15

<a id="OUT-092"></a>

#### OUT-092 `yield_strip[p_ntr_y1_ge_target]`: Strip P(ntr_y1 at or above target)

Yield-strip column: p(ntr_y1 at or above target) at each shift d.

- Client label: "Chance revenue meets the goal" (drafted, for review)
- Client definition: How likely revenue is to reach the goal for the entering class.
- Section F, order 36, tier standard
- Excel: Summary yield strip column 'P(ntr_y1 at or above target)' (YS_YIELD_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: 1 - Phi((target_eff - mean(d)) / sqrt(V_n(d)))
- Fed by: [OUT-087](#OUT-087)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15

<a id="OUT-093"></a>

#### OUT-093 `yield_strip[margin_{measure}_{t}]`: Strip median margin

Yield-strip column: median margin at each shift d.

- Client label: "Net margin above median, {measure} (at {t})" (drafted, for review)
- Client definition: Students at or above {t} minus students below it (mean): the headcount buffer protecting a median {measure} of {t}.
- Section F, order 37, tier standard
- Excel: Summary yield strip column 'margin {measure} {t}' (YS_YIELD_STRIP)
- Unit: count; dimensions: scenario x grid value x target
- Formula: sum g A (y + d)
- Fed by: [OUT-087](#OUT-087), [INT-030](#INT-030), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 27

<a id="OUT-094"></a>

#### OUT-094 `yield_strip[p_median_{measure}_{t}]`: Strip P(median holds)

Yield-strip column: p(median holds) at each shift d.

- Client label: "Chance the median {measure} is {t} or higher" (drafted, for review)
- Client definition: How likely the median target is to hold.
- Section F, order 38, tier standard
- Excel: Summary yield strip column 'P(median) {measure} {t}' (YS_YIELD_STRIP)
- Unit: probability; dimensions: scenario x grid value x target
- Formula: median probability at shift d
- Fed by: [OUT-087](#OUT-087), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 yield strip; sw/contract.py strip_columns; tests: 3; 8; 9; 15; 27

<a id="OUT-095"></a>

#### OUT-095 `shift_pts`: Strip yield shift

The shift d of each yield-strip row.

- Client label: "Change in yield compared with the scenario (percentage points)" (drafted, for review)
- Client definition: Percentage points added to every group's yield in that row, on top of the scenario's own yields.
- Section F, order 31, tier standard
- Excel: Summary yield strip column 'shift (pts)'
- Unit: points; dimensions: scenario x grid value
- Formula: = yield shift grid
- Fed by: [IN-051](#IN-051)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 yield strip; tests: 3

<a id="OUT-096"></a>

#### OUT-096 `clip_count`: Yield-strip clip count

Cells with admits whose yield would cross the floor or cap at the largest or smallest grid shift. While it is zero the strip equals the Ledger with the shift entered.

- Client label: "Groups where a yield bound would bind at the largest change" (drafted, for review)
- Client definition: Applicant groups whose yield would pass its floor or cap at the largest yield change; the what-if table ignores the bounds.
- Section H, order 20, tier technical
- Excel: Checks sheet, yield what-if row (the count across scenarios)
- Unit: count; dimensions: scenario
- Formula: count of cells with A > 0 and (y + max d > cap or y + min d < floor)
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [LG-017](#LG-017), [LG-016](#LG-016), [IN-051](#IN-051)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 yield strip; sw/strip.py yield_strip; tests: 3; 15; 19

<a id="OUT-097"></a>

#### OUT-097 `breakeven_shift_class`: Break-even shift for the class

The uniform yield shift (points) that moves the expected class to the target, unclipped.

- Client label: "Yield change, compared with the scenario, that brings the expected class to its target (percentage points)" (drafted, for review)
- Client definition: A straight-line estimate of the yield change at which the expected class equals the class target.
- Section F, order 41, tier standard
- Excel: Summary yield strip break-evens column 'shift that moves the expected class to target (linear approximation)'; named range YS_BREAKEVEN_SHIFT_CLASS
- Unit: points; dimensions: scenario
- Formula: (class_target - M) / sum A x 100
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [IN-098](#IN-098)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 yield strip; MR 7; sw/strip.py yield_strip; tests: 3; 8; 9; 19

<a id="OUT-098"></a>

#### OUT-098 `breakeven_shift_ntr`: Break-even shift for revenue

The uniform yield shift that moves mean ntr_y1 to the effective target, unclipped; blank with no target.

- Client label: "Yield change, compared with the scenario, that brings mean revenue to the goal (percentage points)" (drafted, for review)
- Client definition: A straight-line estimate of the yield change at which mean total first-year net tuition revenue equals the goal for the entering class.
- Section F, order 42, tier standard
- Excel: Summary yield strip break-evens column 'shift that moves mean ntr_y1 to ntr_target (linear approximation)'; named range YS_BREAKEVEN_SHIFT_NTR
- Unit: points; dimensions: scenario
- Formula: (target_eff - mean) / sum w A x 100
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [LG-037](#LG-037), [INT-034](#INT-034)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: N; status: live
- References: spec 3 yield strip; spec 0A A4; sw/strip.py yield_strip; tests: 3; 9; 19; 25

<a id="OUT-099"></a>

#### OUT-099 `pool_strip`: Pool strip

For each pool multiplier m on the grid, replacing the scenario's: class, cap probability, revenue and median and percentile figures. Each quantity is a below-threshold part plus m times an above-threshold part.

- Client label: "What if top-score applications grow more or less than in the base year?" (drafted, for review)
- Client definition: Results when applications from the top score group grow or shrink, with yields held where the scenario puts them.
- Section F, order 50, tier standard
- Excel: Summary 'Pool strip' table; named range PS_POOL_STRIP (rows: scenario x pool multiplier)
- Unit: count; dimensions: scenario x grid value
- Formula: X(m) = X_lo + m X_hi; V(m) = V_lo + m V_hi + s^2 M(m)^2
- Fed by: [INT-042](#INT-042), [INT-043](#INT-043), [INT-044](#INT-044), [INT-045](#INT-045), [INT-046](#INT-046), [INT-047](#INT-047), [INT-048](#INT-048), [INT-049](#INT-049), [IN-052](#IN-052)
- Feeds: [OUT-100](#OUT-100), [OUT-101](#OUT-101), [OUT-102](#OUT-102), [OUT-103](#OUT-103), [OUT-104](#OUT-104), [OUT-105](#OUT-105), [OUT-106](#OUT-106), [OUT-107](#OUT-107), [OUT-108](#OUT-108), [OUT-313](#OUT-313)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; MR 7; sw/strip.py pool_strip; tests: 3; 9; 15; 24

<a id="OUT-100"></a>

#### OUT-100 `pool_strip[growth]`: Pool growth

Pool-strip column: pool growth at each pool multiplier m.

- Client label: "Growth over the base year (%)" (drafted, for review)
- Client definition: The multiple minus one, as a percent.
- Section F, order 53, tier standard
- Excel: Summary pool strip column 'growth (m - 1)' (PS_POOL_STRIP)
- Unit: rate; dimensions: scenario x grid value
- Formula: m - 1
- Fed by: [OUT-099](#OUT-099)
- Feeds: none
- Role: display; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15

<a id="OUT-101"></a>

#### OUT-101 `pool_strip[class_mean]`: Pool-strip expected class

Pool-strip column: expected class at each pool multiplier m.

- Client label: "Expected class at that application level (mean)" (drafted, for review)
- Client definition: The average class at that application level.
- Section F, order 54, tier standard
- Excel: Summary pool strip column 'expected class' (PS_POOL_STRIP)
- Unit: count; dimensions: scenario x grid value
- Formula: M_lo + m M_hi
- Fed by: [OUT-099](#OUT-099)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15

<a id="OUT-102"></a>

#### OUT-102 `pool_strip[p_class_over_cap]`: Pool-strip P(class above cap)

Pool-strip column: p(class above cap) at each pool multiplier m.

- Client label: "Chance the class exceeds the cap" (drafted, for review)
- Client definition: How likely the class is to be larger than the cap.
- Section F, order 55, tier standard
- Excel: Summary pool strip column 'P(class above cap)' (PS_POOL_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: 1 - Phi((cap + 0.5 - M(m)) / sqrt(V(m)))
- Fed by: [OUT-099](#OUT-099)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15

<a id="OUT-313"></a>

#### OUT-313 `pool_strip[p_class_below_range]`: Pool strip P(class below the range floor)

Pool-strip column: P(class < lo) at each multiplier m (N7).

- Client label: "Chance the class falls below the acceptable range" (drafted, for review)
- Client definition: How likely the class is to be smaller than the low end of the acceptable range.
- Section F, order 55.5, tier standard
- Excel: Summary pool strip column (PS_POOL_STRIP)
- Unit: probability; dimensions: scenario x grid value
- Formula: 1 - Phi((cap + 0.5 - M(m)) / sqrt(V(m)))
- Fed by: [OUT-099](#OUT-099), [IN-144](#IN-144)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 0D item 4 (N7); spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 9; 32

<a id="OUT-103"></a>

#### OUT-103 `pool_strip[ntr_mean]`: Pool-strip mean ntr_y1

Pool-strip column: mean ntr_y1 at each pool multiplier m.

- Client label: "Total first-year net tuition revenue at that application level (mean, $)" (drafted, for review)
- Client definition: Average revenue at that application level.
- Section F, order 56, tier standard
- Excel: Summary pool strip column 'mean ntr_y1' (PS_POOL_STRIP)
- Unit: USD; dimensions: scenario x grid value
- Formula: W_lo + m W_hi - K
- Fed by: [OUT-099](#OUT-099)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15

<a id="OUT-104"></a>

#### OUT-104 `pool_strip[ntr_sd]`: Pool-strip SD of ntr_y1

Pool-strip column: sd of ntr_y1 at each pool multiplier m.

- Client label: "Revenue uncertainty: standard deviation of total first-year net tuition revenue ($)" (drafted, for review)
- Client definition: How far total first-year net tuition revenue typically varies around its mean at that application level.
- Section F, order 57, tier standard
- Excel: Summary pool strip column 'SD of ntr_y1' (PS_POOL_STRIP)
- Unit: USD; dimensions: scenario x grid value
- Formula: sqrt(Vn_lo + m Vn_hi + s^2 W(m)^2)
- Fed by: [OUT-099](#OUT-099)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15

<a id="OUT-105"></a>

#### OUT-105 `pool_strip[margin_score_{t}]`: Pool-strip median margin

Pool-strip column: median margin at each pool multiplier m.

- Client label: "Net margin above median, {measure} (at {t})" (drafted, for review)
- Client definition: Students at or above {t} minus students below it (mean): the headcount buffer protecting a median {measure} of {t}.
- Section F, order 58, tier standard
- Excel: Summary pool strip column 'median margin {t}' (PS_POOL_STRIP)
- Unit: count; dimensions: scenario x grid value x target
- Formula: G+(m) - G-(m)
- Fed by: [OUT-099](#OUT-099), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15; 27

<a id="OUT-106"></a>

#### OUT-106 `pool_strip[p_median_score_{t}]`: Pool-strip P(median holds)

Pool-strip column: p(median holds) at each pool multiplier m.

- Client label: "Chance the median {measure} is {t} or higher" (drafted, for review)
- Client definition: How likely the median target is to hold.
- Section F, order 59, tier standard
- Excel: Summary pool strip column 'P(median) {t}' (PS_POOL_STRIP)
- Unit: probability; dimensions: scenario x grid value x target
- Formula: 1 - Phi((-0.5 - G(m)) / sqrt(V_m(m)))
- Fed by: [OUT-099](#OUT-099), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15; 27

<a id="OUT-107"></a>

#### OUT-107 `pool_strip[p_pct_q{q}_{t}]`: Pool-strip P(percentile holds)

Pool-strip column: p(percentile holds) at each pool multiplier m.

- Client label: "Chance the {ordinal} percentile {measure} is {t} or higher" (drafted, for review)
- Client definition: How likely the percentile target is to hold.
- Section F, order 60, tier standard
- Excel: Summary pool strip column 'P({ordinal} percentile at or above {t})' (PS_POOL_STRIP)
- Unit: probability; dimensions: scenario x grid value x target
- Formula: percentile probability from the split parts at m
- Fed by: [OUT-099](#OUT-099), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15; 27

<a id="OUT-108"></a>

#### OUT-108 `pool_strip[marker]`: Growth-to-date marker

Pool-strip column: growth-to-date marker at each pool multiplier m.

- Client label: "Growth to date" (drafted, for review)
- Client definition: Marks the row nearest the growth reported so far.
- Section F, order 61, tier standard
- Excel: Summary pool strip column 'growth to date' (PS_POOL_STRIP)
- Unit: text; dimensions: scenario x grid value
- Formula: marker text on the row nearest 1 + pool_ytd_growth
- Fed by: [OUT-099](#OUT-099), [IN-068](#IN-068), [IN-069](#IN-069), [INT-051](#INT-051), [OUT-199](#OUT-199)
- Feeds: none
- Role: display; response: Y; shock: N; detail: core; client-safe: Y; status: display only
- References: spec 3 pool strip; spec 0A A6; sw/contract.py strip_columns; tests: 3; 9; 15; 24; 26

<a id="OUT-109"></a>

#### OUT-109 `pool_multiplier`: Strip pool multiplier

The pool multiplier m of each pool-strip row.

- Client label: "Top-score applications as a multiple of the base year (1.0 = same as the base year)" (drafted, for review)
- Client definition: Applications at or above the top score group's lower bound, as a multiple of the base year's.
- Section F, order 52, tier standard
- Excel: Summary pool strip column 'pool multiplier m'
- Unit: multiplier; dimensions: scenario x grid value
- Formula: = pool grid
- Fed by: [IN-052](#IN-052)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 pool strip; tests: 3

<a id="OUT-110"></a>

#### OUT-110 `nearest_m`: Growth to date and nearest pool multiplier

The reported growth to date, its date and the grid multiplier nearest 1 + growth (a tie goes to the upper row).

- Client label: "Top-score application growth to date, compared with the same week last cycle; its date; the nearest row" (drafted, for review)
- Client definition: Growth in complete top-score applications against the same week last cycle, with the row it marks.
- Section F, order 51, tier standard
- Excel: Summary pool strip row 'Pool growth to date, its date, and the pool multiplier m nearest 1 + growth'
- Unit: multiplier; dimensions: scalar
- Formula: INDEX(pool grid, 1 + count of midpoints <= 1 + growth)
- Fed by: [IN-068](#IN-068), [IN-069](#IN-069), [INT-051](#INT-051)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: display only
- References: spec 0A A6; R4-13; sw/strip.py pool_strip; tests: 24; 26

<a id="OUT-111"></a>

#### OUT-111 `pool_breakeven_m`: Break-even pool multipliers

The pool multiplier at which the expected class meets the target, or an expected median or percentile margin is zero. Expectations, not probabilities; a note replaces a number off the grid, and 'at most m' marks a ceiling.

- Client label: "Top-score application growth needed to reach the targets" (drafted, for review)
- Client definition: The application multiple at which each target is met on average; a note where no multiple on the grid does it.
- Section F, order 70, tier standard
- Excel: Summary 'Break-even pool multipliers' table; named range PS_POOL_BREAKEVEN_M (rows: scenarios; columns: class, each median threshold, each other percentile target)
- Unit: multiplier; dimensions: scenario x target
- Formula: m_class = (target - M_lo) / M_hi; m_q = -E[M_q]_lo / E[M_q]_hi
- Fed by: [INT-042](#INT-042), [INT-046](#INT-046), [INT-047](#INT-047), [IN-098](#IN-098), [IN-052](#IN-052), [INT-050](#INT-050)
- Feeds: [OUT-112](#OUT-112), [OUT-113](#OUT-113), [OUT-114](#OUT-114)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0A A6; R4-04; F-2; MR 7; sw/strip.py breakeven_m; tests: 3; 9; 24

<a id="OUT-112"></a>

#### OUT-112 `pool_breakeven_m[m_class]`: Break-even pool multiplier for the class

Break-even pool multiplier for the class: a number, 'at most m', or a note.

- Client label: "Application multiple (versus the base year) at which the expected class meets its target" (drafted, for review)
- Client definition: Top-score applications, as a multiple of last year, at which the expected class equals the target.
- Section F, order 71, tier standard
- Excel: Summary break-even table column 'expected class meets the target' (PS_POOL_BREAKEVEN_M)
- Unit: multiplier; dimensions: scenario
- Formula: see the break-even table
- Fed by: [OUT-111](#OUT-111)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 0A A6; R4-04; sw/contract.py POOL_BE; tests: 3; 9; 24

<a id="OUT-113"></a>

#### OUT-113 `pool_breakeven_m[m_median]`: Break-even pool multiplier for a median

Break-even pool multiplier for a median: a number, 'at most m', or a note.

- Client label: "Application multiple (versus the base year) at which the net margin above median, {measure} (at {t}), reaches zero" (drafted, for review)
- Client definition: The application multiple at which the median target holds on average.
- Section F, order 72, tier standard
- Excel: Summary break-even table column 'expected median margin zero: {measure} {t}' (PS_POOL_BREAKEVEN_M)
- Unit: multiplier; dimensions: scenario x target
- Formula: see the break-even table
- Fed by: [OUT-111](#OUT-111), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A6; R4-04; sw/contract.py POOL_BE; tests: 3; 9; 24; 27

<a id="OUT-114"></a>

#### OUT-114 `pool_breakeven_m[m_q]`: Break-even pool multiplier for a percentile

Break-even pool multiplier for a percentile: a number, 'at most m', or a note.

- Client label: "Application multiple (versus the base year) at which the net margin at the {ordinal} percentile, {measure} (at {t}), reaches zero" (drafted, for review)
- Client definition: The application multiple at which the percentile target holds on average.
- Section F, order 73, tier standard
- Excel: Summary break-even table column 'expected margin zero: {ordinal} percentile at {t}' (PS_POOL_BREAKEVEN_M)
- Unit: multiplier; dimensions: scenario x target
- Formula: see the break-even table
- Fed by: [OUT-111](#OUT-111), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 0A A6; R4-04; sw/contract.py POOL_BE; tests: 3; 9; 24; 27

<a id="OUT-115"></a>

#### OUT-115 `class_table`: Class-size table

For each class size N up to the cap, the shrink path cuts admit rates in a fixed order to reach N, and the table shows the class, cap probability, margins, revenue, segment and the admits cut by band.

- Client label: "What does a smaller class cost? Results at class sizes below the scenario's expected class" (drafted, for review)
- Client definition: Results when admit rates are trimmed to reach each class size, lowest-scoring groups first.
- Section F, order 80, tier standard
- Excel: Summary 'Class-size table (shrink path; Middle case)'; named range CT_CLASS_TABLE (rows: scenario x N); live builds only
- Unit: count; dimensions: scenario x N
- Formula: figures re-evaluated at the trimmed admit rates
- Fed by: [INT-057](#INT-057), [INT-052](#INT-052), [IN-029](#IN-029), [LG-034](#LG-034), [INT-059](#INT-059)
- Feeds: [OUT-116](#OUT-116), [OUT-117](#OUT-117), [OUT-118](#OUT-118), [OUT-119](#OUT-119), [OUT-120](#OUT-120), [OUT-121](#OUT-121), [OUT-122](#OUT-122), [OUT-123](#OUT-123), [OUT-124](#OUT-124), [OUT-125](#OUT-125), [OUT-126](#OUT-126), [OUT-127](#OUT-127), [OUT-128](#OUT-128), [OUT-314](#OUT-314)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table, shrink path; spec 0A A3; MR 7; sw/trim.py class_table; tests: 3; 9; 14; 16; 18

<a id="OUT-116"></a>

#### OUT-116 `class_table[f]`: Proportional factor

Class-size table column: proportional factor at each N.

- Client label: "Class size as a share of the expected class" (drafted, for review)
- Client definition: The row's class size divided by the scenario's expected class.
- Section F, order 82, tier standard
- Excel: Summary class-size table column 'f = N / M' (CT_CLASS_TABLE)
- Unit: ratio; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: display; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-117"></a>

#### OUT-117 `class_table[class_mean]`: Class-table expected class

Class-size table column: expected class at each N.

- Client label: "Expected class after trimming (mean)" (drafted, for review)
- Client definition: The average class after trimming.
- Section F, order 83, tier standard
- Excel: Summary class-size table column 'expected class' (CT_CLASS_TABLE)
- Unit: count; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-118"></a>

#### OUT-118 `class_table[p_class_over_cap]`: Class-table P(class above cap)

Class-size table column: p(class above cap) at each N.

- Client label: "Chance the class exceeds the cap" (drafted, for review)
- Client definition: How likely the trimmed class is to be larger than the cap.
- Section F, order 84, tier standard
- Excel: Summary class-size table column 'P(class above cap)' (CT_CLASS_TABLE)
- Unit: probability; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-314"></a>

#### OUT-314 `class_table[p_class_below_range]`: Class table P(class below the range floor)

Class-size table column: P(class < lo) at each class size N (N7).

- Client label: "Chance the class falls below the acceptable range" (drafted, for review)
- Client definition: How likely the trimmed class is to be smaller than the low end of the acceptable range.
- Section F, order 84.5, tier standard
- Excel: Summary class-size table column (CT_CLASS_TABLE)
- Unit: probability; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [IN-144](#IN-144)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: live
- References: spec 0D item 4 (N7); spec 0D PD-1.1 item 2 (C2); DECISIONS Dec 6; tests: 3; 9; 32

<a id="OUT-119"></a>

#### OUT-119 `class_table[margin_{measure}_{t}]`: Class-table median margin

Class-size table column: median margin at each N.

- Client label: "Net margin above median, {measure} (at {t})" (drafted, for review)
- Client definition: Students at or above {t} minus students below it (mean): the headcount buffer protecting a median {measure} of {t}.
- Section F, order 85, tier standard
- Excel: Summary class-size table column 'margin {measure} {t}' (CT_CLASS_TABLE)
- Unit: count; dimensions: scenario x N x target
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14; 27

<a id="OUT-120"></a>

#### OUT-120 `class_table[p_median_{measure}_{t}]`: Class-table P(median holds)

Class-size table column: p(median holds) at each N.

- Client label: "Chance the median {measure} is {t} or higher" (drafted, for review)
- Client definition: How likely the median target is to hold.
- Section F, order 86, tier standard
- Excel: Summary class-size table column 'P(median) {measure} {t}' (CT_CLASS_TABLE)
- Unit: probability; dimensions: scenario x N x target
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14; 27

<a id="OUT-121"></a>

#### OUT-121 `class_table[margin_q{q}_{t}]`: Class-table percentile margin

Class-size table column: percentile margin at each N.

- Client label: "Net margin at the {ordinal} percentile, {measure} (at {t})" (drafted, for review)
- Client definition: How many more students below {t} the class could take, in place of students at or above {t}, before its {ordinal} percentile falls below {t} (mean).
- Section F, order 87, tier standard
- Excel: Summary class-size table column 'margin {ordinal} pct {t} (swaps)' (CT_CLASS_TABLE)
- Unit: count; dimensions: scenario x N x target
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14; 27

<a id="OUT-122"></a>

#### OUT-122 `class_table[p_pct_q{q}_{t}]`: Class-table P(percentile holds)

Class-size table column: p(percentile holds) at each N.

- Client label: "Chance the {ordinal} percentile {measure} is {t} or higher" (drafted, for review)
- Client definition: How likely the percentile target is to hold.
- Section F, order 88, tier standard
- Excel: Summary class-size table column 'P({ordinal} pct at or above {t})' (CT_CLASS_TABLE)
- Unit: probability; dimensions: scenario x N x target
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [INT-024](#INT-024)
- Feeds: none
- Role: derived; response: Y; shock: Y; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14; 27

<a id="OUT-123"></a>

#### OUT-123 `class_table[ntr_y1]`: Class-table ntr_y1

Class-size table column: ntr_y1 at each N.

- Client label: "Total first-year net tuition revenue of the trimmed class (mean, $)" (drafted, for review)
- Client definition: Average revenue of the trimmed class.
- Section F, order 89, tier standard
- Excel: Summary class-size table column 'ntr_y1' (CT_CLASS_TABLE)
- Unit: USD; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-124"></a>

#### OUT-124 `class_table[discount_entering_y1]`: Class-table discount rate

Class-size table column: discount rate at each N.

- Client label: "Discount rate of the trimmed class" (drafted, for review)
- Client definition: Total aid as a share of tuition before aid, for the trimmed class.
- Section F, order 90, tier standard
- Excel: Summary class-size table column 'Discount rate (entering class, first year)' (CT_CLASS_TABLE)
- Unit: ratio; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-125"></a>

#### OUT-125 `class_table[segment_enrolled]`: Class-table segment enrolled

Class-size table column: segment enrolled at each N.

- Client label: "Priority segment students in the trimmed class (mean)" (drafted, for review)
- Client definition: Expected priority-segment students in the trimmed class.
- Section F, order 91, tier standard
- Excel: Summary class-size table column 'segment enrolled' (CT_CLASS_TABLE)
- Unit: count; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-126"></a>

#### OUT-126 `class_table[lowest_band_admitted]`: Lowest band admitted

Class-size table column: lowest band admitted at each N.

- Client label: "Lowest {measure} band admitted" (drafted, for review)
- Client definition: The lowest score band still admitted after trimming.
- Section F, order 92, tier standard
- Excel: Summary class-size table column 'lowest band admitted' (CT_CLASS_TABLE)
- Unit: score; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-127"></a>

#### OUT-127 `class_table[cut_{band}]`: Admits cut by band

Class-size table column: admits cut by band at each N.

- Client label: "Admitted students cut compared with the scenario, {band}" (drafted, for review)
- Client definition: Offers of admission removed in that score band to reach the row's class size.
- Section F, order 93, tier standard
- Excel: Summary class-size table column 'admits cut, {band}' (CT_CLASS_TABLE)
- Unit: count; dimensions: scenario x N x band
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [OUT-214](#OUT-214)
- Feeds: [CK-054](#CK-054)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-128"></a>

#### OUT-128 `class_table[status]`: Class-table row status

Class-size table column: row status at each N.

- Client label: "Can trimming reach this class size?" (drafted, for review)
- Client definition: Whether the class size can be reached by trimming.
- Section F, order 94, tier standard
- Excel: Summary class-size table column 'status' (CT_CLASS_TABLE)
- Unit: text; dimensions: scenario x N
- Formula: see the class-size table
- Fed by: [OUT-115](#OUT-115), [OUT-228](#OUT-228), [OUT-229](#OUT-229), [OUT-230](#OUT-230), [OUT-231](#OUT-231), [INT-058](#INT-058)
- Feeds: none
- Role: display; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 3 class-size table; sw/contract.py strip_columns; tests: 3; 9; 14

<a id="OUT-129"></a>

#### OUT-129 `N`: Class size N

The class size of each class-size table row (from the class what-if list).

- Client label: "Class size (students)" (drafted, for review)
- Client definition: The class size the row trims to.
- Section F, order 81, tier standard
- Excel: Summary class-size table column 'N'
- Unit: count; dimensions: scenario x N
- Formula: = class what-if list
- Fed by: [IN-029](#IN-029)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 3 class-size table; tests: 3; 14

<a id="OUT-130"></a>

#### OUT-130 `changes`: Narrative: changes from parent

Sentence giving the pool multiplier and how many awards and admit rates differ from the parent, with any ignored award entries. Baseline reads 'Baseline: no parent scenario.'

- Client label: "Changes from parent"
- Client definition: What the scenario changes from the scenario it is built from.
- Section H, order 900, tier standard
- Excel: Summary 'Narratives (Middle case)', row 'Changes from parent' per scenario
- Unit: text; dimensions: scenario
- Formula: template filled from What-If counts
- Fed by: [IN-095](#IN-095), [OUT-132](#OUT-132), [OUT-133](#OUT-133), [OUT-135](#OUT-135), [OUT-233](#OUT-233), [OUT-234](#OUT-234)
- Feeds: none
- Role: display; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 8; sw/narrative.py changes; tests: 3; 18

<a id="OUT-131"></a>

#### OUT-131 `outcome`: Narrative: projected outcome

Sentence summarizing class and range, each median's margin and probability, count below the floor, full-tuition and no-award counts, NTR and range, discount, tuition, target and cap, incentive, segment and evidence share, followed by the labels that apply.

- Client label: "Projected outcome"
- Client definition: The scenario's main results in a sentence or two.
- Section H, order 910, tier standard
- Excel: Summary 'Narratives (Middle case)', row 'Projected outcome' per scenario
- Unit: text; dimensions: scenario
- Formula: template filled from Summary figures
- Fed by: [OUT-008](#OUT-008), [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-019](#OUT-019), [OUT-020](#OUT-020), [OUT-015](#OUT-015), [OUT-029](#OUT-029), [OUT-030](#OUT-030), [OUT-038](#OUT-038), [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-047](#OUT-047), [LG-002](#LG-002), [OUT-055](#OUT-055), [OUT-051](#OUT-051), [OUT-205](#OUT-205), [IN-013](#IN-013), [INT-038](#INT-038), [INT-024](#INT-024)
- Feeds: none
- Role: display; response: Y; shock: N; detail: core; client-safe: Y; status: held under hold_position_rows
- References: spec 8; F-1; sw/narrative.py outcome; tests: 3; 18; 27

<a id="OUT-132"></a>

#### OUT-132 `awards_changed`: Awards changed from parent

Cells whose award or full-tuition flag differs from the parent's (entries ignored under the flag excluded).

- Client label: "Groups whose award changed from the parent" (drafted, for review)
- Client definition: Groups whose award differs from the parent scenario.
- Section H, order 1322, tier technical
- Excel: What-If row 'awards changed from parent (cells)'
- Unit: count; dimensions: scenario
- Formula: count of changed award cells
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [IN-090](#IN-090)
- Feeds: [OUT-130](#OUT-130)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 What-If; P2-03; sw/ledger.py award_changes; tests: 3; 18; 19

<a id="OUT-133"></a>

#### OUT-133 `rates_changed`: Admit rates changed from parent

Cells whose admit rate differs from the parent's.

- Client label: "Groups whose admit rate changed from the parent" (drafted, for review)
- Client definition: Groups whose admit rate differs from the parent scenario.
- Section H, order 1323, tier technical
- Excel: What-If row 'admit rates changed from parent (cells)'
- Unit: count; dimensions: scenario
- Formula: count of rate cells <> parent
- Fed by: [IN-112](#IN-112), [IN-090](#IN-090)
- Feeds: [OUT-130](#OUT-130)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 What-If; sw/workbook.py w_levers; tests: 3; 18

<a id="OUT-134"></a>

#### OUT-134 `vrow_cells_changed`: Cells changed from parent

Cells where any per-cell lever differs from the parent's.

- Client label: "Groups changed from the parent (any lever)" (drafted, for review)
- Client definition: Groups that differ from the parent scenario in any lever.
- Section H, order 1324, tier technical
- Excel: What-If row 'cells changed from parent (any lever)'
- Unit: count; dimensions: scenario
- Formula: count of cells with any change
- Fed by: [IN-112](#IN-112), [IN-113](#IN-113), [IN-114](#IN-114), [IN-090](#IN-090)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 What-If; tests: 3; 18

<a id="OUT-135"></a>

#### OUT-135 `awards_ignored`: Award entries ignored

Award entries typed on full-tuition cells, which are ignored while the flag is set; counted apart from changes and listed on Checks.

- Client label: "Award entries ignored (full-tuition flag set)" (drafted, for review)
- Client definition: Awards typed where the full-tuition flag is set, which do not count.
- Section H, order 1325, tier technical
- Excel: What-If row 'award entries ignored (full-tuition flag set)'; What-If note column
- Unit: count; dimensions: scenario
- Formula: count of flagged cells whose award differs from the inherited value
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [OUT-232](#OUT-232)
- Feeds: [OUT-130](#OUT-130)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 What-If; P2-03; sw/ledger.py full_tuition_conflicts; tests: 18; 19

<a id="OUT-136"></a>

#### OUT-136 `AWARD_MATRIX`: Award matrix

The resolved Middle-case award for every cell and scenario: what the policy document carries.

- Client label: "Award matrix: the award each group receives, after the full-tuition flag and the incentive (plan-year dollars)" (drafted, for review)
- Client definition: The award each group receives in each scenario, after the full-tuition flag and the incentive.
- Section H, order 1326, tier technical
- Excel: What-If 'Award matrix' block; named range AWARD_MATRIX (rows: cells; columns: scenarios)
- Unit: USD; dimensions: scenario x cell
- Formula: = Ledger_Middle award
- Fed by: [LG-030](#LG-030)
- Feeds: none
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 15 items 5 and 11; Q-3; sw/ledger.py awards; tests: 3; 9; 19

<a id="OUT-137"></a>

#### OUT-137 `admit rate`: History admit rate

Admits over applications per cell and cohort; the latest cohort's is Baseline's admit rate.

- Client label: "Admit rate"
- Client definition: Share of applicants admitted, by group and year.
- Section H, order 1327, tier technical
- Excel: History panel 'Admit rate'
- Unit: rate; dimensions: cell x cohort
- Formula: admits / applications
- Fed by: [IN-122](#IN-122), [IN-121](#IN-121)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 History; App F 3, 5; tests: 3

<a id="OUT-138"></a>

#### OUT-138 `award % of tuition`: History award as share of tuition

Award over that cohort's tuition per cell and cohort.

- Client label: "Mean award as a share of tuition"
- Client definition: Average award as a share of tuition.
- Section H, order 1328, tier technical
- Excel: History panel 'Award % of tuition'
- Unit: ratio; dimensions: cell x cohort
- Formula: award / tuition_by_cohort
- Fed by: [IN-123](#IN-123), [IN-008](#IN-008)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 History; App F 3, 5; tests: 3

<a id="OUT-139"></a>

#### OUT-139 `history yield`: History yield

Enrolled over admits per cell and cohort; base yield pools these.

- Client label: "Yield"
- Client definition: Share of admitted students who enrolled.
- Section H, order 1329, tier technical
- Excel: History panel 'Yield'
- Unit: rate; dimensions: cell x cohort
- Formula: enrolled / admits
- Fed by: [IN-124](#IN-124), [IN-122](#IN-122)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 History; App F 3, 5; tests: 3

<a id="OUT-140"></a>

#### OUT-140 `history totals`: History totals

Panel totals by residency, segment and overall (award as an admit-weighted mean). Checks compares the groups with the overall total.

- Client label: "Total {group}"
- Client definition: Totals by residency, segment and overall.
- Section H, order 1330, tier technical
- Excel: History rows 'Total in-state', 'Total out-of-state', 'Total segment {name}', 'Total outside any segment', 'Total'
- Unit: count; dimensions: group x cohort
- Formula: SUMPRODUCT by group
- Fed by: [IN-121](#IN-121), [IN-122](#IN-122), [IN-124](#IN-124), [IN-123](#IN-123), [IN-116](#IN-116), [IN-117](#IN-117)
- Feeds: [CK-018](#CK-018), [CK-019](#CK-019)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 History; sw/workbook.py w_history; tests: 3

<a id="OUT-141"></a>

#### OUT-141 `history tuition row`: History tuition row

Tuition by cohort, shown with the panels.

- Client label: "Tuition (published, first year)"
- Client definition: Published first-year tuition by year.
- Section H, order 1331, tier technical
- Excel: History row 'Tuition (published, first year)'
- Unit: USD; dimensions: cohort
- Formula: = tuition_by_cohort
- Fed by: [IN-008](#IN-008)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 History; tests: 3

<a id="OUT-142"></a>

#### OUT-142 `aba509_reconciliation[first_year_class]`: 509 check: first-year class

The cell data's count (first-year class) beside the published ABA 509 figure, and whether they agree. Report only.

- Client label: "First-year class (students)"
- Client definition: First-year class in the data and the public form.
- Section H, order 1332, tier technical
- Excel: History 509 block row 'first-year class' (columns: cells, 509, verdict per cohort)
- Unit: count; dimensions: cohort
- Formula: cells: SUM over cells; verdict: agrees, differs or not given
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-119](#IN-119), [IN-076](#IN-076), [OUT-244](#OUT-244), [OUT-245](#OUT-245), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-143"></a>

#### OUT-143 `aba509_reconciliation[without_score]`: 509 check: without a score

The cell data's count (without a score) beside the published ABA 509 figure, and whether they agree. Report only.

- Client label: "Students without a score"
- Client definition: Students without a score in the data and the public form.
- Section H, order 1333, tier technical
- Excel: History 509 block row 'without a score' (columns: cells, 509, verdict per cohort)
- Unit: count; dimensions: cohort
- Formula: cells: SUM over cells; verdict: agrees, differs or not given
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-119](#IN-119), [IN-077](#IN-077), [OUT-244](#OUT-244), [OUT-245](#OUT-245), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-144"></a>

#### OUT-144 `aba509_reconciliation[without_gpa]`: 509 check: without a GPA

The cell data's count (without a GPA) beside the published ABA 509 figure, and whether they agree. Report only.

- Client label: "Students without a GPA"
- Client definition: Students without a GPA in the data and the public form.
- Section H, order 1334, tier technical
- Excel: History 509 block row 'without a GPA' (columns: cells, 509, verdict per cohort)
- Unit: count; dimensions: cohort
- Formula: cells: SUM over cells; verdict: agrees, differs or not given
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-119](#IN-119), [IN-078](#IN-078), [OUT-244](#OUT-244), [OUT-245](#OUT-245), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-145"></a>

#### OUT-145 `aba509_reconciliation[score_p25]`: 509 check: score 25th percentile

The range of score bands that can hold the 25th percentile of enrollees with a score, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published {measure} 25th percentile"
- Client definition: Published 25th percentile score and whether the data allow it.
- Section H, order 1335, tier technical
- Excel: History 509 block row '{measure} 25th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-079](#IN-079), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-146"></a>

#### OUT-146 `aba509_reconciliation[score_p50]`: 509 check: score 50th percentile

The range of score bands that can hold the 50th percentile of enrollees with a score, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published {measure} median (50th percentile)"
- Client definition: Published median score and whether the data allow it.
- Section H, order 1336, tier technical
- Excel: History 509 block row '{measure} 50th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-080](#IN-080), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-147"></a>

#### OUT-147 `aba509_reconciliation[score_p75]`: 509 check: score 75th percentile

The range of score bands that can hold the 75th percentile of enrollees with a score, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published {measure} 75th percentile"
- Client definition: Published 75th percentile score and whether the data allow it.
- Section H, order 1337, tier technical
- Excel: History 509 block row '{measure} 75th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-118](#IN-118), [IN-081](#IN-081), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-148"></a>

#### OUT-148 `aba509_reconciliation[gpa_p25]`: 509 check: gpa 25th percentile

The range of GPA bands that can hold the 25th percentile of enrollees with a GPA, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published GPA 25th percentile"
- Client definition: Published 25th percentile GPA and whether the data allow it.
- Section H, order 1338, tier technical
- Excel: History 509 block row '{measure} 25th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-119](#IN-119), [IN-082](#IN-082), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-149"></a>

#### OUT-149 `aba509_reconciliation[gpa_p50]`: 509 check: gpa 50th percentile

The range of GPA bands that can hold the 50th percentile of enrollees with a GPA, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published GPA median (50th percentile)"
- Client definition: Published median GPA and whether the data allow it.
- Section H, order 1339, tier technical
- Excel: History 509 block row '{measure} 50th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-119](#IN-119), [IN-083](#IN-083), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-150"></a>

#### OUT-150 `aba509_reconciliation[gpa_p75]`: 509 check: gpa 75th percentile

The range of GPA bands that can hold the 75th percentile of enrollees with a GPA, beside the published figure, and whether it is consistent. Report only.

- Client label: "Published GPA 75th percentile"
- Client definition: Published 75th percentile GPA and whether the data allow it.
- Section H, order 1340, tier technical
- Excel: History 509 block row '{measure} 75th percentile'
- Unit: text; dimensions: cohort
- Formula: band range from cumulative band shares; consistent if the published figure lies in it
- Fed by: [IN-124](#IN-124), [IN-119](#IN-119), [IN-084](#IN-084), [OUT-246](#OUT-246), [OUT-247](#OUT-247), [OUT-243](#OUT-243)
- Feeds: [CK-032](#CK-032)
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; sw/ledger.py aba509_reconciliation; tests: 3; 9

<a id="OUT-151"></a>

#### OUT-151 `top_quartile_merit`: Merit to the top quartile

Merit dollars to the first quarter of the class by academic position (score band, then GPA class; unscored last), with the position that straddles the line counted in proportion.

- Client label: "Total merit aid to the top quarter of the class ($)" (drafted, for review)
- Client definition: Merit dollars to the highest-ranked quarter of expected students (by score, then GPA).
- Section G, order 50, tier standard
- Excel: Distribution 'Counts and shares by scenario' rows 'Merit dollars to the top quartile of enrolled [USD]'
- Unit: USD; dimensions: scenario x case
- Formula: SUMPRODUCT(position share in top quartile, position merit)
- Fed by: [INT-060](#INT-060), [INT-063](#INT-063)
- Feeds: [OUT-153](#OUT-153)
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 6 Distribution; R4-16; sw/ledger.py top_quartile_merit; tests: 3; 9; 19

<a id="OUT-152"></a>

#### OUT-152 `merit (Distribution)`: Merit dollars (Distribution)

Merit dollars by scenario and case, the denominator of the top-quartile share.

- Client label: "Total merit aid ($)" (drafted, for review)
- Client definition: Total merit awards paid to the expected entering class in its first year.
- Section G, order 60, tier standard
- Excel: Distribution 'Counts and shares by scenario' rows 'Merit dollars [USD]'
- Unit: USD; dimensions: scenario x case
- Formula: SUM(merit $)
- Fed by: [LG-036](#LG-036)
- Feeds: [OUT-153](#OUT-153)
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 6 Distribution; tests: 3; 9

<a id="OUT-153"></a>

#### OUT-153 `top_quartile_merit_share`: Top-quartile merit share

Merit to the top quartile over all merit (zero when merit is zero). How concentrated merit is at the top of the class.

- Client label: "Share of merit aid going to the top quarter of the class" (drafted, for review)
- Client definition: Merit dollars to the highest-ranked quarter of expected students (by score, then GPA), as a share of all merit dollars.
- Section G, order 40, tier standard
- Excel: Distribution 'Counts and shares by scenario' rows 'Share of merit dollars to the top quartile of enrolled [ratio]'; named range DIST_TOP_QUARTILE_MERIT_SHARE
- Unit: ratio; dimensions: scenario x case
- Formula: top-quartile merit / merit
- Fed by: [OUT-151](#OUT-151), [OUT-152](#OUT-152)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: core; client-safe: Y; status: live
- References: spec 6 Distribution; spec 0A A8; R4-05; sw/ledger.py top_quartile_merit; tests: 3; 9; 19

<a id="OUT-154"></a>

#### OUT-154 `STEP_SIZES`: Step sizes

Award at a score band minus the award at the next lower band present, within each residency, segment and GPA class. A plain table with no threshold or flag.

- Client label: "Award steps between adjacent score bands ($)" (drafted, for review)
- Client definition: The award at one score band minus the award at the next lower band, within the same residency, segment and GPA group.
- Section G, order 70, tier technical
- Excel: Distribution 'Step sizes' table; named range STEP_SIZES (rows: adjacent band pairs within residency x segment x GPA class; columns: scenarios)
- Unit: USD; dimensions: step x scenario
- Formula: award(upper band) - award(lower band)
- Fed by: [LG-030](#LG-030)
- Feeds: none
- Role: derived; response: N; shock: N; detail: core; client-safe: Y; status: live
- References: spec 6 Distribution; spec 15 item 6; App F 25; sw/ledger.py awards; tests: 3; 9

<a id="OUT-155"></a>

#### OUT-155 `build id`: RunLog: build id

Hash of the config, cell data, scenario file, requirements.lock and generator code; two builds share it only if they are the same apart from the timestamp.

- Client label: "build id"
- Client definition: none
- Section H, order 1345, tier technical
- Excel: RunLog row 'build id'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-156"></a>

#### OUT-156 `git commit`: RunLog: git commit

Commit of the repository at build time.

- Client label: "git commit"
- Client definition: none
- Section H, order 1346, tier technical
- Excel: RunLog row 'git commit'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-157"></a>

#### OUT-157 `config`: RunLog: config

Path of the client config.

- Client label: "config"
- Client definition: none
- Section H, order 1347, tier technical
- Excel: RunLog row 'config'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-158"></a>

#### OUT-158 `config hash (sha256)`: RunLog: config hash (sha256)

Hash of the config file.

- Client label: "config hash (sha256)"
- Client definition: none
- Section H, order 1348, tier technical
- Excel: RunLog row 'config hash (sha256)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-159"></a>

#### OUT-159 `data source`: RunLog: data source

Where the cell data came from (file, or synthetic with seed).

- Client label: "data source"
- Client definition: none
- Section H, order 1349, tier technical
- Excel: RunLog row 'data source'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-160"></a>

#### OUT-160 `data hash (sha256 of the cell table)`: RunLog: data hash (sha256 of the cell table)

Hash of the cell table.

- Client label: "data hash (sha256 of the cell table)"
- Client definition: none
- Section H, order 1350, tier technical
- Excel: RunLog row 'data hash (sha256 of the cell table)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-161"></a>

#### OUT-161 `scenarios`: RunLog: scenarios

Path of the scenario file.

- Client label: "scenarios"
- Client definition: none
- Section H, order 1351, tier technical
- Excel: RunLog row 'scenarios'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-162"></a>

#### OUT-162 `scenarios hash (sha256)`: RunLog: scenarios hash (sha256)

Hash of the scenario file.

- Client label: "scenarios hash (sha256)"
- Client definition: none
- Section H, order 1352, tier technical
- Excel: RunLog row 'scenarios hash (sha256)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-163"></a>

#### OUT-163 `requirements.lock hash (sha256)`: RunLog: requirements.lock hash (sha256)

Hash of the pinned dependency list.

- Client label: "requirements.lock hash (sha256)"
- Client definition: none
- Section H, order 1353, tier technical
- Excel: RunLog row 'requirements.lock hash (sha256)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-164"></a>

#### OUT-164 `code hash (sha256 of sw/*.py)`: RunLog: code hash (sha256 of sw/*.py)

Hash of the generator code.

- Client label: "code hash (sha256 of sw/*.py)"
- Client definition: none
- Section H, order 1354, tier technical
- Excel: RunLog row 'code hash (sha256 of sw/*.py)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-165"></a>

#### OUT-165 `uncommitted files`: RunLog: uncommitted files

Files changed since the commit, if any.

- Client label: "uncommitted files"
- Client definition: none
- Section H, order 1355, tier technical
- Excel: RunLog row 'uncommitted files'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-166"></a>

#### OUT-166 `cached values`: RunLog: cached values

Whether the cached values are the build's results or the -999 sentinel.

- Client label: "cached values"
- Client definition: none
- Section H, order 1356, tier technical
- Excel: RunLog row 'cached values'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-167"></a>

#### OUT-167 `timestamp`: RunLog: timestamp

Build time; the only field that differs between two builds of the same inputs.

- Client label: "timestamp"
- Client definition: none
- Section H, order 1357, tier technical
- Excel: RunLog row 'timestamp'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-168"></a>

#### OUT-168 `response source`: RunLog: response source

The response's source label (placeholder slopes).

- Client label: "response source"
- Client definition: none
- Section H, order 1358, tier technical
- Excel: RunLog row 'response source'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-169"></a>

#### OUT-169 `shock source`: RunLog: shock source

Shock source and s.

- Client label: "shock source"
- Client definition: none
- Section H, order 1359, tier technical
- Excel: RunLog row 'shock source'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-170"></a>

#### OUT-170 `mode`: RunLog: mode

Live or Reproduce build.

- Client label: "mode"
- Client definition: none
- Section H, order 1360, tier technical
- Excel: RunLog row 'mode'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: [IN-070](#IN-070)
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-171"></a>

#### OUT-171 `python`: RunLog: python

Python version.

- Client label: "python"
- Client definition: none
- Section H, order 1361, tier technical
- Excel: RunLog row 'python'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-172"></a>

#### OUT-172 `xlsxwriter`: RunLog: xlsxwriter

XlsxWriter version.

- Client label: "xlsxwriter"
- Client definition: none
- Section H, order 1362, tier technical
- Excel: RunLog row 'xlsxwriter'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-173"></a>

#### OUT-173 `LibreOffice acceptance version (config/tools.yaml)`: RunLog: LibreOffice acceptance version (config/tools.yaml)

LibreOffice version the parity results are accepted on.

- Client label: "LibreOffice acceptance version (config/tools.yaml)"
- Client definition: none
- Section H, order 1363, tier technical
- Excel: RunLog row 'LibreOffice acceptance version (config/tools.yaml)'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-174"></a>

#### OUT-174 `hold_position_rows`: RunLog: hold_position_rows

Whether median and percentile figures are held in this build.

- Client label: "hold_position_rows"
- Client definition: none
- Section H, order 1364, tier technical
- Excel: RunLog row 'hold_position_rows'
- Unit: text; dimensions: build
- Formula: written at build
- Fed by: [IN-085](#IN-085)
- Feeds: none
- Role: display; response: N; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 6 RunLog; P21-03; sw/build.py; sw/workbook.py w_runlog; tests: 3

<a id="OUT-175"></a>

#### OUT-175 `RESPONSE_LABEL`: Response label

Carried by every output that depends on the placeholder response slopes, on every response-dependent sheet and Summary section.

- Client label: "Response based on client-input"
- Client definition: Every figure that depends on how admitted students respond to aid rests on the school's own input, not on an estimate.
- Section H, order 1410, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7

<a id="OUT-176"></a>

#### OUT-176 `ASSUMPTION_LABEL`: Client-input assumption label

Added to the narrative of any scenario with a non-zero yield shift or application lift.

- Client label: "Includes client-input assumptions (yield shift, application lift)"
- Client definition: The scenario adds assumptions of its own: a change in yield or in applications.
- Section H, order 1411, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7

<a id="OUT-177"></a>

#### OUT-177 `SHOCK_LABEL`: Year-to-year variation label

Beside every probability and range while the shock source is public; s_year, s_base, H and s are filled in (Excel: live from Inputs). The illustrative text is SHOCK_LABEL_ILLUSTRATIVE.

- Client label: "Year-to-year variation included: {s_year} from public ABA data on law school yields (fall 2011 to 2025 entering classes) plus {s_base} for the uncertainty in a starting point built from {H} of your past classes; combined {s}." (drafted, for review)
- Client definition: Chances and likely ranges allow for year-to-year swings in yield: a part measured from public law school data and a part for the uncertainty in a starting point built from a few of your past classes.
- Section H, order 1412, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-011](#OUT-011), [OUT-012](#OUT-012), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-043](#OUT-043), [OUT-046](#OUT-046), [OUT-061](#OUT-061)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C; spec 4; sw/labels.py; tests: 0; 7; 30

<a id="OUT-178"></a>

#### OUT-178 `SEGMENT_SHARE_LABEL`: Segment share label

On every segment figure while the segment share is assumed rather than from client counts.

- Client label: "Segment share assumed, not from client data"
- Client definition: The size of the priority segment is assumed, not taken from the school's counts.
- Section H, order 1413, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7

<a id="OUT-179"></a>

#### OUT-179 `RANGE_OUTCOME`: Range kind: outcome range

Names the 90% outcome range (Middle case) in range labels and the README; never combined with the case range.

- Client label: "Likely range (90%)" (drafted, for review)
- Client definition: A range the result falls in about nine years in ten.
- Section H, order 1414, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7

<a id="OUT-180"></a>

#### OUT-180 `RANGE_CASES`: Range kind: price-response cases

Names the Low and High case range in labels and the README.

- Client label: "Less and more responsive cases (how strongly admitted students respond to aid)"
- Client definition: Results if admitted students respond less or more to aid than in the middle case.
- Section H, order 1415, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7

<a id="OUT-181"></a>

#### OUT-181 `RANGE_OUTCOME_NOTE`: Outcome range note

Explains what the 90% outcome range covers.

- Client label: "enrollment chance and year-to-year variation, middle case"
- Client definition: What the likely range allows for.
- Section H, order 1416, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-182"></a>

#### OUT-182 `RANGE_CASES_NOTE`: Case range note

Says the Low and High cases use placeholder slopes.

- Client label: "placeholder response values for now"
- Client definition: The less and more responsive cases use placeholder values for now.
- Section H, order 1417, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-183"></a>

#### OUT-183 `PROB_UNDER`: Probability text below 5%

Shown instead of a probability below 5% while the shock is illustrative.

- Client label: "under 5%"
- Client definition: Shown in place of a chance below 5% while year-to-year variation is assumed.
- Section H, order 1418, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-011](#OUT-011), [OUT-012](#OUT-012), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-043](#OUT-043), [OUT-046](#OUT-046), [OUT-061](#OUT-061)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7; 19

<a id="OUT-184"></a>

#### OUT-184 `PROB_OVER`: Probability text above 95%

Shown instead of a probability above 95% while the shock is illustrative.

- Client label: "over 95%"
- Client definition: Shown in place of a chance above 95% while year-to-year variation is assumed.
- Section H, order 1419, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-011](#OUT-011), [OUT-012](#OUT-012), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-043](#OUT-043), [OUT-046](#OUT-046), [OUT-061](#OUT-061)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 0; 7; 19

<a id="OUT-185"></a>

#### OUT-185 `DISCOUNT_LABEL`: Discount rate label

Summary and class-table label of the entering-class first-year discount rate.

- Client label: "Discount rate (entering class, first year)"
- Client definition: Total aid as a share of first-year tuition before aid.
- Section H, order 1420, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-186"></a>

#### OUT-186 `NEED_LABEL`: Need-based aid rule, in words

Inputs label stating need total, reference class and rate per enrollee.

- Client label: "Total need-based aid: {total} at a class of {ref} ({rate} per student; grows or shrinks with the class)"
- Client definition: How need-based aid is set: a fixed amount per student.
- Section H, order 1421, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: [INT-019](#INT-019)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 7

<a id="OUT-187"></a>

#### OUT-187 `STICKER_LABEL`: Sticker-price label

On the tuition what-if: the demand effect of a tuition change is not modeled.

- Client label: "Higher published tuition is not assumed to change applications or enrollment."
- Client definition: Higher tuition is not assumed to change how many admitted students enroll.
- Section H, order 1422, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-188"></a>

#### OUT-188 `NET_TUITION_FIXED`: Fixed-dollar line template

Sentence template of the fixed-dollar net-tuition line.

- Client label: "Awards fixed in dollars: every student below full tuition pays {diff} more than at base-year tuition."
- Client definition: What students pay when awards stay fixed in dollars.
- Section H, order 1423, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-086](#OUT-086)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-189"></a>

#### OUT-189 `NET_TUITION_SCALED`: Scaled line template

Sentence template of the scaled net-tuition line.

- Client label: "Awards scaled with tuition: a student pays {p} x (base-year tuition minus award) more, for example {x} at an award of {award}."
- Client definition: What students pay when awards rise with tuition.
- Section H, order 1424, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-086](#OUT-086)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-190"></a>

#### OUT-190 `POOL_STRIP_LABEL`: Pool strip label

Pool strip title: yield is held constant as the pool changes.

- Client label: "each group's yield held constant as applications change"
- Client definition: The application what-if keeps each group's yield where the scenario puts it.
- Section H, order 1425, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-191"></a>

#### OUT-191 `POOL_YTD_LABEL`: Growth-to-date caveat

Beside the pool growth to date: final growth may differ if applicants file earlier or later.

- Client label: "growth to date; final growth may differ if applicants file earlier or later than last year"
- Client definition: Growth so far may not match final growth.
- Section H, order 1426, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-192"></a>

#### OUT-192 `LINEAR_APPROX`: Linear approximation label

On the yield-strip break-even shifts.

- Client label: "straight-line estimate"
- Client definition: The figure is a straight-line estimate.
- Section H, order 1427, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-193"></a>

#### OUT-193 `RHO_SENSITIVITY`: Correlation sensitivity text

Explains the rho 0.5 rows.

- Client label: "if high- and lower-scoring admits' yields move differently from year to year"
- Client definition: The sensitivity case in which the two groups' yields move less in step.
- Section H, order 1428, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-194"></a>

#### OUT-194 `PCT_APPROX_LABEL`: Percentile approximation text

Flags a percentile probability with fewer than 20 expected below t.

- Client label: "approximate (fewer than 20 students expected below the target score)" (drafted, for review)
- Client definition: A percentile chance resting on few students.
- Section H, order 1429, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-026](#OUT-026)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 22

<a id="OUT-195"></a>

#### OUT-195 `BAND_NOT_SCORE_LABEL`: Band-not-score text

On the spread rows: the figure is a band, not a score, unless the band is one point wide.

- Client label: "a band of scores, or a single score where the band is one point wide"
- Client definition: A score band, not an exact score; a band one point wide prints as its single score.
- Section H, order 1430, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; spec 0G item 8 (PF-11); tests: 7; 22

<a id="OUT-196"></a>

#### OUT-196 `CONTINUING_LABEL`: Continuing revenue label

On the continuing-revenue row: client-supplied, attrition and renewals not modeled.

- Client label: "continuing-student revenue from the client's counts and award totals at the scenario's tuition; full-tuition awards renewed at the new tuition; attrition and transfers as supplied by the client"
- Client definition: Continuing-student revenue comes from the school.
- Section H, order 1431, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-044](#OUT-044)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 25

<a id="OUT-197"></a>

#### OUT-197 `CONTINUING_MOVES`: Continuing revenue moves text

Tuition what-if note under all_jd.

- Client label: "continuing-student revenue recalculated at each tuition: paying continuing students x tuition, less their awards"
- Client definition: The tuition what-if recalculates continuing revenue at each tuition.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-082](#OUT-082)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 25

<a id="OUT-198"></a>

#### OUT-198 `POOL_BREAKEVEN_LABEL`: Break-even pool multiplier label

Explains the break-even table: an expectation, not a probability.

- Client label: "application multiple (versus the base year) at which the expected class meets the target or the mean net margin reaches zero; not a chance"
- Client definition: An application multiple, not a chance.
- Section H, order 1433, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 24

<a id="OUT-199"></a>

#### OUT-199 `POOL_YTD_MARKER`: Growth-to-date marker text

Marks the pool-strip row nearest 1 + growth.

- Client label: "growth to date ({as_of}) is about here"
- Client definition: Marks the row nearest the growth reported so far.
- Section H, order 1434, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-108](#OUT-108)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24; 26

<a id="OUT-200"></a>

#### OUT-200 `POOL_YTD_NO_DATE`: No-date text

Used in the marker when no as-of date is given.

- Client label: "date not given"
- Client definition: No date was given for the growth figure.
- Section H, order 1435, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 26

<a id="OUT-201"></a>

#### OUT-201 `PCT_MARGIN_UNIT`: Percentile margin unit text

Explains that the percentile margin counts swaps.

- Client label: "net margin counted in swaps: replacing a student at or above the target score with one below it uses one; adding a student below it, without removing one, uses less than one" (drafted, for review)
- Client definition: How a percentile cushion is counted.
- Section H, order 1436, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 22

<a id="OUT-202"></a>

#### OUT-202 `GPA_PCT_NOTE`: GPA percentile note

States that GPA percentiles are not supported.

- Client label: "GPA percentiles are not supported (the data have one GPA boundary)."
- Client definition: Only score percentiles are supported.
- Section H, order 1437, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-203"></a>

#### OUT-203 `PCT_MARGIN_SWAPS`: Swaps label

Part of each percentile margin row label.

- Client label: "swaps: students below the target score who could replace students at or above it" (drafted, for review)
- Client definition: How a percentile cushion is counted.
- Section H, order 1438, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 27

<a id="OUT-204"></a>

#### OUT-204 `PCT_TIE_RULE`: Tie rule text

States the inclusive tie rule on the Summary and README.

- Client label: "counts as met when exactly the target share is below the score; the ABA averages the two middle scores, so near a tie this can read a few points high" (drafted, for review)
- Client definition: How a tie at the target score is counted.
- Section H, order 1439, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 22; 27

<a id="OUT-205"></a>

#### OUT-205 `HOLD_POSITION`: Hold text

Replaces every median and percentile figure while the hold build setting is true.

- Client label: "held until the LSAT basis is confirmed" (drafted, for review)
- Client definition: Median and percentile figures are withheld until the school confirms which score the bands use.
- Section H, order 1440, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-131](#OUT-131)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: held under hold_position_rows
- References: spec 4; sw/labels.py; tests: 27

<a id="OUT-206"></a>

#### OUT-206 `POOL_BE_ANY`: Break-even note: any pool size

Break-even note when the target holds with no pool growth.

- Client label: "holds at any application level"
- Client definition: The target holds with no growth in top-score applications.
- Section H, order 1441, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [INT-050](#INT-050)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24

<a id="OUT-207"></a>

#### OUT-207 `POOL_BE_NOT_REACHED`: Break-even note: not reached

Break-even note when pool growth cannot reach the target.

- Client label: "not reached by growth"
- Client definition: Growth in applications does not bring the target within reach.
- Section H, order 1442, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [INT-050](#INT-050)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24

<a id="OUT-208"></a>

#### OUT-208 `POOL_BE_ABOVE_GRID`: Break-even note: above grid

Break-even note when m is above the pool grid.

- Client label: "above the largest multiple in the table"
- Client definition: The multiple needed is above the largest one in the table.
- Section H, order 1443, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [INT-050](#INT-050)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24

<a id="OUT-209"></a>

#### OUT-209 `POOL_BE_BELOW_GRID`: Break-even note: below grid

Break-even note when m is below the pool grid.

- Client label: "below the smallest multiple in the table"
- Client definition: The multiple needed is below the smallest one in the table.
- Section H, order 1444, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [INT-050](#INT-050)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24

<a id="OUT-210"></a>

#### OUT-210 `POOL_YTD_TIE`: Marker tie rule

States that a tie between grid rows goes to the upper row.

- Client label: "a tie between two grid rows goes to the upper row"
- Client definition: How the growth marker settles a tie between two rows.
- Section H, order 1445, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24; 26

<a id="OUT-211"></a>

#### OUT-211 `NOT_USED_ENTERING`: Not-used text

Shown in the JD revenue rows under entering_y1.

- Client label: "not used (the goal covers the entering class only)" (drafted, for review)
- Client definition: The figure applies only when the goal covers the whole JD program.
- Section H, order 1446, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-044](#OUT-044), [OUT-082](#OUT-082)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 25; 27

<a id="OUT-212"></a>

#### OUT-212 `NEED_DEPARTURE_NOTE`: Need departure note

States that a scenario's need departure is a fixed amount.

- Client label: "a scenario's need_total departure from need.total is a fixed dollar amount (it does not scale with class); need.total itself scales with class"
- Client definition: none
- Section H, order 1448, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 4; sw/labels.py; tests: 19

<a id="OUT-213"></a>

#### OUT-213 `POOL_BE_AT_MOST`: Ceiling break-even text

A break-even that is a ceiling: the target fails beyond m.

- Client label: "at most {m}"
- Client definition: A ceiling: the target holds up to this multiple and fails beyond it.
- Section H, order 1449, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [INT-050](#INT-050)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 24; 27

<a id="OUT-214"></a>

#### OUT-214 `LOWEST_BAND`: Lowest band text

Names the lowest score band ('below' the next bound).

- Client label: "below {b}"
- Client definition: The lowest score band.
- Section H, order 1450, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-028](#OUT-028), [OUT-127](#OUT-127)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 27

<a id="OUT-215"></a>

#### OUT-215 `HELD_COLUMNS`: Held columns heading

Heading of the collapsed held strip columns in the PDF render.

- Client label: "median and percentile figures"
- Client definition: Heading of withheld columns in the printed copy.
- Section H, order 1451, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: held under hold_position_rows
- References: spec 4; sw/labels.py; tests: 10; 27

<a id="OUT-216"></a>

#### OUT-216 `LEGEND_NAMES`: Legend names

Plain names of the labels in the Summary 'Labels and range kinds' legend.

- Client label: "SHOCK_LABEL: Year-to-year variation; RESPONSE_LABEL: Response; ASSUMPTION_LABEL: Client-input assumptions; SEGMENT_SHARE_LABEL: Segment share; SEGMENT_ALLOCATED_LABEL: Segment counts; PCT_APPROX_LABEL: Approximate percentile; BAND_NOT_SCORE_LABEL: Score bands; CONTINUING_LABEL: Continuing students; POOL_BREAKEVEN_LABEL: Break-even application multiple"
- Client definition: Plain names of the labels in the notes on method.
- Section H, order 1452, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-217"></a>

#### OUT-217 `LEGEND_PROB`: Legend: probability display

Legend line on the clamped probability display (shown while the shock source is illustrative or public).

- Client label: "chances below 5% read '{under}' and above 95% read '{over}'"
- Client definition: How the smallest and largest chances are shown.
- Section H, order 1453, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-218"></a>

#### OUT-218 `LEGEND_NEED`: Legend: need aid

Legend line on how need aid scales.

- Client label: "need aid scales with the class at a fixed amount per enrollee; a scenario's change to total need aid is a fixed dollar amount and does not scale with the class"
- Client definition: How need-based aid changes with the class.
- Section H, order 1454, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-219"></a>

#### OUT-219 `LEGEND_TIE`: Legend: tie rule

Legend line stating the tie rule.

- Client label: "a median or percentile target {rule}"
- Client definition: How a tie at the target score is counted.
- Section H, order 1455, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-220"></a>

#### OUT-220 `LEGEND_HELD`: Legend: held figures

Legend line on held figures, with this workbook's state.

- Client label: "until the LSAT basis is confirmed, every LSAT median and percentile figure reads '{hold}'; GPA figures show. This workbook: {state}"
- Client definition: Which figures are withheld, and whether this workbook withholds them.
- Section H, order 1456, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7; 27

<a id="OUT-221"></a>

#### OUT-221 `NO_SEGMENT_CELLS`: No-segment text

Every segment figure when the active segment has no cells.

- Client label: "no priority-segment students in the data"
- Client definition: The data have no students in the priority segment.
- Section H, order 1457, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 17

<a id="OUT-222"></a>

#### OUT-222 `SEGMENT_APPROX`: Segment approximation text

Flags a segment probability with fewer than 30 expected.

- Client label: "approximate (fewer than 30 students expected)"
- Client definition: A segment chance resting on few students.
- Section H, order 1458, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-064](#OUT-064)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-223"></a>

#### OUT-223 `INCENTIVE_VALID`: Incentive valid text

Validity row when only incentive levers differ.

- Client label: "valid"
- Client definition: The scenario differs from its parent only in the incentive.
- Section H, order 1459, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-074](#OUT-074)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-224"></a>

#### OUT-224 `INCENTIVE_NOT_VALID`: Incentive not valid text

Validity row when the parent differs in more than the incentive.

- Client label: "The scenario differs in more than the incentive." (drafted, for review)
- Client definition: The scenario differs from its parent in more than the incentive.
- Section H, order 1460, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-074](#OUT-074)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-225"></a>

#### OUT-225 `AID_PER_ADDITIONAL`: Aid per additional enrollee text

Reading when at least half a student is added.

- Client label: "aid per additional student"
- Client definition: The figure is aid per student gained.
- Section H, order 1461, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-071](#OUT-071)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-226"></a>

#### OUT-226 `SAVINGS_PER_LOST`: Savings per enrollee lost text

Reading when at least half a student is lost.

- Client label: "savings per student lost"
- Client definition: The figure is savings per student lost.
- Section H, order 1462, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-071](#OUT-071)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-227"></a>

#### OUT-227 `UNDER_HALF`: Under half a student text

Reading when the change is under half a student.

- Client label: "change under half a student"
- Client definition: The change in students is too small to divide by.
- Section H, order 1463, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-071](#OUT-071)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 13

<a id="OUT-228"></a>

#### OUT-228 `CT_OK`: Class-table OK

Status of a reachable class size.

- Client label: "OK"
- Client definition: The class size can be reached.
- Section H, order 1464, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-128](#OUT-128), [INT-058](#INT-058)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 14

<a id="OUT-229"></a>

#### OUT-229 `CT_NOT_APPLICABLE`: Class-table not applicable

Status when N is at or above the expected class.

- Client label: "not applicable: at or above the expected class" (drafted, for review)
- Client definition: The class size is at or above the expected class, so nothing is trimmed.
- Section H, order 1465, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-128](#OUT-128)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 14

<a id="OUT-230"></a>

#### OUT-230 `CT_ABOVE_CAP`: Class-table above cap

Status when N is above the cap.

- Client label: "above cap"
- Client definition: The class size is above the cap.
- Section H, order 1466, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-128](#OUT-128)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 14

<a id="OUT-231"></a>

#### OUT-231 `CT_SHORTFALL`: Class-table shortfall

Status when the walk cannot remove enough enrollment.

- Client label: "class size not reachable: shortfall {shortfall}" (drafted, for review)
- Client definition: Trimming cannot reach the class size; the shortfall is shown.
- Section H, order 1467, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-128](#OUT-128), [INT-058](#INT-058)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 14

<a id="OUT-232"></a>

#### OUT-232 `AWARD_IGNORED`: Ignored award note

What-If note on a full-tuition cell with an award typed in.

- Client label: "award entry ignored: full-tuition flag set"
- Client definition: An award typed where the full-tuition flag is set does not count.
- Section H, order 1468, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-135](#OUT-135)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-233"></a>

#### OUT-233 `AWARDS_IGNORED_ONE`: One ignored award (narrative)

Narrative text for one ignored award entry.

- Client label: "1 award entry ignored: full-tuition flag set."
- Client definition: Count of awards typed where the full-tuition flag is set.
- Section H, order 1469, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-130](#OUT-130)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-234"></a>

#### OUT-234 `AWARDS_IGNORED_MANY`: Ignored awards (narrative)

Narrative text for several ignored award entries.

- Client label: "{k} award entries ignored: full-tuition flag set."
- Client definition: Count of awards typed where the full-tuition flag is set.
- Section H, order 1470, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-130](#OUT-130)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-235"></a>

#### OUT-235 `EXACT_CURRENT`: Exact value current

Status of the static exact segment probability while current.

- Client label: "current"
- Client definition: The exact calculation still matches the levers.
- Section H, order 1473, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-063](#OUT-063)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="OUT-236"></a>

#### OUT-236 `EXACT_STALE`: Exact value stale

Status of the static exact segment probability once inputs change.

- Client label: "stale: segment expected enrollment, goal, cells or year-to-year variation changed since the build; rebuild for the exact value"
- Client definition: The exact calculation no longer matches the levers; rebuild to refresh it.
- Section H, order 1474, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-063](#OUT-063)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; spec 0D PD-1.1 item 5 (PD1-05); tests: 18

<a id="OUT-237"></a>

#### OUT-237 `EVIDENCE_OBSERVED`: Evidence: observed

Evidence label when the award is within the observed range.

- Client label: "observed"
- Client definition: The group's award lies within the awards seen in past cycles.
- Section H, order 1477, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 19

<a id="OUT-238"></a>

#### OUT-238 `EVIDENCE_EXTRAPOLATED`: Evidence: extrapolated

Evidence label otherwise.

- Client label: "extrapolated"
- Client definition: The group's award lies outside the awards seen in past cycles.
- Section H, order 1478, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 19

<a id="OUT-239"></a>

#### OUT-239 `CLASS_TARGET_NOTICE`: Class target notice

Notice when a class target is outside the supported range.

- Client label: "Class target {target} is outside the supported range ({lo} to {hi}); figures are computed, but this class size is outside the tested range."
- Client definition: The class target lies outside the tested range.
- Section H, order 1479, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-028](#CK-028)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 16

<a id="OUT-240"></a>

#### OUT-240 `MARGINAL_ADMIT_NOTE`: Marginal-admit note

Notice when a marginal-admit slope is set (it is ignored).

- Client label: "marginal_admit_yield_slope is {x}; marginal-admit yield is not modeled, so the value is read and ignored."
- Client definition: none
- Section H, order 1480, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: [IN-059](#IN-059)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 4; sw/labels.py; tests: 21

<a id="OUT-241"></a>

#### OUT-241 `POLICY_UNSCORED_TRIMMED_FIRST`: Policy: unscored trimmed first

README, Trim and class-table statement of the shrink-path policy.

- Client label: "When the class is made smaller, applicants without a score are trimmed first. This is a policy choice with access implications."
- Client definition: Applicants without a score are trimmed first when the class is made smaller.
- Section H, order 1481, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-242"></a>

#### OUT-242 `POLICY_UNSCORED_EXCLUDED`: Policy: unscored excluded

README and Inputs statement of the counting rule.

- Client label: "Students without a score are left out of both sides of the net margins above the median and reported as a count."
- Client definition: Students without a score are left out of the median and counted separately.
- Section H, order 1482, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 7

<a id="OUT-243"></a>

#### OUT-243 `ABA509_NOT_GIVEN`: 509: not given

509 verdict when no figure is entered.

- Client label: "not given"
- Client definition: No public figure was given.
- Section H, order 1489, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144), [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 9

<a id="OUT-244"></a>

#### OUT-244 `ABA509_AGREES`: 509: agrees

509 count verdict.

- Client label: "agrees"
- Client definition: The data agree with the public figure.
- Section H, order 1490, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 9

<a id="OUT-245"></a>

#### OUT-245 `ABA509_DIFFERS`: 509: differs

509 count verdict.

- Client label: "differs"
- Client definition: The data disagree with the public figure.
- Section H, order 1491, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 9

<a id="OUT-246"></a>

#### OUT-246 `ABA509_CONSISTENT`: 509: consistent

509 quartile verdict.

- Client label: "consistent"
- Client definition: The public figure lies in the range the data allow.
- Section H, order 1492, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 9

<a id="OUT-247"></a>

#### OUT-247 `ABA509_INCONSISTENT`: 509: inconsistent

509 quartile verdict.

- Client label: "inconsistent"
- Client definition: The public figure lies outside the range the data allow.
- Section H, order 1493, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3; 9

<a id="OUT-248"></a>

#### OUT-248 `sec_title_A`: A. Class size

Section title.

- Client label: "A. Class size" (drafted, for review)
- Client definition: How many students the scenario enrolls.
- Section A, order 0, tier headline
- Excel: Summary and Overview section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-249"></a>

#### OUT-249 `sec_title_B`: B. Revenue and aid

Section title.

- Client label: "B. Revenue and aid" (drafted, for review)
- Client definition: What the entering class pays and receives in its first year.
- Section B, order 0, tier headline
- Excel: Summary and Overview section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-250"></a>

#### OUT-250 `sec_title_C`: C. Academic profile

Section title; the score measure from the config.

- Client label: "C. Academic profile ({measure} and GPA)" (drafted, for review)
- Client definition: Score and GPA targets for the entering class.
- Section C, order 0, tier headline
- Excel: Summary and Overview section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-251"></a>

#### OUT-251 `sec_title_D`: D. Priority segment: {segment}

Section title; the segment's members label from the config.

- Client label: "D. Priority segment: {segment}" (drafted, for review)
- Client definition: Results for the priority segment ({residency} applicants from {segment}).
- Section D, order 0, tier headline
- Excel: Summary and Overview section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-252"></a>

#### OUT-252 `sec_title_E`: E. Incentive

Section title.

- Client label: "E. Incentive" (drafted, for review)
- Client definition: What an incentive adds compared with the scenario it is built from.
- Section E, order 0, tier headline
- Excel: Summary and Overview section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-253"></a>

#### OUT-253 `sec_title_F`: F. What-if tables

Section title.

- Client label: "F. What-if tables" (drafted, for review)
- Client definition: Results at other tuition increases, yields, application levels and class sizes.
- Section F, order 0, tier standard
- Excel: Summary section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-254"></a>

#### OUT-254 `sec_title_G`: G. Award distribution

Section title.

- Client label: "G. Award distribution" (drafted, for review)
- Client definition: How merit aid is spread across the class.
- Section G, order 0, tier standard
- Excel: Summary section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-255"></a>

#### OUT-255 `sec_title_H`: H. Technical detail

Section title.

- Client label: "H. Technical detail" (drafted, for review)
- Client definition: Sensitivity checks, approximation flags and working figures behind the results above.
- Section H, order 0, tier technical
- Excel: Summary section title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-256"></a>

#### OUT-256 `narratives_title`: Scenario Descriptions

Block title of the narratives.

- Client label: "Scenario Descriptions" (drafted, for review)
- Client definition: Each scenario's changes and results in sentences.
- Section H, order 899, tier standard
- Excel: Summary block title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); spec 0G item 15 (JL-5); tests: 28

<a id="OUT-371"></a>

#### OUT-371 `root_scenario_desc`: Narrative: the parent scenario

Product text for the scenario with no parent, in the Scenario Descriptions row 'Changes from parent' and, when the scenario file gives that scenario no description, on About These Figures; the scenario's name fills {scenario}.

- Client label: "{scenario} is the parent scenario from which the others are built." (drafted, for review)
- Client definition: Describes the scenario with no parent: every other scenario starts from it.
- Section H, order 899.5, tier standard
- Excel: Summary, Scenario Descriptions, the parent-scenario row of the scenario with no parent; About These Figures, Scenarios, when that scenario has no description
- Unit: text; dimensions: scenario
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 15 (JL-6); tests: 19; 36

<a id="OUT-257"></a>

#### OUT-257 `definitions_title`: Definitions

Block title of the Definitions list.

- Client label: "Definitions" (drafted, for review)
- Client definition: Every label printed on this sheet, with its meaning.
- Section H, order 950, tier standard
- Excel: Summary block title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-258"></a>

#### OUT-258 `notes_title`: Notes on method

Block title of the notes on method.

- Client label: "Notes on method" (drafted, for review)
- Client definition: The labels that qualify the figures, and how ranges and ties are read.
- Section H, order 960, tier standard
- Excel: Summary block title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-259"></a>

#### OUT-259 `overview_title`: Overview: Scenarios at a Glance

Title of the Overview sheet.

- Client label: "Overview: Scenarios at a Glance" (drafted, for review)
- Client definition: The headline results of every scenario in one table, in the middle case of aid responsiveness; the less and more responsive cases appear in the Summary.
- Section A, order -10, tier headline
- Excel: Overview!A1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); spec 0F item 1 (N47); tests: 28

<a id="OUT-369"></a>

#### OUT-369 `about_title`: About These Figures

Title of the About These Figures sheet (N47).

- Client label: "About These Figures" (drafted, for review)
- Client definition: Key terms, the scenarios in a line each, and what shapes the figures, before the Overview.
- Section A, order -10.5, tier headline
- Excel: About These Figures!A1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0F item 1 (N47); tests: 28; 35

<a id="OUT-260"></a>

#### OUT-260 `overview_meaning_head`: What this means

Column heading.

- Client label: "What this means" (drafted, for review)
- Client definition: Heading of the Overview column that explains each figure.
- Section A, order -9, tier headline
- Excel: Overview header row
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-261"></a>

#### OUT-261 `charts_title`: Charts

Title of the Charts sheet.

- Client label: "Charts" (drafted, for review)
- Client definition: Charts of the main results, linked to the Summary.
- Section A, order -8, tier headline
- Excel: Charts!A1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-262"></a>

#### OUT-262 `class_mean_low`: Expected class, if admitted students respond less to aid

Expected class, Low price-response case.

- Client label: "Expected class (mean), **if admitted students respond less to aid**" (drafted, for review)
- Client definition: Mean class size if admitted students respond less to award changes than in the middle case. The cases change how far yield moves where a scenario's awards differ from those of past classes, so a scenario that pays less than past classes loses fewer students when they respond less.
- Section A, order 210, tier standard
- Excel: Summary section A
- Unit: count; dimensions: s
- Formula: a contract cell of class_mean (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-263"></a>

#### OUT-263 `class_mean_high`: Expected class, if admitted students respond more to aid

Expected class, High price-response case.

- Client label: "Expected class (mean), **if admitted students respond more to aid**" (drafted, for review)
- Client definition: Mean class size if admitted students respond more to award changes than in the middle case. The cases change how far yield moves where a scenario's awards differ from those of past classes, so a scenario that pays less than past classes loses more students when they respond more.
- Section A, order 220, tier standard
- Excel: Summary section A
- Unit: count; dimensions: s
- Formula: a contract cell of class_mean (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-264"></a>

#### OUT-264 `ntr_low`: First-year net tuition revenue, if admitted students respond

First-year net tuition revenue, Low price-response case.

- Client label: "Total first-year net tuition revenue (mean), **if admitted students respond less to aid** ($)" (drafted, for review)
- Client definition: Mean revenue if admitted students respond less to award changes than in the middle case. The cases change how far yield moves where a scenario's awards differ from those of past classes, so a scenario that pays less than past classes earns more revenue when students respond less.
- Section B, order 270, tier standard
- Excel: Summary section B
- Unit: USD; dimensions: s
- Formula: a contract cell of ntr_y1 (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-265"></a>

#### OUT-265 `ntr_high`: First-year net tuition revenue, if admitted students respond

First-year net tuition revenue, High price-response case.

- Client label: "Total first-year net tuition revenue (mean), **if admitted students respond more to aid** ($)" (drafted, for review)
- Client definition: Mean revenue if admitted students respond more to award changes than in the middle case. The cases change how far yield moves where a scenario's awards differ from those of past classes, so a scenario that pays less than past classes earns less revenue when students respond more.
- Section B, order 280, tier standard
- Excel: Summary section B
- Unit: USD; dimensions: s
- Formula: a contract cell of ntr_y1 (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-266"></a>

#### OUT-266 `p_median_low`: Chance the median {measure} is {t} or higher, if admitted st

Median probability, Low price-response case.

- Client label: "Chance the median **{measure} is {t} or higher**, **if admitted students respond less to aid**" (drafted, for review)
- Client definition: The chance the median target holds when admitted students respond less to award changes than in the middle case.
- Section C, order 210, tier standard
- Excel: Summary section C
- Unit: probability; dimensions: s
- Formula: a contract cell of p_median_t (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-267"></a>

#### OUT-267 `p_median_high`: Chance the median {measure} is {t} or higher, if admitted st

Median probability, High price-response case.

- Client label: "Chance the median **{measure} is {t} or higher**, **if admitted students respond more to aid**" (drafted, for review)
- Client definition: The chance the median target holds when admitted students respond more to award changes than in the middle case.
- Section C, order 220, tier standard
- Excel: Summary section C
- Unit: probability; dimensions: s
- Formula: a contract cell of p_median_t (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-268"></a>

#### OUT-268 `p_pct_low`: Chance the {ordinal} percentile {measure} is {t} or higher, 

Percentile probability, Low price-response case.

- Client label: "Chance the {ordinal} percentile **{measure} is {t} or higher**, **if admitted students respond less to aid**" (drafted, for review)
- Client definition: The chance the percentile target holds when admitted students respond less to award changes than in the middle case.
- Section C, order 230, tier standard
- Excel: Summary section C
- Unit: probability; dimensions: s
- Formula: a contract cell of p_pct_q_t (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-269"></a>

#### OUT-269 `p_pct_high`: Chance the {ordinal} percentile {measure} is {t} or higher, 

Percentile probability, High price-response case.

- Client label: "Chance the {ordinal} percentile **{measure} is {t} or higher**, **if admitted students respond more to aid**" (drafted, for review)
- Client definition: The chance the percentile target holds when admitted students respond more to award changes than in the middle case.
- Section C, order 240, tier standard
- Excel: Summary section C
- Unit: probability; dimensions: s
- Formula: a contract cell of p_pct_q_t (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-270"></a>

#### OUT-270 `sel_class`: Expected class, for the case chosen on Inputs

Expected class in the case the Inputs case selector picks.

- Client label: "Expected class (mean), for the case chosen on Inputs" (drafted, for review)
- Client definition: Mean class size in the response case picked on the Inputs sheet.
- Section A, order 310, tier technical
- Excel: Summary section H
- Unit: count; dimensions: scalar
- Formula: a contract cell of class_mean (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-271"></a>

#### OUT-271 `sel_ntr`: First-year net tuition revenue, for the case chosen on Input

First-year net tuition revenue in the case the Inputs case selector picks.

- Client label: "Total first-year net tuition revenue (mean), for the case chosen on Inputs ($)" (drafted, for review)
- Client definition: Mean revenue in the response case picked on the Inputs sheet.
- Section B, order 310, tier technical
- Excel: Summary section H
- Unit: USD; dimensions: scalar
- Formula: a contract cell of ntr_y1 (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-272"></a>

#### OUT-272 `sel_median`: Chance the median {measure} is {t} or higher, for the case c

First median probability in the case the Inputs case selector picks.

- Client label: "Chance the first median {measure} target is {t} or higher, for the case chosen on Inputs" (drafted, for review)
- Client definition: The first median chance in the price-response case picked on the Inputs sheet.
- Section C, order 360, tier technical
- Excel: Summary section H
- Unit: probability; dimensions: scalar
- Formula: a contract cell of p_median_t (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-273"></a>

#### OUT-273 `tuition_echo`: Tuition, plan year

The scenario's plan-year tuition (Ledger header row).

- Client label: "Published tuition per student, plan year ($)" (drafted, for review)
- Client definition: Published first-year tuition per student in the plan year; fees are not included.
- Section B, order 110, tier standard
- Excel: Summary section B
- Unit: USD; dimensions: scalar
- Formula: a contract cell of tuition (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-274"></a>

#### OUT-274 `incentive_cost_e`: Incentive cost

Incentive cost (the incentive block's first row).

- Client label: "Total incentive cost ($)" (drafted, for review)
- Client definition: Total incentive dollars paid to the expected entering class.
- Section E, order 110, tier standard
- Excel: Summary section E
- Unit: USD; dimensions: s
- Formula: a contract cell of incentive_cost (Summary)
- Fed by: none
- Feeds: none
- Role: display; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-275"></a>

#### OUT-275 `net_tuition_lines_title`: What students pay when tuition rises, at the same award

Block title of the two net-tuition lines.

- Client label: "How much more students pay than at base-year tuition when tuition rises, at the same award" (drafted, for review)
- Client definition: How much more a student pays at the scenario's tuition than at base-year tuition, under each award rule.
- Section F, order 20, tier standard
- Excel: Summary section F block title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-276"></a>

#### OUT-276 `yield_breakeven_title`: Yield change needed to reach the targets

Block title of the yield break-evens.

- Client label: "Yield change needed to reach the targets, compared with the scenario" (drafted, for review)
- Client definition: Straight-line estimates of the yield change that meets the class target and the revenue goal.
- Section F, order 40, tier standard
- Excel: Summary section F block title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-278"></a>

#### OUT-278 `overview_range_class`: Expected class, likely range

Low and high ends of the expected class's likely range as one text.

- Client label: "Class size, likely range (90%)" (drafted, for review)
- Client definition: The class size falls inside this range in about nine years in ten, allowing for enrollment chance and year-to-year variation.
- Section A, order 15, tier headline
- Excel: Overview section A
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-279"></a>

#### OUT-279 `overview_range_ntr`: First-year net tuition revenue, likely range

Low and high ends of first-year net tuition revenue's likely range as one text.

- Client label: "Total first-year net tuition revenue, likely range (90%)" (drafted, for review)
- Client definition: Total first-year net tuition revenue falls inside this range in about nine years in ten.
- Section B, order 15, tier headline
- Excel: Overview section B
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-280"></a>

#### OUT-280 `chart_class`: How large will the class be?

Chart: expected class by scenario, 90% range as error bars, cap and target lines.

- Client label: "How large will the class be?" (drafted, for review)
- Client definition: Expected class by scenario with its likely range (90%), against the class cap and target.
- Section A, order 900, tier standard
- Excel: Charts sheet, chart 1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-281"></a>

#### OUT-281 `chart_ntr`: How much first-year net tuition revenue?

Chart: first-year net tuition revenue by scenario, 90% range, goal line.

- Client label: "How much first-year net tuition revenue?" (drafted, for review)
- Client definition: First-year net tuition revenue by scenario with its likely range (90%), against the revenue goal.
- Section B, order 900, tier standard
- Excel: Charts sheet, chart 2
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-282"></a>

#### OUT-282 `chart_chances`: How likely is each outcome?

Chart: probabilities by scenario (class above cap, revenue meets goal, segment goal, median targets).

- Client label: "How likely is each outcome?" (drafted, for review)
- Client definition: The chance of each outcome by scenario, as a percentage.
- Section C, order 900, tier standard
- Excel: Charts sheet, chart 3
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-283"></a>

#### OUT-283 `chart_pool`: What if applications grow more or less?

Chart: expected class against the pool multiplier, cap line and growth marker.

- Client label: "What if top-score applications grow more or less than in the base year?" (drafted, for review)
- Client definition: Expected class against top-score applications as a multiple of last year, by scenario.
- Section F, order 900, tier standard
- Excel: Charts sheet, chart 4
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-284"></a>

#### OUT-284 `chart_pool_cap`: As applications grow, how likely is the class to exceed the 

Chart: P(class above cap) against the pool multiplier.

- Client label: "As top-score applications grow, how likely is the class to exceed the cap?" (drafted, for review)
- Client definition: The chance the class exceeds the cap against top-score applications as a multiple of last year.
- Section F, order 901, tier standard
- Excel: Charts sheet, chart 4 (companion)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-285"></a>

#### OUT-285 `chart_class_size`: What does a smaller class cost?

Chart: first-year net tuition revenue against class size (class-size table).

- Client label: "What does a smaller class cost?" (drafted, for review)
- Client definition: First-year net tuition revenue at each class size in the class-size table, for one scenario.
- Section F, order 902, tier standard
- Excel: Charts sheet, chart 5
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-286"></a>

#### OUT-286 `chart_tuition`: What if tuition rises more or less?

Chart: first-year net tuition revenue against the tuition increase.

- Client label: "What if tuition rises more or less?" (drafted, for review)
- Client definition: First-year net tuition revenue against the tuition increase, by scenario.
- Section F, order 903, tier standard
- Excel: Charts sheet, chart 6
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-287"></a>

#### OUT-287 `chart_yield`: What if more or fewer admits enroll?

Chart: expected class against the yield shift, cap line.

- Client label: "What if more or fewer admits enroll?" (drafted, for review)
- Client definition: Expected class against a change in yield, by scenario, against the class cap.
- Section F, order 904, tier standard
- Excel: Charts sheet, chart 7
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-288"></a>

#### OUT-288 `chart_merit`: Where do merit dollars go?

Chart: merit dollars by score band by scenario (Distribution).

- Client label: "Where do merit dollars go?" (drafted, for review)
- Client definition: Merit aid by score band, by scenario.
- Section G, order 900, tier standard
- Excel: Charts sheet, chart 8
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-289"></a>

#### OUT-289 `merit_by_band`: Merit aid by {measure} band

Merit dollars by score band per scenario, Middle case: the sum of merit dollars over the cells of the band.

- Client label: "Total merit aid by {measure} band, middle case ($)" (drafted, for review)
- Client definition: Merit dollars paid to expected entering students in each score band.
- Section G, order 80, tier standard
- Excel: Distribution 'Merit aid by band' table (rows: score bands, then no score; columns: scenarios)
- Unit: USD; dimensions: s
- Formula: SUMPRODUCT((scored=1)*(score_lo=band)*merit $) per band; unscored: SUMPRODUCT((scored=0)*merit $)
- Fed by: [LG-036](#LG-036)
- Feeds: none
- Role: derived; response: Y; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-290"></a>

#### OUT-290 `chart_data`: Chart data

Formulas the charts read: error-bar lengths, reference lines, the chance matrix and the class-size selection.

- Client label: "Chart data (formulas on the Summary and Distribution; not printed)" (drafted, for review)
- Client definition: The cells the charts read.
- Section H, order 990, tier technical
- Excel: Charts sheet, block below the charts
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-1 to CP-5); tests: 28

<a id="OUT-292"></a>

#### OUT-292 `h_from`: Section H sub-heading

Sub-heading in section H.

- Client label: "From {section}" (drafted, for review)
- Client definition: A sub-heading in section H naming the section the rows below belong to.
- Section H, order 1, tier technical
- Excel: Summary section H sub-heading
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-3); tests: 28

<a id="OUT-293"></a>

#### OUT-293 `h_response`: Section H sub-heading

Sub-heading in section H.

- Client label: "Response and evidence" (drafted, for review)
- Client definition: A sub-heading in section H for the response and evidence detail.
- Section H, order 9, tier technical
- Excel: Summary section H sub-heading
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0B (CP-3); tests: 28

<a id="OUT-294"></a>

#### OUT-294 `SHOCK_LABEL_ILLUSTRATIVE`: Year-to-year variation label (illustrative)

The label while the shock source is illustrative; s (the total) is filled in.

- Client label: "Year-to-year variation assumed (s = {s}), not yet calibrated"
- Client definition: Chances and likely ranges allow for year-to-year swings in yield of an assumed size, not yet calibrated to data.
- Section H, order 1412.1, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C; spec 4; sw/labels.py; tests: 0; 30

<a id="OUT-296"></a>

#### OUT-296 `convention_mean`: (mean): an average over likely outcomes (enrollment chance a

The (mean) label convention, in one line on the Overview and in the Notes on method (spec 0C item 1).

- Client label: "(mean): an average over likely outcomes (enrollment chance and year-to-year variation), middle case; used on counts and dollar figures that vary from year to year." (drafted, for review)
- Client definition: What (mean) after a label means.
- Section H, order 993, tier technical
- Excel: Overview note (row 2); Summary Notes on method row "Mean"
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C (P5-1 to P5-5); tests: 28

<a id="OUT-297"></a>

#### OUT-297 `convention_projected`: (projected): follows directly from the scenario's settings, 

The (projected) label convention, in one line on the Overview and in the Notes on method (spec 0C item 1).

- Client label: "(projected): follows directly from the scenario's settings, with no chance involved; used on applications and admitted students." (drafted, for review)
- Client definition: What (projected) after a label means.
- Section H, order 994, tier technical
- Excel: Overview note (row 2); Summary Notes on method row "Projected"
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C (P5-1 to P5-5); tests: 28

<a id="OUT-299"></a>

#### OUT-299 `jd_rows_collapsed`: Whole JD program figures

Under the entering-class goal the render prints this label once, with the not-used text, in place of the three rows whose cells read 'not used'.

- Client label: "Whole JD program figures" (drafted, for review)
- Client definition: Continuing-student revenue, projected whole-program revenue and its chance of meeting the goal; shown as one line when the goal covers the entering class only.
- Section H, order 996, tier technical
- Excel: PDF render, section B: one line in place of the three whole-JD-program rows under entering_y1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C (P5-1 to P5-5); tests: 10; 28

<a id="OUT-300"></a>

#### OUT-300 `NOT_USED`: Not used text

Cells of the three whole-JD-program rows under the entering-class goal (one line each; the render collapses the rows into one line).

- Client label: "not used" (drafted, for review)
- Client definition: The figure does not apply because the goal covers the entering class only.
- Section H, order 1461, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0C item 2; sw/labels.py; tests: 27; 10

<a id="OUT-315"></a>

#### OUT-315 `admit_rate_note_head`: Admit rates (notes heading)

Heading of the Notes on method line: changing admit rates moves no yield.

- Client label: "Admit rates" (drafted, for review)
- Client definition: The heading of the note on admit rates and yield.
- Section H, order 993, tier technical
- Excel: Summary Notes on method row
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D BR-6; tests: 28

<a id="OUT-316"></a>

#### OUT-316 `SEGMENT_ALLOCATED_LABEL`: Segment allocated label

Segment counts were split from the client's state totals, with one share in every score band.

- Client label: "Segment counts allocated from the client's state totals (the same share in every score band)"
- Client definition: Segment counts were split from the client's state totals, with one share in every score band.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="OUT-317"></a>

#### OUT-317 `NO_GOAL`: No goal

Printed for the gap to the revenue goal when no goal is set.

- Client label: "--"
- Client definition: Printed for the gap to the revenue goal when no goal is set.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="OUT-318"></a>

#### OUT-318 `ADMIT_RATE_NOTE`: Admit rate note

Notes on method: changing admit rates does not move yield.

- Client label: "Changing admit rates moves no yield: the yield of each group stays the same when more or fewer of its applicants are admitted (marginal-admit yield is not modeled)."
- Client definition: Notes on method: changing admit rates does not move yield.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="OUT-319"></a>

#### OUT-319 `CLIENT_REPORTED_TAG`: Client reported tag

Marks client-reported percentiles as preliminary.

- Client label: "client-reported (preliminary)"
- Client definition: Marks client-reported percentiles as preliminary.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="OUT-323"></a>

#### OUT-323 `POOL_YTD_ALL_APPS`: Pool ytd all apps

Growth to date counts complete applications at or above the top score group only.

- Client label: "a series of all applications does not fill this: growth to date counts complete applications at or above the top score group's lowest score only"
- Client definition: Growth to date counts complete applications at or above the top score group only.
- Section H, order 1432, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="OUT-325"></a>

#### OUT-325 `key_terms_title`: Key terms

About These Figures block heading (N2 a).

- Client label: "Key terms" (drafted, for review)
- Client definition: Heading of the Overview's key terms.
- Section A, order -6, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-326"></a>

#### OUT-326 `key_term_middle`: Key term: middle case

About These Figures key term (N2 a).

- Client label: "Middle case: the expected response of admitted students to aid; every figure on the Overview uses it." (drafted, for review)
- Client definition: What the middle case is.
- Section A, order -5.9, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-327"></a>

#### OUT-327 `key_term_cases`: Key term: the cases

About These Figures key term (N2 a); {less} and {more} are the low and high response slopes over the middle slope in words (for example 'about half as', 'about one and a half times as'), filled at build.

- Client label: "Less and more responsive cases: admitted students {less} responsive to aid as in the middle case, or {more} responsive; the Summary shows both." (drafted, for review)
- Client definition: What the less and more responsive cases are, in plain words.
- Section A, order -5.8, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-328"></a>

#### OUT-328 `key_term_range`: Key term: likely range

About These Figures key term (N2 a).

- Client label: "Likely range (90%): the class or revenue lands inside it in about nine years in ten, allowing for enrollment chance and year-to-year variation." (drafted, for review)
- Client definition: What a likely range is.
- Section A, order -5.7, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-329"></a>

#### OUT-329 `key_term_chance`: Key term: chance

About These Figures key term (N2 a).

- Client label: "Chance: how often an outcome happens across the likely outcomes of the scenario's admit plan, as a percentage." (drafted, for review)
- Client definition: What a chance is.
- Section A, order -5.6, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-330"></a>

#### OUT-330 `key_term_mean`: Key term: mean and projected

About These Figures key term (N2 a).

- Client label: "(mean): an average over the likely outcomes; (projected): follows directly from the scenario's settings, with no chance involved." (drafted, for review)
- Client definition: What (mean) and (projected) after a label mean.
- Section A, order -5.5, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-331"></a>

#### OUT-331 `scenarios_title`: Scenarios

About These Figures block heading (N2 b): one line per scenario from its description.

- Client label: "Scenarios" (drafted, for review)
- Client definition: Heading of the Overview's scenario lines.
- Section A, order -5, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-332"></a>

#### OUT-332 `shapes_title`: What shapes these figures

About These Figures block heading (N2 c).

- Client label: "What shapes these figures" (drafted, for review)
- Client definition: Heading of the Overview's narrative on the main assumptions and inputs.
- Section A, order -4, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-333"></a>

#### OUT-333 `shapes_case`: Narrative: the middle case

About These Figures narrative sentence (N2 c), a formula: {less} and {more} are the low and high response slopes over the middle slope on Inputs, in words.

- Client label: "The middle case assumes admitted students respond to aid as expected; the less and more responsive cases set that response at {less} and {more} its expected strength." (drafted, for review)
- Client definition: The middle case and the tolerance around it, in plain words.
- Section A, order -3.9, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); tests: 28

<a id="OUT-334"></a>

#### OUT-334 `shapes_plausible`: Narrative: plausible outcomes

About These Figures sentence on the plausible class sizes beside the acceptable range and the cap (the ceiling); a formula on Inputs; printed only when the config sets a plausible range.

- Client label: "If the admit plan is not adjusted, classes from {plo} to {phi} are plausible; the acceptable range is {lo} to {hi} and the ceiling {cap}." (drafted, for review)
- Client definition: The plausible outcomes beside the acceptable range and the cap.
- Section A, order -3.8, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); PDF notes N2 c and N7; spec 0F item 1 (N47); spec 0F item 3 (PP-17); tests: 28

<a id="OUT-336"></a>

#### OUT-336 `shapes_inputs`: Narrative: main inputs

About These Figures narrative sentence (N2 c), a formula: {s} is s on Inputs.

- Client label: "Set by the client on the What-If sheet: the application multiple, tuition, the class target, any incentive and any yield shift. Calculated from the history: the year-to-year variation and each group's base yield. The figures describe the scenarios and recommend none of them." (drafted, for review)
- Client definition: The main inputs, client-set and calculated.
- Section A, order -3.7, tier headline
- Excel: About These Figures sheet (N47), block under the label line
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 1 (N47); spec 0G item 13 (JL-2: the figure moves to its own sentence); tests: 28

<a id="OUT-370"></a>

#### OUT-370 `shapes_target_outside`: Narrative: class target outside the tested sizes

About These Figures sentence, a formula on What-If and Inputs: one per scenario whose class target lies outside the supported range; empty otherwise. The Checks row stays.

- Client label: "{scenario}: the class target of {target} lies outside the class sizes this workbook was tested for ({lo} to {hi}); its figures are computed but untested at that size." (drafted, for review)
- Client definition: Names a scenario whose class target lies outside the class sizes the workbook was tested for.
- Section A, order -3.65, tier headline
- Excel: About These Figures sheet (N47), last sentence of What shapes these figures
- Unit: text; dimensions: scenario
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0F item 2 (PP-13); spec section 2 (B5-1); tests: 35

<a id="OUT-337"></a>

#### OUT-337 `summary_title`: Summary of the Proposed Scenarios

Summary title (N20).

- Client label: "Summary of the Proposed Scenarios" (drafted, for review)
- Client definition: Title of the Summary sheet.
- Section A, order -7.5, tier headline
- Excel: Summary!A1
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-372"></a>

#### OUT-372 `prepared_line`: Date line

Static text from --prepared on sw.build and sw.reproduce (default the build day); recorded on RunLog; not part of the build id.

- Client label: "Prepared {date}" (drafted, for review)
- Client definition: The date this edition was prepared, so editions can be referred to by date.
- Section A, order -7.45, tier headline
- Excel: About These Figures, Overview and Summary, the row under the title; the printed page header
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 14 (JL-3, JL-4, JL-7); tests: 36

<a id="OUT-373"></a>

#### OUT-373 `ytd_line`: Date line: applications to date

The date line when the config gives the date of the application counts: the preparation date, then that date; static text at build.

- Client label: "{prepared} \| Applications to date as of {date}" (drafted, for review)
- Client definition: The date of the application counts behind growth to date.
- Section A, order -7.44, tier headline
- Excel: About These Figures, Overview and Summary, the row under the title; the printed page header; when the config gives the date of the application counts
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 14 (JL-4); tests: 36

<a id="OUT-374"></a>

#### OUT-374 `stmt_response`: Page statement: response

Plain-language statement, first part, on every client page; the analyst wording RESPONSE_LABEL stays in code, the Ledger, technical sheets and Notes on method.

- Client label: "These figures rest on a planning assumption about how strongly admitted students respond to scholarship offers; that response has not yet been measured." (drafted, for review)
- Client definition: Always part of the page statement: the response to aid is assumed, not measured.
- Section A, order -7.40, tier headline
- Excel: The page statement under the title of every client page (About These Figures, Overview, Charts, Summary sections, Scenario Descriptions)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-375"></a>

#### OUT-375 `stmt_chances`: Page statement: ranges and chances

Plain-language statement part on pages that print chances or likely ranges; replaces SHOCK_LABEL and the fixed-plan note in the label line.

- Client label: "Ranges and chances allow for normal year-to-year swings in enrollment and assume the admit plan stays as set; the office's active management will move them during the cycle." (drafted, for review)
- Client definition: Part of the page statement where chances or likely ranges print.
- Section A, order -7.39, tier headline
- Excel: The page statement under the title of every client page (About These Figures, Overview, Charts, Summary sections, Scenario Descriptions)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-376"></a>

#### OUT-376 `stmt_segment_assumed`: Page statement: segment share assumed

Plain-language statement part in place of SEGMENT_SHARE_LABEL; {members} is ' (members label)' or empty, {residency} the segment's residency in words.

- Client label: "Priority segment{members} figures use an assumed share of {residency} students." (drafted, for review)
- Client definition: Part of the page statement where priority-segment figures print and the segment's share is assumed.
- Section A, order -7.38, tier headline
- Excel: The page statement under the title of every client page (About These Figures, Overview, Charts, Summary sections, Scenario Descriptions)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-377"></a>

#### OUT-377 `stmt_segment_allocated`: Page statement: segment shares from state totals

Plain-language statement part in place of SEGMENT_ALLOCATED_LABEL.

- Client label: "Priority segment{members} figures use shares estimated from state totals." (drafted, for review)
- Client definition: Part of the page statement where priority-segment figures print and the segment's counts come from the client's state totals.
- Section A, order -7.37, tier headline
- Excel: The page statement under the title of every client page (About These Figures, Overview, Charts, Summary sections, Scenario Descriptions)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-378"></a>

#### OUT-378 `stmt_assumption`: Page statement: What-If changes

Plain-language statement part in place of ASSUMPTION_LABEL; a live formula on the What-If sheet's shift and lift cells.

- Client label: "Some scenarios include yield or application changes set on the What-If sheet." (drafted, for review)
- Client definition: Part of the page statement while any scenario sets a yield shift or an application lift on the What-If sheet.
- Section A, order -7.36, tier headline
- Excel: The page statement under the title of every client page (About These Figures, Overview, Charts, Summary sections, Scenario Descriptions)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-379"></a>

#### OUT-379 `shapes_variation`: Narrative: year-to-year variation

About These Figures sentence: the combined variation s as a percentage (TEXT of s, whole percent), live from Inputs; the parts (s_year, s_base) and their sources stay in Notes on method.

- Client label: "Normal year-to-year swings in enrollment are built in: yields that typically move about {pct} up or down from one year to the next, beyond enrollment chance. Notes on method gives the parts and sources." (drafted, for review)
- Client definition: The year-to-year variation in one plain sentence, as a percentage with its meaning.
- Section A, order -3.85, tier headline
- Excel: About These Figures sheet, What shapes these figures
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); spec 0H item 8 (FP-09); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36; 37

<a id="OUT-380"></a>

#### OUT-380 `notes_cases`: Notes: case slopes

Notes on method row: the response slopes of the three cases, live from Inputs.

- Client label: "yield moves {middle} percentage points per $1,000 of award change in the middle case, {low} in the less responsive case and {high} in the more responsive case (placeholder values until a response is measured)" (drafted, for review)
- Client definition: The case slopes behind the less and more responsive cases.
- Section H, order 1390.5, tier technical
- Excel: Summary, Notes on method
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 13 (JL-2); CLAUDE.md label rule (Dec 10); tests: 7; 28; 36

<a id="OUT-338"></a>

#### OUT-338 `summary_exec`: Summary executive summary

Summary subheader (N21).

- Client label: "Each section scores the scenarios the client wrote: class size, revenue and aid, the academic profile, the priority segment, the incentive, what-if tables and the award distribution. Figures are the middle case unless a row says otherwise; definitions and notes on method follow the tables. {data}" (drafted, for review)
- Client definition: The Summary's executive summary.
- Section A, order -7.4, tier headline
- Excel: Summary header
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0G item 14 (JL-3: no build id); tests: 28

<a id="OUT-339"></a>

#### OUT-339 `data_line_synthetic`: Data line (synthetic)

Summary header data line for a synthetic build: the seed.

- Client label: "Data: synthetic (seed {seed})" (drafted, for review)
- Client definition: The data behind a synthetic build.
- Section H, order 997, tier technical
- Excel: Summary header
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); review R51-07; tests: 28

<a id="OUT-340"></a>

#### OUT-340 `data_line_client`: Data line (client)

Summary header data line: the synthetic seed, or the first and last entering classes of the client cell history.

- Client label: "Data: client cell history as supplied ({first} to {last} entering classes)" (drafted, for review)
- Client definition: The data behind a client build.
- Section H, order 998, tier technical
- Excel: Summary header
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); review R51-07; tests: 28

<a id="OUT-341"></a>

#### OUT-341 `chart_class_note`: The expected class for each scenario, with its likely range 

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "The expected class for each scenario as a dot, with its likely range as a whisker, against the class cap (dashed line) and the class target (dash). Overview section A has the same figures." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 980, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-342"></a>

#### OUT-342 `chart_ntr_note`: First-year net tuition revenue for each scenario, with its l

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "First-year net tuition revenue for each scenario as a dot, with its likely range as a whisker, against the revenue goal (dashed line). Overview section B has the same figures." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 981, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-343"></a>

#### OUT-343 `chart_chances_note`: The chance of each outcome by scenario; a longer bar is a li

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "The chance of each outcome by scenario; a longer bar is a likelier outcome. Outcomes that do not apply to a scenario are left out." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 982, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-344"></a>

#### OUT-344 `chart_pool_note`: How the expected class moves as top-score applications grow 

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "How the expected class moves as top-score applications grow or shrink against the base year, with yields held; the dotted line marks growth to date. Summary section F has the table." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 983, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-345"></a>

#### OUT-345 `chart_pool_cap_note`: How the chance of exceeding the class cap moves as top-score

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "How the chance of exceeding the class cap moves as top-score applications grow or shrink. Read across at the growth you expect." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 984, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-346"></a>

#### OUT-346 `chart_class_size_note`: First-year net tuition revenue at each class size when the c

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "First-year net tuition revenue at each class size when the class is trimmed, lowest scores first, for the scenario chosen on Inputs; blank above the class cap." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 985, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-347"></a>

#### OUT-347 `chart_tuition_note`: First-year net tuition revenue at other tuition increases, w

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "First-year net tuition revenue at other tuition increases, with the class and its mix held fixed; a steeper line means revenue depends more on the increase." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 986, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-348"></a>

#### OUT-348 `chart_yield_note`: How the expected class moves if a larger or smaller share of

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "How the expected class moves if a larger or smaller share of admitted students enroll than the scenario assumes, against the class cap." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 987, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-349"></a>

#### OUT-349 `chart_merit_note`: Where merit dollars go, by score band and scenario. Summary 

Chart note (N17): one-to-two-sentence executive summary.

- Client label: "Where merit dollars go, by score band and scenario. Summary section G has the distribution figures." (drafted, for review)
- Client definition: The chart's executive summary.
- Section H, order 988, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-381"></a>

#### OUT-381 `chart_axis_note`: Chart note: axis not at zero

Sentence appended to a chart note when the chart's fitted value axis does not start at zero.

- Client label: "The vertical axis starts near the lowest value shown, not at zero, so differences between scenarios show." (drafted, for review)
- Client definition: Added to the note of every chart whose value axis does not start at zero.
- Section H, order 988.5, tier technical
- Excel: Charts sheet, note under the chart
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 12 (JL-1); tests: 36

<a id="OUT-382"></a>

#### OUT-382 `PROTECT_WORDS`: Segment protection in words

The segment protection setting in words, in the Checks message that asks for a rebuild when the setting changes; keyed by the setting's value.

- Client label: "below_threshold: segment groups below the first median target trimmed last; above_floor: segment groups from the score floor up trimmed last; none: no segment protection"
- Client definition: The segment protection in words, for the rebuild message on Checks.
- Section H, order 1520.5, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-038](#CK-038)
- Role: display; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0G item 2; sw/labels.py; tests: 35

<a id="OUT-350"></a>

#### OUT-350 `axis_scenario`: Scenario

Chart axis title (N18, N19).

- Client label: "Scenario" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.0, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-351"></a>

#### OUT-351 `axis_students`: Students

Chart axis title (N18, N19).

- Client label: "Students" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.01, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-352"></a>

#### OUT-352 `axis_ntr`: First-year net tuition revenue ($)

Chart axis title (N18, N19).

- Client label: "First-year net tuition revenue ($)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.02, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-353"></a>

#### OUT-353 `axis_chance`: Chance (%)

Chart axis title (N18, N19).

- Client label: "Chance (%)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.03, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-354"></a>

#### OUT-354 `axis_outcome`: Outcome

Chart axis title (N18, N19).

- Client label: "Outcome" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.04, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-355"></a>

#### OUT-355 `axis_pool`: Top-score applications (multiple of the base year)

Chart axis title (N18, N19).

- Client label: "Top-score applications (multiple of the base year)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.05, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-356"></a>

#### OUT-356 `axis_chance_cap`: Chance the class exceeds the cap (%)

Chart axis title (N18, N19).

- Client label: "Chance (%)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.06, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-357"></a>

#### OUT-357 `axis_class_size`: Class size

Chart axis title (N18, N19).

- Client label: "Class size" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.07, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-358"></a>

#### OUT-358 `axis_tuition`: Tuition increase (%)

Chart axis title (N18, N19).

- Client label: "Tuition increase (%)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.08, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-359"></a>

#### OUT-359 `axis_yield`: Change in yield (percentage points)

Chart axis title (N18, N19).

- Client label: "Change in yield (percentage points)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.09, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-360"></a>

#### OUT-360 `axis_merit`: Merit aid ($)

Chart axis title (N18, N19).

- Client label: "Merit aid ($)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.1, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-361"></a>

#### OUT-361 `axis_band`: {measure} band (lower bound)

Chart axis title (N18, N19).

- Client label: "{measure} band (lower bound)" (drafted, for review)
- Client definition: A chart axis title, with its unit.
- Section H, order 989.11, tier technical
- Excel: Charts sheet, axis title
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 28

<a id="OUT-362"></a>

#### OUT-362 `MORE_THAN`: more than

Fixed text, spec 0E.

- Client label: "more than {x}" (drafted, for review)
- Client definition: Cost per additional student when an incentive adds under half a student: more than twice the aid change.
- Section H, order 1490, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-363"></a>

#### OUT-363 `FIXED_PLAN_NOTE`: fixed plan note

Fixed text, spec 0E.

- Client label: "These ranges and chances assume the admit plan is set now and not adjusted during the cycle. In practice the office manages the class, so they will shift as the cycle proceeds." (drafted, for review)
- Client definition: The ranges and chances hold the admit plan fixed.
- Section H, order 1491, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-364"></a>

#### OUT-364 `DASH`: dash

Fixed text, spec 0E.

- Client label: "--" (drafted, for review)
- Client definition: A value left out on purpose.
- Section H, order 1492, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-365"></a>

#### OUT-365 `DASH_LEGEND`: dash legend

Fixed text, spec 0E.

- Client label: "-- not applicable to this scenario" (drafted, for review)
- Client definition: What -- means.
- Section H, order 1493, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-366"></a>

#### OUT-366 `CT_FOOTNOTE`: ct footnote

Fixed text, spec 0E.

- Client label: "-- in a row: trimming cannot reach that class size, or it is above the class cap. A row at or above the scenario's expected class shows the scenario without trimming." (drafted, for review)
- Client definition: Why a class-size row reads --.
- Section H, order 1494, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-367"></a>

#### OUT-367 `S_BASE_NOT_COMPUTED`: s base not computed

Fixed text, spec 0E.

- Client label: "not computed: a past class has no admitted or enrolled students (see Checks)" (drafted, for review)
- Client definition: The year-to-year variation cannot be computed from the history.
- Section H, order 1495, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-368"></a>

#### OUT-368 `HISTORY_ZERO`: history zero

Fixed text, spec 0E.

- Client label: "past class {years} has no admitted or enrolled students; the year-to-year variation is not computed" (drafted, for review)
- Client definition: A past class without admitted or enrolled students.
- Section H, order 1496, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); tests: 7; 28

<a id="OUT-383"></a>

#### OUT-383 `continued_title`: Continued title

Title row of every printed page after a section's first: the section title with (continued); the render prints a section that runs to more than one page as one sheet per page.

- Client label: "{title} (continued)" (drafted, for review)
- Client definition: The section's title on each page that continues it.
- Section H, order 988.6, tier technical
- Excel: Printed pages (PDF render) and the Charts sheet: the title row of every page after a section's first
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0H item 2 (FP-02); tests: 37

<a id="OUT-384"></a>

#### OUT-384 `charts_notice`: Charts notice

Live line at the top of the Charts sheet: prints when any chart-axis row on Checks reads CHART_AXIS_OUT; empty otherwise.

- Client label: "After edits on the What-If sheet, some values fall outside a chart's range; rebuild the workbook to redraw the charts." (drafted, for review)
- Client definition: Shown at the top of the Charts sheet when a What-If edit moves a plotted value past a chart's axis.
- Section H, order 988.7, tier technical
- Excel: Charts sheet, the top row beside the title (live; empty unless a chart-axis row on Checks fires)
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: [CK-062](#CK-062)
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0H item 3 (FP-03); tests: 37

<a id="layer-check"></a>

## Checks

Checks sheet rows and the check messages.

<a id="CK-001"></a>

#### CK-001 `ALL_JD_NEEDS_CONTINUING`: Continuing-student inputs missing

Checks message when the revenue goal counts all students and a continuing-student input is blank.

- Client label: "the revenue goal counts continuing students, but their paying count or award total is blank" (drafted, for review)
- Client definition: A revenue goal over all students needs both continuing-student inputs.
- Section H, order 1447, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-030](#CK-030)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; spec 0F item 9 (PP-11); tests: 26

<a id="CK-002"></a>

#### CK-002 `FT_CONFLICT_CHECK`: Full-tuition conflict message

Checks message for each full-tuition conflict.

- Client label: "award entered for a full-tuition group is ignored; clear the flag to use it"
- Client definition: An award typed where the full-tuition flag is set is ignored.
- Section H, order 1471, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-045](#CK-045)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="CK-003"></a>

#### CK-003 `REBUILD_NEEDED`: Rebuild needed message

Checks message when a build-time input differs from its value at build.

- Client label: "rebuild needed: differs from its value at build ({build})"
- Client definition: A setting fixed at build has changed; rebuild to apply it.
- Section H, order 1472, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-037](#CK-037), [CK-038](#CK-038), [CK-039](#CK-039), [CK-040](#CK-040), [CK-041](#CK-041), [CK-043](#CK-043)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18; 23

<a id="CK-004"></a>

#### CK-004 `SCOPE_ERROR`: Segment scope error

Checks message for segment scope with no segment cells.

- Client label: "error: the incentive is aimed at the priority segment, but the data have no segment students (Python refuses this scenario)"
- Client definition: The incentive targets a segment that has no students.
- Section H, order 1475, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-035](#CK-035)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 18

<a id="CK-005"></a>

#### CK-005 `SEGMENT_UNNAMED`: Segment unnamed error

Checks message when several segments exist and none is named.

- Client label: "error: several segments are configured and none is named; name the active segment on the What-If sheet"
- Client definition: Several segments exist and the scenario names none.
- Section H, order 1476, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-036](#CK-036)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 17

<a id="CK-006"></a>

#### CK-006 `MODE_REPRO_OK`: Mode OK (Reproduce)

Mode check in a reproduce build set to Reproduce.

- Client label: "OK (Reproduce: the Ledgers take the loaded yields and tuition)"
- Client definition: The workbook reads the values loaded from the validation file.
- Section H, order 1483, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-016](#CK-016)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 4; sw/labels.py; tests: 6

<a id="CK-007"></a>

#### CK-007 `MODE_REPRO_LIVE`: Mode Live in a reproduce build

Mode check when a reproduce build is set to Live.

- Client label: "Live: the Ledgers take the response yields and the tuition formula; the loaded values are not read"
- Client definition: The workbook reads the response yields, not the loaded values.
- Section H, order 1484, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-016](#CK-016)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 4; sw/labels.py; tests: 3; 6

<a id="CK-008"></a>

#### CK-008 `MODE_UNKNOWN`: Unknown mode

Mode check when the switch holds anything else.

- Client label: "mode must be Live or Reproduce"
- Client definition: The mode switch must read Live or Reproduce.
- Section H, order 1485, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-015](#CK-015), [CK-016](#CK-016)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3

<a id="CK-009"></a>

#### CK-009 `MODE_LIVE_BUILD`: Reproduce set in a live build

Mode check when a live build is set to Reproduce.

- Client label: "this is a live build with no loaded values; the Ledgers ignore the switch (set it back to Live)"
- Client definition: This workbook has no loaded values, so the switch has no effect.
- Section H, order 1486, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-015](#CK-015)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3

<a id="CK-010"></a>

#### CK-010 `REPRO_LEVERS_DIFFER`: What-If differ from loaded values

Reproduce check message.

- Client label: "{rates} admit rates and {awards} awards differ from the loaded values; pool multiplier {pool}"
- Client definition: How many loaded values the levers no longer match.
- Section H, order 1487, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-046](#CK-046)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 4; sw/labels.py; tests: 6

<a id="CK-011"></a>

#### CK-011 `REPRO_TUITION_DIFFERS`: Tuition differs from loaded

Reproduce check message.

- Client label: "tuition formula gives {formula}; loaded tuition {loaded}"
- Client definition: The tuition formula and the loaded tuition disagree.
- Section H, order 1488, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-047](#CK-047)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 4; sw/labels.py; tests: 6

<a id="CK-012"></a>

#### CK-012 `ABA509_NOT_RUN`: 509 not run

Checks summary for a cohort without 509 figures.

- Client label: "not run: no ABA 509 figures given for {y}" (drafted, for review)
- Client definition: No public 509 figures were entered for that class.
- Section H, order 1494, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-032](#CK-032)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; spec 0F item 9 (PP-11); tests: 3

<a id="CK-013"></a>

#### CK-013 `ABA509_ALL_AGREE`: 509 all agree

Checks summary when every given figure agrees.

- Client label: "report only: the cell data agree with every given 509 figure"
- Client definition: The data agree with every public figure given.
- Section H, order 1495, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-032](#CK-032)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3

<a id="CK-014"></a>

#### CK-014 `ABA509_SOME_DIFFER`: 509 some differ

Checks summary when some figures disagree.

- Client label: "report only: {k} of {n} given 509 figures disagree with the cell data (see History)"
- Client definition: How many public figures disagree with the data.
- Section H, order 1496, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-032](#CK-032)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 4; sw/labels.py; tests: 3

<a id="CK-015"></a>

#### CK-015 `Mode: a live build has no loaded values`: Check: reports ok unless the mode switch is set to reproduce in a live build, which has no loaded values

Reports OK unless the mode switch is set to Reproduce in a live build, which has no loaded values.

- Client label: "Mode: a live build has no loaded values"
- Client definition: Whether the mode switch is set correctly for a workbook without loaded values.
- Section H, order 1497, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-070](#IN-070), [CK-009](#CK-009), [CK-008](#CK-008)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-016"></a>

#### CK-016 `Mode: the Ledgers take the loaded yields and tuition (Reproduce) or the response (Live)`: Check: in a reproduce build, says whether the ledgers read the loaded values or the response

In a reproduce build, says whether the Ledgers read the loaded values or the response.

- Client label: "Mode: the Ledgers take the loaded yields and tuition (Reproduce) or the response (Live)"
- Client definition: Which yields and tuition the workbook reads.
- Section H, order 1498, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-070](#IN-070), [CK-006](#CK-006), [CK-007](#CK-007), [CK-008](#CK-008)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 7; sw/workbook.py w_checks; tests: 3; 6

<a id="CK-017"></a>

#### CK-017 `probe_cell`: Check: the spreadsheet program's rounding of a borderline value

Shows the spreadsheet program's rounding of a value one binary step below a half, so the desktop Excel comparison can report it.

- Client label: "Rounding check: a value just below two and a half, rounded to a whole number" (drafted, for review)
- Client definition: Shows how this spreadsheet program rounds a borderline value; the analyst compares it across programs.
- Section H, order 1499, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: fixed: ROUND(0.35/0.14, 0) evaluated by the spreadsheet engine
- Fed by: none
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: R3-3; R4-17; spec 0F item 9 (PP-11); tests: 3

<a id="CK-018"></a>

#### CK-018 `History: in-state plus out-of-state totals equal the overall total`: Check: residency totals on history add to the overall total

Residency totals on History add to the overall total.

- Client label: "History: in-state plus out-of-state totals equal the overall total"
- Client definition: In-state and out-of-state history totals add up to the overall total.
- Section H, order 1500, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [OUT-140](#OUT-140)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-019"></a>

#### CK-019 `History: segment totals plus cells outside any segment equal the overall total`: Check: segment totals on history add to the overall total

Segment totals on History add to the overall total.

- Client label: "History: segment totals plus cells outside any segment equal the overall total"
- Client definition: Segment and non-segment history totals add up to the overall total.
- Section H, order 1501, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [OUT-140](#OUT-140)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-020"></a>

#### CK-020 `Ledger: totals row equals the sum of in-state and out-of-state cell rows (enrolled)`: Check: each ledger's totals row equals the sum of its cell rows

Each Ledger's totals row equals the sum of its cell rows.

- Client label: "Calculation sheets: the totals row equals the in-state plus out-of-state rows (enrolled)"
- Client definition: The calculation's totals row adds up.
- Section H, order 1502, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario x case
- Formula: OK or a message
- Fed by: [LG-040](#LG-040), [LG-035](#LG-035)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-021"></a>

#### CK-021 `Ledger: admits at most applications`: Check: no cell has more admits than applications

No cell has more admits than applications.

- Client label: "Calculation sheets: admitted students at most applications"
- Client definition: No group admits more students than apply.
- Section H, order 1503, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario x case
- Formula: OK or a message
- Fed by: [LG-027](#LG-027), [LG-025](#LG-025)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-022"></a>

#### CK-022 `Ledger: enrolled at most admits`: Check: no cell has more enrolled than admits

No cell has more enrolled than admits.

- Client label: "Calculation sheets: enrolled at most admitted students"
- Client definition: No group enrolls more students than it admits.
- Section H, order 1504, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario x case
- Formula: OK or a message
- Fed by: [LG-035](#LG-035), [LG-027](#LG-027)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-023"></a>

#### CK-023 `Ledger: award at least zero and at most tuition after the incentive`: Check: every resolved award lies between zero and tuition

Every resolved award lies between zero and tuition.

- Client label: "Calculation sheets: every award at least zero and at most tuition after the incentive"
- Client definition: Every award is between zero and full tuition.
- Section H, order 1505, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario x case
- Formula: OK or a message
- Fed by: [LG-030](#LG-030), [LG-002](#LG-002)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-024"></a>

#### CK-024 `Ledger: yield between 0 and 1`: Check: every yield lies between 0 and 1

Every yield lies between 0 and 1.

- Client label: "Calculation sheets: every yield between 0 and 1"
- Client definition: Every yield is a share between 0 and 1.
- Section H, order 1506, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario x case
- Formula: OK or a message
- Fed by: [LG-032](#LG-032)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-025"></a>

#### CK-025 `tuition_rounding_usd`: Check: the tuition rounding rule reproduces each history step

The tuition rounding rule reproduces each history step.

- Client label: "Tuition rule reproduces the step {y0} to {y1} (increase rounded to a tenth of a percent, tuition to the rounding unit)" (drafted, for review)
- Client definition: The tuition rule rebuilds each past tuition from the year before.
- Section H, order 1507, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [IN-008](#IN-008), [IN-012](#IN-012)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; spec 0F item 9 (PP-11); tests: 3

<a id="CK-026"></a>

#### CK-026 `Class against cap and acceptable range (a result, not a warning; Middle case)`: Check: reports the middle expected class against the cap and the target band, as a result

Reports the Middle expected class against the cap and the target band, as a result.

- Client label: "Class against cap and acceptable range (a result, not a warning; Middle case)"
- Client definition: Where the expected class sits against the cap and the target band; a result, not a warning.
- Section H, order 1508, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [OUT-008](#OUT-008), [IN-099](#IN-099), [IN-098](#IN-098), [IN-028](#IN-028), [IN-144](#IN-144), [IN-145](#IN-145)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-027"></a>

#### CK-027 `Class target at most the cap`: Check: each scenario's class target is at most its cap

Each scenario's class target is at most its cap.

- Client label: "Class target at most the cap"
- Client definition: The class target is no larger than the cap.
- Section H, order 1509, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-098](#IN-098), [IN-099](#IN-099)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3; 16

<a id="CK-028"></a>

#### CK-028 `Class target within the supported range`: Check: each class target is inside the supported range, else the class-target notice

Each class target is inside the supported range, else the class-target notice.

- Client label: "Class target within the supported range"
- Client definition: The class target lies in the tested range.
- Section H, order 1510, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-098](#IN-098), [IN-030](#IN-030), [OUT-239](#OUT-239)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3; 16

<a id="CK-029"></a>

#### CK-029 `budget_total`: Check: middle-case aid spending against the budget, when one is set

Middle-case spending (total aid, or merit aid only, as the budget basis says) against the budget, when one is set; otherwise 'not set (no budget entered)'.

- Client label: "Aid spending against the aid budget (Middle case; total aid, or merit aid only, as set)" (drafted, for review)
- Client definition: Expected aid spending in the middle case against the budget, when a budget is entered.
- Section H, order 1511, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-038](#IN-038), [IN-039](#IN-039), [OUT-037](#OUT-037), [OUT-033](#OUT-033)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; spec 0F item 9 (PP-11); tests: 3; 19

<a id="CK-030"></a>

#### CK-030 `Revenue goal: ntr_goal_basis all_jd needs continuing.paying_count and continuing.awards_usd`: Check: continuing-student inputs given for an all-student goal

Flags a revenue goal over all students when a continuing-student input is blank.

- Client label: "Revenue goal: continuing-student inputs given when the goal counts all students" (drafted, for review)
- Client definition: A revenue goal over all students needs the continuing students' paying count and award total.
- Section H, order 1512, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-035](#IN-035), [IN-036](#IN-036), [CK-001](#CK-001)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; spec 0F item 9 (PP-11); tests: 26

<a id="CK-031"></a>

#### CK-031 `History reconciliation {y}: grid-implied merit (enrolled x award over cells) against reported merit (merit_actual_by_cohort; percent gap)`: Check: implied merit aid against reported merit aid, by past class

Merit aid implied by the group data for a past class against the reported figure, as a percent gap; 'not run: no reported merit aid for' the class when none is given.

- Client label: "History reconciliation {y}: merit aid implied by the groups (enrolled x award) against reported merit aid (percent gap)" (drafted, for review)
- Client definition: Merit aid rebuilt from the group data against the merit aid reported for that class.
- Section H, order 1513, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [IN-124](#IN-124), [IN-123](#IN-123), [IN-040](#IN-040)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; Q-8f; sw/ledger.py history_reconciliation; spec 0F item 9 (PP-11); tests: 3; 19

<a id="CK-032"></a>

#### CK-032 `History 509 reconciliation {y}: cell data against the public ABA 509 (class, without a score or GPA, quartiles; reported, not asserted)`: Check: summarizes the history 509 block for a cohort: not run, all agree, or how many disagree

Summarizes the History 509 block for a cohort: not run, all agree, or how many disagree. Report only.

- Client label: "History 509 reconciliation {y}: cell data against the public ABA 509 (class, without a score or GPA, quartiles; reported, not asserted)"
- Client definition: Whether the data agree with the school's public ABA 509 figures; report only.
- Section H, order 1514, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [OUT-142](#OUT-142), [OUT-143](#OUT-143), [OUT-144](#OUT-144), [OUT-145](#OUT-145), [OUT-146](#OUT-146), [OUT-147](#OUT-147), [OUT-148](#OUT-148), [OUT-149](#OUT-149), [OUT-150](#OUT-150), [CK-012](#CK-012), [CK-013](#CK-013), [CK-014](#CK-014)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A B7; R3-4; tests: 3; 9

<a id="CK-048"></a>

#### CK-048 `History client-reported percentiles {y}: cell data against the client's preliminary figures (reported, not asserted)`: Check: client-reported percentiles

Report-only summary of the History client-reported block.

- Client label: "History client-reported percentiles {y}: cell data against the client's preliminary figures (reported, not asserted)"
- Client definition: Whether the history cell data agree with the percentiles the client reported (preliminary).
- Section H, order 1514, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: cohort
- Formula: OK or a message
- Fed by: [IN-139](#IN-139)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D BR-9; tests: 28; 32

<a id="CK-033"></a>

#### CK-033 `Summary expected class equals the Ledger total`: Check: the summary's expected class equals the ledger's expected enrolled total

The Summary's expected class equals the Ledger's expected enrolled total.

- Client label: "Summary expected class equals the calculation sheets' total"
- Client definition: The expected class on the Summary equals the calculation's total.
- Section H, order 1515, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: case
- Formula: OK or a message
- Fed by: [OUT-008](#OUT-008), [LG-040](#LG-040)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-034"></a>

#### CK-034 `Segment cells lie within their residency`: Check: every segment cell has the segment's residency

Every segment cell has the segment's residency.

- Client label: "Priority-segment groups lie within their residency"
- Client definition: Every priority-segment group lies within its residency.
- Section H, order 1516, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: segment
- Formula: OK or a message
- Fed by: [IN-117](#IN-117), [IN-116](#IN-116), [IN-062](#IN-062)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; sw/workbook.py w_checks; tests: 3

<a id="CK-035"></a>

#### CK-035 `Bonus scope 'segment' has segment cells when a bonus, lift or goal is set`: Check: shows the scope error when a segment-scoped incentive, lift or goal has no segment cells

Shows the scope error when a segment-scoped incentive, lift or goal has no segment cells.

- Client label: "An incentive, application growth or goal aimed at the priority segment has segment students to reach"
- Client definition: An incentive aimed at the segment has segment students to reach.
- Section H, order 1517, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-101](#IN-101), [IN-100](#IN-100), [IN-105](#IN-105), [IN-106](#IN-106), [LG-023](#LG-023), [CK-004](#CK-004)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-07; tests: 3; 18

<a id="CK-036"></a>

#### CK-036 `Active segment named (several segments configured)`: Check: when several segments are configured, each scenario must name its active segment

When several segments are configured, each scenario must name its active segment.

- Client label: "Active segment named (several segments configured)"
- Client definition: The scenario names its segment when several exist.
- Section H, order 1518, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-104](#IN-104), [IN-060](#IN-060), [CK-005](#CK-005)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-07; tests: 17

<a id="CK-037"></a>

#### CK-037 `Trim order: first median threshold equals its value at build`: Check: rebuild needed when the first median threshold, which fixes the trim order, changes

Rebuild needed when the first median threshold, which fixes the trim order, changes.

- Client label: "Trimming order: the first median target equals its value at build"
- Client definition: The first median target matches the value the trimming order was built with.
- Section H, order 1519, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-020](#IN-020), [CK-003](#CK-003)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-06; tests: 18

<a id="CK-038"></a>

#### CK-038 `Trim order: trim.protect_segment equals its value at build`: Check: rebuild needed when the segment protection setting changes

Rebuild needed when the segment protection setting changes.

- Client label: "Trimming order: the segment protection setting equals its value at build" (drafted, for review)
- Client definition: The trimming order was set at build; a changed protection setting needs a rebuild.
- Section H, order 1520, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-065](#IN-065), [CK-003](#CK-003), [OUT-382](#OUT-382)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-06; spec 0F item 9 (PP-11); tests: 18

<a id="CK-039"></a>

#### CK-039 `Trim: trim.exempt_cells equals its value at build`: Check: rebuild needed when the exempt groups change

Rebuild needed when the groups exempt from trimming change.

- Client label: "Trimming order: the groups exempt from trimming equal their value at build" (drafted, for review)
- Client definition: The trimming order was set at build; changed exempt groups need a rebuild.
- Section H, order 1521, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-067](#IN-067), [CK-003](#CK-003)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-06; spec 0F item 9 (PP-11); tests: 18

<a id="CK-040"></a>

#### CK-040 `Trim order: score.floor equals its value at build (protect_segment above_floor)`: Check: rebuild needed when the score floor changes

When the segment is protected above the floor, rebuild needed when the floor changes.

- Client label: "Trimming order: the score floor equals its value at build (segment protected above the floor)" (drafted, for review)
- Client definition: When the segment is protected above the score floor, a changed floor needs a rebuild.
- Section H, order 1522, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-016](#IN-016), [IN-065](#IN-065), [CK-003](#CK-003)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A A5, A7; spec 0F item 9 (PP-11); tests: 23

<a id="CK-041"></a>

#### CK-041 `Trim order: active segment equals its value at build`: Check: rebuild needed when a scenario's active segment changes

Rebuild needed when a scenario's active segment changes.

- Client label: "Trimming order: the priority segment equals its value at build"
- Client definition: The active segment matches the value the trimming order was built with.
- Section H, order 1523, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-104](#IN-104), [CK-003](#CK-003)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-06; tests: 18

<a id="CK-042"></a>

#### CK-042 `Percentile target {j}: the target score is a band bound`: Check: each percentile threshold must be a band lower bound

Each percentile threshold must be a band lower bound.

- Client label: "Percentile target {j}: the target score is a band bound" (drafted, for review)
- Client definition: Each percentile target's score must be the lowest score of a band.
- Section H, order 1524, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: target
- Formula: OK or a message
- Fed by: [IN-019](#IN-019), [IN-014](#IN-014)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A A7; spec 0F item 9 (PP-11); tests: 23; 26

<a id="CK-043"></a>

#### CK-043 `Percentile target {j}: the share below the score equals its value at build`: Check: rebuild needed when a percentile share changes (it sets the rows and labels)

Rebuild needed when a percentile share changes (it sets the rows and labels).

- Client label: "Percentile target {j}: the share below the score equals its value at build" (drafted, for review)
- Client definition: A percentile target's share matches its value at build.
- Section H, order 1525, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: target
- Formula: OK or a message
- Fed by: [IN-018](#IN-018), [CK-003](#CK-003)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0A A7; tests: 23

<a id="CK-044"></a>

#### CK-044 `Exact segment chance is current (Summary section H)`: Check: repeats the exact-value status of the segment block

Repeats the exact-value status of the segment block.

- Client label: "Exact segment chance is current (Summary section H)" (drafted, for review)
- Client definition: The exact segment chance still matches the levers.
- Section H, order 1526, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [OUT-063](#OUT-063)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P2-06; tests: 18

<a id="CK-045"></a>

#### CK-045 `Full-tuition award conflicts`: Check: counts award entries on full-tuition cells, then lists each conflicting cell ('conflict k', 'more')

Counts award entries on full-tuition cells, then lists each conflicting cell ('conflict k', 'more').

- Client label: "Full-tuition award conflicts" (drafted, for review)
- Client definition: Groups where an award is typed although the full-tuition flag is set; the award is ignored.
- Section H, order 1527, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-113](#IN-113), [IN-114](#IN-114), [CK-002](#CK-002)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 7; P1.1-1; sw/ledger.py full_tuition_conflicts; tests: 18

<a id="CK-046"></a>

#### CK-046 `Reproduce: What-If admit rates, resolved awards (Middle) and pool multiplier equal the loaded values`: Check: counts admit rates and awards that differ from the loaded values and compares the pool multiplier

Counts admit rates and awards that differ from the loaded values and compares the pool multiplier.

- Client label: "Reproduce: What-If admit rates, resolved awards (Middle) and pool multiplier equal the loaded values"
- Client definition: The levers match the values loaded from the validation file.
- Section H, order 1528, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-112](#IN-112), [LG-030](#LG-030), [IN-095](#IN-095), [IN-128](#IN-128), [IN-129](#IN-129), [IN-130](#IN-130), [CK-010](#CK-010)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 7; sw/workbook.py w_checks; tests: 3; 6

<a id="CK-047"></a>

#### CK-047 `Reproduce: the tuition formula at the scenario's increase equals the loaded tuition`: Check: compares the tuition formula with the loaded tuition

Compares the tuition formula with the loaded tuition.

- Client label: "Reproduce: the tuition formula at the scenario's increase equals the loaded tuition"
- Client definition: The tuition formula gives the loaded tuition.
- Section H, order 1529, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-093](#IN-093), [IN-127](#IN-127), [CK-011](#CK-011)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: reproduce only
- References: spec 7; sw/workbook.py w_checks; tests: 3; 6

<a id="CK-049"></a>

#### CK-049 `CLIENT_REPORTED_NOT_RUN`: Client reported not run

Checks summary for a cohort without client-reported figures.

- Client label: "not run: no client-reported figures for {y}"
- Client definition: No client-reported figures were entered for that class.
- Section H, order 1494, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; spec 0F item 9 (PP-11); tests: 7; 32

<a id="CK-050"></a>

#### CK-050 `CLIENT_REPORTED_ALL_AGREE`: Client reported all agree

The data agree with every client-reported figure.

- Client label: "report only: the cell data agree with every client-reported figure"
- Client definition: The data agree with every client-reported figure.
- Section H, order 1495, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="CK-051"></a>

#### CK-051 `CLIENT_REPORTED_SOME_DIFFER`: Client reported some differ

How many client-reported figures disagree with the data.

- Client label: "report only: {k} of {n} client-reported figures disagree with the cell data (see History)"
- Client definition: How many client-reported figures disagree with the data.
- Section H, order 1496, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: none
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D; sw/labels.py; tests: 7; 32

<a id="CK-052"></a>

#### CK-052 `Acceptable class range in order, inside the supported range, within the cap and holding the class target`: Check: each scenario's acceptable class range

Per scenario, live from What-If: 'low end above the high end', else 'outside the supported range (lo to hi)', else 'class target outside the range', else OK. A range out of order would make the chance within it negative. [v0.6.7, C7] also the high end above the scenario's class cap.

- Client label: "Acceptable class range in order, inside the supported range, within the cap and holding the class target" (drafted, for review)
- Client definition: The scenario's acceptable range runs low to high, lies in the tested range and holds the class target.
- Section H, order 1510.5, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scenario
- Formula: OK or a message
- Fed by: [IN-144](#IN-144), [IN-145](#IN-145), [IN-098](#IN-098), [IN-030](#IN-030), [CK-057](#CK-057), [CK-058](#CK-058), [CK-059](#CK-059), [CK-060](#CK-060)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 2 (C2, PD1-03); sw/workbook.py w_checks; tests: 3; 33

<a id="CK-053"></a>

#### CK-053 `Revenue goal: continuing revenue not negative (all_jd; paying count x the scenario's tuition less their award total)`: Check: continuing revenue is not negative

Per scenario, when the revenue goal counts all students: a warning naming the negative figure when the continuing award total exceeds the paying count x the scenario's tuition, else OK.

- Client label: "Revenue goal: continuing revenue not negative (when the goal counts all students: paying count x the scenario's tuition less their award total)" (drafted, for review)
- Client definition: Continuing students' award total should not exceed what the paying students are charged.
- Section H, order 1512.5, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-035](#IN-035), [IN-036](#IN-036), [IN-137](#IN-137), [CK-061](#CK-061)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 5 (PD1-07); sw/workbook.py w_checks; spec 0F item 9 (PP-11); tests: 3; 33

<a id="CK-054"></a>

#### CK-054 `Class-size table: no cut in a score band left off the print`: Check: hidden band columns stay zero

OK, or the bands left off the printed class-size table (no cut there at build) where an edit now cuts admitted students.

- Client label: "Class-size table: no cut in a score band left off the print"
- Client definition: A score band left off the printed class-size table must show no cut; otherwise the print would hide one.
- Section H, order 1512.6, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [OUT-127](#OUT-127)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 9 (PP-11); tests: 3; 34

<a id="CK-055"></a>

#### CK-055 `Yield what-if: no group's yield pushed past its floor or cap at the largest change`: Check: yield bounds in the yield what-if

OK at zero, otherwise the count of groups whose yield the largest yield change would push past a floor or cap, across scenarios.

- Client label: "Yield what-if: no group's yield pushed past its floor or cap at the largest change"
- Client definition: Counts the groups whose yield would hit its floor or cap at the largest yield change shown.
- Section H, order 1512.7, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [OUT-087](#OUT-087)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 9 (PP-11); tests: 3; 34

<a id="CK-056"></a>

#### CK-056 `History: every past class has admitted and enrolled students`: Check: History cohorts for the year-to-year variation

OK, or the past classes with no admitted or enrolled students; the year-to-year variation then reads a message.

- Client label: "History: every past class has admitted and enrolled students"
- Client definition: The year-to-year variation needs admitted and enrolled students in every past class.
- Section H, order 1512.8, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: OK or a message
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124)
- Feeds: none
- Role: derived; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0E (polish pass); spec 0F item 9 (PP-11); tests: 3; 34

<a id="CK-057"></a>

#### CK-057 `RANGE_CHECK_ORDER`: Range out of order

Checks message on the acceptable class range: the acceptable range is entered backwards.

- Client label: "low end above the high end"
- Client definition: The acceptable range is entered backwards.
- Section H, order 1510.51, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-052](#CK-052)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 2; spec 0E C7; spec 0F item 9 (PP-11); sw/labels.py; tests: 3; 33; 35

<a id="CK-058"></a>

#### CK-058 `RANGE_CHECK_SUPPORTED`: Range outside the supported range

Checks message on the acceptable class range: an end of the acceptable range lies outside the class sizes this workbook was tested for.

- Client label: "outside the supported range ({lo} to {hi})"
- Client definition: An end of the acceptable range lies outside the class sizes this workbook was tested for.
- Section H, order 1510.52, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-052](#CK-052)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 2; spec 0E C7; spec 0F item 9 (PP-11); sw/labels.py; tests: 3; 33; 35

<a id="CK-059"></a>

#### CK-059 `RANGE_CHECK_CAP`: Range above the cap

Checks message on the acceptable class range: the acceptable range runs past the class cap.

- Client label: "high end above the class cap"
- Client definition: The acceptable range runs past the class cap.
- Section H, order 1510.53, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-052](#CK-052)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 2; spec 0E C7; spec 0F item 9 (PP-11); sw/labels.py; tests: 3; 33; 35

<a id="CK-060"></a>

#### CK-060 `RANGE_CHECK_TARGET`: Target outside the range

Checks message on the acceptable class range: the class target lies outside the acceptable range.

- Client label: "class target outside the range"
- Client definition: The class target lies outside the acceptable range.
- Section H, order 1510.54, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-052](#CK-052)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 item 2; spec 0E C7; spec 0F item 9 (PP-11); sw/labels.py; tests: 3; 33; 35

<a id="CK-061"></a>

#### CK-061 `CONTINUING_NEGATIVE`: Continuing revenue negative

Checks message on continuing revenue: the paying count times the scenario's tuition, less the continuing award total, is below zero.

- Client label: "Continuing revenue is negative: the continuing students' awards exceed what they pay at this tuition."
- Client definition: Shown when the revenue goal counts continuing students and their award total is larger than what the paying continuing students are charged at the scenario's tuition.
- Section H, order 1510.55, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-053](#CK-053)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0D PD-1.1 (PD1-07); spec 0G item 2 (PF-02); sw/labels.py; tests: 33; 35

<a id="CK-062"></a>

#### CK-062 `Charts: every plotted value inside its chart's value axis`: Chart axes hold the plotted values

One row per chart with a fitted axis: OK while the smallest and largest plotted values lie inside the axis bounds set at build; otherwise CHART_AXIS_OUT.

- Client label: "Charts: every plotted value inside its chart's value axis"
- Client definition: Each chart's value axis is fixed when the workbook is built; after a What-If edit a value can fall outside it and be cut off.
- Section H, order 1510.56, tier technical
- Excel: Checks sheet, row(s) headed by this text; column B scope, column C result
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: [CK-063](#CK-063)
- Feeds: [OUT-384](#OUT-384)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 12 (JL-1 d); tests: 36

<a id="CK-063"></a>

#### CK-063 `CHART_AXIS_OUT`: Chart axis message

Checks message on the chart-axis row: a plotted value lies outside the axis set at build.

- Client label: "A plotted value lies outside this chart's value axis; rebuild the workbook to refit the axis."
- Client definition: Shown when a What-If edit moves a charted value past the axis set when the workbook was built.
- Section H, order 1510.57, tier technical
- Excel: sw/labels.py constant; text as shown in the workbook
- Unit: text; dimensions: scalar
- Formula: fixed text
- Fed by: none
- Feeds: [CK-062](#CK-062)
- Role: display; response: N; shock: N; detail: supporting; client-safe: Y; status: live
- References: spec 0G item 12 (JL-1 d); sw/labels.py; tests: 36

<a id="layer-internal"></a>

## Internals

Python and Excel intermediates. Not client-facing; listed so a reader can see what each does and what it feeds.

<a id="INT-001"></a>

#### INT-001 `score_group_upper`: Upper score group

True for cells at or above the pool threshold (unscored cells are lower). Chooses the pool, the yield floor and cap, and which applications the pool multiplier scales.

- Client label: "upper score group (1/0)"
- Client definition: none
- Section H, order 1173, tier technical
- Excel: Response!G
- Unit: flag; dimensions: cell
- Formula: score_lo >= score.pool_threshold
- Fed by: [IN-118](#IN-118), [IN-015](#IN-015)
- Feeds: [LG-013](#LG-013), [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [INT-014](#INT-014), [INT-015](#INT-015)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 2 score group; sw/response.py score_group_upper; tests: 1; 3

<a id="INT-002"></a>

#### INT-002 `n`: History admits (n)

The cell's admits summed over the history cohorts: its weight in partial pooling.

- Client label: "n (admits, all cohorts)"
- Client definition: none
- Section H, order 1174, tier technical
- Excel: Response!H
- Unit: count; dimensions: cell
- Formula: sum over cohorts of admits
- Fed by: [IN-122](#IN-122), [IN-007](#IN-007)
- Feeds: [INT-005](#INT-005), [INT-006](#INT-006), [INT-013](#INT-013)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 11

<a id="INT-003"></a>

#### INT-003 `enrolled, all cohorts`: History enrolled (all cohorts)

The cell's enrolled summed over history cohorts; with n gives the cell's history yield.

- Client label: "enrolled, all cohorts"
- Client definition: none
- Section H, order 1175, tier technical
- Excel: Response!I
- Unit: count; dimensions: cell
- Formula: sum over cohorts of enrolled
- Fed by: [IN-124](#IN-124)
- Feeds: [INT-005](#INT-005)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 11

<a id="INT-004"></a>

#### INT-004 `a0`: Base award (a0)

Latest-cohort award of the cell. Base yield is re-centered at it; the yield formula measures award changes from it.

- Client label: "a0 (latest award)"
- Client definition: none
- Section H, order 1176, tier technical
- Excel: Response!J
- Unit: USD; dimensions: cell
- Formula: award at base_cycle
- Fed by: [IN-123](#IN-123), [IN-005](#IN-005)
- Feeds: [LG-018](#LG-018), [INT-013](#INT-013), [INT-018](#INT-018)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 1; 3

<a id="INT-005"></a>

#### INT-005 `ybar`: History yield (ybar)

Admits-weighted history yield of the cell. The cell's own term in partial pooling.

- Client label: "ybar"
- Client definition: none
- Section H, order 1177, tier technical
- Excel: Response!K
- Unit: rate; dimensions: cell
- Formula: enrolled, all cohorts / n
- Fed by: [INT-003](#INT-003), [INT-002](#INT-002)
- Feeds: [INT-013](#INT-013)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 11

<a id="INT-006"></a>

#### INT-006 `abar`: History award (abar)

Admits-weighted history award of the cell. Base yield moves the cell mean from abar to a0 along the slope.

- Client label: "abar"
- Client definition: none
- Section H, order 1178, tier technical
- Excel: Response!L
- Unit: USD; dimensions: cell
- Formula: sum(admits x award) / n
- Fed by: [IN-122](#IN-122), [IN-123](#IN-123), [INT-002](#INT-002)
- Feeds: [INT-013](#INT-013)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 11

<a id="INT-007"></a>

#### INT-007 `pool admits: res x seg x group`: Pool totals (res x seg x group)

History admits and enrolled summed over the cell's (res x seg x group) pool. One level of the pooling fallback that gives ypool.

- Client label: "pool admits: res x seg x group"
- Client definition: none
- Section H, order 1179, tier technical
- Excel: Response 'pool admits: res x seg x group' and 'pool enrolled: res x seg x group' columns
- Unit: count; dimensions: cell
- Formula: sum over cells in the same (res x seg x group) pool
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124), [INT-001](#INT-001), [IN-116](#IN-116), [IN-117](#IN-117)
- Feeds: [INT-011](#INT-011)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield (_pool_yields); tests: 3; 11

<a id="INT-008"></a>

#### INT-008 `pool admits: res x group`: Pool totals (res x group)

History admits and enrolled summed over the cell's (res x group) pool. One level of the pooling fallback that gives ypool.

- Client label: "pool admits: res x group"
- Client definition: none
- Section H, order 1180, tier technical
- Excel: Response 'pool admits: res x group' and 'pool enrolled: res x group' columns
- Unit: count; dimensions: cell
- Formula: sum over cells in the same (res x group) pool
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124), [INT-001](#INT-001), [IN-116](#IN-116), [IN-117](#IN-117)
- Feeds: [INT-011](#INT-011)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield (_pool_yields); tests: 3; 11

<a id="INT-009"></a>

#### INT-009 `pool admits: group`: Pool totals (group)

History admits and enrolled summed over the cell's (group) pool. One level of the pooling fallback that gives ypool.

- Client label: "pool admits: group"
- Client definition: none
- Section H, order 1181, tier technical
- Excel: Response 'pool admits: group' and 'pool enrolled: group' columns
- Unit: count; dimensions: cell
- Formula: sum over cells in the same (group) pool
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124), [INT-001](#INT-001), [IN-116](#IN-116), [IN-117](#IN-117)
- Feeds: [INT-011](#INT-011)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield (_pool_yields); tests: 3; 11

<a id="INT-010"></a>

#### INT-010 `pool admits: all`: Pool totals (all)

History admits and enrolled summed over the cell's (all) pool. One level of the pooling fallback that gives ypool.

- Client label: "pool admits: all"
- Client definition: none
- Section H, order 1182, tier technical
- Excel: Response 'pool admits: all' and 'pool enrolled: all' columns
- Unit: count; dimensions: cell
- Formula: sum over cells in the same (all) pool
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124), [INT-001](#INT-001), [IN-116](#IN-116), [IN-117](#IN-117)
- Feeds: [INT-011](#INT-011)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield (_pool_yields); tests: 3; 11

<a id="INT-011"></a>

#### INT-011 `ypool`: Pool yield

Admits-weighted yield of the cell's pool: (residency, segment, score group) if it has enough admits, else (residency, score group), else score group, else all cells. The prior mean in partial pooling.

- Client label: "ypool"
- Client definition: none
- Section H, order 1183, tier technical
- Excel: Response!U
- Unit: rate; dimensions: cell
- Formula: pool enrolled / pool admits at the first level that qualifies
- Fed by: [INT-007](#INT-007), [INT-008](#INT-008), [INT-009](#INT-009), [INT-010](#INT-010), [IN-055](#IN-055)
- Feeds: [INT-012](#INT-012), [INT-013](#INT-013)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 11

<a id="INT-012"></a>

#### INT-012 `pool_level`: Pool level used

Which pooling level gave the cell's ypool (segment, residency, group, all).

- Client label: "pool used"
- Client definition: none
- Section H, order 1184, tier technical
- Excel: Response!V
- Unit: text; dimensions: cell
- Formula: first qualifying level
- Fed by: [INT-011](#INT-011)
- Feeds: none
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 11

<a id="INT-013"></a>

#### INT-013 `y0`: Base yield (y0)

Base yield per cell and case by partial pooling, re-centered at the latest award. The Ledger yield starts from it.

- Client label: "y0 {case}"
- Client definition: none
- Section H, order 1185, tier technical
- Excel: Response!W:Y (y0 Low, Middle, High)
- Unit: rate; dimensions: cell x case
- Formula: y0 = (n (ybar + b/100 (a0 - abar)/1000) + k ypool) / (n + k); no admits: ypool
- Fed by: [INT-002](#INT-002), [INT-005](#INT-005), [INT-006](#INT-006), [INT-004](#INT-004), [INT-011](#INT-011), [IN-054](#IN-054), [IN-044](#IN-044), [IN-045](#IN-045), [IN-046](#IN-046)
- Feeds: [LG-019](#LG-019), [INT-018](#INT-018)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 1; 3; 11; 19

<a id="INT-014"></a>

#### INT-014 `floor`: Yield floor (cell)

The cell's yield floor: the upper or lower group value.

- Client label: "yield floor"
- Client definition: none
- Section H, order 1186, tier technical
- Excel: Response!Z
- Unit: rate; dimensions: cell
- Formula: upper ? floor.upper : floor.lower
- Fed by: [INT-001](#INT-001), [IN-047](#IN-047), [IN-049](#IN-049)
- Feeds: [LG-016](#LG-016), [INT-018](#INT-018)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 1; 3

<a id="INT-015"></a>

#### INT-015 `cap`: Yield cap (cell)

The cell's yield cap: the upper or lower group value.

- Client label: "yield cap"
- Client definition: none
- Section H, order 1187, tier technical
- Excel: Response!AA
- Unit: rate; dimensions: cell
- Formula: upper ? cap.upper : cap.lower
- Fed by: [INT-001](#INT-001), [IN-048](#IN-048), [IN-050](#IN-050)
- Feeds: [LG-017](#LG-017), [INT-018](#INT-018)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 1; 3

<a id="INT-016"></a>

#### INT-016 `award_lo`: Observed award low

Lowest award over history cohorts with admits (blank if none). Bounds the evidence label's observed range.

- Client label: "observed award low"
- Client definition: none
- Section H, order 1188, tier technical
- Excel: Response!AB
- Unit: USD; dimensions: cell
- Formula: min award over cohorts with admits
- Fed by: [IN-123](#IN-123), [IN-122](#IN-122)
- Feeds: [LG-020](#LG-020)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 19

<a id="INT-017"></a>

#### INT-017 `award_hi`: Observed award high

Highest award over history cohorts with admits. Bounds the evidence label's observed range.

- Client label: "observed award high"
- Client definition: none
- Section H, order 1189, tier technical
- Excel: Response!AC
- Unit: USD; dimensions: cell
- Formula: max award over cohorts with admits
- Fed by: [IN-123](#IN-123), [IN-122](#IN-122)
- Feeds: [LG-021](#LG-021)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 4; MR 5.1; sw/response.py base_yield; tests: 3; 19

<a id="INT-018"></a>

#### INT-018 `Yield at award rungs`: Yield at award rungs (display)

Yield at award rungs from zero to tuition for each cell and case, for display only. No Ledger formula reads it; a pipeline rung table would replace the yield column later.

- Client label: "Yield at award rungs (display only; R-01). Full-tuition rung = Baseline tuition in the plan year."
- Client definition: none
- Section H, order 1190, tier technical
- Excel: Response from column AE: Low, Middle and High blocks
- Unit: rate; dimensions: cell x case x rung
- Formula: clip(y0 + b/100 (rung - a0)/1000, floor, cap)
- Fed by: [INT-013](#INT-013), [INT-004](#INT-004), [INT-014](#INT-014), [INT-015](#INT-015), [LG-002](#LG-002)
- Feeds: none
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: display only
- References: spec 4 yield method (R-01); sw/workbook.py w_response; tests: 3

<a id="INT-019"></a>

#### INT-019 `in_need_rate`: Need rate (Inputs)

Need total over the reference class, shown on Inputs with the need label.

- Client label: "Need-based aid per student ($)" (drafted, for review)
- Client definition: Total need-based aid divided by the reference class size.
- Section B, order 1365, tier standard
- Excel: Inputs!B51 (in_need_rate)
- Unit: USD; dimensions: scalar
- Formula: need.total / need.reference_class
- Fed by: [IN-032](#IN-032), [IN-033](#IN-033)
- Feeds: [OUT-186](#OUT-186)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 2 need; sw/workbook.py w_inputs; tests: 3

<a id="INT-021"></a>

#### INT-021 `in_tuition_implied_pct`: Implied tuition increase

Cumulative increase from base-year tuition to the plan year; a dollar tuition resets it to that figure. Baseline's tuition increase.

- Client label: "Implied tuition increase over the base year (%)" (drafted, for review)
- Client definition: The increase that turns base-year tuition into the planned dollar figure.
- Section B, order 1367, tier standard
- Excel: Inputs!B24 (in_tuition_implied_pct); What-If Baseline tuition_increase_pct
- Unit: percent; dimensions: scalar
- Formula: IF(dollar tuition blank, prod(1 + increase/100), tuition_by_year_usd / tuition_base) - 1, x 100
- Fed by: [IN-010](#IN-010), [IN-011](#IN-011), [IN-009](#IN-009), [IN-006](#IN-006)
- Feeds: [IN-093](#IN-093)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0A A2; R4-14; sw/config.py plan_increase_pct; tests: 21; 26

<a id="INT-022"></a>

#### INT-022 `in_pct_corr`: Percentile continuity correction

Half the lattice step of the percentile margin, 1/(2n) with q = m/n in lowest terms. Enters every percentile probability.

- Client label: "Correction for counting whole students" (drafted, for review)
- Client definition: A small adjustment that lets a smooth curve stand in for whole-student counts in the chance calculations.
- Section H, order 1368, tier technical
- Excel: Inputs!B34:E34 (in_pct_corr)
- Unit: rate; dimensions: target
- Formula: 1 / (2 n)
- Fed by: [IN-018](#IN-018)
- Feeds: [OUT-023](#OUT-023), [OUT-024](#OUT-024)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0A A1; MR 6.4; sw/config.py pct_lattice_n; tests: 3; 22

<a id="INT-023"></a>

#### INT-023 `score_thresholds`: Score thresholds for shares

The median thresholds, pool threshold and floor, highest first: the thresholds of the 'enrolled at or above' and share rows.

- Client label: "score thresholds for the share rows" (proposed)
- Client definition: none
- Section H, order 1369, tier technical
- Excel: Python only
- Unit: score; dimensions: threshold
- Formula: sorted set of median thresholds, pool threshold, floor
- Fed by: [IN-020](#IN-020), [IN-015](#IN-015), [IN-016](#IN-016)
- Feeds: [OUT-013](#OUT-013)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: sw/ledger.py score_thresholds; tests: 3; 9

<a id="INT-024"></a>

#### INT-024 `is_held`: Hold rule

Decides which figures read the hold text under hold_position_rows: every median and percentile figure, shares and counts at a median or percentile threshold, the count below a held floor and the GPA-hi count.

- Client label: "held figure rule" (proposed)
- Client definition: none
- Section H, order 1370, tier technical
- Excel: Python only
- Unit: flag; dimensions: figure
- Formula: name in held set, or t in held thresholds
- Fed by: [IN-085](#IN-085), [IN-020](#IN-020), [IN-019](#IN-019), [IN-016](#IN-016), [IN-022](#IN-022)
- Feeds: [OUT-013](#OUT-013), [OUT-014](#OUT-014), [OUT-015](#OUT-015), [OUT-016](#OUT-016), [OUT-019](#OUT-019), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-022](#OUT-022), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-025](#OUT-025), [OUT-026](#OUT-026), [OUT-027](#OUT-027), [OUT-028](#OUT-028), [OUT-093](#OUT-093), [OUT-094](#OUT-094), [OUT-105](#OUT-105), [OUT-106](#OUT-106), [OUT-107](#OUT-107), [OUT-113](#OUT-113), [OUT-114](#OUT-114), [OUT-119](#OUT-119), [OUT-120](#OUT-120), [OUT-121](#OUT-121), [OUT-122](#OUT-122), [OUT-131](#OUT-131)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: R4-06; F-1; sw/contract.py is_held, held_ts; tests: 27

<a id="INT-025"></a>

#### INT-025 `v`: Binomial variance (v)

Variance of a cell's enrolled count given the year: admits x yield x (1 - yield). Summed into every variance.

- Client label: "binomial variance per cell" (proposed)
- Client definition: none
- Section H, order 1371, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x cell
- Formula: v_c = A_c y_c (1 - y_c)
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032)
- Feeds: [INT-026](#INT-026), [INT-031](#INT-031), [INT-033](#INT-033), [INT-035](#INT-035), [INT-036](#INT-036)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_class; MR 3.2; tests: 2; 4

<a id="INT-026"></a>

#### INT-026 `V`: Class variance (V)

Variance of the class: binomial part plus the year-shock part. Sets the class range and probabilities.

- Client label: "class variance" (proposed)
- Client definition: none
- Section H, order 1372, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case
- Formula: V = sum v_c + s^2 M^2
- Fed by: [INT-025](#INT-025), [LG-034](#LG-034), [INT-065](#INT-065)
- Feeds: [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-011](#OUT-011), [OUT-012](#OUT-012), [INT-027](#INT-027)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_class; MR 6.2; tests: 2; 4

<a id="INT-027"></a>

#### INT-027 `class_sd`: Class SD

Square root of the class variance.

- Client label: "class standard deviation" (proposed)
- Client definition: none
- Section H, order 1373, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case
- Formula: sqrt(V)
- Fed by: [INT-026](#INT-026)
- Feeds: none
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py class_dist; tests: 2

<a id="INT-028"></a>

#### INT-028 `g_plus`: G+ (expected at or above t)

Expected scored enrollees at or above a threshold. With G- it gives the expected margin and the shock part of the median and percentile variances.

- Client label: "expected scored enrolled at or above t" (proposed)
- Client definition: none
- Section H, order 1374, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: G+ = sum over g = +1 of mu_c
- Fed by: [LG-014](#LG-014), [LG-015](#LG-015), [LG-034](#LG-034)
- Feeds: [OUT-020](#OUT-020), [OUT-021](#OUT-021), [INT-030](#INT-030), [INT-031](#INT-031), [INT-032](#INT-032), [INT-033](#INT-033)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_median, cf_pct; tests: 2; 22

<a id="INT-029"></a>

#### INT-029 `g_minus`: G- (expected below t)

Expected scored enrollees below a threshold. Feeds the margin, the variances and the percentile approximation flag.

- Client label: "expected scored enrolled below t" (proposed)
- Client definition: none
- Section H, order 1375, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: G- = sum over g = -1 of mu_c
- Fed by: [LG-014](#LG-014), [LG-015](#LG-015), [LG-034](#LG-034)
- Feeds: [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-025](#OUT-025), [INT-030](#INT-030), [INT-031](#INT-031), [INT-032](#INT-032), [INT-033](#INT-033)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_median, cf_pct; tests: 2; 22

<a id="INT-030"></a>

#### INT-030 `margin_expected`: Expected margin (m)

Expected margin at t from mu (unrounded); equals the Summary margin when enrolled is not rounded.

- Client label: "expected median margin" (proposed)
- Client definition: none
- Section H, order 1376, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: m = G+ - G-
- Fed by: [INT-028](#INT-028), [INT-029](#INT-029)
- Feeds: [OUT-093](#OUT-093)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_median; tests: 2

<a id="INT-031"></a>

#### INT-031 `v_m`: Median margin variance (V_m)

Variance of the median margin: binomial part over scored cells plus the shock part with correlation rho.

- Client label: "median margin variance" (proposed)
- Client definition: none
- Section H, order 1377, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: V_m = sum_{g != 0} v_c + s^2 (G+^2 + G-^2 - 2 rho G+ G-)
- Fed by: [INT-025](#INT-025), [INT-028](#INT-028), [INT-029](#INT-029), [INT-065](#INT-065), [IN-043](#IN-043)
- Feeds: [OUT-020](#OUT-020), [OUT-021](#OUT-021)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_median; MR 6.3; tests: 2; 4

<a id="INT-032"></a>

#### INT-032 `margin_expected`: Expected percentile margin E[M_q]

Expected percentile margin with weights q at or above t and -(1 - q) below.

- Client label: "expected percentile margin" (proposed)
- Client definition: none
- Section H, order 1378, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: E[M_q] = q G+ - (1 - q) G-
- Fed by: [INT-028](#INT-028), [INT-029](#INT-029), [IN-018](#IN-018)
- Feeds: [OUT-023](#OUT-023), [OUT-024](#OUT-024)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_pct; spec 0A A1; tests: 2; 22

<a id="INT-033"></a>

#### INT-033 `v_q`: Percentile margin variance (V_q)

Variance of the percentile margin.

- Client label: "percentile margin variance" (proposed)
- Client definition: none
- Section H, order 1379, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case x target
- Formula: V_q = q^2 sum_above v + (1-q)^2 sum_below v + s^2 (q^2 G+^2 + (1-q)^2 G-^2 - 2 rho q (1-q) G+ G-)
- Fed by: [INT-025](#INT-025), [INT-028](#INT-028), [INT-029](#INT-029), [IN-018](#IN-018), [INT-065](#INT-065), [IN-043](#IN-043)
- Feeds: [OUT-023](#OUT-023), [OUT-024](#OUT-024)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_pct; MR 6.4; tests: 2; 4; 22

<a id="INT-034"></a>

#### INT-034 `ntr_const`: Revenue constant (K)

Specialty aid plus the need departure: the constant subtracted from the sum of w x enrolled to give ntr_y1.

- Client label: "revenue constant (specialty plus need departure)" (proposed)
- Client definition: none
- Section H, order 1380, tier technical
- Excel: Python only
- Unit: USD; dimensions: scenario
- Formula: K = specialty_usd + need departure
- Fed by: [IN-096](#IN-096), [LG-005](#LG-005)
- Feeds: [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-043](#OUT-043), [OUT-076](#OUT-076), [OUT-087](#OUT-087), [OUT-098](#OUT-098)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0A B5; R4-07; sw/ledger.py LedgerCase.ntr_const; tests: 1; 3; 19

<a id="INT-035"></a>

#### INT-035 `Vn`: NTR variance (V_n)

Variance of ntr_y1: binomial part weighted by w^2 plus the shock part. Gives the NTR range and probability.

- Client label: "NTR variance" (proposed)
- Client definition: none
- Section H, order 1381, tier technical
- Excel: Python only
- Unit: USD; dimensions: scenario x case
- Formula: V_n = sum w^2 v + s^2 (sum w mu)^2
- Fed by: [LG-037](#LG-037), [INT-025](#INT-025), [LG-034](#LG-034), [INT-065](#INT-065)
- Feeds: [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-043](#OUT-043)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py cf_ntr; MR 6.5; tests: 2; 4

<a id="INT-036"></a>

#### INT-036 `segment_v`: Segment variance (V_S)

Mean M_S and variance V_S of segment enrolled over segment cells. Feed the segment range, normal-form probability and approximation flag.

- Client label: "segment variance" (proposed)
- Client definition: none
- Section H, order 1382, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x case
- Formula: M_S = sum_S mu; V_S = sum_S v + s^2 M_S^2
- Fed by: [LG-023](#LG-023), [LG-034](#LG-034), [INT-025](#INT-025), [INT-065](#INT-065)
- Feeds: [OUT-058](#OUT-058), [OUT-059](#OUT-059), [OUT-061](#OUT-061), [OUT-064](#OUT-064)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 3 segment block; sw/ledger.py segment; tests: 13

<a id="INT-037"></a>

#### INT-037 `exact_pmf`: Exact distribution

Exact distribution of a sum of cell binomials mixed over the shock by 20-node Gauss-Hermite quadrature. Gives the static exact segment probability and checks the closed forms in tests.

- Client label: "exact distribution (convolution)" (proposed)
- Client definition: none
- Section H, order 1383, tier technical
- Excel: Python only
- Unit: probability; dimensions: scenario x case
- Formula: convolution of cell pmfs, averaged over shock nodes
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [INT-065](#INT-065)
- Feeds: [OUT-062](#OUT-062)
- Role: internal; response: Y; shock: Y; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py exact_pmf, segment_exact; MR 6.6; tests: 2; 13

<a id="INT-038"></a>

#### INT-038 `Z90`: 90% range multiplier

1.645: the normal quantile for the 90% outcome ranges.

- Client label: "90% range multiplier" (proposed)
- Client definition: none
- Section H, order 1384, tier technical
- Excel: Python only
- Unit: rate; dimensions: scalar
- Formula: fixed: 1.645
- Fed by: none
- Feeds: [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-039](#OUT-039), [OUT-040](#OUT-040), [OUT-058](#OUT-058), [OUT-059](#OUT-059), [OUT-131](#OUT-131)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py Z90; tests: 2; 19

<a id="INT-039"></a>

#### INT-039 `PCT_APPROX_BELOW`: Percentile approximation threshold

20: below this many expected enrollees below t a percentile probability is marked approximate.

- Client label: "percentile approximation threshold" (proposed)
- Client definition: none
- Section H, order 1385, tier technical
- Excel: Python only
- Unit: count; dimensions: scalar
- Formula: fixed: 20
- Fed by: none
- Feeds: [OUT-026](#OUT-026)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py PCT_APPROX_BELOW; tests: 22

<a id="INT-040"></a>

#### INT-040 `SEGMENT_APPROX_BELOW`: Segment approximation threshold

30: below this many expected segment enrollees the segment probability is marked approximate.

- Client label: "segment approximation threshold" (proposed)
- Client definition: none
- Section H, order 1386, tier technical
- Excel: Python only
- Unit: count; dimensions: scalar
- Formula: fixed: 30
- Fed by: none
- Feeds: [OUT-064](#OUT-064)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 segment block; sw/ledger.py SEGMENT_APPROX_BELOW; tests: 13

<a id="INT-041"></a>

#### INT-041 `SPREAD_QS`: Spread band shares

0.25 and 0.75: the shares for which the Summary shows a spread band.

- Client label: "spread band shares" (proposed)
- Client definition: none
- Section H, order 1387, tier technical
- Excel: Python only
- Unit: rate; dimensions: q
- Formula: fixed: (0.25, 0.75)
- Fed by: none
- Feeds: [OUT-027](#OUT-027)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 5; MR 6; sw/risk.py SPREAD_QS; tests: 22

<a id="INT-042"></a>

#### INT-042 `parts.M`: Pool-strip part M

Expected enrolled in the below-threshold (lo) and above-threshold (hi) parts at m = 1. The strip's expected class is M_lo + m M_hi; the class break-even reads both.

- Client label: "Expected class (working value)"
- Client definition: Mean class size, split for the application what-if table.
- Section H, order 1388, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'M' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part
- Formula: sum over the part of admits at m = 1 x yield
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013)
- Feeds: [OUT-099](#OUT-099), [OUT-111](#OUT-111)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-043"></a>

#### INT-043 `parts.V`: Pool-strip part V

Binomial variance of each part; the strip's class variance is V_lo + m V_hi plus the shock term.

- Client label: "Variance of class size (working value)"
- Client definition: How widely class size varies, before year-to-year variation; used for chances and ranges.
- Section H, order 1389, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'V' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part
- Formula: sum over the part of A1 y (1 - y)
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013)
- Feeds: [OUT-099](#OUT-099)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-044"></a>

#### INT-044 `parts.W`: Pool-strip part W

Net tuition (w x expected enrolled) of each part; the strip's mean NTR is W_lo + m W_hi minus K.

- Client label: "Net tuition per student, by group (working value)"
- Client definition: Tuition minus award minus need-based aid per student; weights for the revenue figures.
- Section H, order 1390, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'W' (rows lo and hi per scenario)
- Unit: USD; dimensions: scenario x part
- Formula: sum over the part of w A1 y
- Fed by: [LG-037](#LG-037), [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013)
- Feeds: [OUT-099](#OUT-099)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-045"></a>

#### INT-045 `parts.Vn`: Pool-strip part Vn

NTR binomial variance of each part; with the shock term gives the strip's NTR SD.

- Client label: "Variance of total first-year net tuition revenue (working value)"
- Client definition: How widely revenue varies, before year-to-year variation.
- Section H, order 1391, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'Vn' (rows lo and hi per scenario)
- Unit: USD; dimensions: scenario x part
- Formula: sum over the part of w^2 A1 y (1 - y)
- Fed by: [LG-037](#LG-037), [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013)
- Feeds: [OUT-099](#OUT-099)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-046"></a>

#### INT-046 `med_parts.Gp`: Pool-strip part Gp

Expected scored enrolled at or above t in each part, per median threshold and percentile target. Feeds the strip margins and the margin break-evens.

- Client label: "Expected students at or above the target score (working value): median {t} / percentile q {q}, {t}"
- Client definition: none
- Section H, order 1392, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'Gp median {t} / Gp q {q}, t {t}' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part x target
- Formula: sum over the part with sign +1 of A1 y
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013), [LG-014](#LG-014), [LG-015](#LG-015)
- Feeds: [OUT-099](#OUT-099), [OUT-111](#OUT-111)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-047"></a>

#### INT-047 `med_parts.Gm`: Pool-strip part Gm

Expected scored enrolled below t in each part. Cells below t can sit above the pool threshold, so the hi part is not zero in general.

- Client label: "Expected students below the target score (working value): median {t} / percentile q {q}, {t}"
- Client definition: none
- Section H, order 1393, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'Gm median {t} / Gm q {q}, t {t}' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part x target
- Formula: sum over the part with sign -1 of A1 y
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013), [LG-014](#LG-014), [LG-015](#LG-015)
- Feeds: [OUT-099](#OUT-099), [OUT-111](#OUT-111)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-048"></a>

#### INT-048 `med_parts.Vm`: Pool-strip part Vm

Binomial variance of scored cells (median) or of cells below t (percentile) in each part.

- Client label: "Variance of the median or percentile cushion (working value): median {t} / percentile q {q}, {t}"
- Client definition: none
- Section H, order 1394, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'Vm median {t} / Vm q {q}, t {t}' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part x target
- Formula: sum over the part of A1 y (1 - y) by sign
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013), [LG-014](#LG-014), [LG-015](#LG-015)
- Feeds: [OUT-099](#OUT-099)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-049"></a>

#### INT-049 `pct_parts.Vp`: Pool-strip part Vp

Binomial variance of cells at or above t in each part (percentile targets only).

- Client label: "Variance, students at or above the target score (working value): percentile q {q}, {t}"
- Client definition: none
- Section H, order 1395, tier technical
- Excel: Summary 'Working values: pool strip split at m = 1 (not printed)', column 'Vp q {q}, t {t}' (rows lo and hi per scenario)
- Unit: count; dimensions: scenario x part x target
- Formula: sum over the part with sign +1 of A1 y (1 - y)
- Fed by: [LG-039](#LG-039), [LG-032](#LG-032), [LG-013](#LG-013), [LG-015](#LG-015)
- Feeds: [OUT-099](#OUT-099)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 pool strip; spec 0A A6; F-1; sw/strip.py pool_strip; tests: 3; 15; 24; 27

<a id="INT-050"></a>

#### INT-050 `breakeven_m`: Break-even rule

Turns a lo part and a hi part into the pool multiplier where their sum is zero, or a note: holds at any pool size, not reached by growth, above or below the grid, or 'at most m' for a ceiling.

- Client label: "break-even rule" (proposed)
- Client definition: none
- Section H, order 1396, tier technical
- Excel: Python only
- Unit: multiplier; dimensions: scenario
- Formula: m = -e_lo / e_hi, checked against the grid
- Fed by: [IN-052](#IN-052), [OUT-206](#OUT-206), [OUT-207](#OUT-207), [OUT-208](#OUT-208), [OUT-209](#OUT-209), [OUT-213](#OUT-213)
- Feeds: [OUT-111](#OUT-111)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: R4-04; F-2; sw/strip.py breakeven_m; tests: 24

<a id="INT-051"></a>

#### INT-051 `nearest_row`: Nearest pool-grid row

The pool-grid row nearest 1 + growth to date; a tie goes to the upper row.

- Client label: "Nearest table row (working value)" (proposed)
- Client definition: The what-if row nearest the growth to date.
- Section H, order 1397, tier technical
- Excel: Summary pool strip, growth-to-date row, third value
- Unit: count; dimensions: scalar
- Formula: 1 + count of grid midpoints <= 1 + growth
- Fed by: [IN-068](#IN-068), [IN-052](#IN-052)
- Feeds: [OUT-108](#OUT-108), [OUT-110](#OUT-110)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0A A6; R4-13; sw/strip.py pool_strip; tests: 24; 26

<a id="INT-052"></a>

#### INT-052 `trim_order`: Trim order

Order in which the shrink path cuts cells: lowest score first (unscored first), then GPA class blank, lo, hi; segment cells placed by the protection rule. Fixed at build.

- Client label: "k / trim position"
- Client definition: none
- Section H, order 1398, tier technical
- Excel: Trim columns 'k', 'cell_id', 'Ledger row' (left table) and 'trim position' (right table)
- Unit: count; dimensions: scenario x cell
- Formula: sort by (protection tier, score_lo, GPA, residency/segment tie)
- Fed by: [IN-118](#IN-118), [IN-119](#IN-119), [IN-116](#IN-116), [LG-023](#LG-023), [IN-020](#IN-020), [IN-065](#IN-065), [IN-016](#IN-016)
- Feeds: [OUT-115](#OUT-115), [INT-054](#INT-054)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_order; tests: 14; 23

<a id="INT-053"></a>

#### INT-053 `rm_k`: Removable enrollment (rm)

Expected enrollment the walk can remove from a cell by cutting its admit rate to the floor rate; zero for exempt cells.

- Client label: "rm_k"
- Client definition: none
- Section H, order 1399, tier technical
- Excel: Trim column 'rm_k'
- Unit: count; dimensions: scenario x cell
- Formula: rm_k = A_k y_k max(0, r_k - floor_rate) / r_k
- Fed by: [LG-027](#LG-027), [LG-032](#LG-032), [LG-026](#LG-026), [IN-066](#IN-066), [IN-067](#IN-067)
- Feeds: [INT-054](#INT-054), [INT-056](#INT-056)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 3; 14

<a id="INT-054"></a>

#### INT-054 `R`: Cumulative removable (R)

Running total of removable enrollment in trim order; R_K at the end bounds how far the class can shrink (a larger cut is a shortfall).

- Client label: "R_k"
- Client definition: none
- Section H, order 1400, tier technical
- Excel: Trim columns 'R_(k-1)', 'R_k', and 'R_K' in the block header
- Unit: count; dimensions: scenario x cell
- Formula: R_k = sum_{j <= k} rm_j
- Fed by: [INT-053](#INT-053), [INT-052](#INT-052)
- Feeds: [INT-056](#INT-056), [INT-058](#INT-058)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 3; 14

<a id="INT-055"></a>

#### INT-055 `M (trim)`: Middle expected class (Trim)

The Middle-case expected class the walk cuts from.

- Client label: "M (Middle expected class)"
- Client definition: none
- Section H, order 1401, tier technical
- Excel: Trim block header 'M (Middle expected class)'
- Unit: count; dimensions: scenario
- Formula: = sum of Ledger_Middle expected enrolled
- Fed by: [LG-034](#LG-034)
- Feeds: [INT-056](#INT-056), [INT-058](#INT-058)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 3; 14

<a id="INT-056"></a>

#### INT-056 `removed_share`: Removed share

Share of a cell's removable enrollment the walk takes to reach N.

- Client label: "removed share"
- Client definition: none
- Section H, order 1402, tier technical
- Excel: Trim columns 'removed share' (one per N)
- Unit: rate; dimensions: scenario x cell x N
- Formula: MIN(1, MAX(0, (M - N - R_(k-1)) / rm_k)); 0 when rm_k = 0
- Fed by: [INT-054](#INT-054), [INT-053](#INT-053), [INT-055](#INT-055), [IN-029](#IN-029)
- Feeds: [INT-057](#INT-057)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 3; 14

<a id="INT-057"></a>

#### INT-057 `rates`: Trimmed admit rates

Admit rate of each cell after the walk for class size N (cells not cut keep their rates), the admits they give, and a helper that finds the lowest band still admitted. The class-size table evaluates the ledger at these rates.

- Client label: "rate(N)"
- Client definition: none
- Section H, order 1403, tier technical
- Excel: Trim columns 'rate(N)', 'admits(N)' and 'low band helper' (right table, one group per N)
- Unit: rate; dimensions: scenario x cell x N
- Formula: rate_k(N) = r_k - (r_k - floor_rate) x removed share
- Fed by: [LG-026](#LG-026), [INT-056](#INT-056), [IN-066](#IN-066), [LG-025](#LG-025)
- Feeds: [OUT-115](#OUT-115), [INT-059](#INT-059)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 3; 14

<a id="INT-058"></a>

#### INT-058 `status (trim)`: Shrink-path status

OK, or 'N not reachable: shortfall' when M - N exceeds R_K.

- Client label: "status"
- Client definition: none
- Section H, order 1404, tier technical
- Excel: Python only; shown in the class-size table status column
- Unit: text; dimensions: scenario x N
- Formula: IF(M - N > R_K, shortfall, OK)
- Fed by: [INT-054](#INT-054), [INT-055](#INT-055), [OUT-228](#OUT-228), [OUT-231](#OUT-231)
- Feeds: [OUT-128](#OUT-128)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py trim_rates; tests: 14

<a id="INT-059"></a>

#### INT-059 `_settle_integer`: Integer settling

With integer admits, rounds the trimmed admits and settles the residual in the last cell cut; cells the walk did not cut keep their rates exactly. Used in Python (reproduce builds have no Trim sheet).

- Client label: "integer settling" (proposed)
- Client definition: none
- Section H, order 1405, tier technical
- Excel: Python only
- Unit: count; dimensions: scenario x N
- Formula: admits rounded; last cut cell absorbs the residual
- Fed by: [INT-057](#INT-057), [IN-056](#IN-056)
- Feeds: [OUT-115](#OUT-115)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 3 shrink path; MR 7; sw/trim.py _settle_integer; R-05; tests: 14; 19

<a id="INT-060"></a>

#### INT-060 `position_groups`: Academic positions

Academic positions highest first (score band descending, then GPA hi, lo, blank; unscored last), with the enrolled and merit dollars at each per scenario and case.

- Client label: "position (highest first)"
- Client definition: none
- Section H, order 1406, tier technical
- Excel: Distribution 'Top quartile by academic position' table, columns 'position (highest first)', 'score_lo (lower bound)', 'gpa_class', 'cells', 'enrolled', 'merit $'
- Unit: count; dimensions: position x scenario x case
- Formula: group cells by (score_lo, gpa_class); sum enrolled and merit
- Fed by: [IN-118](#IN-118), [IN-119](#IN-119), [LG-035](#LG-035), [LG-036](#LG-036)
- Feeds: [OUT-151](#OUT-151), [INT-061](#INT-061), [INT-063](#INT-063)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: spec 6 Distribution; sw/ledger.py position_groups; tests: 3; 9; 19

<a id="INT-061"></a>

#### INT-061 `cum_before`: Enrolled at higher positions

Enrolled at all higher positions.

- Client label: "enrolled above"
- Client definition: none
- Section H, order 1407, tier technical
- Excel: Distribution 'Top quartile by academic position' table, column 'enrolled above'
- Unit: count; dimensions: position x scenario x case
- Formula: running sum of enrolled
- Fed by: [INT-060](#INT-060)
- Feeds: [INT-063](#INT-063)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: sw/ledger.py top_quartile_merit; tests: 3; 19

<a id="INT-062"></a>

#### INT-062 `top_quartile_enrolled`: Top-quartile size

A quarter of the class: the size of the top quartile.

- Client label: "{case} case; class / 4:"
- Client definition: none
- Section H, order 1408, tier technical
- Excel: Distribution 'Top quartile by academic position' table, header 'class / 4'
- Unit: count; dimensions: scenario x case
- Formula: class / 4
- Fed by: [LG-035](#LG-035)
- Feeds: [INT-063](#INT-063)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: sw/ledger.py top_quartile_merit; tests: 3; 19

<a id="INT-063"></a>

#### INT-063 `fraction`: Share of a position in the top quartile

Fraction of a position's enrolled inside the top quartile (the straddling position counts in proportion).

- Client label: "share in top quartile"
- Client definition: none
- Section H, order 1409, tier technical
- Excel: Distribution 'Top quartile by academic position' table, column 'share in top quartile'
- Unit: rate; dimensions: position x scenario x case
- Formula: MIN(1, MAX(0, (class/4 - enrolled above) / enrolled))
- Fed by: [INT-062](#INT-062), [INT-061](#INT-061), [INT-060](#INT-060)
- Feeds: [OUT-151](#OUT-151)
- Role: internal; response: Y; shock: N; detail: internal; client-safe: N; status: live
- References: R4-16; sw/ledger.py top_quartile_merit; tests: 3; 19

<a id="INT-064"></a>

#### INT-064 `in_s_base`: Base-yield uncertainty (s_base)

s_base: the binomial uncertainty of a base yield built from the H history cohorts, s_base^2 = (1 / H^2) x sum_h (1 - y_h) / (A_h x y_h), A_h the cohort admits and y_h its class yield (all cells). Excel: a formula on the History Total row, so it follows edits to History.

- Client label: "Year-to-year variation in yield: uncertainty in the starting point (from your past classes)" (drafted, for review)
- Client definition: none
- Section H, order 1040.1, tier technical
- Excel: Inputs (in_s_base)
- Unit: rate; dimensions: scalar
- Formula: sqrt(sum_h (1 - y_h) / (A_h y_h)) / H over the history cohorts
- Fed by: [IN-122](#IN-122), [IN-124](#IN-124), [IN-007](#IN-007)
- Feeds: [INT-065](#INT-065), [INT-066](#INT-066)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0C; methodology 6; sw/risk.py shock_parts; tests: 30

<a id="INT-065"></a>

#### INT-065 `in_s`: Year-shock standard deviation, total (s)

s = sqrt(s_year^2 + s_base^2): the s of every variance (class, median, percentile, revenue, segment, strips, class-size table, simulation, exact segment probability).

- Client label: "Year-to-year variation in yield: total (used in every chance and likely range)" (drafted, for review)
- Client definition: none
- Section H, order 1040.2, tier technical
- Excel: Inputs (in_s)
- Unit: rate; dimensions: scalar
- Formula: sqrt(s_year^2 + s_base^2)
- Fed by: [IN-041](#IN-041), [INT-064](#INT-064)
- Feeds: [OUT-009](#OUT-009), [OUT-010](#OUT-010), [OUT-020](#OUT-020), [OUT-021](#OUT-021), [OUT-023](#OUT-023), [OUT-024](#OUT-024), [OUT-087](#OUT-087), [INT-026](#INT-026), [INT-031](#INT-031), [INT-033](#INT-033), [INT-035](#INT-035), [INT-036](#INT-036), [INT-037](#INT-037), [INT-066](#INT-066)
- Role: internal; response: N; shock: N; detail: internal; client-safe: N; status: live
- References: spec 0C; spec 5; sw/risk.py total_s; tests: 2; 4; 30

<a id="INT-066"></a>

#### INT-066 `in_shock_label`: Year-to-year variation label cell

The one cell every printed copy of the variation label reads (R51-01): SHOCK_LABEL filled from s_year, s_base, H and s under public, the illustrative text under illustrative, blank under client.

- Client label: "Year-to-year variation label (as printed)" (drafted, for review)
- Client definition: none
- Section H, order 1040.3, tier technical
- Excel: Inputs (in_shock_label)
- Unit: text; dimensions: scalar
- Formula: SHOCK_LABEL from Inputs
- Fed by: [INT-064](#INT-064), [INT-065](#INT-065)
- Feeds: none
- Role: internal; response: N; shock: N; detail: supporting; client-safe: N; status: live
- References: spec 0E (polish pass); tests: 7; 30; 32; 34

<a id="index-by-analyst-name"></a>

## Index by analyst name

| Analyst name | Rows |
|---|---|
| `_range_text` | [OUT-028](#OUT-028) |
| `_settle_integer` | [INT-059](#INT-059) |
| `a0` | [LG-018](#LG-018), [INT-004](#INT-004) |
| `ABA509_AGREES` | [OUT-244](#OUT-244) |
| `ABA509_ALL_AGREE` | [CK-013](#CK-013) |
| `ABA509_CONSISTENT` | [OUT-246](#OUT-246) |
| `ABA509_DIFFERS` | [OUT-245](#OUT-245) |
| `ABA509_INCONSISTENT` | [OUT-247](#OUT-247) |
| `ABA509_NOT_GIVEN` | [OUT-243](#OUT-243) |
| `ABA509_NOT_RUN` | [CK-012](#CK-012) |
| `aba509_reconciliation[first_year_class]` | [OUT-142](#OUT-142) |
| `aba509_reconciliation[gpa_p25]` | [OUT-148](#OUT-148) |
| `aba509_reconciliation[gpa_p50]` | [OUT-149](#OUT-149) |
| `aba509_reconciliation[gpa_p75]` | [OUT-150](#OUT-150) |
| `aba509_reconciliation[score_p25]` | [OUT-145](#OUT-145) |
| `aba509_reconciliation[score_p50]` | [OUT-146](#OUT-146) |
| `aba509_reconciliation[score_p75]` | [OUT-147](#OUT-147) |
| `aba509_reconciliation[without_gpa]` | [OUT-144](#OUT-144) |
| `aba509_reconciliation[without_score]` | [OUT-143](#OUT-143) |
| `ABA509_SOME_DIFFER` | [CK-014](#CK-014) |
| `aba_509_by_cohort` | [IN-075](#IN-075) |
| `aba_509_by_cohort.first_year_class` | [IN-076](#IN-076) |
| `aba_509_by_cohort.gpa_p25` | [IN-082](#IN-082) |
| `aba_509_by_cohort.gpa_p50` | [IN-083](#IN-083) |
| `aba_509_by_cohort.gpa_p75` | [IN-084](#IN-084) |
| `aba_509_by_cohort.score_p25` | [IN-079](#IN-079) |
| `aba_509_by_cohort.score_p50` | [IN-080](#IN-080) |
| `aba_509_by_cohort.score_p75` | [IN-081](#IN-081) |
| `aba_509_by_cohort.without_gpa` | [IN-078](#IN-078) |
| `aba_509_by_cohort.without_score` | [IN-077](#IN-077) |
| `abar` | [INT-006](#INT-006) |
| `about_title` | [OUT-369](#OUT-369) |
| `Acceptable class range in order, inside the supported range, within the cap and holding the class target` | [CK-052](#CK-052) |
| `Active segment named (several segments configured)` | [CK-036](#CK-036) |
| `active_segment` | [OUT-052](#OUT-052) |
| `additional_enrollees` | [OUT-067](#OUT-067) |
| `additional_enrollees_high` | [OUT-305](#OUT-305) |
| `additional_enrollees_low` | [OUT-304](#OUT-304) |
| `admit rate` | [LG-026](#LG-026), [OUT-137](#OUT-137) |
| `admit_rate` | [IN-112](#IN-112) |
| `ADMIT_RATE_NOTE` | [OUT-318](#OUT-318) |
| `admit_rate_note_head` | [OUT-315](#OUT-315) |
| `admit_rate_projected` | [OUT-302](#OUT-302) |
| `admits` | [IN-122](#IN-122), [LG-027](#LG-027) |
| `admits at pool multiplier 1` | [LG-039](#LG-039) |
| `admits_in` | [OUT-006](#OUT-006) |
| `admits_out` | [OUT-007](#OUT-007) |
| `admits_total` | [OUT-005](#OUT-005) |
| `aid` | [OUT-037](#OUT-037) |
| `AID_PER_ADDITIONAL` | [OUT-225](#OUT-225) |
| `aid_per_additional` | [OUT-070](#OUT-070) |
| `aid_per_additional_kind` | [OUT-071](#OUT-071) |
| `ALL_JD_NEEDS_CONTINUING` | [CK-001](#CK-001) |
| `applications` | [LG-025](#LG-025) |
| `applications (base cycle)` | [LG-022](#LG-022) |
| `apps` | [IN-121](#IN-121) |
| `apps_in` | [OUT-003](#OUT-003) |
| `apps_out` | [OUT-004](#OUT-004) |
| `apps_total` | [OUT-002](#OUT-002) |
| `ASSUMPTION_LABEL` | [OUT-176](#OUT-176) |
| `avg_aid` | [OUT-048](#OUT-048) |
| `award` | [LG-030](#LG-030) |
| `award % of tuition` | [OUT-138](#OUT-138) |
| `award at T(p)` | [LG-038](#LG-038) |
| `award base` | [LG-028](#LG-028) |
| `award high (observed)` | [LG-021](#LG-021) |
| `award low (observed)` | [LG-020](#LG-020) |
| `award_hi` | [INT-017](#INT-017) |
| `AWARD_IGNORED` | [OUT-232](#OUT-232) |
| `award_lo` | [INT-016](#INT-016) |
| `AWARD_MATRIX` | [OUT-136](#OUT-136) |
| `award_scale_with_tuition` | [IN-094](#IN-094) |
| `award_usd` | [IN-113](#IN-113), [IN-123](#IN-123) |
| `awards_changed` | [OUT-132](#OUT-132) |
| `awards_ignored` | [OUT-135](#OUT-135) |
| `AWARDS_IGNORED_MANY` | [OUT-234](#OUT-234) |
| `AWARDS_IGNORED_ONE` | [OUT-233](#OUT-233) |
| `axis_band` | [OUT-361](#OUT-361) |
| `axis_chance` | [OUT-353](#OUT-353) |
| `axis_chance_cap` | [OUT-356](#OUT-356) |
| `axis_class_size` | [OUT-357](#OUT-357) |
| `axis_merit` | [OUT-360](#OUT-360) |
| `axis_ntr` | [OUT-352](#OUT-352) |
| `axis_outcome` | [OUT-354](#OUT-354) |
| `axis_pool` | [OUT-355](#OUT-355) |
| `axis_scenario` | [OUT-350](#OUT-350) |
| `axis_students` | [OUT-351](#OUT-351) |
| `axis_tuition` | [OUT-358](#OUT-358) |
| `axis_yield` | [OUT-359](#OUT-359) |
| `BAND_NOT_SCORE_LABEL` | [OUT-195](#OUT-195) |
| `barbell` | [OUT-031](#OUT-031) |
| `Bonus scope 'segment' has segment cells when a bonus, lift or goal is set` | [CK-035](#CK-035) |
| `bonus_implied_by_pool` | [OUT-075](#OUT-075) |
| `bonus_min_score` | [IN-102](#IN-102) |
| `bonus_pool_usd` | [IN-103](#IN-103) |
| `bonus_scope` | [IN-101](#IN-101) |
| `bonus_usd` | [IN-100](#IN-100) |
| `breakeven_m` | [INT-050](#INT-050) |
| `breakeven_shift_class` | [OUT-097](#OUT-097) |
| `breakeven_shift_ntr` | [OUT-098](#OUT-098) |
| `budget_basis` | [IN-039](#IN-039) |
| `budget_total` | [IN-038](#IN-038), [CK-029](#CK-029) |
| `build id` | [OUT-155](#OUT-155) |
| `cached values` | [OUT-166](#OUT-166) |
| `cap` | [INT-015](#INT-015) |
| `cell_id` | [IN-115](#IN-115), [LG-007](#LG-007) |
| `changes` | [OUT-130](#OUT-130) |
| `chart_axis_note` | [OUT-381](#OUT-381) |
| `CHART_AXIS_OUT` | [CK-063](#CK-063) |
| `chart_chances` | [OUT-282](#OUT-282) |
| `chart_chances_note` | [OUT-343](#OUT-343) |
| `chart_class` | [OUT-280](#OUT-280) |
| `chart_class_note` | [OUT-341](#OUT-341) |
| `chart_class_size` | [OUT-285](#OUT-285) |
| `chart_class_size_note` | [OUT-346](#OUT-346) |
| `chart_data` | [OUT-290](#OUT-290) |
| `chart_merit` | [OUT-288](#OUT-288) |
| `chart_merit_note` | [OUT-349](#OUT-349) |
| `chart_ntr` | [OUT-281](#OUT-281) |
| `chart_ntr_note` | [OUT-342](#OUT-342) |
| `chart_pool` | [OUT-283](#OUT-283) |
| `chart_pool_cap` | [OUT-284](#OUT-284) |
| `chart_pool_cap_note` | [OUT-345](#OUT-345) |
| `chart_pool_note` | [OUT-344](#OUT-344) |
| `chart_tuition` | [OUT-286](#OUT-286) |
| `chart_tuition_note` | [OUT-347](#OUT-347) |
| `chart_yield` | [OUT-287](#OUT-287) |
| `chart_yield_note` | [OUT-348](#OUT-348) |
| `Charts: every plotted value inside its chart's value axis` | [CK-062](#CK-062) |
| `charts_notice` | [OUT-384](#OUT-384) |
| `charts_title` | [OUT-261](#OUT-261) |
| `Class against cap and acceptable range (a result, not a warning; Middle case)` | [CK-026](#CK-026) |
| `Class target at most the cap` | [CK-027](#CK-027) |
| `Class target within the supported range` | [CK-028](#CK-028) |
| `Class-size table: no cut in a score band left off the print` | [CK-054](#CK-054) |
| `class.cap` | [IN-026](#IN-026) |
| `class.plausible_range` | [IN-136](#IN-136) |
| `class.range` | [IN-028](#IN-028) |
| `class.reject_range` | [IN-031](#IN-031) |
| `class.supported_range` | [IN-030](#IN-030) |
| `class.target` | [IN-027](#IN-027) |
| `class.what_if` | [IN-029](#IN-029) |
| `class_cap` | [IN-099](#IN-099) |
| `class_hi90` | [OUT-010](#OUT-010) |
| `class_lo90` | [OUT-009](#OUT-009) |
| `class_mean` | [OUT-008](#OUT-008) |
| `class_mean_high` | [OUT-263](#OUT-263) |
| `class_mean_low` | [OUT-262](#OUT-262) |
| `class_range_hi` | [IN-145](#IN-145) |
| `class_range_lo` | [IN-144](#IN-144) |
| `class_sd` | [INT-027](#INT-027) |
| `class_table` | [OUT-115](#OUT-115) |
| `class_table[class_mean]` | [OUT-117](#OUT-117) |
| `class_table[cut_{band}]` | [OUT-127](#OUT-127) |
| `class_table[discount_entering_y1]` | [OUT-124](#OUT-124) |
| `class_table[f]` | [OUT-116](#OUT-116) |
| `class_table[lowest_band_admitted]` | [OUT-126](#OUT-126) |
| `class_table[margin_q{q}_{t}]` | [OUT-121](#OUT-121) |
| `class_table[margin_{measure}_{t}]` | [OUT-119](#OUT-119) |
| `class_table[ntr_y1]` | [OUT-123](#OUT-123) |
| `class_table[p_class_below_range]` | [OUT-314](#OUT-314) |
| `class_table[p_class_over_cap]` | [OUT-118](#OUT-118) |
| `class_table[p_median_{measure}_{t}]` | [OUT-120](#OUT-120) |
| `class_table[p_pct_q{q}_{t}]` | [OUT-122](#OUT-122) |
| `class_table[segment_enrolled]` | [OUT-125](#OUT-125) |
| `class_table[status]` | [OUT-128](#OUT-128) |
| `class_target` | [IN-098](#IN-098) |
| `CLASS_TARGET_NOTICE` | [OUT-239](#OUT-239) |
| `client.id` | [IN-001](#IN-001) |
| `client.name` | [IN-002](#IN-002) |
| `client.small_cell_policy` | [IN-004](#IN-004) |
| `client.vertical` | [IN-003](#IN-003) |
| `CLIENT_REPORTED_ALL_AGREE` | [CK-050](#CK-050) |
| `client_reported_by_cohort` | [IN-139](#IN-139) |
| `client_reported_by_cohort.score_p10` | [IN-140](#IN-140) |
| `client_reported_by_cohort.score_p25` | [IN-141](#IN-141) |
| `client_reported_by_cohort.score_p50` | [IN-142](#IN-142) |
| `client_reported_by_cohort.score_p75` | [IN-143](#IN-143) |
| `CLIENT_REPORTED_NOT_RUN` | [CK-049](#CK-049) |
| `CLIENT_REPORTED_SOME_DIFFER` | [CK-051](#CK-051) |
| `CLIENT_REPORTED_TAG` | [OUT-319](#OUT-319) |
| `clip_count` | [OUT-096](#OUT-096) |
| `code hash (sha256 of sw/*.py)` | [OUT-164](#OUT-164) |
| `cohort` | [IN-120](#IN-120) |
| `config` | [OUT-157](#OUT-157) |
| `config hash (sha256)` | [OUT-158](#OUT-158) |
| `continued_title` | [OUT-383](#OUT-383) |
| `continuing` | [IN-138](#IN-138) |
| `continuing.awards_usd` | [IN-137](#IN-137) |
| `continuing.paying_count` | [IN-036](#IN-036) |
| `CONTINUING_LABEL` | [OUT-196](#OUT-196) |
| `CONTINUING_MOVES` | [OUT-197](#OUT-197) |
| `CONTINUING_NEGATIVE` | [CK-061](#CK-061) |
| `continuing_note` | [OUT-082](#OUT-082) |
| `continuing_ntr` | [OUT-044](#OUT-044) |
| `convention_mean` | [OUT-296](#OUT-296) |
| `convention_projected` | [OUT-297](#OUT-297) |
| `CT_ABOVE_CAP` | [OUT-230](#OUT-230) |
| `CT_FOOTNOTE` | [OUT-366](#OUT-366) |
| `CT_NOT_APPLICABLE` | [OUT-229](#OUT-229) |
| `CT_OK` | [OUT-228](#OUT-228) |
| `CT_SHORTFALL` | [OUT-231](#OUT-231) |
| `cum_before` | [INT-061](#INT-061) |
| `cycle.base_cycle` | [IN-005](#IN-005) |
| `cycle.history` | [IN-007](#IN-007) |
| `cycle.plan_cycle` | [IN-006](#IN-006) |
| `DASH` | [OUT-364](#OUT-364) |
| `DASH_LEGEND` | [OUT-365](#OUT-365) |
| `data hash (sha256 of the cell table)` | [OUT-160](#OUT-160) |
| `data source` | [OUT-159](#OUT-159) |
| `data_line_client` | [OUT-340](#OUT-340) |
| `data_line_synthetic` | [OUT-339](#OUT-339) |
| `definitions_title` | [OUT-257](#OUT-257) |
| `description` | [IN-091](#IN-091) |
| `discount_entering_y1` | [OUT-047](#OUT-047) |
| `DISCOUNT_LABEL` | [OUT-185](#OUT-185) |
| `discount_target` | [IN-037](#IN-037), [IN-111](#IN-111) |
| `enrolled` | [IN-124](#IN-124), [LG-035](#LG-035) |
| `enrolled, all cohorts` | [INT-003](#INT-003) |
| `enrolled_at_or_above` | [OUT-013](#OUT-013) |
| `enrolled_below_floor` | [OUT-015](#OUT-015) |
| `enrolled_gpa_hi` | [OUT-016](#OUT-016) |
| `evidence` | [LG-033](#LG-033) |
| `EVIDENCE_EXTRAPOLATED` | [OUT-238](#OUT-238) |
| `evidence_extrapolated_share` | [OUT-051](#OUT-051) |
| `EVIDENCE_OBSERVED` | [OUT-237](#OUT-237) |
| `evidence_tolerance_usd` | [IN-058](#IN-058) |
| `Exact segment chance is current (Summary section H)` | [CK-044](#CK-044) |
| `EXACT_CURRENT` | [OUT-235](#OUT-235) |
| `exact_pmf` | [INT-037](#INT-037) |
| `EXACT_STALE` | [OUT-236](#OUT-236) |
| `exact_status_row` | [OUT-063](#OUT-063) |
| `example_award` | [OUT-084](#OUT-084) |
| `expected enrolled` | [LG-034](#LG-034) |
| `FIXED_PLAN_NOTE` | [OUT-363](#OUT-363) |
| `floor` | [INT-014](#INT-014) |
| `fraction` | [INT-063](#INT-063) |
| `FT_CONFLICT_CHECK` | [CK-002](#CK-002) |
| `Full-tuition award conflicts` | [CK-045](#CK-045) |
| `full_tuition` | [IN-114](#IN-114) |
| `full_tuition_n` | [OUT-029](#OUT-029) |
| `g_minus` | [INT-029](#INT-029) |
| `g_plus` | [INT-028](#INT-028) |
| `generator` | [IN-087](#IN-087) |
| `git commit` | [OUT-156](#OUT-156) |
| `gpa.classes` | [IN-023](#IN-023) |
| `gpa.hi_at_or_above` | [IN-022](#IN-022) |
| `gpa.measure` | [IN-021](#IN-021) |
| `gpa.median_threshold` | [IN-024](#IN-024) |
| `gpa_blank_count` | [OUT-018](#OUT-018) |
| `gpa_class` | [IN-119](#IN-119), [LG-011](#LG-011) |
| `GPA_PCT_NOTE` | [OUT-202](#OUT-202) |
| `gross_y1` | [OUT-032](#OUT-032) |
| `h_from` | [OUT-292](#OUT-292) |
| `h_response` | [OUT-293](#OUT-293) |
| `HELD_COLUMNS` | [OUT-215](#OUT-215) |
| `History 509 reconciliation {y}: cell data against the public ABA 509 (class, without a score or GPA, quartiles; reported, not asserted)` | [CK-032](#CK-032) |
| `History client-reported percentiles {y}: cell data against the client's preliminary figures (reported, not asserted)` | [CK-048](#CK-048) |
| `History reconciliation {y}: grid-implied merit (enrolled x award over cells) against reported merit (merit_actual_by_cohort; percent gap)` | [CK-031](#CK-031) |
| `history totals` | [OUT-140](#OUT-140) |
| `history tuition row` | [OUT-141](#OUT-141) |
| `history yield` | [OUT-139](#OUT-139) |
| `History: every past class has admitted and enrolled students` | [CK-056](#CK-056) |
| `History: in-state plus out-of-state totals equal the overall total` | [CK-018](#CK-018) |
| `History: segment totals plus cells outside any segment equal the overall total` | [CK-019](#CK-019) |
| `HISTORY_ZERO` | [OUT-368](#OUT-368) |
| `HOLD_POSITION` | [OUT-205](#OUT-205) |
| `hold_position_rows` | [IN-085](#IN-085), [OUT-174](#OUT-174) |
| `in segment` | [LG-023](#LG-023) |
| `in_case_selector` | [IN-125](#IN-125) |
| `in_chart_scenario` | [IN-135](#IN-135) |
| `in_need_rate` | [INT-019](#INT-019) |
| `in_pct_corr` | [INT-022](#INT-022) |
| `in_s` | [INT-065](#INT-065) |
| `in_s_base` | [INT-064](#INT-064) |
| `in_shock_label` | [INT-066](#INT-066) |
| `in_tuition_implied_pct` | [INT-021](#INT-021) |
| `incentive` | [LG-029](#LG-029) |
| `incentive eligible` | [LG-024](#LG-024) |
| `incentive_cells` | [OUT-073](#OUT-073) |
| `incentive_cost` | [OUT-034](#OUT-034) |
| `incentive_cost_e` | [OUT-274](#OUT-274) |
| `INCENTIVE_NOT_VALID` | [OUT-224](#OUT-224) |
| `incentive_paid_anyway` | [OUT-065](#OUT-065) |
| `incentive_paid_anyway_high` | [OUT-307](#OUT-307) |
| `incentive_paid_anyway_low` | [OUT-306](#OUT-306) |
| `incentive_paid_anyway_share` | [OUT-066](#OUT-066) |
| `incentive_paid_anyway_share_high` | [OUT-309](#OUT-309) |
| `incentive_paid_anyway_share_low` | [OUT-308](#OUT-308) |
| `INCENTIVE_VALID` | [OUT-223](#OUT-223) |
| `incentive_valid` | [OUT-074](#OUT-074) |
| `increase %` | [LG-003](#LG-003) |
| `integer_admits` | [IN-056](#IN-056) |
| `integer_enrolled` | [IN-057](#IN-057) |
| `is_held` | [INT-024](#INT-024) |
| `jd_ntr` | [OUT-045](#OUT-045) |
| `jd_rows_collapsed` | [OUT-299](#OUT-299) |
| `key_term_cases` | [OUT-327](#OUT-327) |
| `key_term_chance` | [OUT-329](#OUT-329) |
| `key_term_mean` | [OUT-330](#OUT-330) |
| `key_term_middle` | [OUT-326](#OUT-326) |
| `key_term_range` | [OUT-328](#OUT-328) |
| `key_terms_title` | [OUT-325](#OUT-325) |
| `Ledger: admits at most applications` | [CK-021](#CK-021) |
| `Ledger: award at least zero and at most tuition after the incentive` | [CK-023](#CK-023) |
| `Ledger: enrolled at most admits` | [CK-022](#CK-022) |
| `Ledger: totals row equals the sum of in-state and out-of-state cell rows (enrolled)` | [CK-020](#CK-020) |
| `Ledger: yield between 0 and 1` | [CK-024](#CK-024) |
| `LEGEND_HELD` | [OUT-220](#OUT-220) |
| `LEGEND_NAMES` | [OUT-216](#OUT-216) |
| `LEGEND_NEED` | [OUT-218](#OUT-218) |
| `LEGEND_PROB` | [OUT-217](#OUT-217) |
| `LEGEND_TIE` | [OUT-219](#OUT-219) |
| `LibreOffice acceptance version (config/tools.yaml)` | [OUT-173](#OUT-173) |
| `LINEAR_APPROX` | [OUT-192](#OUT-192) |
| `loaded.admit_rate` | [IN-128](#IN-128) |
| `loaded.award_usd` | [IN-129](#IN-129) |
| `loaded.need_total` | [IN-132](#IN-132) |
| `loaded.parent` | [IN-134](#IN-134) |
| `loaded.pool_multiplier` | [IN-130](#IN-130) |
| `loaded.sources` | [IN-133](#IN-133) |
| `loaded.specialty_usd` | [IN-131](#IN-131) |
| `loaded.tuition` | [IN-127](#IN-127) |
| `loaded.yield` | [IN-126](#IN-126) |
| `LOWEST_BAND` | [OUT-214](#OUT-214) |
| `M (trim)` | [INT-055](#INT-055) |
| `margin_expected` | [INT-030](#INT-030), [INT-032](#INT-032) |
| `margin_q_t` | [OUT-022](#OUT-022) |
| `margin_t` | [OUT-019](#OUT-019) |
| `margin_to_target` | [OUT-050](#OUT-050) |
| `MARGINAL_ADMIT_NOTE` | [OUT-240](#OUT-240) |
| `marginal_admit_yield_slope` | [IN-059](#IN-059) |
| `med_parts.Gm` | [INT-047](#INT-047) |
| `med_parts.Gp` | [INT-046](#INT-046) |
| `med_parts.Vm` | [INT-048](#INT-048) |
| `median sign {measure} {t}` | [LG-014](#LG-014) |
| `merit` | [OUT-033](#OUT-033) |
| `merit $` | [LG-036](#LG-036) |
| `merit (Distribution)` | [OUT-152](#OUT-152) |
| `merit_actual_by_cohort` | [IN-040](#IN-040) |
| `merit_by_band` | [OUT-289](#OUT-289) |
| `merit_change` | [OUT-068](#OUT-068) |
| `mode` | [IN-070](#IN-070), [OUT-170](#OUT-170) |
| `Mode: a live build has no loaded values` | [CK-015](#CK-015) |
| `Mode: the Ledgers take the loaded yields and tuition (Reproduce) or the response (Live)` | [CK-016](#CK-016) |
| `MODE_LIVE_BUILD` | [CK-009](#CK-009) |
| `MODE_REPRO_LIVE` | [CK-007](#CK-007) |
| `MODE_REPRO_OK` | [CK-006](#CK-006) |
| `MODE_UNKNOWN` | [CK-008](#CK-008) |
| `MORE_THAN` | [OUT-362](#OUT-362) |
| `N` | [OUT-129](#OUT-129) |
| `n` | [INT-002](#INT-002) |
| `name` | [IN-089](#IN-089) |
| `narratives_title` | [OUT-256](#OUT-256) |
| `nearest_m` | [OUT-110](#OUT-110) |
| `nearest_row` | [INT-051](#INT-051) |
| `need` | [OUT-035](#OUT-035) |
| `need departure` | [LG-005](#LG-005) |
| `need rate` | [LG-004](#LG-004) |
| `need.reference_class` | [IN-033](#IN-033) |
| `need.total` | [IN-032](#IN-032) |
| `NEED_DEPARTURE_NOTE` | [OUT-212](#OUT-212) |
| `NEED_LABEL` | [OUT-186](#OUT-186) |
| `need_total` | [IN-097](#IN-097) |
| `net tuition weight` | [LG-037](#LG-037) |
| `NET_TUITION_FIXED` | [OUT-188](#OUT-188) |
| `net_tuition_line_fixed` | [OUT-083](#OUT-083) |
| `net_tuition_line_fixed_text` | [OUT-086](#OUT-086) |
| `net_tuition_line_scaled` | [OUT-085](#OUT-085) |
| `net_tuition_lines_title` | [OUT-275](#OUT-275) |
| `NET_TUITION_SCALED` | [OUT-189](#OUT-189) |
| `NO_GOAL` | [OUT-317](#OUT-317) |
| `no_merit_award_n` | [OUT-030](#OUT-030) |
| `NO_SEGMENT_CELLS` | [OUT-221](#OUT-221) |
| `NOT_USED` | [OUT-300](#OUT-300) |
| `NOT_USED_ENTERING` | [OUT-211](#OUT-211) |
| `notes_cases` | [OUT-380](#OUT-380) |
| `notes_title` | [OUT-258](#OUT-258) |
| `ntr_change` | [OUT-069](#OUT-069) |
| `ntr_change_vs_baseline` | [OUT-049](#OUT-049) |
| `ntr_const` | [INT-034](#INT-034) |
| `ntr_gap_to_goal` | [OUT-303](#OUT-303) |
| `ntr_goal_basis` | [IN-035](#IN-035) |
| `ntr_hi90` | [OUT-040](#OUT-040) |
| `ntr_high` | [OUT-265](#OUT-265) |
| `ntr_lo90` | [OUT-039](#OUT-039) |
| `ntr_low` | [OUT-264](#OUT-264) |
| `ntr_per_additional` | [OUT-072](#OUT-072) |
| `ntr_target` | [IN-034](#IN-034), [OUT-041](#OUT-041) |
| `ntr_target_effective` | [OUT-042](#OUT-042) |
| `ntr_y1` | [OUT-038](#OUT-038) |
| `outcome` | [OUT-131](#OUT-131) |
| `overview_meaning_head` | [OUT-260](#OUT-260) |
| `overview_range_class` | [OUT-278](#OUT-278) |
| `overview_range_ntr` | [OUT-279](#OUT-279) |
| `overview_title` | [OUT-259](#OUT-259) |
| `p_class_below_range` | [OUT-301](#OUT-301) |
| `p_class_in_band` | [OUT-012](#OUT-012) |
| `p_class_over_cap` | [OUT-011](#OUT-011) |
| `p_jd_ntr_ge_goal` | [OUT-046](#OUT-046) |
| `p_median_high` | [OUT-267](#OUT-267) |
| `p_median_low` | [OUT-266](#OUT-266) |
| `p_median_t` | [OUT-020](#OUT-020) |
| `p_median_t_rho05` | [OUT-021](#OUT-021) |
| `p_ntr_y1_ge_target` | [OUT-043](#OUT-043) |
| `p_pct_high` | [OUT-269](#OUT-269) |
| `p_pct_low` | [OUT-268](#OUT-268) |
| `p_pct_q_t` | [OUT-023](#OUT-023) |
| `p_pct_q_t_rho05` | [OUT-024](#OUT-024) |
| `p_segment_goal` | [OUT-061](#OUT-061) |
| `p_segment_goal_exact` | [OUT-062](#OUT-062) |
| `parent` | [IN-090](#IN-090) |
| `parts.M` | [INT-042](#INT-042) |
| `parts.V` | [INT-043](#INT-043) |
| `parts.Vn` | [INT-045](#INT-045) |
| `parts.W` | [INT-044](#INT-044) |
| `PCT_APPROX_BELOW` | [INT-039](#INT-039) |
| `PCT_APPROX_LABEL` | [OUT-194](#OUT-194) |
| `pct_approximate` | [OUT-026](#OUT-026) |
| `pct_band_q` | [OUT-027](#OUT-027) |
| `pct_expected_below` | [OUT-025](#OUT-025) |
| `PCT_MARGIN_SWAPS` | [OUT-203](#OUT-203) |
| `PCT_MARGIN_UNIT` | [OUT-201](#OUT-201) |
| `pct_parts.Vp` | [INT-049](#INT-049) |
| `PCT_TIE_RULE` | [OUT-204](#OUT-204) |
| `percentile sign q {q}, t {t}` | [LG-015](#LG-015) |
| `Percentile target {j}: the share below the score equals its value at build` | [CK-043](#CK-043) |
| `Percentile target {j}: the target score is a band bound` | [CK-042](#CK-042) |
| `plan_year` | [IN-092](#IN-092) |
| `POLICY_UNSCORED_EXCLUDED` | [OUT-242](#OUT-242) |
| `POLICY_UNSCORED_TRIMMED_FIRST` | [OUT-241](#OUT-241) |
| `pool admits: all` | [INT-010](#INT-010) |
| `pool admits: group` | [INT-009](#INT-009) |
| `pool admits: res x group` | [INT-008](#INT-008) |
| `pool admits: res x seg x group` | [INT-007](#INT-007) |
| `POOL_BE_ABOVE_GRID` | [OUT-208](#OUT-208) |
| `POOL_BE_ANY` | [OUT-206](#OUT-206) |
| `POOL_BE_AT_MOST` | [OUT-213](#OUT-213) |
| `POOL_BE_BELOW_GRID` | [OUT-209](#OUT-209) |
| `POOL_BE_NOT_REACHED` | [OUT-207](#OUT-207) |
| `POOL_BREAKEVEN_LABEL` | [OUT-198](#OUT-198) |
| `pool_breakeven_m` | [OUT-111](#OUT-111) |
| `pool_breakeven_m[m_class]` | [OUT-112](#OUT-112) |
| `pool_breakeven_m[m_median]` | [OUT-113](#OUT-113) |
| `pool_breakeven_m[m_q]` | [OUT-114](#OUT-114) |
| `pool_level` | [INT-012](#INT-012) |
| `pool_multiplier` | [IN-095](#IN-095), [OUT-109](#OUT-109) |
| `pool_strip` | [OUT-099](#OUT-099) |
| `pool_strip[class_mean]` | [OUT-101](#OUT-101) |
| `pool_strip[growth]` | [OUT-100](#OUT-100) |
| `pool_strip[margin_score_{t}]` | [OUT-105](#OUT-105) |
| `pool_strip[marker]` | [OUT-108](#OUT-108) |
| `pool_strip[ntr_mean]` | [OUT-103](#OUT-103) |
| `pool_strip[ntr_sd]` | [OUT-104](#OUT-104) |
| `pool_strip[p_class_below_range]` | [OUT-313](#OUT-313) |
| `pool_strip[p_class_over_cap]` | [OUT-102](#OUT-102) |
| `pool_strip[p_median_score_{t}]` | [OUT-106](#OUT-106) |
| `pool_strip[p_pct_q{q}_{t}]` | [OUT-107](#OUT-107) |
| `POOL_STRIP_LABEL` | [OUT-190](#OUT-190) |
| `POOL_YTD_ALL_APPS` | [OUT-323](#OUT-323) |
| `pool_ytd_as_of` | [IN-069](#IN-069) |
| `pool_ytd_growth` | [IN-068](#IN-068) |
| `POOL_YTD_LABEL` | [OUT-191](#OUT-191) |
| `POOL_YTD_MARKER` | [OUT-199](#OUT-199) |
| `POOL_YTD_NO_DATE` | [OUT-200](#OUT-200) |
| `POOL_YTD_TIE` | [OUT-210](#OUT-210) |
| `pooling_k` | [IN-054](#IN-054) |
| `pooling_min_admits` | [IN-055](#IN-055) |
| `position_groups` | [INT-060](#INT-060) |
| `prepared_line` | [OUT-372](#OUT-372) |
| `PROB_OVER` | [OUT-184](#OUT-184) |
| `PROB_UNDER` | [OUT-183](#OUT-183) |
| `probe_cell` | [CK-017](#CK-017) |
| `PROTECT_WORDS` | [OUT-382](#OUT-382) |
| `python` | [OUT-171](#OUT-171) |
| `q_selected` | [OUT-001](#OUT-001) |
| `R` | [INT-054](#INT-054) |
| `RANGE_CASES` | [OUT-180](#OUT-180) |
| `RANGE_CASES_NOTE` | [OUT-182](#OUT-182) |
| `RANGE_CHECK_CAP` | [CK-059](#CK-059) |
| `RANGE_CHECK_ORDER` | [CK-057](#CK-057) |
| `RANGE_CHECK_SUPPORTED` | [CK-058](#CK-058) |
| `RANGE_CHECK_TARGET` | [CK-060](#CK-060) |
| `RANGE_OUTCOME` | [OUT-179](#OUT-179) |
| `RANGE_OUTCOME_NOTE` | [OUT-181](#OUT-181) |
| `rates` | [INT-057](#INT-057) |
| `rates_changed` | [OUT-133](#OUT-133) |
| `REBUILD_NEEDED` | [CK-003](#CK-003) |
| `removed_share` | [INT-056](#INT-056) |
| `REPRO_LEVERS_DIFFER` | [CK-010](#CK-010) |
| `REPRO_TUITION_DIFFERS` | [CK-011](#CK-011) |
| `reproduce` | [IN-071](#IN-071) |
| `reproduce.round_apps_after_pool` | [IN-074](#IN-074) |
| `reproduce.tuition_increase_pct` | [IN-072](#IN-072) |
| `reproduce.unscored_in_median` | [IN-073](#IN-073) |
| `Reproduce: the tuition formula at the scenario's increase equals the loaded tuition` | [CK-047](#CK-047) |
| `Reproduce: What-If admit rates, resolved awards (Middle) and pool multiplier equal the loaded values` | [CK-046](#CK-046) |
| `requirements.lock hash (sha256)` | [OUT-163](#OUT-163) |
| `residency` | [IN-116](#IN-116), [LG-008](#LG-008) |
| `response source` | [OUT-168](#OUT-168) |
| `RESPONSE_LABEL` | [OUT-175](#OUT-175) |
| `Revenue goal: continuing revenue not negative (all_jd; paying count x the scenario's tuition less their award total)` | [CK-053](#CK-053) |
| `Revenue goal: ntr_goal_basis all_jd needs continuing.paying_count and continuing.awards_usd` | [CK-030](#CK-030) |
| `RHO_SENSITIVITY` | [OUT-193](#OUT-193) |
| `risk.common_shock_sd` | [IN-041](#IN-041) |
| `risk.pool_grid` | [IN-052](#IN-052) |
| `risk.sensitivity_slopes.high` | [IN-046](#IN-046) |
| `risk.sensitivity_slopes.low` | [IN-044](#IN-044) |
| `risk.sensitivity_slopes.middle` | [IN-045](#IN-045) |
| `risk.shock_corr_above_below` | [IN-043](#IN-043) |
| `risk.shock_source` | [IN-042](#IN-042) |
| `risk.tuition_grid` | [IN-053](#IN-053) |
| `risk.yield_cap.lower` | [IN-050](#IN-050) |
| `risk.yield_cap.upper` | [IN-048](#IN-048) |
| `risk.yield_floor.lower` | [IN-049](#IN-049) |
| `risk.yield_floor.upper` | [IN-047](#IN-047) |
| `risk.yield_shift_grid` | [IN-051](#IN-051) |
| `rm_k` | [INT-053](#INT-053) |
| `root_scenario_desc` | [OUT-371](#OUT-371) |
| `S_BASE_NOT_COMPUTED` | [OUT-367](#OUT-367) |
| `SAVINGS_PER_LOST` | [OUT-226](#OUT-226) |
| `Scenario` | [LG-001](#LG-001) |
| `scenarios` | [OUT-161](#OUT-161) |
| `scenarios hash (sha256)` | [OUT-162](#OUT-162) |
| `scenarios_title` | [OUT-331](#OUT-331) |
| `SCOPE_ERROR` | [CK-004](#CK-004) |
| `score.bands` | [IN-014](#IN-014) |
| `score.floor` | [IN-016](#IN-016) |
| `score.measure` | [IN-013](#IN-013) |
| `score.median_thresholds` | [IN-020](#IN-020) |
| `score.percentile_targets` | [IN-017](#IN-017) |
| `score.percentile_targets.q` | [IN-018](#IN-018) |
| `score.percentile_targets.t` | [IN-019](#IN-019) |
| `score.pool_threshold` | [IN-015](#IN-015) |
| `score_group_upper` | [INT-001](#INT-001) |
| `score_lo` | [IN-118](#IN-118) |
| `score_lo (blank = unscored)` | [LG-010](#LG-010) |
| `score_thresholds` | [INT-023](#INT-023) |
| `scored (1/0)` | [LG-012](#LG-012) |
| `sec_title_A` | [OUT-248](#OUT-248) |
| `sec_title_B` | [OUT-249](#OUT-249) |
| `sec_title_C` | [OUT-250](#OUT-250) |
| `sec_title_D` | [OUT-251](#OUT-251) |
| `sec_title_E` | [OUT-252](#OUT-252) |
| `sec_title_F` | [OUT-253](#OUT-253) |
| `sec_title_G` | [OUT-254](#OUT-254) |
| `sec_title_H` | [OUT-255](#OUT-255) |
| `segment` | [IN-104](#IN-104), [IN-117](#IN-117), [LG-006](#LG-006), [LG-009](#LG-009) |
| `Segment cells lie within their residency` | [CK-034](#CK-034) |
| `segment_admits` | [OUT-054](#OUT-054) |
| `SEGMENT_ALLOCATED_LABEL` | [OUT-316](#OUT-316) |
| `SEGMENT_APPROX` | [OUT-222](#OUT-222) |
| `SEGMENT_APPROX_BELOW` | [INT-040](#INT-040) |
| `segment_approximate` | [OUT-064](#OUT-064) |
| `segment_apps` | [OUT-053](#OUT-053) |
| `segment_enrolled` | [OUT-055](#OUT-055) |
| `segment_goal` | [IN-106](#IN-106), [OUT-060](#OUT-060) |
| `segment_hi90` | [OUT-059](#OUT-059) |
| `segment_lo90` | [OUT-058](#OUT-058) |
| `segment_merit` | [OUT-057](#OUT-057) |
| `segment_pool_lift_pct` | [IN-105](#IN-105) |
| `segment_share` | [OUT-056](#OUT-056) |
| `SEGMENT_SHARE_LABEL` | [OUT-178](#OUT-178) |
| `SEGMENT_UNNAMED` | [CK-005](#CK-005) |
| `segment_v` | [INT-036](#INT-036) |
| `segments` | [IN-060](#IN-060) |
| `segments.members_label` | [IN-063](#IN-063) |
| `segments.name` | [IN-061](#IN-061) |
| `segments.share_source` | [IN-064](#IN-064) |
| `segments.within.residency` | [IN-062](#IN-062) |
| `sel_class` | [OUT-270](#OUT-270) |
| `sel_median` | [OUT-272](#OUT-272) |
| `sel_ntr` | [OUT-271](#OUT-271) |
| `shapes_case` | [OUT-333](#OUT-333) |
| `shapes_inputs` | [OUT-336](#OUT-336) |
| `shapes_plausible` | [OUT-334](#OUT-334) |
| `shapes_target_outside` | [OUT-370](#OUT-370) |
| `shapes_title` | [OUT-332](#OUT-332) |
| `shapes_variation` | [OUT-379](#OUT-379) |
| `share_at_or_above_t` | [OUT-014](#OUT-014) |
| `shift_pts` | [OUT-095](#OUT-095) |
| `shock source` | [OUT-169](#OUT-169) |
| `SHOCK_LABEL` | [OUT-177](#OUT-177) |
| `SHOCK_LABEL_ILLUSTRATIVE` | [OUT-294](#OUT-294) |
| `specialty` | [OUT-036](#OUT-036) |
| `specialty_usd` | [IN-096](#IN-096) |
| `SPREAD_QS` | [INT-041](#INT-041) |
| `status (trim)` | [INT-058](#INT-058) |
| `STEP_SIZES` | [OUT-154](#OUT-154) |
| `STICKER_LABEL` | [OUT-187](#OUT-187) |
| `stmt_assumption` | [OUT-378](#OUT-378) |
| `stmt_chances` | [OUT-375](#OUT-375) |
| `stmt_response` | [OUT-374](#OUT-374) |
| `stmt_segment_allocated` | [OUT-377](#OUT-377) |
| `stmt_segment_assumed` | [OUT-376](#OUT-376) |
| `Summary expected class equals the Ledger total` | [CK-033](#CK-033) |
| `summary_exec` | [OUT-338](#OUT-338) |
| `summary_title` | [OUT-337](#OUT-337) |
| `test4` | [IN-088](#IN-088) |
| `timestamp` | [OUT-167](#OUT-167) |
| `top_quartile_enrolled` | [INT-062](#INT-062) |
| `top_quartile_merit` | [OUT-151](#OUT-151) |
| `top_quartile_merit_share` | [OUT-153](#OUT-153) |
| `Total` | [LG-040](#LG-040) |
| `Trim order: active segment equals its value at build` | [CK-041](#CK-041) |
| `Trim order: first median threshold equals its value at build` | [CK-037](#CK-037) |
| `Trim order: score.floor equals its value at build (protect_segment above_floor)` | [CK-040](#CK-040) |
| `Trim order: trim.protect_segment equals its value at build` | [CK-038](#CK-038) |
| `trim.exempt_cells` | [IN-067](#IN-067) |
| `trim.floor_rate` | [IN-066](#IN-066) |
| `trim.protect_segment` | [IN-065](#IN-065) |
| `Trim: trim.exempt_cells equals its value at build` | [CK-039](#CK-039) |
| `trim_order` | [INT-052](#INT-052) |
| `tuition` | [LG-002](#LG-002) |
| `tuition_base` | [IN-009](#IN-009) |
| `tuition_by_cohort` | [IN-008](#IN-008) |
| `tuition_by_year_usd` | [IN-011](#IN-011) |
| `tuition_echo` | [OUT-273](#OUT-273) |
| `tuition_increase_by_year` | [IN-010](#IN-010) |
| `tuition_increase_pct` | [IN-093](#IN-093), [OUT-081](#OUT-081) |
| `tuition_rounding_usd` | [IN-012](#IN-012), [CK-025](#CK-025) |
| `tuition_whatif` | [OUT-076](#OUT-076) |
| `tuition_whatif[continuing_ntr]` | [OUT-310](#OUT-310) |
| `tuition_whatif[discount_entering_y1]` | [OUT-080](#OUT-080) |
| `tuition_whatif[jd_ntr]` | [OUT-311](#OUT-311) |
| `tuition_whatif[net_tuition_per_student]` | [OUT-079](#OUT-079) |
| `tuition_whatif[ntr_y1]` | [OUT-078](#OUT-078) |
| `tuition_whatif[tuition]` | [OUT-077](#OUT-077) |
| `uncommitted files` | [OUT-165](#OUT-165) |
| `UNDER_HALF` | [OUT-227](#OUT-227) |
| `unscored_count` | [OUT-017](#OUT-017) |
| `unscored_in_median` | [IN-025](#IN-025) |
| `upper group (1/0)` | [LG-013](#LG-013) |
| `V` | [INT-026](#INT-026) |
| `v` | [INT-025](#INT-025) |
| `v_m` | [INT-031](#INT-031) |
| `v_q` | [INT-033](#INT-033) |
| `Vn` | [INT-035](#INT-035) |
| `vrow_cells_changed` | [OUT-134](#OUT-134) |
| `xlsxwriter` | [OUT-172](#OUT-172) |
| `y0` | [INT-013](#INT-013) |
| `y0 {case}` | [LG-019](#LG-019) |
| `ybar` | [INT-005](#INT-005) |
| `yield` | [LG-032](#LG-032) |
| `Yield at award rungs` | [INT-018](#INT-018) |
| `yield cap` | [LG-017](#LG-017) |
| `yield floor` | [LG-016](#LG-016) |
| `yield shift (pts)` | [LG-031](#LG-031) |
| `Yield what-if: no group's yield pushed past its floor or cap at the largest change` | [CK-055](#CK-055) |
| `yield_breakeven_title` | [OUT-276](#OUT-276) |
| `yield_shift_pts` | [IN-107](#IN-107) |
| `yield_shift_pts_in` | [IN-108](#IN-108) |
| `yield_shift_pts_out` | [IN-109](#IN-109) |
| `yield_shift_pts_segment` | [IN-110](#IN-110) |
| `yield_strip` | [OUT-087](#OUT-087) |
| `yield_strip[class_mean]` | [OUT-088](#OUT-088) |
| `yield_strip[margin_{measure}_{t}]` | [OUT-093](#OUT-093) |
| `yield_strip[ntr_mean]` | [OUT-091](#OUT-091) |
| `yield_strip[p_class_below_range]` | [OUT-312](#OUT-312) |
| `yield_strip[p_class_in_band]` | [OUT-090](#OUT-090) |
| `yield_strip[p_class_over_cap]` | [OUT-089](#OUT-089) |
| `yield_strip[p_median_{measure}_{t}]` | [OUT-094](#OUT-094) |
| `yield_strip[p_ntr_y1_ge_target]` | [OUT-092](#OUT-092) |
| `ypool` | [INT-011](#INT-011) |
| `ytd_line` | [OUT-373](#OUT-373) |
| `Z90` | [INT-038](#INT-038) |
