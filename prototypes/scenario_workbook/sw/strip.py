"""Tuition, yield and pool what-if strips (spec section 3). Middle case. Each strip is closed form over Ledger columns.
"""
import math
from dataclasses import replace

import numpy as np

from . import labels
from . import ledger as L
from . import risk
from .config import continuing_ntr, ntr_target_effective, pct_lattice_n, scenario_class_range, scenario_tuition


def tuition(lc, grid=None, example_award=None):
    """Tuition what-if: for each p in tuition_grid, ntr_y1, net tuition per student and the discount rate, with the
    scenario's class and mix held fixed and the award rule applied at T(p). Plus the two net-tuition lines."""
    cfg = lc.cfg
    scen = lc.scenario
    grid = cfg["risk"]["tuition_grid"] if grid is None else grid
    e = lc.enrolled
    cls = float(e.sum())
    need = lc.need_rate * cls
    rows = []
    all_jd = lc.cfg.get("ntr_goal_basis") == "all_jd"
    held = labels.CONTINUING_MOVES if all_jd else ""           # [v0.6.6, BR-4] continuing revenue moves with tuition
    for pct in grid:
        T = scenario_tuition(cfg, pct)
        _, award = L.resolve_awards(scen, T, pct / 100.0, lc.eligible)
        ntr = float((e * (T - award)).sum()) - need - lc.ntr_const
        gross = cls * T
        cont = continuing_ntr(cfg, T)                          # None under entering_y1
        rows.append({
            "tuition_increase_pct": pct, "tuition": T, "ntr_y1": ntr,
            "net_tuition_per_student": ntr / cls if cls > 0 else 0.0,
            "discount_entering_y1": (gross - ntr) / gross if gross > 0 else 0.0,
            "continuing_ntr": cont if all_jd else labels.NOT_USED,
            "jd_ntr": cont + ntr if all_jd else labels.NOT_USED,
            "label": labels.STICKER_LABEL,
        })
    t_base = float(cfg["tuition_base"])
    diff = lc.tuition - t_base
    if example_award is None:
        # Enrolled-weighted mean base-cycle lever award (award_usd, not award_base) over enrollees whose base-cycle
        # lever award, before any incentive, is below base-cycle tuition and whose cell has no full_tuition flag, zero
        # awards included, rounded to $1,000 [v0.6.1, R-07, OP-7c; v0.6.2, Q-5; P1.1-4]. An unflagged award typed at
        # or above base-cycle tuition is a full-tuition student; an incentive that lifts a cell to the cap does not
        # drop it.
        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (e > 0)
        example_award = float(L.xround((e[below] * scen.award_usd[below]).sum() / e[below].sum() / 1000.0) * 1000.0) \
            if below.any() else 0.0
    x = lc.p * (t_base - example_award)
    return {
        "tuition_whatif": rows,
        "net_tuition_line_fixed": diff,
        "net_tuition_line_scaled": x,
        "example_award": example_award,
        "net_tuition_line_fixed_text": labels.NET_TUITION_FIXED.format(diff=f"${labels.xl(diff):,.0f}"),
        "net_tuition_line_scaled_text": labels.NET_TUITION_SCALED.format(
            p=f"{labels.xl(100 * lc.p, 1):.1f}%", x=f"${labels.xl(x):,.0f}",
            award=f"${labels.xl(example_award):,.0f}"),
        "labels": [labels.STICKER_LABEL],
        "continuing_note": held,                     # [v0.6.6, BR-4] under all_jd: continuing revenue moves with T
    }


def yield_strip(lc, grid=None):
    """Yield what-if strip: shift d (points) on top of the scenario's own shift; floor and cap ignored."""
    cfg = lc.cfg
    scen = lc.scenario
    s = risk.total_s(cfg, lc.cells)                 # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)
    rho = float(cfg["risk"]["shock_corr_above_below"])
    grid = cfg["risk"]["yield_shift_grid"] if grid is None else grid
    A, y = lc.admits, lc.yld
    targets = risk.median_targets(cfg)
    signs = {(m, t): risk.median_signs(lc.cells, cfg, m, t) for m, t in targets}
    ntr_target = ntr_target_effective(cfg, lc.tuition)     # [v0.6.6, BR-4] all_jd: less continuing revenue at T
    lo_r, hi_r = scenario_class_range(cfg, scen)          # [PD-1.1, C2]
    rows = []
    for d in grid:
        yd = y + d / 100.0
        c = risk.cf_class(A, yd, s, scen.class_cap, lo_r, hi_r)
        n = risk.cf_ntr(A, yd, lc.w, s, lc.ntr_const, ntr_target)
        row = {"shift_pts": d, "class_mean": c["class_mean"], "p_class_over_cap": c["p_class_over_cap"],
               "p_class_below_range": c["p_class_below_range"],
               "p_class_in_band": c["p_class_in_band"], "ntr_mean": n["ntr_mean"],
               "p_ntr_y1_ge_target": n.get("p_ntr_y1_ge_target"), "median": {}}
        for key, g in signs.items():
            r = risk.cf_median(A, yd, g, s, rho)
            row["median"][key] = {"margin": r["margin_expected"], "p": r["p"]}
        rows.append(row)
    active = A > 0
    dmax, dmin = max(grid) / 100.0, min(grid) / 100.0
    binds = active & ((y + dmax > lc.ycap) | (y + dmin < lc.yfloor))
    sumA = float(A.sum())
    M = float((A * y).sum())
    sumwA = float((lc.w * A).sum())
    mean_ntr = float((lc.w * A * y).sum()) - lc.ntr_const
    be_class = (scen.class_target - M) / sumA * 100.0 if sumA > 0 else None
    be_ntr = (ntr_target - mean_ntr) / sumwA * 100.0 if (ntr_target is not None and sumwA != 0) else None
    return {
        "yield_strip": rows,
        "clip_count": int(binds.sum()),
        "breakeven_shift_class": be_class,
        "breakeven_shift_ntr": be_ntr,
        "breakeven_label": labels.LINEAR_APPROX,
        "labels": [labels.ASSUMPTION_LABEL] + risk.shock_labels(cfg, lc.cells),
    }


def pool_strip(cells, cfg, scen, base, grid=None):
    """Pool strip: every lever applied except the pool multiplier, which m replaces (the segment lift stays).

    Splits the Ledger at m = 1 into a lo part (score below score.pool_threshold) and a hi part; the hi part scales
    with m. Exact for the ledger without rounding; with integer_admits the ledger rounds and the strip does not.
    F-4 (Review_Phase4_FixPass.md): the median at every score median threshold (row "median", keyed by t), and P(holds)
    for each percentile target other than q = 0.5 (row "pct"; the median columns carry q = 0.5). The columns are in
    contract.strip_columns order: class, P(class above cap), NTR, then the median and percentile figures.
    """
    s = risk.total_s(cfg, cells)                    # [v0.6.5, O37]
    rho = float(cfg["risk"]["shock_corr_above_below"])
    grid = cfg["risk"]["pool_grid"] if grid is None else grid
    lc1 = L.evaluate(cells, cfg, replace(scen, pool_multiplier=1.0), base, "middle")
    hi = lc1.upper
    lo = ~hi
    mu = lc1.admits * lc1.yld
    v = lc1.admits * lc1.yld * (1 - lc1.yld)
    w = lc1.w
    parts = {}
    for name, msk in (("lo", lo), ("hi", hi)):
        parts[name] = {"M": float(mu[msk].sum()), "V": float(v[msk].sum()),
                       "W": float((w * mu)[msk].sum()), "Vn": float((w * w * v)[msk].sum())}
    P, Q = parts["lo"], parts["hi"]
    # medians: G+ and G- (expected scored enrolled at or above and below t) and their binomial variance, split the same
    # way, at every score median threshold
    med_parts = {}
    for t in cfg["score"]["median_thresholds"]:
        g = risk.median_signs(cells, cfg, "score", t)
        med_parts[t] = {name: {"Gp": float(mu[msk & (g > 0)].sum()), "Gm": float(mu[msk & (g < 0)].sum()),
                               "Vm": float(v[msk & (g != 0)].sum())} for name, msk in (("lo", lo), ("hi", hi))}
    # [v0.6.3, BM-6] percentile targets other than q = 0.5 (F-4): G+ and G- (and their binomial variances) split the
    # same way
    pparts = {}
    for q, tq in risk.pct_targets(cfg):
        if q == 0.5:
            continue
        gq = risk.median_signs(cells, cfg, "score", tq)
        pparts[(q, tq)] = {name: {"Gp": float(mu[msk & (gq > 0)].sum()), "Gm": float(mu[msk & (gq < 0)].sum()),
                                  "Vp": float(v[msk & (gq > 0)].sum()), "Vm": float(v[msk & (gq < 0)].sum())}
                           for name, msk in (("lo", lo), ("hi", hi))}
    rows = []
    lo_r = scenario_class_range(cfg, scen)[0]             # [PD-1.1, C2]
    for m in grid:
        M = P["M"] + m * Q["M"]
        V = P["V"] + m * Q["V"] + s * s * M * M
        Wm = P["W"] + m * Q["W"]
        Vn = P["Vn"] + m * Q["Vn"] + s * s * Wm * Wm
        cap = scen.class_cap
        rows.append({
            "pool_multiplier": m, "growth": m - 1.0, "class_mean": M,
            "p_class_over_cap": float(1 - risk.Phi((cap + 0.5 - M) / math.sqrt(max(V, 1e-300)))),
            "p_class_below_range": float(risk.Phi((lo_r - 0.5 - M) / math.sqrt(max(V, 1e-300)))),     # [v0.6.6, N7]
            "ntr_mean": Wm - lc1.ntr_const, "ntr_sd": math.sqrt(max(Vn, 0.0)),
            "median": {t: _pool_median(mp, m, s, rho) for t, mp in med_parts.items()},
            "pct": {key: _pool_pct(pparts[key], key[0], m, s, rho) for key in pparts},
        })
    # [v0.6.3, BM-6] growth-to-date marker: the grid row nearest 1 + pool_ytd_growth. R4-13: a tie goes to the upper
    # row (round half up), with a 1e-9 tolerance so 1 + 0.15 marks the 1.2 row whatever the last binary digit
    g_ytd = cfg.get("pool_ytd_growth")
    nearest = None
    if g_ytd is not None:
        target = 1.0 + float(g_ytd)
        nearest = 1 + sum(1 for a, b in zip(grid[:-1], grid[1:]) if (a + b) / 2 - target <= 1e-9)
    marker = labels.POOL_YTD_MARKER.format(as_of=cfg.get("pool_ytd_as_of") or labels.POOL_YTD_NO_DATE)
    for gi, row in enumerate(rows):
        row["marker"] = marker if nearest == gi + 1 else ""
    # [v0.6.3, BM-6] break-even pool multipliers (expectations, not probabilities). R4-04: a plain note instead of a
    # number when the break-even is not a pool size on the grid (breakeven_m). F-4: the medians under their own key
    # ("median", t); the percentile targets other than q = 0.5
    be = {"class": breakeven_m(P["M"] - scen.class_target, Q["M"], grid)}
    for t, mp in med_parts.items():
        be[("median", t)] = breakeven_m(mp["lo"]["Gp"] - mp["lo"]["Gm"], mp["hi"]["Gp"] - mp["hi"]["Gm"], grid)
    for key, pp in pparts.items():
        q = key[0]
        e_lo = q * pp["lo"]["Gp"] - (1 - q) * pp["lo"]["Gm"]
        e_hi = q * pp["hi"]["Gp"] - (1 - q) * pp["hi"]["Gm"]
        be[key] = breakeven_m(e_lo, e_hi, grid)
    return {
        "pool_breakeven_m": be,
        "pool_breakeven_label": labels.POOL_BREAKEVEN_LABEL,
        "med_parts": med_parts,
        "pct_parts": pparts,
        "nearest_row": nearest,
        "nearest_m": None if nearest is None else grid[nearest - 1],
        "pool_strip": rows,
        "parts": parts,
        "pool_ytd_growth": cfg.get("pool_ytd_growth"),
        "pool_ytd_label": labels.POOL_YTD_LABEL,
        "label": labels.POOL_STRIP_LABEL,
        "rounding_note": "ledger rounds admits; strip does not" if cfg["integer_admits"] else "",
    }


def breakeven_m(e_lo, e_hi, grid):
    """R4-04. The pool multiplier m at which e_lo + m x e_hi = 0 (the expected class minus the target, or the expected
    median or percentile margin), or a note:
      e_hi > 0 and e_lo >= 0, or e_hi = 0 and e_lo >= 0   POOL_BE_ANY (holds with no top-pool growth at all)
      e_hi < 0 and e_lo <= 0, or e_hi = 0 and e_lo < 0    POOL_BE_NOT_REACHED (pool growth does not lift it to zero)
      m above / below the grid                            POOL_BE_ABOVE_GRID / POOL_BE_BELOW_GRID
    otherwise m, a number on the grid's range: with e_hi > 0 a floor (the target holds from m up); with e_hi < 0 a
    ceiling (the margin falls to zero at m as the pool grows), shown as the text labels.POOL_BE_AT_MOST (F-2)."""
    if e_hi == 0:
        return labels.POOL_BE_ANY if e_lo >= 0 else labels.POOL_BE_NOT_REACHED
    m = -e_lo / e_hi
    if m <= 0:
        return labels.POOL_BE_ANY if e_hi > 0 else labels.POOL_BE_NOT_REACHED
    if m > max(grid):
        return labels.POOL_BE_ABOVE_GRID
    if m < min(grid):
        return labels.POOL_BE_BELOW_GRID
    if e_hi < 0:
        return labels.POOL_BE_AT_MOST.format(m=f"{m:.3f}")
    return m


def _pool_median(mp, m, s, rho):
    """Margin and P(median holds) at threshold t and pool multiplier m from the lo/hi split (risk.cf_median on the split
    sums)."""
    P_, Q_ = mp["lo"], mp["hi"]
    Gp = P_["Gp"] + m * Q_["Gp"]
    Gm = P_["Gm"] + m * Q_["Gm"]
    Vm = P_["Vm"] + m * Q_["Vm"] + s * s * (Gp * Gp + Gm * Gm - 2 * rho * Gp * Gm)
    return {"margin": Gp - Gm, "p": float(1 - risk.Phi((-0.5 - (Gp - Gm)) / math.sqrt(max(Vm, 1e-300))))}


def _pool_pct(pp, q, m, s, rho):
    """P(percentile q at or above t) at pool multiplier m from the lo/hi split (risk.cf_pct on the split sums)."""
    gp = pp["lo"]["Gp"] + m * pp["hi"]["Gp"]
    gm = pp["lo"]["Gm"] + m * pp["hi"]["Gm"]
    vp = pp["lo"]["Vp"] + m * pp["hi"]["Vp"]
    vm = pp["lo"]["Vm"] + m * pp["hi"]["Vm"]
    E = q * gp - (1 - q) * gm
    V = q * q * vp + (1 - q) * (1 - q) * vm + s * s * (q * q * gp * gp + (1 - q) * (1 - q) * gm * gm
                                                       - 2 * rho * q * (1 - q) * gp * gm)
    corr = 1.0 / (2 * pct_lattice_n(q))
    return {"margin": E, "p": float(1 - risk.Phi((-corr - E) / math.sqrt(max(V, 1e-300))))}
