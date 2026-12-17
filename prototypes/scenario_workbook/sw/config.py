"""Client config loading and validation (spec section 2).

Every client value comes from config/<client>.yaml (spec rule 7). A required value that is missing or null is an
error. The defaults below are product rules stated in the spec, not client values.
"""
import copy

import numpy as np
import yaml

from . import CASES
from . import labels


class ConfigError(ValueError):
    pass


REQUIRED = [
    "client.id", "client.name", "client.vertical", "client.small_cell_policy",
    "cycle.base_cycle", "cycle.plan_cycle", "cycle.history",
    "tuition_by_cohort", "tuition_base", "tuition_rounding_usd",
    "score.measure", "score.bands", "score.pool_threshold", "score.floor",
    "gpa.measure", "gpa.hi_at_or_above", "gpa.classes", "gpa.median_threshold",
    "class.cap", "class.target", "class.what_if",
    "need.total", "need.reference_class",
    "risk.common_shock_sd", "risk.shock_source", "risk.shock_corr_above_below", "risk.sensitivity_slopes",
    "risk.yield_floor", "risk.yield_cap", "risk.yield_shift_grid", "risk.pool_grid", "risk.tuition_grid",
    "pooling_k", "integer_admits", "integer_enrolled", "evidence_tolerance_usd", "segments",
]

# Product defaults stated in the spec (not client values).
DEFAULTS = {
    "unscored_in_median": "excluded",            # [v0.6, B3-3]
    "pooling_min_admits": 30,                     # section 4: pool with at least 30 admits
    "trim": {"protect_segment": "below_threshold", "floor_rate": 0.0, "exempt_cells": []},
    "marginal_admit_yield_slope": 0.0,
    "ntr_target": None,
    "discount_target": None,
    "budget_total": None,
    "budget_basis": "total_aid",                  # [v0.6.2, Q-8e] total aid (merit + need + specialty) or merit
    "merit_actual_by_cohort": None,               # [v0.6.2, Q-8f] optional; feeds the history reconciliation
    "pool_ytd_growth": None,
    "pool_ytd_as_of": None,                       # [v0.6.3, BM-6] date of pool_ytd_growth (display only)
    "tuition_increase_by_year": {},               # [v0.6.3, BM-2] optional when tuition_by_year_usd covers the years
    "tuition_by_year_usd": {},                    # [v0.6.3, BM-2] takes precedence over tuition_increase_by_year
    "ntr_goal_basis": "entering_y1",              # [v0.6.3, BM-4] entering_y1 or all_jd
    "continuing": None,                           # [v0.6.6, BR-4] {paying_count, awards_usd}; required under all_jd
    "client_reported_by_cohort": None,            # [v0.6.6, BR-9] optional client-reported percentiles (report only)
    "mode": "live",                               # live or reproduce (spec section 9); reproduce builds come from
                                                  # sw/reproduce.py, which sets it
    "reproduce": None,                            # reproduce-mode settings (spec section 9; DECISIONS Nov 18)
    "aba_509_by_cohort": None,                    # optional public ABA 509 figures per history cohort (R3-4)
    "hold_position_rows": False,                  # R4-06: true replaces every median and percentile figure on the
                                                  # Summary with labels.HOLD_POSITION (Richmond until OD-14)
}

REPRODUCE_KEYS = {"tuition_increase_pct", "unscored_in_median", "round_apps_after_pool"}
ABA_509_KEYS = ("first_year_class", "without_score", "without_gpa", "score_p25", "score_p50", "score_p75",
                "gpa_p25", "gpa_p50", "gpa_p75")
CLIENT_REPORTED_KEYS = ("score_p10", "score_p25", "score_p50", "score_p75")     # [v0.6.6, BR-9]
CONTINUING_KEYS = ("paying_count", "awards_usd")                                # [v0.6.6, BR-4]

SHOCK_SOURCES = ("illustrative", "public", "client")
PROTECT_SEGMENT = ("below_threshold", "above_floor", "none")     # [v0.6.3, BM-5]
NTR_GOAL_BASES = ("entering_y1", "all_jd")                       # [v0.6.3, BM-4]
SCORE_GROUPS = ("upper", "lower")


def _get(d, dotted):
    cur = d
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None, False
        cur = cur[part]
    return cur, True


def excel_round0(x):
    """Round to a whole number as Excel's and LibreOffice's ROUND(x, 0) do: x taken at 15 significant digits, then half
    away from zero. A value one binary step below a half rounds up (LibreOffice ROUND(2.4999999999999996, 0) = 3, where
    floor(x + 0.5) gives 2); found while exercising the integer-admit branches (Phase 3)."""
    a = np.asarray(x, float)
    x15 = np.vectorize(lambda v: float(f"{v:.15g}") if np.isfinite(v) else v, otypes=[float])(a)
    return np.sign(x15) * np.floor(np.abs(x15) + 0.5)


def round_apps_after_pool(cfg):
    """True when the ledger rounds applications to whole numbers after the pool multiplier: reproduce mode with
    reproduce.round_apps_after_pool set (DECISIONS Nov 18; the fixture's arithmetic). Live mode never rounds them
    (spec section 3)."""
    return cfg.get("mode") == "reproduce" and bool((cfg.get("reproduce") or {}).get("round_apps_after_pool", False))


def round_to(x, unit):
    """Round half up to a multiple of unit, as Excel ROUND(x / unit, 0) x unit does."""
    return unit * float(excel_round0(x / unit))


def load(path, local=None):
    """Load and validate a config; `local` (optional path) is deep-merged over it first [v0.6.6, BR-10]."""
    return validate(merged_raw(path, local))


def merged_raw(path, local=None):
    with open(path) as f:
        raw = yaml.safe_load(f)
    if local is not None:
        check_local_config_path(local)
        with open(local) as f:
            loc = yaml.safe_load(f) or {}
        if not isinstance(loc, dict):
            raise ConfigError("the local config must be a mapping")
        raw = deep_merge(raw, loc)
    return raw


SMALL_CELL_SHOWN = "none"          # [v0.6.8, PP-02] the only small-cell policy the prototype builds


def check_small_cell_policy(raw, missing_ok=True):
    """[v0.6.8, PP-02] The prototype suppresses no small cell: it shows every cell. A config whose
    client.small_cell_policy is anything but 'none' is refused until suppression is built (sw.build and sw.reproduce
    both load through here). Richmond's policy is 'none' (named, authenticated roles; DECISIONS Nov 5); synthetic data
    have no real students. missing_ok=False [v0.6.9, PF-12]: a missing or empty policy is refused here too (the
    reproduce path, before it reads the fixture); the build path leaves it to validate's required-key check."""
    v, _ = _get(raw, "client.small_cell_policy")
    if v is None and missing_ok:
        return
    if v is None or (isinstance(v, str) and not v.strip()):
        raise ConfigError(
            "client.small_cell_policy is missing or empty: set it to 'none' (the prototype shows every cell; "
            "small-cell suppression is not built).")
    if str(v).strip().lower() != SMALL_CELL_SHOWN:
        raise ConfigError(
            f"client.small_cell_policy is {v!r}: small-cell suppression is not built in the prototype, which shows "
            "every cell, so it builds only a config whose policy is 'none'. Material for anyone other than the "
            "client's named roles needs the default rule (suppress cells under 10, with complementary suppression) "
            "applied outside the prototype (methodology section 9).")


def validate(raw):
    """Return a validated copy of a config dict with product defaults filled in."""
    cfg = copy.deepcopy(raw)
    missing = [k for k in REQUIRED if _get(cfg, k)[0] is None and k != "segments"]
    if _get(cfg, "segments")[1] is False:
        missing.append("segments")
    if missing:
        raise ConfigError("missing required config values: " + ", ".join(missing))
    check_small_cell_policy(cfg)

    for k, v in DEFAULTS.items():
        if k not in cfg:
            cfg[k] = copy.deepcopy(v)
    for k, v in DEFAULTS["trim"].items():
        cfg["trim"].setdefault(k, copy.deepcopy(v))
    notes = []

    # cycle
    cyc = cfg["cycle"]
    if cyc["base_cycle"] not in cyc["history"]:
        raise ConfigError("cycle.base_cycle must be one of cycle.history")
    if cyc["base_cycle"] != max(cyc["history"]):
        raise ConfigError("cycle.base_cycle must be the latest history cohort")
    if cyc["plan_cycle"] <= cyc["base_cycle"]:
        raise ConfigError("cycle.plan_cycle must follow cycle.base_cycle")

    # tuition
    tbc = {int(k): float(v) for k, v in cfg["tuition_by_cohort"].items()}
    cfg["tuition_by_cohort"] = tbc
    for y in cyc["history"]:
        if y not in tbc:
            raise ConfigError(f"tuition_by_cohort has no value for history cohort {y}")
    if abs(tbc[cyc["base_cycle"]] - float(cfg["tuition_base"])) > 0.5:
        raise ConfigError("tuition_base must equal tuition_by_cohort at base_cycle")
    cfg["tuition_increase_by_year"] = {int(k): float(v) for k, v in (cfg["tuition_increase_by_year"] or {}).items()
                                       if v is not None}
    # [v0.6.3, BM-2] tuition in dollars by plan year; precedence over the increase for the same year
    tby = {int(k): float(v) for k, v in (cfg["tuition_by_year_usd"] or {}).items() if v is not None}
    unit = float(cfg["tuition_rounding_usd"])
    for y, v in tby.items():
        if y <= cyc["base_cycle"]:
            raise ConfigError(f"tuition_by_year_usd: {y} is not a plan year (after base_cycle)")
        if v <= 0:
            raise ConfigError("tuition_by_year_usd values must be positive")
        if abs(v / unit - round(v / unit)) > 1e-9:
            raise ConfigError(f"tuition_by_year_usd {y}: {v:g} is not a multiple of tuition_rounding_usd ({unit:g}), "
                              "so the implied increase cannot reproduce it")
    cfg["tuition_by_year_usd"] = tby
    if cyc["plan_cycle"] not in cfg["tuition_increase_by_year"] and cyc["plan_cycle"] not in tby:
        raise ConfigError("tuition_increase_by_year (or tuition_by_year_usd) has no value for plan_cycle")

    # score and GPA
    sc = cfg["score"]
    bands = list(sc["bands"])
    if bands != sorted(bands, reverse=True):
        raise ConfigError("score.bands must be ordered lower bounds, descending")
    for key in ("pool_threshold", "floor"):
        if sc[key] not in bands:
            raise ConfigError(f"score.{key} must be one of score.bands")
    _percentile_targets(sc, bands)
    g = cfg["gpa"]
    if list(g["classes"]) != ["hi", "lo", "blank"]:
        raise ConfigError("gpa.classes must be [hi, lo, blank]")
    if abs(float(g["median_threshold"]) - float(g["hi_at_or_above"])) > 1e-9:
        raise ConfigError("gpa.median_threshold must equal gpa.hi_at_or_above (one GPA boundary in the cell schema)")
    if cfg["unscored_in_median"] not in ("excluded", "below"):
        raise ConfigError("unscored_in_median must be 'excluded' or 'below'")
    if cfg["mode"] not in ("live", "reproduce"):
        raise ConfigError("mode must be 'live' or 'reproduce'")
    rp = cfg["reproduce"]
    if rp is not None:
        if not isinstance(rp, dict) or set(rp) - REPRODUCE_KEYS:
            raise ConfigError(f"reproduce: allowed keys are {sorted(REPRODUCE_KEYS)}")
        if rp.get("unscored_in_median") not in (None, "excluded", "below"):
            raise ConfigError("reproduce.unscored_in_median must be 'excluded' or 'below'")
        if not isinstance(rp.get("round_apps_after_pool", False), bool):
            raise ConfigError("reproduce.round_apps_after_pool must be true or false")
    a5 = cfg["aba_509_by_cohort"]
    if a5 is not None:
        out = {}
        for y, row in a5.items():
            if int(y) not in cyc["history"]:
                raise ConfigError(f"aba_509_by_cohort: {y} is not a history cohort")
            if not isinstance(row, dict) or set(row) - set(ABA_509_KEYS):
                raise ConfigError(f"aba_509_by_cohort {y}: allowed keys are {list(ABA_509_KEYS)}")
            out[int(y)] = {k: (None if v is None else float(v)) for k, v in row.items()}
        cfg["aba_509_by_cohort"] = out

    cr = cfg["client_reported_by_cohort"]                     # [v0.6.6, BR-9] report only, like aba_509_by_cohort
    if cr is not None:
        out = {}
        for y, row in cr.items():
            if int(y) not in cyc["history"]:
                raise ConfigError(f"client_reported_by_cohort: {y} is not a history cohort")
            if not isinstance(row, dict) or set(row) - set(CLIENT_REPORTED_KEYS):
                raise ConfigError(f"client_reported_by_cohort {y}: allowed keys are {list(CLIENT_REPORTED_KEYS)}")
            out[int(y)] = {k: (None if v is None else float(v)) for k, v in row.items()}
        cfg["client_reported_by_cohort"] = out

    # class
    cl = cfg["class"]
    cap = float(cl["cap"])
    cl.setdefault("supported_range", [0.7 * cap, cap])
    cl.setdefault("reject_range", [0.6 * cap, 1.1 * cap])
    check_class_target(cfg, cl["target"], cap)
    _class_range(cl)

    # risk
    rk = cfg["risk"]
    if rk["shock_source"] not in SHOCK_SOURCES:
        raise ConfigError(f"risk.shock_source must be one of {SHOCK_SOURCES}")
    if set(rk["sensitivity_slopes"]) != set(CASES):
        raise ConfigError("risk.sensitivity_slopes must give low, middle and high")
    for key in ("yield_floor", "yield_cap"):
        if set(rk[key]) != set(SCORE_GROUPS):
            raise ConfigError(f"risk.{key} must give upper and lower score groups")
    if not 0.0 <= float(rk["shock_corr_above_below"]) <= 1.0:
        raise ConfigError("risk.shock_corr_above_below must lie in [0, 1]")

    # segments [v0.6, B5-1, D13]
    for s in cfg["segments"] or []:
        for key in ("name", "within", "members_label", "share_source"):
            if key not in s or s[key] is None:
                raise ConfigError(f"segment is missing {key}")
        if s["within"].get("residency") not in ("in", "out"):
            raise ConfigError("segment.within.residency must be 'in' or 'out'")
        if s["share_source"] not in ("client_counts", "assumed"):
            raise ConfigError("segment.share_source must be 'client_counts' or 'assumed'")
    cfg["segments"] = cfg["segments"] or []

    # budget basis and reported merit [v0.6.2, Q-8e, Q-8f]
    if cfg["budget_basis"] not in ("total_aid", "merit"):
        raise ConfigError("budget_basis must be 'total_aid' or 'merit'")
    if cfg["merit_actual_by_cohort"] is not None:
        mab = {int(k): float(v) for k, v in cfg["merit_actual_by_cohort"].items() if v is not None}
        for y in mab:
            if y not in cyc["history"]:
                raise ConfigError(f"merit_actual_by_cohort: {y} is not a history cohort")
            if mab[y] <= 0:
                raise ConfigError("merit_actual_by_cohort values must be positive")
        cfg["merit_actual_by_cohort"] = mab

    # trim
    if cfg["trim"]["protect_segment"] not in PROTECT_SEGMENT:
        raise ConfigError(f"trim.protect_segment must be one of {PROTECT_SEGMENT}")

    # NTR goal basis [v0.6.3, BM-4]; continuing revenue derived from two client inputs [v0.6.6, BR-4]
    if cfg["ntr_goal_basis"] not in NTR_GOAL_BASES:
        raise ConfigError(f"ntr_goal_basis must be one of {NTR_GOAL_BASES}")
    if "continuing_ntr_usd" in cfg:
        raise ConfigError("continuing_ntr_usd is no longer accepted: continuing-student revenue is derived from "
                          "continuing.paying_count and continuing.awards_usd (paying count x the scenario's tuition, "
                          "less their awards)")
    cont = cfg["continuing"]
    if cont is not None:
        if not isinstance(cont, dict) or set(cont) - set(CONTINUING_KEYS):
            raise ConfigError(f"continuing: allowed keys are {list(CONTINUING_KEYS)}")
        cont = {k: (None if cont.get(k) is None else float(cont[k])) for k in CONTINUING_KEYS}
        for k, v in cont.items():
            if v is not None and v < 0:
                raise ConfigError(f"continuing.{k} must not be negative")
        cfg["continuing"] = cont
    if cfg["ntr_goal_basis"] == "all_jd" and (cont is None or any(cont[k] is None for k in CONTINUING_KEYS)):
        raise ConfigError("ntr_goal_basis all_jd needs continuing.paying_count and continuing.awards_usd "
                          "(continuing students without a full-tuition award, and their total awards; client-supplied)")

    # pool growth to date [v0.6.3, BM-6]: the as-of date is text on Inputs (ISO date when YAML gives a date)
    if cfg["pool_ytd_as_of"] is not None:
        a = cfg["pool_ytd_as_of"]
        cfg["pool_ytd_as_of"] = a.isoformat() if hasattr(a, "isoformat") else str(a)
    pg = [float(x) for x in cfg["risk"]["pool_grid"]]
    if pg != sorted(pg) or len(set(pg)) != len(pg):
        raise ConfigError("risk.pool_grid must be strictly ascending (the growth-to-date marker reads it in order)")

    if not isinstance(cfg["hold_position_rows"], bool):
        raise ConfigError("hold_position_rows must be true or false")

    if float(cfg["marginal_admit_yield_slope"]) != 0.0:
        notes.append(labels.MARGINAL_ADMIT_NOTE.format(x=cfg["marginal_admit_yield_slope"]))
    cfg["_notes"] = notes
    return cfg


def _percentile_targets(sc, bands):
    """[v0.6.3, BM-1] score.percentile_targets: list of {q, t}; q in (0, 1) with at most two decimals, t a band lower
    bound. The legacy score.median_thresholds [t, ...] loads as {q: 0.5, t} each. median_thresholds is kept as the
    derived list of q = 0.5 thresholds (reproduce mode and the median rows read it). Both may be given only when they
    agree (a validated config carries both, so validation is idempotent). At least one q = 0.5 target is required:
    the Trim threshold is the first one."""
    pts = sc.get("percentile_targets")
    legacy = sc.get("median_thresholds")
    if pts is None and legacy is None:
        raise ConfigError("missing required config values: score.percentile_targets (or the legacy "
                          "score.median_thresholds)")
    if pts is None:
        pts = [{"q": 0.5, "t": t} for t in legacy]
    out = []
    for p in pts:
        if not isinstance(p, dict) or set(p) != {"q", "t"}:
            raise ConfigError("each score.percentile_targets entry is {q, t}")
        q, t = float(p["q"]), p["t"]
        if not 0.0 < q < 1.0:
            raise ConfigError(f"score.percentile_targets: q = {q:g} must lie strictly between 0 and 1")
        if abs(q * 100 - round(q * 100)) > 1e-9:
            raise ConfigError(f"score.percentile_targets: q = {q!r} has more than two decimals")
        if t not in bands:
            raise ConfigError(f"score.percentile_targets: t = {t} must be one of score.bands (a band lower bound)")
        out.append({"q": round(q, 2), "t": t})
    keys = [(p["q"], p["t"]) for p in out]
    if len(set(keys)) != len(keys):
        raise ConfigError("score.percentile_targets lists a target twice")
    med = [p["t"] for p in out if p["q"] == 0.5]
    if not med:
        raise ConfigError("score.percentile_targets needs at least one q = 0.5 target (the median; the Trim order's "
                          "threshold is the first one)")
    if legacy is not None and list(legacy) != med:
        raise ConfigError("score.median_thresholds and score.percentile_targets disagree; give percentile_targets "
                          "only (median_thresholds is derived from its q = 0.5 targets)")
    sc["percentile_targets"] = out
    sc["median_thresholds"] = med


def pct_lattice_n(q):
    """Denominator n of q = m/n in lowest terms (q has at most two decimals, so n divides 100): the smallest divisor
    k of 100 with q x k a whole number. The continuity correction is 1/(2n) [v0.6.3, BM-1]."""
    for k in (1, 2, 4, 5, 10, 20, 25, 50, 100):
        if abs(q * k - round(q * k)) < 1e-9:
            return k
    raise ConfigError(f"q = {q!r} has more than two decimals")


def ntr_target_effective(cfg, tuition, target=None):
    """The target every ntr_target figure reads [v0.6.3, BM-4]: ntr_target under entering_y1; under all_jd (ntr_target
    is the total JD goal) ntr_target less continuing-student net tuition at the scenario's plan-year tuition
    [v0.6.6, BR-4]. None when no target is set."""
    target = cfg.get("ntr_target") if target is None else target
    if target is None:
        return None
    if cfg.get("ntr_goal_basis", "entering_y1") == "all_jd":
        return float(target) - continuing_ntr(cfg, tuition)
    return float(target)


def check_class_target(cfg, target, cap):
    """Validate a class target under a hard cap (spec section 2). Returns a notice string or None; raises on reject."""
    cl = cfg["class"]
    target = float(target)
    cap = float(cap)
    if target > cap:
        raise ConfigError(f"class target {target:g} exceeds the cap {cap:g}")
    rlo, rhi = cl.get("reject_range", [0.6 * cap, 1.1 * cap])
    if not rlo <= target <= rhi:
        raise ConfigError(f"class target {target:g} is outside the reject range ({rlo:g} to {rhi:g})")
    slo, shi = cl.get("supported_range", [0.7 * cap, cap])
    if not slo <= target <= shi:
        return labels.CLASS_TARGET_NOTICE.format(target=f"{target:g}", lo=f"{slo:g}", hi=f"{shi:g}")
    return None


def _class_range(cl):
    """[v0.6.6, BR-1] class.range [lo, hi], the client's acceptable class; a legacy class.band loads as [target - band,
    target + band]. lo <= target <= hi <= cap. Optional class.plausible_range [lo, hi] (display text only; N7): lo < hi.
    """
    if "range" in cl and cl["range"] is not None:
        if "band" in cl and cl["band"] is not None:
            raise ConfigError("give class.range or the legacy class.band, not both")
        rg = cl["range"]
    elif cl.get("band") is not None:
        t, b = float(cl["target"]), float(cl["band"])
        rg = [t - b, t + b]
    else:
        raise ConfigError("missing required config values: class.range (or the legacy class.band)")
    cl.pop("band", None)
    if not isinstance(rg, (list, tuple)) or len(rg) != 2:
        raise ConfigError("class.range must be [lo, hi]")
    lo, hi = float(rg[0]), float(rg[1])
    if not lo <= float(cl["target"]) <= hi <= float(cl["cap"]):
        raise ConfigError(f"class.range [{lo:g}, {hi:g}]: needs lo <= class.target ({float(cl['target']):g}) <= hi <= "
                          f"class.cap ({float(cl['cap']):g})")
    cl["range"] = [lo, hi]
    pr = cl.get("plausible_range")
    if pr is not None:
        if not isinstance(pr, (list, tuple)) or len(pr) != 2 or not float(pr[0]) < float(pr[1]):
            raise ConfigError("class.plausible_range must be [lo, hi] with lo < hi (display only)")
        cl["plausible_range"] = [float(pr[0]), float(pr[1])]
    else:
        cl["plausible_range"] = None


def class_range(cfg):
    """(lo, hi) of class.range [v0.6.6, BR-1]."""
    lo, hi = cfg["class"]["range"]
    return float(lo), float(hi)


def scenario_class_range(cfg, scen):
    """[PD-1.1, C2] (lo, hi): the scenario's own acceptable class range (scenario field class_range, inherited from its
    parent; Baseline takes class.range), else class.range. Read by the chances within and below the range only; the
    trim target is not affected."""
    lo, hi = getattr(scen, "class_range_lo", None), getattr(scen, "class_range_hi", None)
    if lo is None or hi is None:
        return class_range(cfg)
    return float(lo), float(hi)


def check_class_range(cfg, lo, hi, target, cap=None):
    """[PD-1.1, C2, PD1-03] The Checks verdict on a scenario's acceptable class range: "OK", or the first of: the low
    end above the high end; an end outside class.supported_range; [v0.6.7, C7] the high end above the scenario's class
    cap (when cap is given); the class target outside the range. The workbook's Checks row computes the same from the
    live What-If cells."""
    slo, shi = cfg["class"].get("supported_range", [0.7 * float(cfg["class"]["cap"]), float(cfg["class"]["cap"])])
    lo, hi, target = float(lo), float(hi), float(target)
    if lo > hi:
        return RANGE_CHECK_ORDER
    if lo < float(slo) or hi > float(shi):
        return RANGE_CHECK_SUPPORTED.format(lo=f"{float(slo):g}", hi=f"{float(shi):g}")
    if cap is not None and hi > float(cap):
        return RANGE_CHECK_CAP
    if not lo <= target <= hi:
        return RANGE_CHECK_TARGET
    return "OK"


RANGE_CHECK_ORDER = labels.RANGE_CHECK_ORDER               # the texts live in sw/labels.py (spec 0F, PP-11)
RANGE_CHECK_SUPPORTED = labels.RANGE_CHECK_SUPPORTED
RANGE_CHECK_TARGET = labels.RANGE_CHECK_TARGET
RANGE_CHECK_CAP = labels.RANGE_CHECK_CAP                                             # [v0.6.7, C7]


def continuing_ntr(cfg, tuition):
    """[v0.6.6, BR-4] Continuing-student net tuition at plan-year tuition T: paying_count x T - awards_usd (continuing
    students with a full-tuition award contribute zero at any tuition). None unless ntr_goal_basis is all_jd."""
    if cfg.get("ntr_goal_basis", "entering_y1") != "all_jd":
        return None
    c = cfg["continuing"]
    return float(c["paying_count"]) * float(tuition) - float(c["awards_usd"])


def repo_root(start=None):
    """The git repository that holds the prototype (the nearest directory up from `start` with a .git entry), or
    None."""
    import os
    d = os.path.realpath(start or os.path.dirname(os.path.abspath(__file__)))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def _fold(p):
    """A resolved path in the form compared by the refusal: Unicode NFC, case-folded (macOS volumes are
    case-insensitive and normalization-insensitive by default) [PD-1.1, PD1-02]."""
    import unicodedata
    return unicodedata.normalize("NFC", p).casefold()


def inside_repo(path):
    """True when `path` lies inside the repository [v0.6.6, BR-10]: compared after resolving links, case-insensitively,
    so a path spelled in another letter case is refused too [PD-1.1, PD1-02]."""
    import os
    root = repo_root()
    if root is None:
        return False
    p = _fold(os.path.realpath(os.path.abspath(os.path.expanduser(path))))
    r = _fold(os.path.realpath(root))
    return p == r or p.startswith(r + os.sep)


def check_local_config_path(path):
    """[v0.6.6, BR-10] A local config holds values taken from client files; it must live outside the repository."""
    if inside_repo(path):
        raise ConfigError(f"--config-local {path}: the local config must be outside the repository (client values "
                          "never enter git)")


def deep_merge(base, local):
    """[v0.6.6, BR-10] local over base: mappings merge key by key; lists and scalars replace."""
    out = copy.deepcopy(base)
    for k, v in (local or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def plan_increase_pct(cfg, plan_year):
    """Cumulative tuition increase (percent) from base_cycle to plan_year from tuition_increase_by_year.

    [v0.6.3, BM-2] A year in tuition_by_year_usd takes precedence: the factor relative to tuition_base becomes
    tuition_by_year_usd / tuition_base there, so the implied increase 100 x (tuition_by_year_usd / tuition_base - 1)
    is stored unrounded and round_to(tuition_base x (1 + p), tuition_rounding_usd) returns the dollar figure.

    R4-14: the factor starts at the last year up to plan_year with a dollar figure (it resets the factor), so years
    before it need no increase."""
    base = cfg["cycle"]["base_cycle"]
    usd = cfg.get("tuition_by_year_usd") or {}
    start = max([y for y in usd if base < y <= plan_year], default=base)
    f = usd[start] / float(cfg["tuition_base"]) if start in usd else 1.0
    for y in range(start + 1, plan_year + 1):
        if y in usd:
            f = usd[y] / float(cfg["tuition_base"])
            continue
        if y not in cfg["tuition_increase_by_year"]:
            raise ConfigError(f"tuition_increase_by_year has no value for {y} (each year from base_cycle to the plan "
                              "year needs an increase, unless a later year up to the plan year has tuition_by_year_usd)")
        f *= 1.0 + cfg["tuition_increase_by_year"][y] / 100.0
    return 100.0 * (f - 1.0)


def scenario_tuition(cfg, increase_pct):
    """tuition_s = round_to(tuition_base x (1 + p_s), tuition_rounding_usd)."""
    return float(round_to(float(cfg["tuition_base"]) * (1.0 + increase_pct / 100.0), cfg["tuition_rounding_usd"]))


def segment_def(cfg, name):
    for s in cfg["segments"]:
        if s["name"] == name:
            return s
    raise ConfigError(f"segment {name!r} is not configured")
