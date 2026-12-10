"""Interface contract (spec section 15 item 11): the Python dump keyed by the same names as the Summary named ranges.

Named ranges: each name is the Source prefix plus the contract name in upper case (`class_lo90` -> `SUM_CLASS_LO90`).
Scenario, case and grid value are the range's rows and columns, never part of the name. Layouts, shared by the
workbook and the tests:

  grain s x k      rows: cases (low, middle, high); columns: scenarios (Baseline first)
  grain s x k x t  rows: for each threshold t (median targets, or score thresholds for shares), the three cases
  grain s x k x target  rows: for each percentile target (q, t) other than q = 0.5, in config order, the three cases
                   [v0.6.3, BM-1; F-4: a q = 0.5 target is the median at t, carried by the median names]
  PCT_BAND_Q       rows: q = 0.25, 0.75; columns: scenarios; the spread band's lower bound (Middle case)
  POOL_BREAKEVEN_M rows: scenarios; columns: m_class, then m_median for each score median threshold, then m_q for each
                   percentile target other than q = 0.5 [v0.6.3, BM-6; F-4]; a number, "at most m" (a ceiling, F-2)
                   or a note
  strips (s x p, s x d, s x m, s x N)  rows: for each scenario, the grid values; columns: the fields in STRIP_COLUMNS
  per-scenario lines and break-evens   rows: scenarios; one column
  AWARD_MATRIX     rows: cells (workbook order); columns: scenarios; the resolved award (plan-year dollars)
  STEP_SIZES       rows: adjacent score-band pairs within residency x segment x GPA class (ledger.awards order);
                   columns: scenarios; the award at the higher band minus the award at the lower band (Distribution)
  DIST_TOP_QUARTILE_MERIT_SHARE  grain s x k on the Distribution sheet (rows cases, columns scenarios) [R4-05]

One margin per event (R4-03, F-4): the percentile rows, the percentile contract ranges, the class-size table, the pool
strip and the break-even table leave out q = 0.5 targets; the median rows and columns carry them (one range per figure,
no aliases, Q-1). The pool strip shows the median at every score median threshold. Break-even pool multipliers (R4-04) are numbers or a note (strip.breakeven_m).
Hold (config hold_position_rows, R4-06): every LSAT (score) median and percentile figure (HELD_NAMES, the share and
count at or above a median or percentile t, the spread bands, the score median and percentile strip columns, m_median
and m_q) is labels.HOLD_POSITION. F-1: so is the count from which a held figure can be read off directly: enrolled below
the score floor when the floor is a held t. [v0.6.6, 0D] The hold covers LSAT figures only: the GPA median, its margin,
its strip columns and the GPA-hi count show (DECISIONS Nov 20).

Names are canonical: one range per figure, no aliases [v0.6.2, Q-1]; a short form in the spec's Source column (for
example SUM_PCAP) is read as the prefix only. `p_segment_goal` in the workbook is the normal form (spec section 3);
`p_segment_goal_exact` is Python only (`risk.segment_exact`) and the workbook shows a static copy with a stale flag
[v0.6.2, Q-2, P2-06]. Values: numbers, text, or None (an empty cell in Excel).
"""
import math

import numpy as np

from . import CASES
from . import labels
from . import ledger as L
from . import response
from . import risk
from . import strip
from . import trim
from .config import continuing_ntr, ntr_target_effective

SK = [  # (name, prefix, python source)
    ("class_mean", "SUM", "risk.class_dist"), ("class_lo90", "SUM", "risk.class_dist"),
    ("class_hi90", "SUM", "risk.class_dist"),
    ("p_class_over_cap", "SUM", "risk.class_probs"), ("p_class_in_band", "SUM", "risk.class_probs"),
    ("p_class_below_range", "SUM", "risk.class_probs"),                                # [v0.6.6, N7]
    ("admit_rate_projected", "SUM", "ledger.kpis"),                                   # [v0.6.6, BR-6]
    ("unscored_count", "SUM", "ledger.kpis"),
    ("gross_y1", "SUM", "ledger.money"), ("merit", "SUM", "ledger.money"), ("need", "SUM", "ledger.money"),
    ("specialty", "SUM", "ledger.money"), ("aid", "SUM", "ledger.money"), ("ntr_y1", "SUM", "ledger.money"),
    ("discount_entering_y1", "SUM", "ledger.money"), ("avg_aid", "SUM", "ledger.money"),
    ("ntr_change_vs_baseline", "SUM", "ledger.ntr_change_vs_baseline"),           # [v0.6.5, P5-1]
    ("p_ntr_y1_ge_target", "SUM", "risk.ntr"), ("p_jd_ntr_ge_goal", "SUM", "risk.ntr (all_jd)"),
    ("ntr_gap_to_goal", "SUM", "risk.ntr"),                                           # [v0.6.6, N9]
    ("full_tuition_n", "SUM", "ledger.kpis"), ("no_merit_award_n", "SUM", "ledger.kpis"),
    ("barbell", "SUM", "ledger.kpis"),
    ("evidence_extrapolated_share", "SUM", "response.evidence"),
    ("segment_enrolled", "SEG", "ledger.segment"), ("segment_lo90", "SEG", "ledger.segment"),
    ("segment_hi90", "SEG", "ledger.segment"), ("p_segment_goal", "SEG", "ledger.segment (normal form)"),
    ("segment_share", "SEG", "ledger.segment"),
    ("incentive_cost", "INC", "ledger.incentive"), ("incentive_paid_anyway", "INC", "ledger.incentive"),
    ("incentive_paid_anyway_share", "INC", "ledger.incentive"), ("additional_enrollees", "INC", "ledger.incentive"),
    ("aid_per_additional", "INC", "ledger.incentive"), ("ntr_per_additional", "INC", "ledger.incentive"),
    ("incentive_valid", "INC", "ledger.incentive"),   # text: "valid" or labels.INCENTIVE_NOT_VALID, a sentence (PP-15)
]
SKT = [("margin_t", "SUM", "risk.median"), ("p_median_t", "SUM", "risk.median"),
       ("p_median_t_rho05", "SUM", "risk.median")]
SKT_SHARE = [("share_at_or_above_t", "SUM", "ledger.kpis")]
SKQ = [("margin_q_t", "SUM", "risk.pct"), ("p_pct_q_t", "SUM", "risk.pct"),           # [v0.6.3, BM-1]
       ("p_pct_q_t_rho05", "SUM", "risk.pct")]
PER_SCENARIO_Q = [("pct_band_q", "SUM", "risk.pct_band")]                              # rows q, columns s
DIST_SK = [("top_quartile_merit_share", "DIST", "ledger.top_quartile_merit")]          # s x k on Distribution [R4-05]
HELD_NAMES = {"margin_t", "p_median_t", "p_median_t_rho05", "margin_q_t", "p_pct_q_t", "p_pct_q_t_rho05",
              "pct_band_q", "pct_expected_below", "pct_approximate"}                    # R4-06
POOL_BE = [("pool_breakeven_m", "PS", "strip.pool_strip")]                            # rows s, columns m_class, m_q
PER_SCENARIO = [("net_tuition_line_fixed", "TW", "strip.tuition"), ("net_tuition_line_scaled", "TW", "strip.tuition"),
                ("breakeven_shift_class", "YS", "strip.yield_strip"),
                ("breakeven_shift_ntr", "YS", "strip.yield_strip")]
STRIPS = [("tuition_whatif", "TW", "strip.tuition"), ("yield_strip", "YS", "strip.yield_strip"),
          ("pool_strip", "PS", "strip.pool_strip"), ("class_table", "CT", "trim.class_table")]
# Contract figures with no workbook range (spec section 15 item 11): name -> python source. The dump carries them under
# the contract name.
PYTHON_ONLY = {"p_segment_goal_exact": "risk.segment_exact"}

PARENT_ONLY = {"incentive_paid_anyway", "incentive_paid_anyway_share", "additional_enrollees", "aid_per_additional",
               "ntr_per_additional", "incentive_valid"}


def range_name(name, prefix):
    return f"{prefix}_{name.upper()}"


def hold(cfg):
    """R4-06: config hold_position_rows."""
    return bool(cfg.get("hold_position_rows"))


def held_ts(cfg):
    """Score thresholds whose share and count at or above are median or percentile figures (held under hold)."""
    return set(cfg["score"]["median_thresholds"]) | {t for _, t in risk.pct_targets(cfg)}


MEDIAN_NAMES = {"margin_t", "p_median_t", "p_median_t_rho05"}


def is_held(cfg, name, t=None, measure=None):
    """True when the figure `name` (at score threshold t, for the share and count at or above t) is held. The hold
    covers LSAT (score) figures only [v0.6.6, 0D; DECISIONS Nov 20]: a median figure with measure 'gpa' shows, and so
    does the GPA-hi count."""
    if not hold(cfg):
        return False
    if name in MEDIAN_NAMES and measure == "gpa":
        return False
    if name in HELD_NAMES:
        return True
    if name in ("share_at_or_above_t", "enrolled_at_or_above"):
        return t in held_ts(cfg)
    if name == "enrolled_below_floor":                       # F-1: G- at the floor when the floor is a held t
        return cfg["score"]["floor"] in held_ts(cfg)
    return False


def held_strip_col(col):
    """A strip column that carries a score median or percentile figure (held under hold); GPA median columns show
    [v0.6.6, 0D]."""
    return col.startswith(("margin", "p_median", "p_pct")) and "_gpa_" not in col


def ct_ptargets(cfg):
    """(index, (q, t)) of the percentile targets shown apart from the medians: q = 0.5 left out (R4-03, F-4). Used by
    the percentile rows and contract ranges, the class-size table, the pool strip and the break-even table."""
    return [(j, qt) for j, qt in enumerate(risk.pct_targets(cfg)) if qt[0] != 0.5]


def band_keys(cfg):
    """Columns of 'admits cut by band' in the class-size table: each score band, then unscored."""
    return [float(b) for b in cfg["score"]["bands"]] + ["unscored"]


def strip_columns(cfg):
    targets = risk.median_targets(cfg)
    med = []
    for meas, t in targets:
        med += [f"margin_{meas}_{t:g}", f"p_median_{meas}_{t:g}"]
    pct_cols = []
    for _, (q, t) in ct_ptargets(cfg):
        pct_cols += [f"margin_q{q:g}_{t:g}", f"p_pct_q{q:g}_{t:g}"]
    return {
        "tuition_whatif": ["tuition", "ntr_y1", "net_tuition_per_student", "discount_entering_y1",
                           "continuing_ntr", "jd_ntr"],                                    # [v0.6.6, BR-4]
        "yield_strip": ["class_mean", "p_class_over_cap", "p_class_below_range", "p_class_in_band", "ntr_mean",
                        "p_ntr_y1_ge_target"] + med,                                       # [v0.6.6, N7]
        "pool_strip": (["growth", "class_mean", "p_class_over_cap", "p_class_below_range", "ntr_mean", "ntr_sd"]
                       + [x for t in cfg["score"]["median_thresholds"]                             # F-4: every median,
                          for x in (f"margin_score_{t:g}", f"p_median_score_{t:g}")]               # then q other than
                       + [f"p_pct_q{q:g}_{t:g}" for _, (q, t) in ct_ptargets(cfg)] + ["marker"]),  # 0.5
        "class_table": (["f", "class_mean", "p_class_over_cap", "p_class_below_range"] + med + pct_cols
                        + ["ntr_y1", "discount_entering_y1", "segment_enrolled", "lowest_band_admitted"]
                        + [f"cut_{'unscored' if b == 'unscored' else format(b, 'g')}" for b in band_keys(cfg)]
                        + ["status"]),
    }


def strip_grid(cfg, scen, which):
    rk = cfg["risk"]
    return {"tuition_whatif": rk["tuition_grid"], "yield_strip": rk["yield_shift_grid"],
            "pool_strip": rk["pool_grid"], "class_table": cfg["class"]["what_if"]}[which]


def _num(x):
    if x is None or isinstance(x, str):
        return x
    if isinstance(x, (bool, np.bool_)):
        return int(x)
    x = float(x)
    return None if math.isnan(x) else x


def compute(run):
    """Every figure the workbook shows, from the Python reference functions. Returns a nested dict."""
    cfg, cells, base = run.cfg, run.cells, run.base
    targets = risk.median_targets(cfg)
    ptargets = risk.pct_targets(cfg)
    out = {"sk": {}, "strips": {}, "lines": {}, "parts": {}, "ct_rates": {}, "seg_exact": {}, "conflicts": {},
           "targets": targets, "ptargets": ptargets, "score_ts": L.score_thresholds(cfg), "pct_band": {},
           "pool_be": {},
           "history_reconciliation": L.history_reconciliation(cells, cfg),
           "aba509_reconciliation": L.aba509_reconciliation(cells, cfg),
           "client_reported_reconciliation": L.client_reported_reconciliation(cells, cfg)}      # [v0.6.6, BR-9]
    for s in run.scenarios:
        p = run.parents[s.name]
        for k in CASES:
            lc = run.lcs[s.name][k]
            cd, cp, kp, mo = risk.class_dist(lc), risk.class_probs(lc), L.kpis(lc), L.money(lc)
            nt = risk.ntr(lc)
            eff = ntr_target_effective(cfg, lc.tuition)
            cont = continuing_ntr(cfg, lc.tuition)                                  # [v0.6.6, BR-4] None: entering
            sg = L.segment(lc)
            ev = response.evidence(lc, base, cfg)
            d = {
                "class_mean": cd["class_mean"], "class_lo90": cd["class_lo90"], "class_hi90": cd["class_hi90"],
                "p_class_over_cap": cp["p_class_over_cap"], "p_class_in_band": cp["p_class_in_band"],
                "p_class_below_range": cp["p_class_below_range"],
                "admit_rate_projected": kp["admit_rate_projected"],
                "unscored_count": kp["unscored_count"],
                # [v0.6.6, N9] expected revenue minus the goal: ntr_y1 minus the effective target (under all_jd the JD
                # total minus the goal, the same figure); labels.NO_GOAL when no goal is set
                "ntr_gap_to_goal": labels.NO_GOAL if eff is None else nt["ntr_mean"] - eff,
                "ntr_target_effective": eff, "continuing_ntr": cont,
                "p_ntr_y1_ge_target": nt.get("p_ntr_y1_ge_target"),
                "ntr_lo90": nt["ntr_lo90"], "ntr_hi90": nt["ntr_hi90"], "ntr_mean": nt["ntr_mean"],
                "full_tuition_n": kp["full_tuition_n"], "no_merit_award_n": kp["no_merit_award_n"],
                "barbell": kp["barbell"], "evidence_extrapolated_share": ev["evidence_extrapolated_share"],
                "evidence_labels": ev["evidence_labels"],
                "top_quartile_merit_share": kp["top_quartile_merit_share"],
                "segment_enrolled": sg["segment_enrolled"], "segment_lo90": sg["segment_lo90"],
                "segment_hi90": sg["segment_hi90"], "p_segment_goal": sg["p_segment_goal_normal"],
                "p_segment_goal_exact": sg["p_segment_goal"], "segment_share": sg["segment_share"],
                "segment_apps": sg["segment_apps"], "segment_admits": sg["segment_admits"],
                "segment_merit": sg["segment_merit"], "segment_goal": sg["segment_goal"],
                "segment_approximate": sg["approximate"],
                "kpis": kp, "money": mo,
                "median": {(m, t): risk.median(lc, m, t) for m, t in targets},
                "pct": {(q, t): risk.pct(lc, q, t) for q, t in ptargets},
                "incentive_cost": mo["incentive_cost"],
                # [v0.6.3, BM-4] P(continuing + ntr_y1 >= ntr_target) under all_jd: the same event as ntr_y1 >= the
                # effective target; None under entering_y1
                "p_jd_ntr_ge_goal": (nt.get("p_ntr_y1_ge_target") if cfg.get("ntr_goal_basis") == "all_jd"
                                     else None),
                "jd_ntr": (cont + mo["ntr_y1"] if cfg.get("ntr_goal_basis") == "all_jd" else None),
            }
            for key in ("gross_y1", "merit", "need", "specialty", "aid", "ntr_y1", "discount_entering_y1", "avg_aid"):
                d[key] = mo[key]
            # [v0.6.5, P5-1] scenario minus Baseline, case by case
            d["ntr_change_vs_baseline"] = L.ntr_change_vs_baseline(run.lcs[run.scenarios[0].name][k], lc)
            if p is not None:
                inc = L.incentive(lc, run.lcs[p.name][k])
                d.update({kk: inc[kk] for kk in PARENT_ONLY})
                d["incentive_cost"] = inc["incentive_cost"]
                d["merit_change"] = inc["merit_change"]
                d["ntr_change"] = inc["ntr_change"]
                d["aid_per_additional_kind"] = inc["aid_per_additional_kind"]
            else:
                for kk in PARENT_ONLY | {"merit_change", "ntr_change", "aid_per_additional_kind"}:
                    d[kk] = None
            out["sk"][(s.name, k)] = d
        out["seg_exact"][s.name] = out["sk"][(s.name, "middle")]["p_segment_goal_exact"]
        lcm = run.lcs[s.name]["middle"]
        out["pct_band"][s.name] = {q: risk.pct_band(lcm, q) for q in risk.SPREAD_QS}
        tw = strip.tuition(lcm)
        ys = strip.yield_strip(lcm)
        ps = strip.pool_strip(cells, cfg, s, base)
        ct = trim.class_table(cells, cfg, s, base)
        out["strips"][s.name] = {"tuition_whatif": tw, "yield_strip": ys, "pool_strip": ps, "class_table": ct}
        out["lines"][s.name] = {"net_tuition_line_fixed": tw["net_tuition_line_fixed"],
                                "net_tuition_line_scaled": tw["net_tuition_line_scaled"],
                                "breakeven_shift_class": ys["breakeven_shift_class"],
                                "breakeven_shift_ntr": ys["breakeven_shift_ntr"]}
        out["parts"][s.name] = ps["parts"]
        out["pool_be"][s.name] = ([ps["pool_breakeven_m"]["class"]]                         # F-4: medians, then q
                                  + [ps["pool_breakeven_m"][("median", t)] for t in cfg["score"]["median_thresholds"]]
                                  + [ps["pool_breakeven_m"][k] for _, k in ct_ptargets(cfg)])          # other than 0.5
        out["conflicts"][s.name] = L.full_tuition_conflicts(cells, cfg, s, p)
        out.setdefault("award_changes", {})[s.name] = L.award_changes(cells, cfg, s, p)
        out["ntr_change_vs_baseline"] = out.get("ntr_change_vs_baseline", {})              # Middle case [P5-1]
        out["ntr_change_vs_baseline"][s.name] = L.ntr_change_vs_baseline(run.lcs[run.scenarios[0].name]["middle"],
                                                                         lcm)
    return out


def strip_rows(run, vals, which):
    """Rows (s, grid value) and values in STRIP_COLUMNS order for one strip."""
    cfg = run.cfg
    cols = strip_columns(cfg)[which]
    targets = vals["targets"]
    rows = []
    for s in run.scenarios:
        st = vals["strips"][s.name][which]
        if which == "tuition_whatif":
            for r in st["tuition_whatif"]:
                rows.append((s.name, r["tuition_increase_pct"],
                             [r["tuition"], r["ntr_y1"], r["net_tuition_per_student"], r["discount_entering_y1"],
                              r["continuing_ntr"], r["jd_ntr"]]))
        elif which == "yield_strip":
            for r in st["yield_strip"]:
                v = [r["class_mean"], r["p_class_over_cap"], r["p_class_below_range"], r["p_class_in_band"],
                     r["ntr_mean"], r["p_ntr_y1_ge_target"]]
                for key in targets:
                    v += [r["median"][key]["margin"], r["median"][key]["p"]]
                rows.append((s.name, r["shift_pts"], v))
        elif which == "pool_strip":
            for r in st["pool_strip"]:
                med = [x for t in cfg["score"]["median_thresholds"] for x in (r["median"][t]["margin"],
                                                                             r["median"][t]["p"])]
                rows.append((s.name, r["pool_multiplier"],
                             [r["growth"], r["class_mean"], r["p_class_over_cap"], r["p_class_below_range"],
                              r["ntr_mean"], r["ntr_sd"]] + med
                             + [r["pct"][k]["p"] for _, k in ct_ptargets(cfg)] + [r["marker"]]))
        else:
            for r in st["class_table"]:
                if "class_mean" not in r:
                    v = [r["f"]] + [None] * (len(cols) - 2) + [r["status"]]
                else:
                    v = [r["f"], r["class_mean"], r["p_class_over_cap"], r["p_class_below_range"]]
                    for key in targets:
                        v += [r["median"][key]["margin"], r["median"][key]["p"]]
                    for _, key in ct_ptargets(cfg):
                        v += [r["pct"][key]["margin"], r["pct"][key]["p"]]
                    v += [r["ntr_y1"], r["discount_entering_y1"], r["segment_enrolled"], r["lowest_band_admitted"]]
                    cut = r["admits_cut_by_band"]
                    v += [cut.get(b, 0.0) for b in band_keys(cfg)]
                    v += [r["status"]]
                rows.append((s.name, r["N"], v))
        assert all(len(r[2]) == len(cols) for r in rows)
    return rows


def dump(run, vals=None):
    """The Python dump: range name -> 2-D list in the workbook layout (see module docstring)."""
    vals = vals or compute(run)
    names = [s.name for s in run.scenarios]
    out = {}
    for name, prefix, _ in SK:
        out[range_name(name, prefix)] = [[_num(vals["sk"][(s, k)][name]) for s in names] for k in CASES]
    for name, prefix, _ in SKT:
        key = {"margin_t": "margin_t", "p_median_t": "p_median_t", "p_median_t_rho05": "p_median_t_rho05"}[name]
        out[range_name(name, prefix)] = [[_num(vals["sk"][(s, k)]["median"][tg][key]) for s in names]
                                         for tg in vals["targets"] for k in CASES]
    out["SUM_SHARE_AT_OR_ABOVE_T"] = [[_num(vals["sk"][(s, k)]["kpis"]["share_at_or_above_t"][t]) for s in names]
                                      for t in vals["score_ts"] for k in CASES]
    for name, prefix, _ in SKQ:                                     # F-4: q = 0.5 targets are the median ranges
        out[range_name(name, prefix)] = [[_num(vals["sk"][(s, k)]["pct"][tg][name]) for s in names]
                                         for _, tg in ct_ptargets(run.cfg) for k in CASES]
    out["SUM_PCT_BAND_Q"] = [[_num(vals["pct_band"][s][q]) for s in names] for q in risk.SPREAD_QS]
    out["PS_POOL_BREAKEVEN_M"] = [[_num(x) for x in vals["pool_be"][s]] for s in names]
    for name, prefix, _ in PER_SCENARIO:
        out[range_name(name, prefix)] = [[_num(vals["lines"][s][name])] for s in names]
    for which, prefix, _ in STRIPS:
        out[range_name(which, prefix)] = [[_num(x) for x in r[2]] for r in strip_rows(run, vals, which)]
    out["AWARD_MATRIX"] = [[_num(run.lcs[s]["middle"].award[i]) for s in names] for i in range(run.cells.n)]
    steps = {s: L.awards(run.lcs[s]["middle"])["step_sizes"] for s in names}
    out["STEP_SIZES"] = [[_num(steps[s][i]["step_usd"]) for s in names] for i in range(len(steps[names[0]]))]
    for name, prefix, _ in DIST_SK:
        out[range_name(name, prefix)] = [[_num(vals["sk"][(s, k)][name]) for s in names] for k in CASES]
    out["p_segment_goal_exact"] = [[_num(vals["sk"][(s, k)]["p_segment_goal_exact"]) for s in names] for k in CASES]
    if hold(run.cfg):
        _apply_hold(run.cfg, vals, out)
    return out


def _apply_hold(cfg, vals, out):
    """R4-06: replace every median and percentile figure in the dump by labels.HOLD_POSITION, as the workbook does."""
    H = labels.HOLD_POSITION
    for name, prefix, _ in SKQ + PER_SCENARIO_Q:
        rn = range_name(name, prefix)
        out[rn] = [[H for _ in row] for row in out[rn]]
    for name, prefix, _ in SKT:                        # [v0.6.6, 0D] the GPA median rows show
        rn = range_name(name, prefix)
        out[rn] = [[H for _ in row] if vals["targets"][i // len(CASES)][0] == "score" else row
                   for i, row in enumerate(out[rn])]
    rn = "SUM_SHARE_AT_OR_ABOVE_T"                      # the same rule as the workbook's rows (is_held)
    out[rn] = [[H for _ in row] if is_held(cfg, "share_at_or_above_t", vals["score_ts"][i // len(CASES)]) else row
               for i, row in enumerate(out[rn])]
    out["PS_POOL_BREAKEVEN_M"] = [[row[0]] + [H for _ in row[1:]] for row in out["PS_POOL_BREAKEVEN_M"]]
    for which, prefix, _ in STRIPS:
        rn = range_name(which, prefix)
        cols = strip_columns(cfg)[which]
        hc = {i for i, c in enumerate(cols) if held_strip_col(c)}
        out[rn] = [[H if j in hc else x for j, x in enumerate(row)] for row in out[rn]]


def contract_table():
    """(range name, contract name, grain, python source) for the README and test 9."""
    rows = [(range_name(n, p), n, "s x k", src) for n, p, src in SK]
    rows += [(range_name(n, p), n, "s x k x t", src) for n, p, src in SKT + SKT_SHARE]
    rows += [(range_name(n, p), n, "s x k x target", src) for n, p, src in SKQ]
    rows += [(range_name(n, p), n, "s x q", src) for n, p, src in PER_SCENARIO_Q]
    rows += [(range_name(n, p), n, "s x (class, target)", src) for n, p, src in POOL_BE]
    rows += [(range_name(n, p), n, "s", src) for n, p, src in PER_SCENARIO]
    rows += [(range_name(n, p), f"{n}[grid]", "s x grid", src) for n, p, src in STRIPS]
    rows += [("AWARD_MATRIX", "award_matrix", "s x cell", "ledger.awards")]
    rows += [("STEP_SIZES", "step_sizes", "s x step", "ledger.awards")]
    rows += [(range_name(n, p), n, "s x k", src) for n, p, src in DIST_SK]
    return rows


def python_only_table():
    """(contract name, grain, python source) for figures the workbook does not carry as a range."""
    return [(n, "s x k", src) for n, src in PYTHON_ONLY.items()]


def label_for(name):
    if name in ("p_class_over_cap", "p_class_in_band", "p_class_below_range", "class_mean", "class_lo90",
                "class_hi90", "ntr_gap_to_goal", "margin_t",
                "p_median_t", "p_median_t_rho05", "p_ntr_y1_ge_target", "margin_q_t", "p_pct_q_t",
                "p_pct_q_t_rho05", "p_jd_ntr_ge_goal"):
        return "SHOCK_LABEL"
    if name.startswith("segment") or name == "p_segment_goal":
        return "RESPONSE_LABEL, SEGMENT_SHARE_LABEL"
    if name.startswith("incentive") or name in PARENT_ONLY:
        return "RESPONSE_LABEL"
    return ""


__all__ = ["compute", "dump", "contract_table", "python_only_table", "strip_columns", "strip_rows", "band_keys",
           "range_name", "PYTHON_ONLY", "labels"]
