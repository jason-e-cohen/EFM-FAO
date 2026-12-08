"""Reference ledger and KPIs (spec section 3). Python is the definition; the workbook mirrors it.

Metric names follow methodology Appendix F (`ntr_y1`, `discount_entering_y1`, ...). Ratios are ratios of expected
values, E[X] / E[Y], everywhere [v0.6, B3-5].
"""
import copy
import math
from dataclasses import dataclass, field, fields, replace

import numpy as np

from . import CASES
from . import labels
from . import response
from .config import (ConfigError, check_class_target, excel_round0, plan_increase_pct, round_apps_after_pool,
                     scenario_tuition, segment_def)

# Levers that must equal the parent's for the incentive decomposition to be valid (section 3, incentive block).
VALIDITY_FIELDS = (
    "pool_multiplier", "specialty_usd", "need_total", "tuition_increase_pct", "award_scale_with_tuition",
    "class_target", "class_cap", "segment_pool_lift_pct", "yield_shift_pts", "yield_shift_pts_in",
    "yield_shift_pts_out", "yield_shift_pts_segment", "plan_year", "segment",
)
BONUS_SCOPES = ("residency_out", "segment", "none")
SEGMENT_APPROX_BELOW = 30          # segment "approximate" flag below this expected count [v0.6.1, OP-3]


def xround(x):
    """Round half up as Excel ROUND(x, 0) does (config.excel_round0: 15 significant digits first)."""
    return excel_round0(x)


@dataclass
class Scenario:
    name: str
    parent: str | None
    admit_rate: np.ndarray
    award_usd: np.ndarray            # lever dollars (base-cycle dollars when awards scale with tuition)
    full_tuition: np.ndarray         # full-tuition rung: the award equals tuition_s whatever tuition_s is
    tuition_increase_pct: float
    class_target: float
    class_cap: float
    plan_year: int
    class_range_lo: float | None = None   # [PD-1.1, C2] the scenario's acceptable class range (scenario file:
    class_range_hi: float | None = None   # class_range: [lo, hi]); inherited; Baseline takes class.range
    description: str = ""
    pool_multiplier: float = 1.0
    specialty_usd: float = 0.0
    need_total: float | None = None
    award_scale_with_tuition: bool = False
    bonus_usd: float = 0.0
    bonus_scope: str = "residency_out"
    bonus_min_score: float | None = None
    segment: str | None = None       # active segment (at most one per scenario)
    segment_pool_lift_pct: float = 0.0
    segment_goal: float | None = None
    yield_shift_pts: float = 0.0
    yield_shift_pts_in: float | None = None
    yield_shift_pts_out: float | None = None
    yield_shift_pts_segment: float | None = None
    discount_target: float | None = None
    bonus_pool_usd: float | None = None   # informational: "bonus implied by a dollar pool" [v0.6.2, Q-8d]
    # Reproduce mode (spec section 9): loaded values that replace the response yield (every case) and the tuition
    # formula while cfg["mode"] is "reproduce". Set only by sw/reproduce.py; a scenario file cannot set them.
    yield_loaded: np.ndarray | None = None
    tuition_loaded_usd: float | None = None
    notices: list = field(default_factory=list)


@dataclass
class LedgerCase:
    scenario: Scenario
    case: str
    tuition: float
    p: float
    need_rate: float
    specialty: float
    in_segment: np.ndarray
    upper: np.ndarray
    eligible: np.ndarray
    apps: np.ndarray
    rate: np.ndarray
    admits: np.ndarray
    award_base: np.ndarray
    incentive: np.ndarray
    award: np.ndarray
    shift: np.ndarray
    yld: np.ndarray
    mu: np.ndarray                   # admits x yield (expected, unrounded): the risk functions use it
    enrolled: np.ndarray             # mu, rounded when integer_enrolled
    yfloor: np.ndarray
    ycap: np.ndarray
    cells: object
    cfg: dict
    need_lump: float = 0.0           # need_total's departure from need.total, a fixed amount (B5; R4-07)

    @property
    def ntr_const(self):
        """Constant subtracted from sum_c w_c e_c to give ntr_y1: specialty, plus the need departure (R4-07)."""
        return self.specialty + self.need_lump

    @property
    def w(self):
        """NTR weight per enrollee: tuition - award - need_rate (section 5)."""
        return self.tuition - self.award - self.need_rate

    @property
    def class_n(self):
        return float(self.enrolled.sum())


def active_segment(cfg, scen):
    if scen.segment is not None:
        segment_def(cfg, scen.segment)
        return scen.segment
    if len(cfg["segments"]) == 1:
        return cfg["segments"][0]["name"]
    if len(cfg["segments"]) > 1:
        raise ConfigError("more than one segment is configured; the scenario must name its active segment")
    return None


def segment_mask(cells, cfg, scen):
    name = active_segment(cfg, scen)
    if name is None:
        return np.zeros(cells.n, dtype=bool)
    return cells.segment == name


def baseline(cells, cfg, name="Baseline", segment=None):
    """Scenario 0: admit rate and award from the latest cohort, tuition at the plan year, yield from the response base.

    full_tuition is true where the latest-cohort award is at or above base-cycle tuition [v0.6.1, OP-1]. `segment`
    names the active segment; it defaults to the only configured segment and is an error when several are configured
    and none is named [v0.6.1, OP-5]. The resolved name is stored, so children inherit it.
    """
    j = cells.col(cfg["cycle"]["base_cycle"])
    apps = cells.apps[:, j]
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = np.where(apps > 0, cells.admits[:, j] / np.where(apps > 0, apps, 1.0), 0.0)
    award = cells.award[:, j].astype(float).copy()
    full = award >= float(cfg["tuition_base"]) - 1e-6
    plan_year = cfg["cycle"]["plan_cycle"]
    scen = Scenario(
        name=name, parent=None, admit_rate=rate, award_usd=award, full_tuition=full,
        tuition_increase_pct=plan_increase_pct(cfg, plan_year), class_target=float(cfg["class"]["target"]),
        class_cap=float(cfg["class"]["cap"]), plan_year=plan_year,
        class_range_lo=float(cfg["class"]["range"][0]), class_range_hi=float(cfg["class"]["range"][1]),
        need_total=float(cfg["need"]["total"]), discount_target=cfg.get("discount_target"), segment=segment,
    )
    scen.segment = active_segment(cfg, scen)
    _validate_scenario(cells, cfg, scen)
    return scen


def derive(parent, name, cfg, cells, admit_rate=None, award=None, full_tuition=None, **changes):
    """Child scenario: copies the parent's levers and applies changes.

    admit_rate, award, full_tuition: mappings cell_id -> value (overrides relative to the parent); full columns are
    materialized. full_tuition is a per-cell flag inherited from the parent unless overridden here; an award override
    does not change it [v0.6.1, OP-1]. While the flag is set, award_base equals tuition_s and the award lever is not
    read (section 3, step 4).
    """
    unknown = set(changes) - {f.name for f in fields(Scenario)}
    if unknown:
        raise ConfigError(f"unknown scenario fields: {sorted(unknown)}")
    child = replace(parent, name=name, parent=parent.name, admit_rate=parent.admit_rate.copy(),
                    award_usd=parent.award_usd.copy(), full_tuition=parent.full_tuition.copy(),
                    notices=[], **changes)
    if admit_rate:
        for cid, r in admit_rate.items():
            child.admit_rate[cells.index(cid)] = float(r)
    if award:
        for cid, a in award.items():
            child.award_usd[cells.index(cid)] = float(a)
    if full_tuition:
        for cid, flag in full_tuition.items():
            child.full_tuition[cells.index(cid)] = bool(flag)
    child.segment = active_segment(cfg, child)
    _validate_scenario(cells, cfg, child)
    return child


def full_tuition_conflicts(cells, cfg, scen, parent=None):
    """Cells where an award is entered on a full-tuition cell [v0.6.1, P1.1-1]: the flag is set and award_usd differs
    from the value the cell inherits (the parent's award_usd; for Baseline, the latest-cohort award). The entered
    award is ignored while the flag is set; the Checks sheet lists these cells. Returns a boolean array."""
    if parent is None:
        ref = cells.award[:, cells.col(cfg["cycle"]["base_cycle"])]
    else:
        ref = parent.award_usd
    return np.asarray(scen.full_tuition, bool) & (np.asarray(scen.award_usd, float) != np.asarray(ref, float))


def award_changes(cells, cfg, scen, parent=None):
    """Award edits relative to the parent [v0.6.2, P2-03, Q-4]. Returns (changed, ignored), boolean arrays.

    ignored: award entries on full-tuition cells (full_tuition_conflicts); they change nothing and are counted
    separately. changed: the flag differs from the parent's, or award_usd differs on a cell without the flag. Baseline
    (no parent) has no changes; its ignored entries are judged against the latest-cohort award."""
    ignored = full_tuition_conflicts(cells, cfg, scen, parent)
    if parent is None:
        return np.zeros(cells.n, dtype=bool), ignored
    ft = np.asarray(scen.full_tuition, bool)
    changed = (ft != np.asarray(parent.full_tuition, bool)) | ((scen.award_usd != parent.award_usd) & ~ft)
    return changed, ignored


def history_reconciliation(cells, cfg):
    """Grid-implied merit (sum of enrolled x award over cells) against `merit_actual_by_cohort`, per history cohort
    [v0.6.2, Q-8f]. Returns a list of dicts (cohort, implied, actual, gap); actual and gap are None when not given."""
    act = cfg.get("merit_actual_by_cohort") or {}
    out = []
    for j, y in enumerate(cells.cohorts):
        implied = float((cells.enrolled[:, j] * cells.award[:, j]).sum())
        a = act.get(int(y))
        out.append({"cohort": int(y), "implied": implied, "actual": None if a is None else float(a),
                    "gap": None if a is None else (implied - float(a)) / float(a)})
    return out


ABA509_COUNTS = (("first_year_class", "first-year class"), ("without_score", "without a score"),
                 ("without_gpa", "without a GPA"))
ABA509_QUANTILES = ((0.25, "p25", "25th"), (0.50, "p50", "50th"), (0.75, "p75", "75th"))


def _band_range(lows, counts, q):
    """Bands (lower bounds ascending, enrolled counts) that can hold the q-th percentile of these enrollees: band k
    when the count below it is at most q x N and the count up to its top is at least q x N. Returns (lo index, hi
    index) of the bands, or None when no one is counted."""
    n = float(sum(counts))
    if n <= 0:
        return None
    qn = q * n
    below, ks = 0.0, []
    for k, c in enumerate(counts):
        if c > 0 and below <= qn + 1e-9 and below + c >= qn - 1e-9:
            ks.append(k)
        below += c
    return (min(ks), max(ks)) if ks else None


def _range_text(lows, k0, k1, measure_fmt):
    lo = lows[k0]
    hi = lows[k1 + 1] if k1 + 1 < len(lows) else None
    if k0 == 0 and lo <= 0:
        return f"below {measure_fmt(hi)}" if hi is not None else "any"
    return f"{measure_fmt(lo)}+" if hi is None else f"{measure_fmt(lo)} to below {measure_fmt(hi)}"


def aba509_reconciliation(cells, cfg):
    """History 509 reconciliation (R3-4; report only, never asserted): per history cohort, the cell data against the
    client's public ABA 509 figures (`aba_509_by_cohort`, optional). Counts: first-year class (all enrolled), enrolled
    without a score (unscored cells) and without a GPA (blank-GPA cells); each "agrees" or "differs". Quartiles: the
    range of values the band shares allow for the 25th, 50th and 75th percentile of enrollees with a score (with a
    GPA), the ABA 509 basis (unscored excluded); a published figure inside that range is "consistent". Returns a list
    of dicts (cohort, rows, summary), each row (key, label, cells, aba, verdict)."""
    a5 = cfg.get("aba_509_by_cohort") or {}
    sb = sorted(float(b) for b in cfg["score"]["bands"])
    h = float(cfg["gpa"]["hi_at_or_above"])
    out = []
    for j, y in enumerate(cells.cohorts):
        e = cells.enrolled[:, j]
        fig = a5.get(int(y)) or {}
        grid = {"first_year_class": float(e.sum()), "without_score": float(e[~cells.scored].sum()),
                "without_gpa": float(e[cells.gpa_class == "blank"].sum())}
        rows = []
        for key, lab in ABA509_COUNTS:
            v = fig.get(key)
            verdict = labels.ABA509_NOT_GIVEN if v is None else (
                labels.ABA509_AGREES if abs(grid[key] - v) < 1e-6 else labels.ABA509_DIFFERS)
            rows.append({"key": key, "label": lab, "cells": grid[key], "aba": v, "verdict": verdict})
        sc = cells.score_lo
        score_counts = [float(e[cells.scored & (sc == b)].sum()) for b in sb]
        gpa_counts = [float(e[cells.gpa_class == "lo"].sum()), float(e[cells.gpa_class == "hi"].sum())]
        for meas, lows, counts, fmt, name in (
                ("score", sb, score_counts, lambda x: f"{x:g}", cfg["score"]["measure"]),
                ("gpa", [0.0, h], gpa_counts, lambda x: f"{x:.2f}", cfg["gpa"]["measure"])):
            for q, key, qlab in ABA509_QUANTILES:
                v = fig.get(f"{meas}_{key}")
                kk = _band_range(lows, counts, q)
                txt = "" if kk is None else _range_text(lows, kk[0], kk[1], fmt)
                if v is None or kk is None:
                    verdict = labels.ABA509_NOT_GIVEN
                else:
                    top = lows[kk[1] + 1] if kk[1] + 1 < len(lows) else float("inf")
                    ok = (lows[kk[0]] <= v < top) or (kk[0] == 0 and v < top)
                    verdict = labels.ABA509_CONSISTENT if ok else labels.ABA509_INCONSISTENT
                rows.append({"key": f"{meas}_{key}", "label": f"{name} {qlab} percentile", "cells": txt, "aba": v,
                             "verdict": verdict})
        given = [r for r in rows if r["verdict"] != labels.ABA509_NOT_GIVEN]
        bad = [r for r in given if r["verdict"] in (labels.ABA509_DIFFERS, labels.ABA509_INCONSISTENT)]
        summary = (labels.ABA509_NOT_RUN.format(y=int(y)) if not given else labels.ABA509_ALL_AGREE if not bad else
                   labels.ABA509_SOME_DIFFER.format(k=len(bad), n=len(given)))
        out.append({"cohort": int(y), "rows": rows, "summary": summary})
    return out


CLIENT_REPORTED_QUANTILES = ((0.10, "p10", "10th"), (0.25, "p25", "25th"), (0.50, "p50", "50th"),
                             (0.75, "p75", "75th"))


def client_reported_reconciliation(cells, cfg):
    """[v0.6.6, BR-9] Client-reported score percentiles (`client_reported_by_cohort`: score_p10, p25, p50, p75, any
    subset; labeled "client-reported (preliminary)") against the history cell data, as the 509 quartile rows are
    checked: the range of band values the band shares allow for the q-th percentile of enrollees with a score; a reported
    figure inside it is "consistent". Report only, never asserted. Returns a list of dicts (cohort, rows, summary) for
    every history cohort; a cohort with no figures reads "not run"."""
    cr = cfg.get("client_reported_by_cohort") or {}
    sb = sorted(float(b) for b in cfg["score"]["bands"])
    name = cfg["score"]["measure"]
    out = []
    for j, y in enumerate(cells.cohorts):
        e = cells.enrolled[:, j]
        fig = cr.get(int(y)) or {}
        sc = cells.score_lo
        counts = [float(e[cells.scored & (sc == b)].sum()) for b in sb]
        rows = []
        for q, key, qlab in CLIENT_REPORTED_QUANTILES:
            v = fig.get(f"score_{key}")
            kk = _band_range(sb, counts, q)
            txt = "" if kk is None else _range_text(sb, kk[0], kk[1], lambda x: f"{x:g}")
            if v is None or kk is None:
                verdict = labels.ABA509_NOT_GIVEN
            else:
                top = sb[kk[1] + 1] if kk[1] + 1 < len(sb) else float("inf")
                ok = (sb[kk[0]] <= v < top) or (kk[0] == 0 and v < top)
                verdict = labels.ABA509_CONSISTENT if ok else labels.ABA509_INCONSISTENT
            rows.append({"key": f"score_{key}", "label": f"{name} {qlab} percentile, {labels.CLIENT_REPORTED_TAG}",
                         "cells": txt, "reported": v, "verdict": verdict})
        given = [r for r in rows if r["verdict"] != labels.ABA509_NOT_GIVEN]
        bad = [r for r in given if r["verdict"] == labels.ABA509_INCONSISTENT]
        summary = (labels.CLIENT_REPORTED_NOT_RUN.format(y=int(y)) if not given else
                   labels.CLIENT_REPORTED_ALL_AGREE if not bad else
                   labels.CLIENT_REPORTED_SOME_DIFFER.format(k=len(bad), n=len(given)))
        out.append({"cohort": int(y), "rows": rows, "summary": summary})
    return out


def with_rates(scen, rates, name=None):
    """Copy of a scenario with a full admit-rate column (used by the shrink path)."""
    s = copy.copy(scen)
    s.admit_rate = np.asarray(rates, float).copy()
    if name:
        s.name = name
    return s


def _validate_scenario(cells, cfg, scen):
    if scen.bonus_scope not in BONUS_SCOPES:
        raise ConfigError(f"bonus_scope must be one of {BONUS_SCOPES}")
    if ((scen.admit_rate < 0) | (scen.admit_rate > 1)).any():
        raise ConfigError(f"{scen.name}: admit rates must lie in [0, 1]")
    if (scen.award_usd < 0).any():
        raise ConfigError(f"{scen.name}: awards must be non-negative")
    notice = check_class_target(cfg, scen.class_target, scen.class_cap)
    if notice:
        scen.notices.append(notice)
    seg = segment_mask(cells, cfg, scen)
    if scen.bonus_scope == "segment" and not seg.any():
        if scen.bonus_usd > 0 or scen.segment_pool_lift_pct != 0 or scen.segment_goal is not None:
            raise ConfigError(f"{scen.name}: bonus scope 'segment' with no segment cells in the data")


def _shift(cells, scen, in_seg):
    out = np.full(cells.n, float(scen.yield_shift_pts))
    for res, val in (("in", scen.yield_shift_pts_in), ("out", scen.yield_shift_pts_out)):
        if val is not None:
            out[cells.residency == res] = float(val)
    if scen.yield_shift_pts_segment is not None:
        out[in_seg] = float(scen.yield_shift_pts_segment)
    return out


def eligibility(cells, scen, in_seg):
    if scen.bonus_scope == "residency_out":
        el = cells.residency == "out"
    elif scen.bonus_scope == "segment":
        el = in_seg.copy()
    else:
        el = np.zeros(cells.n, dtype=bool)
    if scen.bonus_min_score is not None:
        with np.errstate(invalid="ignore"):
            el = el & np.where(np.isnan(cells.score_lo), False, cells.score_lo >= scen.bonus_min_score)
    return el.astype(bool)


def resolve_awards(scen, tuition, p, eligible):
    """Section 3, step 4. Returns (award_base, award)."""
    lever = scen.award_usd * (1.0 + p) if scen.award_scale_with_tuition else scen.award_usd
    base = np.where(scen.full_tuition, tuition, lever)
    base = np.minimum(base, tuition)
    award = np.minimum(base + scen.bonus_usd * eligible, tuition)
    return base, award


def reproducing(cfg, scen):
    """True when the ledger takes the scenario's loaded yields and tuition (reproduce mode, spec section 9)."""
    if cfg.get("mode", "live") != "reproduce":
        return False
    if scen.yield_loaded is None or scen.tuition_loaded_usd is None:
        raise ConfigError(f"{scen.name}: reproduce mode needs loaded yields and tuition for every scenario")
    return True


def evaluate(cells, cfg, scen, base, case):
    """One scenario, one case. Section 3, steps 1 to 6."""
    if case not in CASES:
        raise ValueError(case)
    j = cells.col(cfg["cycle"]["base_cycle"])
    p = scen.tuition_increase_pct / 100.0
    rep = reproducing(cfg, scen)
    tuition = float(scen.tuition_loaded_usd) if rep else scenario_tuition(cfg, scen.tuition_increase_pct)
    upper = response.score_group_upper(cells, cfg)
    in_seg = segment_mask(cells, cfg, scen)
    # 2. applications
    pool = np.where(upper, scen.pool_multiplier, 1.0)
    apps = cells.apps[:, j] * pool * (1.0 + (scen.segment_pool_lift_pct / 100.0) * in_seg)
    if rep and round_apps_after_pool(cfg):
        # reproduce mode only: whole applications after the pool multiplier, as the fixture computes them
        apps = xround(apps)
    # 3. admits
    admits = apps * scen.admit_rate
    if cfg["integer_admits"]:
        admits = xround(admits)
    # 4. awards
    elig = eligibility(cells, scen, in_seg)
    award_base, award = resolve_awards(scen, tuition, p, elig)
    incentive = award - award_base
    # 5. yield
    shift = _shift(cells, scen, in_seg)
    if rep:
        # Reproduce mode: the loaded yield, as entered; the response, the shift, the floor and the cap do not apply
        yld = np.asarray(scen.yield_loaded, float).copy()
    else:
        yld = np.clip(response.yield_at(base, award, case) + shift / 100.0, base.floor, base.cap)
    # 6. enrolled
    mu = admits * yld
    enrolled = xround(mu) if cfg["integer_enrolled"] else mu.copy()
    need_total = cfg["need"]["total"] if scen.need_total is None else scen.need_total
    # R4-07 (DECISIONS Nov 19): need.total scales with class (the rate per enrollee); a scenario's departure from
    # need.total is a fixed dollar amount, in live and reproduce modes (OD-16)
    need_rate = float(cfg["need"]["total"]) / float(cfg["need"]["reference_class"])
    need_lump = float(need_total) - float(cfg["need"]["total"])
    if rep:
        # Reproduce mode (spec section 0A item B5): the need rate rounded to whole dollars per enrollee, as the file
        # computes it
        need_rate = float(xround(float(cfg["need"]["total"]) / float(cfg["need"]["reference_class"])))
    return LedgerCase(
        scenario=scen, case=case, tuition=tuition, p=p, need_rate=need_rate, specialty=float(scen.specialty_usd),
        in_segment=in_seg, upper=upper, eligible=elig, apps=apps, rate=scen.admit_rate.copy(), admits=admits,
        award_base=award_base, incentive=incentive, award=award, shift=shift, yld=yld, mu=mu, enrolled=enrolled,
        yfloor=base.floor, ycap=base.cap, cells=cells, cfg=cfg, need_lump=need_lump,
    )


def evaluate_all(cells, cfg, scen, base):
    return {k: evaluate(cells, cfg, scen, base, k) for k in CASES}


# ---------------------------------------------------------------------------------------------------------------
# Outputs (interface contract names, spec section 15 item 11)

def money(lc):
    """Steps 7 and 8: gross_y1, merit, need, specialty, aid, ntr_y1, discount_entering_y1, avg_aid."""
    e = lc.enrolled
    cls = float(e.sum())
    merit = float((e * lc.award).sum())
    need = lc.need_rate * cls + lc.need_lump
    gross = cls * lc.tuition
    aid = merit + need + lc.specialty
    return {
        "class_n": cls,
        "gross_y1": gross,
        "merit": merit,
        "incentive_cost": float((e * lc.incentive).sum()),
        "need": need,
        "need_rate": lc.need_rate,
        "specialty": lc.specialty,
        "aid": aid,
        "ntr_y1": gross - aid,
        "discount_entering_y1": aid / gross if gross > 0 else 0.0,
        "avg_aid": aid / cls if cls > 0 else 0.0,
        "tuition": lc.tuition,
        "labels": [labels.RESPONSE_LABEL],
    }


def score_thresholds(cfg):
    sc = cfg["score"]
    return sorted(set(sc["median_thresholds"]) | {sc["pool_threshold"], sc["floor"]}, reverse=True)


def kpis(lc):
    """KPIs per scenario and case (section 3). Counts use enrolled; shares are ratios of expected values."""
    cells, cfg = lc.cells, lc.cfg
    e = lc.enrolled
    s = cells.score_lo
    scored = ~np.isnan(s)
    e_scored = float(e[scored].sum())
    out = {
        "class_n": float(e.sum()),
        "apps_total": float(lc.apps.sum()),
        "apps_in": float(lc.apps[cells.residency == "in"].sum()),
        "apps_out": float(lc.apps[cells.residency == "out"].sum()),
        "admits_total": float(lc.admits.sum()),
        "admits_in": float(lc.admits[cells.residency == "in"].sum()),
        "admits_out": float(lc.admits[cells.residency == "out"].sum()),
        "enrolled_at_or_above": {},
        "share_at_or_above_t": {},
        "unscored_count": float(e[~scored].sum()),
        "gpa_blank_count": float(e[cells.gpa_class == "blank"].sum()),
        "enrolled_gpa_hi": float(e[cells.gpa_class == "hi"].sum()),
    }
    with np.errstate(invalid="ignore"):
        for t in score_thresholds(cfg):
            at = float(e[scored & (s >= t)].sum())
            out["enrolled_at_or_above"][t] = at
            out["share_at_or_above_t"][t] = at / e_scored if e_scored > 0 else 0.0
        out["enrolled_below_floor"] = float(e[scored & (s < cfg["score"]["floor"])].sum())
    cls = out["class_n"]
    # [v0.6.6, BR-6] projected admit rate: Total projected admits / Total projected applications, all cells (a ratio of
    # expected values; methodology Appendix F item 28); a readout, not a constraint
    out["admit_rate_projected"] = out["admits_total"] / out["apps_total"] if out["apps_total"] > 0 else 0.0
    out["full_tuition_n"] = float(e[lc.award >= lc.tuition - 1e-6].sum())
    out["no_merit_award_n"] = float(e[lc.award <= 1e-9].sum())
    out["barbell"] = (out["full_tuition_n"] + out["no_merit_award_n"]) / cls if cls > 0 else 0.0
    out["top_quartile_merit_share"] = top_quartile_merit(lc)["top_quartile_merit_share"]
    return out


GPA_POSITION = ("hi", "lo", "blank")


def position_groups(cells):
    """Academic positions for the Distribution sheet (spec section 6), highest first: scored cells by score_lo
    descending, then GPA class (hi, lo, blank); unscored cells last, by GPA class. Cells that share a position (different
    residency or segment) form one group. Returns a list of (score_lo or None, gpa_class, cell indices)."""
    keys = {}
    for i in range(cells.n):
        s = cells.score_lo[i]
        keys.setdefault((None if np.isnan(s) else float(s), cells.gpa_class[i]), []).append(i)

    def order(k):
        s, g = k
        return (1, 0.0, GPA_POSITION.index(g)) if s is None else (0, -s, GPA_POSITION.index(g))
    return [(k[0], k[1], keys[k]) for k in sorted(keys, key=order)]


def top_quartile_merit(lc):
    """Share of merit dollars to the top quartile of enrolled by academic position (spec section 6): positions ordered
    as in position_groups, weighted by enrolled; the top quartile is the first class / 4 enrollees in that order. The
    position that straddles the boundary contributes the fraction of its enrolled that lies inside, applied to its
    merit dollars (the cells sharing a position are taken in the same proportion, so the order of residency and
    segment within a position does not matter). A ratio of expected values; 0 when merit is 0."""
    e = lc.enrolled
    cls = float(e.sum())
    q = cls / 4.0
    cum, top = 0.0, 0.0
    rows = []
    for s, g, idx in position_groups(lc.cells):
        E = float(e[idx].sum())
        M = float((e[idx] * lc.award[idx]).sum())
        f = 0.0 if E <= 0 else min(1.0, max(0.0, (q - cum) / E))
        rows.append({"score_lo": s, "gpa_class": g, "enrolled": E, "merit": M, "cum_before": cum, "fraction": f})
        top += f * M
        cum += E
    merit = float((e * lc.award).sum())
    return {"top_quartile_enrolled": q, "top_quartile_merit": top, "merit": merit,
            "top_quartile_merit_share": top / merit if merit > 0 else 0.0, "positions": rows}


def ntr_change_vs_baseline(base_lc, lc):
    """[v0.6.5, P5-1] Scenario ntr_y1 minus Baseline ntr_y1 (positive = more revenue than Baseline); spec section 3's
    "price of the target" is read as this figure (DECISIONS Nov 23)."""
    return money(lc)["ntr_y1"] - money(base_lc)["ntr_y1"]


def discount_row(lc):
    t = lc.scenario.discount_target
    if t is None:
        return None
    d = money(lc)["discount_entering_y1"]
    return {"discount_entering_y1": d, "discount_target": t, "margin_to_target": t - d}


def scenario_labels(scen, cfg, cells):
    """Labels that apply to a scenario's response-dependent outputs (section 4)."""
    out = [labels.RESPONSE_LABEL]
    shifts = [scen.yield_shift_pts, scen.yield_shift_pts_in, scen.yield_shift_pts_out, scen.yield_shift_pts_segment]
    if any(v not in (None, 0, 0.0) for v in shifts) or scen.segment_pool_lift_pct != 0:
        out.append(labels.ASSUMPTION_LABEL)
    if labels.shock_on(cfg["risk"]["shock_source"]):
        from . import risk
        out.append(risk.shock_text(cfg, cells))
    return out


def segment(lc, goal=None):
    """Segment block (section 3). Every figure is the 'no segment cells' text when the segment is empty."""
    from . import risk
    cfg = lc.cfg
    keys = ("segment_apps", "segment_admits", "segment_enrolled", "segment_share", "segment_merit", "segment_v",
            "segment_lo90", "segment_hi90", "p_segment_goal", "p_segment_goal_normal", "segment_goal")
    goal = lc.scenario.segment_goal if goal is None else goal
    m = lc.in_segment
    if not m.any():
        out = {k: labels.NO_SEGMENT_CELLS for k in keys}
        out["labels"] = []
        out["approximate"] = labels.NO_SEGMENT_CELLS
        return out
    s = risk.total_s(cfg, lc.cells)                 # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)
    mu = lc.mu[m]
    M = float(mu.sum())
    V = float((lc.admits[m] * lc.yld[m] * (1 - lc.yld[m])).sum() + s * s * M * M)
    sd = math.sqrt(max(V, 0.0))
    cls = float(lc.enrolled.sum())
    out = {
        "segment_apps": float(lc.apps[m].sum()),
        "segment_admits": float(lc.admits[m].sum()),
        "segment_enrolled": float(lc.enrolled[m].sum()),
        "segment_share": float(lc.enrolled[m].sum()) / cls if cls > 0 else 0.0,
        "segment_merit": float((lc.enrolled[m] * lc.award[m]).sum()),
        "segment_v": V,
        "segment_lo90": max(0.0, M - risk.Z90 * sd),
        "segment_hi90": M + risk.Z90 * sd,
        "segment_goal": None,
        "p_segment_goal": None,
        "p_segment_goal_normal": None,
        "approximate": labels.SEGMENT_APPROX if M < SEGMENT_APPROX_BELOW else "",
    }
    if goal is not None:
        g = math.ceil(goal)
        out["segment_goal"] = g
        out["p_segment_goal"] = risk.segment_exact(lc, g)
        out["p_segment_goal_normal"] = risk.segment_normal(M, V, g)
    lab = [labels.RESPONSE_LABEL]
    sd_cfg = segment_def(cfg, active_segment(cfg, lc.scenario))
    if sd_cfg["share_source"] == "assumed":
        lab.append(labels.SEGMENT_SHARE_LABEL)
    elif sd_cfg["share_source"] == "client_counts":
        lab.append(labels.SEGMENT_ALLOCATED_LABEL)                 # [v0.6.6, BR-8]
    lab += risk.shock_labels(cfg, lc.cells)
    out["labels"] = lab
    return out


def incentive_valid(scen_s, scen_p):
    for f in VALIDITY_FIELDS:
        if getattr(scen_s, f) != getattr(scen_p, f):
            return False
    for arr in ("admit_rate", "award_usd", "full_tuition"):
        a, b = getattr(scen_s, arr), getattr(scen_p, arr)
        if a.shape != b.shape or not np.array_equal(a, b):
            return False
    return True


def incentive(lc_s, lc_p):
    """Incentive block: one decomposition over the cells with incentive > 0, against the parent (section 3)."""
    pop = lc_s.incentive > 0
    e_s, e_p = lc_s.enrolled, lc_p.enrolled
    a_s, a_p = lc_s.award, lc_p.award
    inc = lc_s.incentive
    C = float((e_s * inc)[pop].sum())
    C_any = float((np.minimum(e_p, e_s) * inc)[pop].sum())
    dE = float((e_s - e_p)[pop].sum())
    dSpend = float((e_s * a_s - e_p * a_p)[pop].sum())
    dNTR = float((e_s * lc_s.w - e_p * lc_p.w)[pop].sum())
    valid = incentive_valid(lc_s.scenario, lc_p.scenario)
    out = {
        "incentive_cost": C,
        "incentive_paid_anyway": C_any,
        "incentive_paid_anyway_share": C_any / C if C > 0 else 0.0,
        "additional_enrollees": dE,
        "merit_change": dSpend,
        "ntr_change": dNTR,
        "incentive_cells": int(pop.sum()),
        "incentive_valid": labels.INCENTIVE_VALID if valid else labels.INCENTIVE_NOT_VALID,
        "labels": [labels.RESPONSE_LABEL],
    }
    if dE >= 0.5:
        out["aid_per_additional"] = dSpend / dE
        out["aid_per_additional_kind"] = labels.AID_PER_ADDITIONAL
        out["ntr_per_additional"] = dNTR / dE
    elif dE <= -0.5:
        out["aid_per_additional"] = dSpend / dE
        out["aid_per_additional_kind"] = labels.SAVINGS_PER_LOST
        out["ntr_per_additional"] = dNTR / dE
    else:
        out["aid_per_additional"] = labels.UNDER_HALF
        out["aid_per_additional_kind"] = labels.UNDER_HALF
        out["ntr_per_additional"] = labels.UNDER_HALF
    return out


def bonus_implied_by_pool(pool_usd, base_lc, scen):
    """Informational: dollar pool / baseline expected enrolled in the scope."""
    el = eligibility(base_lc.cells, scen, base_lc.in_segment)
    n = float(base_lc.enrolled[el].sum())
    return pool_usd / n if n > 0 else None


def awards(lc):
    """Award matrix and step sizes (award difference between adjacent score bands within residency x segment x GPA
    class). A plain table: no threshold, flag or message."""
    cells = lc.cells
    matrix = {cid: float(a) for cid, a in zip(cells.cell_id, lc.award)}
    steps = []
    groups = {}
    for i in range(cells.n):
        if np.isnan(cells.score_lo[i]):
            continue
        groups.setdefault((cells.residency[i], cells.segment[i], cells.gpa_class[i]), []).append(i)
    for key, idx in groups.items():
        idx = sorted(idx, key=lambda i: -cells.score_lo[i])
        for hi_i, lo_i in zip(idx[:-1], idx[1:]):
            steps.append({"residency": key[0], "segment": key[1], "gpa_class": key[2],
                          "band_upper": float(cells.score_lo[hi_i]), "band_lower": float(cells.score_lo[lo_i]),
                          "step_usd": float(lc.award[hi_i] - lc.award[lo_i])})
    return {"award_matrix": matrix, "step_sizes": steps}
