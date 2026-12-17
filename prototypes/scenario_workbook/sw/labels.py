"""Fixed text (spec section 4 and the blocks of section 3). Each label is one constant with exact text."""

# Spec section 4 labels [v0.6, B4-6]
RESPONSE_LABEL = "Response based on client-input"
ASSUMPTION_LABEL = "Includes client-input assumptions (yield shift, application lift)"
# [v0.6.5, O37] two-part s: SHOCK_LABEL is the public text; the illustrative text stays for configs that set it
SHOCK_LABEL = ("Year-to-year variation included: {s_year} from public ABA data on law school yields (fall 2011 to 2025 "
               "entering classes) plus {s_base} for the uncertainty in a starting point built from {H} of your past "
               "classes; combined {s}.")                                            # [v0.6.7, R51-10]
SHOCK_LABEL_ILLUSTRATIVE = "Year-to-year variation assumed (s = {s}), not yet calibrated"
SEGMENT_SHARE_LABEL = "Segment share assumed, not from client data"
# [v0.6.6, BR-8] segment cells split from client state totals (prep/segment_shares.py; share_source client_counts)
SEGMENT_ALLOCATED_LABEL = "Segment counts allocated from the client's state totals (the same share in every score band)"

# Range kinds [v0.6, B4-9]; never combined
RANGE_OUTCOME = "Likely range (90%)"                       # CP-2: was "90% outcome range"
RANGE_CASES = "Less and more responsive cases (how strongly admitted students respond to aid)"
RANGE_OUTCOME_NOTE = "enrollment chance and year-to-year variation, middle case"
RANGE_CASES_NOTE = "placeholder response values for now"

# Probability display [v0.6, B4-7]; kept under shock_source public [v0.6.5, O37]
PROB_UNDER = "under 5%"
PROB_OVER = "over 95%"

# Section 3 blocks
DISCOUNT_LABEL = "Discount rate (entering class, first year)"
NEED_LABEL = "Total need-based aid: {total} at a class of {ref} ({rate} per student; grows or shrinks with the class)"
STICKER_LABEL = "Higher published tuition is not assumed to change applications or enrollment."
NET_TUITION_FIXED = ("Awards fixed in dollars: every student below full tuition pays {diff} more than"
                     " at base-year tuition.")
NET_TUITION_SCALED = ("Awards scaled with tuition: a student pays {p} x (base-year tuition minus "
                      "award) more, for example {x} at an award of {award}.")
POOL_STRIP_LABEL = "each group's yield held constant as applications change"
POOL_YTD_LABEL = "growth to date; final growth may differ if applicants file earlier or later than last year"
LINEAR_APPROX = "straight-line estimate"
RHO_SENSITIVITY = "if high- and lower-scoring admits' yields move differently from year to year"

# Percentile targets, revenue goal and pool growth [v0.6.3, BM-1, BM-4, BM-6]
PCT_APPROX_LABEL = "approximate (fewer than 20 students expected below the target score)"
BAND_NOT_SCORE_LABEL = "a band of scores, or a single score where the band is one point wide"   # [v0.6.9, PF-11]
CONTINUING_LABEL = ("continuing-student revenue from the client's counts and award totals at the scenario's tuition; "
                    "full-tuition awards renewed at the new tuition; attrition and transfers as supplied by the "
                    "client")                                                                   # [v0.6.6, BR-4]
CONTINUING_MOVES = ("continuing-student revenue recalculated at each tuition: paying continuing students x tuition, "
                    "less their awards")                                                        # [v0.6.6, BR-4]
POOL_BREAKEVEN_LABEL = ("application multiple (versus the base year) at which the expected class "
                        "meets the target or the mean net margin reaches zero; not a chance")
POOL_YTD_MARKER = "growth to date ({as_of}) is about here"
POOL_YTD_NO_DATE = "date not given"
PCT_MARGIN_UNIT = ("net margin counted in swaps: replacing a student at or above the target score with one below it "
                   "uses one; adding a student below it, without removing one, uses less than one")
GPA_PCT_NOTE = "GPA percentiles are not supported (the data have one GPA boundary)."

# Phase 4 review fix pass (Review_Phase4_Build.md; DECISIONS Nov 19)
PCT_MARGIN_SWAPS = "swaps: students below the target score who could replace students at or above it"            # R4-03
PCT_TIE_RULE = ("counts as met when exactly the target share is below the score; the ABA averages the two middle "
                "scores, so near a tie this can read a few points high")                                                     # R4-08
HOLD_POSITION = "held until the LSAT basis is confirmed"                                       # CP-2                             # R4-06
POOL_BE_ANY = "holds at any application level"  # R4-04
POOL_BE_NOT_REACHED = "not reached by growth"
POOL_BE_ABOVE_GRID = "above the largest multiple in the table"
POOL_BE_BELOW_GRID = "below the smallest multiple in the table"
POOL_YTD_TIE = "a tie between two grid rows goes to the upper row"                                # R4-13
NOT_USED = "not used"                         # [v0.6.5, P5-2] cells of the whole-JD-program rows (one line each)
NOT_USED_ENTERING = "not used (the goal covers the entering class only)"                       # CP-2                                                       # R4-12
ALL_JD_NEEDS_CONTINUING = ("the revenue goal counts continuing students, but their paying count or award total is "
                           "blank")                          # R4-11; [v0.6.6, BR-4]; client-safe text (spec 0F, PP-11)
NEED_DEPARTURE_NOTE = ("a scenario's need_total departure from need.total is a fixed dollar amount (it does not scale "
                       "with class); need.total itself scales with class")                       # R4-07

# Phase 4.2 (Review_Phase4_FixPass.md F-1 to F-6, section 7)
POOL_BE_AT_MOST = "at most {m}"                     # F-2: a break-even that is a ceiling (the target fails beyond m)
LOWEST_BAND = "below {b}"                           # section 7: the lowest score band (lower bound 0 or less)
HELD_COLUMNS = "median and percentile figures"      # section 7: held strip columns collapsed into one in the PDF
# The client legend (Summary "Labels and range kinds"): plain names and wording, no review IDs or config keys
LEGEND_NAMES = {"SHOCK_LABEL": "Year-to-year variation", "RESPONSE_LABEL": "Response",
                "ASSUMPTION_LABEL": "Client-input assumptions", "SEGMENT_SHARE_LABEL": "Segment share",
                "SEGMENT_ALLOCATED_LABEL": "Segment counts",
                "PCT_APPROX_LABEL": "Approximate percentile", "BAND_NOT_SCORE_LABEL": "Score bands",
                "CONTINUING_LABEL": "Continuing students", "POOL_BREAKEVEN_LABEL": "Break-even application multiple"}
LEGEND_PROB = "chances below 5% read '{under}' and above 95% read '{over}'"     # [v0.6.5, O37]
LEGEND_NEED = ("need aid scales with the class at a fixed amount per enrollee; a scenario's change to total need aid "
               "is a fixed dollar amount and does not scale with the class")
LEGEND_TIE = "a median or percentile target {rule}"
LEGEND_HELD = ("until the LSAT basis is confirmed, every LSAT median and percentile figure reads '{hold}'; GPA figures "
               "show. This workbook: {state}")                                              # [v0.6.6, 0D]

# PD-1 (spec 0D) [v0.6.6]
NO_GOAL = "--"                                       # N9: the gap to the revenue goal when no goal is set
ADMIT_RATE_NOTE = ("Changing admit rates moves no yield: the yield of each group stays the same when more or fewer of "
                   "its applicants are admitted (marginal-admit yield is not modeled).")       # BR-6, BR-13
CLIENT_REPORTED_TAG = "client-reported (preliminary)"                                          # BR-9
CLIENT_REPORTED_NOT_RUN = "not run: no client-reported figures for {y}"
CLIENT_REPORTED_ALL_AGREE = "report only: the cell data agree with every client-reported figure"
CLIENT_REPORTED_SOME_DIFFER = ("report only: {k} of {n} client-reported figures disagree with the cell data "
                               "(see History)")
POOL_YTD_ALL_APPS = ("a series of all applications does not fill this: growth to date counts complete applications at "
                     "or above the top score group's lowest score only")                       # BR-7

# Segment block [v0.6, B1-8, B1-14]
NO_SEGMENT_CELLS = "no priority-segment students in the data"
SEGMENT_APPROX = "approximate (fewer than 30 students expected)"  # [v0.6.1, OP-3]

# Incentive block [v0.6, B1-4, B1-11]
INCENTIVE_VALID = "valid"
INCENTIVE_NOT_VALID = "The scenario differs in more than the incentive."                     # [v0.6.7, N36]
AID_PER_ADDITIONAL = "aid per additional student"
SAVINGS_PER_LOST = "savings per student lost"
UNDER_HALF = "change under half a student"
MORE_THAN = "more than {x}"             # [v0.6.7, N35] cost per additional student when the incentive adds under half

# Class-size table [v0.6, B1-19]
CT_OK = "OK"
CT_NOT_APPLICABLE = "not applicable: at or above the expected class"
CT_ABOVE_CAP = "above cap"
CT_SHORTFALL = "class size not reachable: shortfall {shortfall}"

# Award entries ignored under a full-tuition flag [v0.6.2, P2-03]
AWARD_IGNORED = "award entry ignored: full-tuition flag set"
AWARDS_IGNORED_ONE = "1 award entry ignored: full-tuition flag set."
AWARDS_IGNORED_MANY = "{k} award entries ignored: full-tuition flag set."
FT_CONFLICT_CHECK = "award entered for a full-tuition group is ignored; clear the flag to use it"

# [v0.6.7, 0E items 1 to 3] the polish pass: the fixed-plan note (N7, N8; verbatim), the mark of a value left out on
# purpose and its legend (N15), the class-size table's footnote for rows trimming cannot reach (N43)
FIXED_PLAN_NOTE = ("These ranges and chances assume the admit plan is set now and not adjusted during the cycle. In "
                   "practice the office manages the class, so they will shift as the cycle proceeds.")
DASH = "--"
DASH_LEGEND = "-- not applicable to this scenario"
CT_FOOTNOTE = ("-- in a row: trimming cannot reach that class size, or it is above the class cap. A row at or above "
               "the scenario's expected class shows the scenario without trimming.")
S_BASE_NOT_COMPUTED = "not computed: a past class has no admitted or enrolled students (see Checks)"    # R51-08
HISTORY_ZERO = "past class {years} has no admitted or enrolled students; the year-to-year variation is not computed"

# Build-time inputs and static figures [v0.6.2, P2-06, P2-07]
REBUILD_NEEDED = "rebuild needed: differs from its value at build ({build})"
# the segment protection when trimming, in words, for REBUILD_NEEDED (no config value in a Checks message) [v0.6.9, PF-02]
PROTECT_WORDS = {"below_threshold": "segment groups below the first median target trimmed last",
                 "above_floor": "segment groups from the score floor up trimmed last",
                 "none": "no segment protection"}
EXACT_CURRENT = "current"
EXACT_STALE = ("stale: segment expected enrollment, goal, cells or year-to-year variation changed since the build; "
               "rebuild for the exact value")                                                         # PD1-05
SCOPE_ERROR = ("error: the incentive is aimed at the priority segment, but the data have no segment "
               "students (Python refuses this scenario)")
SEGMENT_UNNAMED = "error: several segments are configured and none is named; name the active segment on the What-If sheet"

# Evidence label (information only; never a judgment of the award)
EVIDENCE_OBSERVED = "observed"
EVIDENCE_EXTRAPOLATED = "extrapolated"

# Notices
CLASS_TARGET_NOTICE = (
    "Class target {target} is outside the supported range ({lo} to {hi}); "
    "figures are computed, but this class size is outside the tested range."
)
MARGINAL_ADMIT_NOTE = (
    "marginal_admit_yield_slope is {x}; marginal-admit yield is not modeled, so the value is read and ignored."
)

# Policy choices stated in the README [v0.6, B1-24, B3-3]
POLICY_UNSCORED_TRIMMED_FIRST = ("When the class is made smaller, applicants without a score are "
                                 "trimmed first. This is a policy choice with access implications.")
POLICY_UNSCORED_EXCLUDED = ("Students without a score are left out of both sides of the net "
                            "margins above the median and reported as a count.")


_shock_shown = ("illustrative", "public")       # [v0.6.5, O37] sources with a label and the "under 5%" display


def shock_on(source):
    """True when the shock label shows and probabilities beyond 5% and 95% read 'under 5%' and 'over 95%'."""
    return source in _shock_shown


def s3(v):
    """A variation figure as the label prints it: rounded to 3 decimals, shortest form (Excel: ROUND(v,3)&"")."""
    return f"{xl(v, 3):g}"


def shock_label(source, s, s_year=None, s_base=None, H=None):
    """SHOCK_LABEL text for the shock source: the two-part text under public, the illustrative text under illustrative
    (s is the total), and "" under client (no label)."""
    if source == "public":
        return SHOCK_LABEL.format(s_year=s3(s_year), s_base=s3(s_base), H=H, s=s3(s))
    if source == "illustrative":
        return SHOCK_LABEL_ILLUSTRATIVE.format(s=s3(s))
    return ""


def xl(v, nd=0):
    """v rounded to nd decimals the way Excel's TEXT and ROUND show it: 15 significant digits, then half away from
    zero. Python's own formatting rounds an exact binary tie (for example 1424.5) half to even, so every Python text
    that a TEXT() formula also renders goes through this first."""
    from decimal import ROUND_HALF_UP, Decimal
    v = float(v)
    if v != v or v in (float("inf"), float("-inf")):
        return v
    d = Decimal(format(v, ".15g")).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    return float(d)


def fmt_prob(p, shock_source):
    """Probability as display text. Under an illustrative or public shock, values beyond 5% and 95% are clamped in
    text."""
    if shock_on(shock_source):
        if p < 0.05:
            return PROB_UNDER
        if p > 0.95:
            return PROB_OVER
    return f"{xl(100 * p):.0f}%"

# Reproduce mode (spec section 9)
MODE_REPRO_OK = "OK (Reproduce: the Ledgers take the loaded yields and tuition)"
MODE_REPRO_LIVE = "Live: the Ledgers take the response yields and the tuition formula; the loaded values are not read"
MODE_UNKNOWN = "mode must be Live or Reproduce"
MODE_LIVE_BUILD = "this is a live build with no loaded values; the Ledgers ignore the switch (set it back to Live)"
REPRO_LEVERS_DIFFER = "{rates} admit rates and {awards} awards differ from the loaded values; pool multiplier {pool}"
REPRO_TUITION_DIFFERS = "tuition formula gives {formula}; loaded tuition {loaded}"

# ABA 509 reconciliation on History (R3-4; report only, never asserted)
ABA509_NOT_GIVEN = "not given"
ABA509_AGREES = "agrees"
ABA509_DIFFERS = "differs"
ABA509_CONSISTENT = "consistent"
ABA509_INCONSISTENT = "inconsistent"
ABA509_NOT_RUN = "not run: no ABA 509 figures given for {y}"
ABA509_ALL_AGREE = "report only: the cell data agree with every given 509 figure"
ABA509_SOME_DIFFER = "report only: {k} of {n} given 509 figures disagree with the cell data (see History)"

# Checks: a scenario's acceptable class range (config.check_class_range and the Checks row; [PD-1.1, C2], [v0.6.7, C7];
# client text, spec 0F, PP-11)
RANGE_CHECK_ORDER = "low end above the high end"
RANGE_CHECK_SUPPORTED = "outside the supported range ({lo} to {hi})"
RANGE_CHECK_TARGET = "class target outside the range"
RANGE_CHECK_CAP = "high end above the class cap"
# Checks: continuing revenue below zero under the all-students goal basis ([PD-1.1, PD1-07]; plain words, no config key
# or code name [v0.6.9, PF-02])
CONTINUING_NEGATIVE = ("Continuing revenue is negative: the continuing students' awards exceed what they pay at this "
                       "tuition.")

# Checks: a charted value outside its chart's value axis, fixed at build [v0.6.9, JL-1 (d)]
CHART_AXIS_OUT = "A plotted value lies outside this chart's value axis; rebuild the workbook to refit the axis."
