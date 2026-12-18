"""Test 20: mutation check [v0.6.1, v0.6.2] (spec section 11). Run on demand; pytest does not collect this file.

Applies each mutant below, one at a time, to a scratch copy of the prototype (everything except output/), runs the
suite there (stopping at the first failure, slow tests last) and reports which mutants survive. Acceptance: no
survivor except those listed in EQUIVALENT, each with the reason it cannot change any result on valid input.

Two modes:
  Python (default)  the Python mutants (MUTANTS) against every test, with SW_SKIP_EXCEL set (the workbook tests
                    compare Excel with Python, so any Python mutant would fail them for a trivial reason)
  Excel (--excel)   the workbook-formula mutants (EXCEL_MUTANTS, sw/workbook.py and a few in sw/narrative.py and
                    sw/lo.py) against the tests in EXCEL_TESTS (3, 6, 7, 8, 9, 10, 18, 23, 26, 27, 29, 30, 32, 33, 34
                    and 35), with LibreOffice recalculating every build [v0.6.2, P2-01]

Run the two modes one after the other, with nothing else heavy running on the machine (no suite, no other mutation
run, no LibreOffice job): a loaded machine makes suite runs reach the time limit [v0.6.8, PP-14].

    cd prototypes/scenario_workbook
    ../../.venv/bin/python tests/mutation_check.py
    ../../.venv/bin/python tests/mutation_check.py --excel --jobs 6
    ../../.venv/bin/python tests/mutation_check.py --jobs 6 --only L8,P3

Guards [v0.6.2, P2-02]: the unmutated baseline always runs, in a copy made the same way as the mutant copies, and
must pass; every mutant run must collect the same number of tests as the baseline ("count mismatch" otherwise); the
report warns when one test accounts for more than half of the catches.

Mutant sources:
  A    the 24 survivors in Review_Phase1_Build.md Appendix A (their IDs)
  A+   the 46 mutants Appendix A lists as caught, reconstructed from its one-line descriptions (the review's own
       mutant code was not saved), IDs X01 to X45
  1.1  mutants of the Phase 1.1 changes and of the choices recorded in spec v0.6.1 (R-05, R-07, R-08, OP-1, OP-3,
       OP-5), IDs N01 to N17
  2.1  mutants of the Phase 2.1 Python changes (spec v0.6.2), IDs N18 to N22; P21-03, N23
  P3   mutants of the Phase 3 changes (reproduce mode, the loader, integer counts, Excel-style rounding), IDs N24
       to N39
  P3.1 mutants of the Phase 3 completion (application rounding, unknown applications, exclusion, 509 block), IDs
       N40 to N46
  P2.2 mutants of the Phase 2.2 changes (spec v0.6.3 section 0A: percentile targets, tuition in dollars, the class-
       table P(cap), the revenue goal basis, above_floor, the pool strip's percentile columns, marker and break-evens,
       the reproduce whole-dollar need rule), IDs N47 to N76; Excel E76 to E104
  P4   mutants of the Phase 4 changes (the Distribution sheet: top-quartile merit share, academic positions, step
       sizes; the section 4 labels in the Summary section notes and on Trim), IDs N77 to N85; Excel E105 to E116
  R4   the Phase 4 reviewer's mutants (Review_Phase4_Build.md section 3) that survived there or sit on the fix pass:
       R01, R02 (Python), RX01 to RX07 (Excel), reconstructed from the review's descriptions
  P4.1 mutants of the Phase 4 review fix pass (hold_position_rows, one margin per event, break-even notes, the need
       rule, tuition years, the DIST range, the all_jd Checks row, the growth-marker tie), IDs N86 to N94; Excel E117
       to E124
  P4.2 mutants of Phase 4.2 (Review_Phase4_FixPass.md F-1 to F-4 and section 7: the held working values and counts,
       q = 0.5 out of the strips, break-evens and contract, every median in the pool strip, the ceiling break-even,
       the growth-to-date multiplier, the render's wrapping, gaps, collapsed held columns, headings, fills and
       padding, the plain legend, the lowest band), IDs N95 to N117 (the render mutants run in Python mode through
       test 10's LibreOffice-free layout test); Excel E125 to E142. P3, X38, E84 to E86 and E124 are retargeted to the
       rewritten pool strip with the same intent
  XL, XL+, 2.1, P21, P3, P3.1, P2.2, P4 (Excel mode)  see EXCEL_MUTANTS, IDs E01 to E116

--deselect PREFIX (repeatable) leaves tests out of every run, baseline included; not used by default (R3-5: the
fixture's pass-criterion tests pass since the Nov 18 decisions). Test 6's fixture tests run when YA_FIXTURE_PATH is
set (absolute path).
Statuses [v0.6.8, PP-14]: caught (a test failed; caught_by names it), survived, equivalent (a survivor listed in
EQUIVALENT), timeout (the suite run reached --timeout; never counted as caught), not applied, count mismatch. The
summary lists the timeouts on their own line.
Exit status: 1 while any mutant of the run is unresolved (survived, timeout, not applied, count mismatch); 0 otherwise.
A rerun with --only that catches a timeout or survivor by a failing test resolves it; --standing prints the full run
combined with the later reruns of the same mode and exits 1 while any mutant is still unresolved. Report JSON: output/mutation/report.json (Python) or report_excel.json (Excel) for a full run. A
rerun of chosen mutants (--only) writes report_rerun_<ids>_<time>.json (report_excel_rerun_... in Excel mode) and never
touches a full run's report [v0.6.5, P5-6].
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOW_LAST = ["test_13_segment_incentive.py", "test_05_shape.py", "test_04_cf_vs_sim.py"]
EXCEL_TESTS = ["test_03_excel_equals_python.py", "test_06_reproduce.py", "test_07_guardrails.py", "test_08_levers.py",
               "test_10_render.py",
               "test_09_reconciliation.py", "test_18_v06_blocks.py", "test_23_above_floor.py",
               "test_26_marker_excel.py", "test_27_fix_pass.py", "test_29_charts.py", "test_30_two_part_s.py",
               "test_32_pd1.py", "test_33_pd11.py", "test_34_polish.py", "test_35_polish_fix.py",
               "test_36_final_polish.py", "test_37_last_polish.py"]
DESELECT = []          # node-id prefixes passed to pytest --deselect (set from the command line)

# (id, source, file, old, new, description). `old` must occur exactly once in the file.
MUTANTS = [
    # ---- A: Appendix A survivors ----------------------------------------------------------------------------
    ("L8", "A", "sw/ledger.py",
     "            out[cells.residency == res] = float(val)",
     "            out[cells.residency == res] += float(val)",
     "Residency yield-shift override adds instead of replacing"),
    ("L9", "A", "sw/ledger.py",
     "    yld = np.clip(response.yield_at(base, award, case) + shift / 100.0, base.floor, base.cap)",
     "    yld = response.yield_at(base, award, case) + shift / 100.0",
     "No clip after the shift"),
    ("L13", "A", "sw/ledger.py",
     "    C_any = float((np.minimum(e_p, e_s) * inc)[pop].sum())",
     "    C_any = float((e_p * inc)[pop].sum())",
     "C_any without min (uses the parent's enrolled)"),
    ("L15", "A", "sw/ledger.py",
     "    dNTR = float((e_s * lc_s.w - e_p * lc_p.w)[pop].sum())",
     "    dNTR = float((e_s * lc_s.w - e_p * lc_s.w)[pop].sum())",
     "dNTR prices the parent with the child's weights"),
    ("L17", "A", "sw/ledger.py",
     "    V = float((lc.admits[m] * lc.yld[m] * (1 - lc.yld[m])).sum() + s * s * M * M)",
     "    V = float((lc.admits[m] * lc.yld[m] * (1 - lc.yld[m])).sum())",
     "Segment V_S without the shock term"),
    ("L19", "A", "sw/ledger.py",
     '    out["full_tuition_n"] = float(e[lc.award >= lc.tuition - 1e-6].sum())',
     '    out["full_tuition_n"] = float(e[lc.award >= lc.tuition - 10000].sum())',
     "Full-tuition count tolerance of $10,000"),
    ("R3", "A", "sw/response.py",
     "        if a >= min_adm:",
     "        if a > min_adm:",
     "Segment pool needs more than 30 admits"),
    ("R6", "A", "sw/response.py",
     '    tol = float(cfg["evidence_tolerance_usd"])',
     "    tol = 0.0",
     "Evidence tolerance ignored"),
    ("K9", "A", "sw/risk.py",
     "            out.append((1 + s * zi, 1 + s * (rho * zi + c * zj), wi * wj / math.pi))",
     "            out.append((1 + s * zi, 1 + s * zj, wi * wj / math.pi))",
     "Exact two-group shocks independent"),
    ("K10", "A", "sw/risk.py",
     "Z90 = 1.645",
     "Z90 = 1.96",
     "90% ranges use 1.96 (class, NTR and segment share the constant)"),
    ("K13", "A", "sw/risk.py",
     "    r05 = cf_median(lc.admits, lc.yld, g, s, 0.5)",
     "    r05 = cf_median(lc.admits, lc.yld, g, s, rho)",
     "rho 0.5 sensitivity uses the configured rho"),
    ("T2", "A", "sw/trim.py",
     "    rates = r - (r - f) * share",
     "    rates = r - r * share",
     "Trimmed rate ignores floor_rate"),
    ("T6", "A", "sw/trim.py",
     "        rates = _settle_integer(lc, rates, share, order, N, f)",
     "        rates = rates",
     "Integer settling removed"),
    ("T6b", "A", "sw/trim.py",
     "            admits[last] = np.clip(admits[last] - L.xround(resid / y_last), lo, lc.admits[last])",
     "            admits[last] = np.clip(admits[last], lo, lc.admits[last])",
     "Integer settling step idle"),
    ("T8", "A", "sw/trim.py",
     "float(lc.cells.score_lo[adm & scored].min())",
     "float(lc.cells.score_lo[scored].min())",
     "Lowest band admitted ignores admits"),
    ("P3", "A", "sw/strip.py",
     "    Vm = P_[\"Vm\"] + m * Q_[\"Vm\"] + s * s * (Gp * Gp + Gm * Gm - 2 * rho * Gp * Gm)",
     "    Vm = P_[\"Vm\"] + m * Q_[\"Vm\"] + s * s * (Gp * Gp + Gm * Gm - 2 * Gp * Gm)",
     "Pool strip median ignores rho"),
    ("P4", "A", "sw/strip.py",
     "        Vn = P[\"Vn\"] + m * Q[\"Vn\"] + s * s * Wm * Wm",
     "        Vn = P[\"Vn\"] + m * Q[\"Vn\"]",
     "Pool strip NTR SD without the shock"),
    ("P6", "A", "sw/strip.py",
     "    be_ntr = (ntr_target - mean_ntr) / sumwA * 100.0",
     "    be_ntr = (ntr_target - mean_ntr) / sumA * 100.0",
     "NTR break-even uses the wrong denominator"),
    ("P7", "A", "sw/strip.py",
     '        "clip_count": int(binds.sum()),',
     '        "clip_count": 0,',
     "Clip count always 0"),
    ("P8", "A", "sw/strip.py",
     '            "discount_entering_y1": (gross - ntr) / gross if gross > 0 else 0.0,',
     '            "discount_entering_y1": (gross - ntr - lc.specialty) / gross if gross > 0 else 0.0,',
     "Tuition what-if discount column wrong (specialty left out of aid)"),
    ("P9", "A", "sw/strip.py",
     "    x = lc.p * (t_base - example_award)",
     "    x = lc.p * t_base",
     "Scaled net-tuition line ignores the award"),
    ("P10", "A", "sw/strip.py",
     "        _, award = L.resolve_awards(scen, T, pct / 100.0, lc.eligible)",
     "        award = lc.award",
     "Tuition what-if awards not recomputed at T(p)"),
    ("P12", "A", "sw/strip.py",
     "            r = risk.cf_median(A, yd, g, s, rho)",
     "            r = risk.cf_median(A, y, g, s, rho)",
     "Yield-strip medians ignore the shift"),
    ("C3", "A", "sw/config.py",
     '        f *= 1.0 + cfg["tuition_increase_by_year"][y] / 100.0',
     '        f += cfg["tuition_increase_by_year"][y] / 100.0',
     "Multi-year tuition increase added instead of compounded"),

    # ---- A+: Appendix A "caught" list, reconstructed ----------------------------------------------------------
    ("X01", "A+", "sw/ledger.py",
     "    pool = np.where(upper, scen.pool_multiplier, 1.0)",
     "    pool = np.full(cells.n, scen.pool_multiplier)",
     "Pool multiplier applied below the pool threshold"),
    ("X02", "A+", "sw/ledger.py",
     "(1.0 + (scen.segment_pool_lift_pct / 100.0) * in_seg)",
     "(1.0 + (scen.segment_pool_lift_pct / 100.0))",
     "Segment lift applied outside the segment"),
    ("X03", "A+", "sw/ledger.py",
     "    base = np.minimum(base, tuition)",
     "    base = base",
     "award_base not capped at tuition"),
    ("X04", "A+", "sw/ledger.py",
     "    award = np.minimum(base + scen.bonus_usd * eligible, tuition)",
     "    award = base + scen.bonus_usd * eligible",
     "Award with incentive not capped at tuition"),
    ("X05", "A+", "sw/ledger.py",
     '    full = award >= float(cfg["tuition_base"]) - 1e-6',
     "    full = np.zeros(len(award), dtype=bool)",
     "Baseline sets no full-tuition flag"),
    ("X06", "A+", "sw/ledger.py",
     "            child.full_tuition[cells.index(cid)] = bool(flag)",
     "            pass",
     "Full-tuition flag override ignored"),
    ("X07", "A+", "sw/ledger.py",
     "    lever = scen.award_usd * (1.0 + p) if scen.award_scale_with_tuition else scen.award_usd",
     "    lever = scen.award_usd",
     "award_scale_with_tuition ignored"),
    ("X08", "A+", "sw/ledger.py",
     "        out[in_seg] = float(scen.yield_shift_pts_segment)",
     "        out[in_seg] += float(scen.yield_shift_pts_segment)",
     "Segment yield-shift override adds instead of replacing"),
    ("X09", "A+", "sw/ledger.py",
     "    need = lc.need_rate * cls",
     '    need = float(lc.cfg["need"]["total"])',
     "Need aid does not scale with the class"),
    ("X10", "A+", "sw/ledger.py",
     '        "discount_entering_y1": aid / gross if gross > 0 else 0.0,',
     '        "discount_entering_y1": (merit + need) / gross if gross > 0 else 0.0,',
     "Discount rate leaves out specialty"),
    ("X11", "A+", "sw/ledger.py",
     "    if scen.bonus_min_score is not None:",
     "    if False:",
     "bonus_min_score ignored"),
    ("X12", "A+", "sw/ledger.py",
     "    if dE >= 0.5:",
     "    if dE > 0:",
     "Aid-per-additional threshold of half a student dropped"),
    ("X13", "A+", "sw/ledger.py",
     '    "pool_multiplier", "specialty_usd",',
     '    "specialty_usd",',
     "Validity check drops pool_multiplier"),
    ("X14", "A+", "sw/ledger.py",
     '        "segment_lo90": max(0.0, M - risk.Z90 * sd),',
     '        "segment_lo90": M - risk.Z90 * sd,',
     "Segment lo90 not clipped at zero"),
    ("X15", "A+", "sw/ledger.py",
     '            out["share_at_or_above_t"][t] = at / e_scored if e_scored > 0 else 0.0',
     '            out["share_at_or_above_t"][t] = at / out["class_n"] if e_scored > 0 else 0.0',
     "Share at or above t over the whole class, not the scored class"),
    ("X16", "A+", "sw/ledger.py",
     "        admits = xround(admits)",
     "        admits = admits",
     "integer_admits does not round"),
    ("X17", "A+", "sw/response.py",
     "        y0[c] = np.where(n > 0, (n * centered + k * ypool) / (n + k), ypool)",
     "        y0[c] = np.where(n > 0, (n * centered + k * ypool) / (n + k + 1), ypool)",
     "Pooling denominator"),
    ("X18", "A+", "sw/response.py",
     "(a0 - np.nan_to_num(abar))",
     "(np.nan_to_num(abar) - a0)",
     "Re-centering sign"),
    ("X19", "A+", "sw/response.py",
     "        if a >= min_adm:",
     "        if False:",
     "Segment pool never used"),
    ("X20", "A+", "sw/response.py",
     "        y0[c] = np.where(n > 0, (n * centered + k * ypool) / (n + k), ypool)",
     "        y0[c] = np.where(n > 0, (n * centered + k * ypool) / (n + k), 0.0)",
     "Zero-admit cells get yield 0 instead of the pool"),
    ("X21", "A+", "sw/response.py",
     "        ybar = np.where(n > 0, cells.enrolled.sum(axis=1) / n, np.nan)",
     "        ybar = np.where(n > 0, (cells.enrolled / np.where(adm > 0, adm, 1.0)).mean(axis=1), np.nan)",
     "ybar unweighted across cohorts"),
    ("X22", "A+", "sw/risk.py",
     "    V = float((A * y * (1 - y)).sum() + s * s * M * M)",
     "    V = float((A * y * (1 - y)).sum())",
     "Class variance without the shock"),
    ("X23", "A+", "sw/risk.py",
     '"p_class_over_cap": float(1 - Phi((cap + 0.5 - M) / sd)),',
     '"p_class_over_cap": float(1 - Phi((cap - M) / sd)),',
     "Cap probability without continuity correction"),
    ("X24", "A+", "sw/risk.py",
     "Phi((target + band + 0.5 - M) / sd)",
     "Phi((target + band - M) / sd)",
     "Band upper edge without continuity correction"),
    ("X25", "A+", "sw/risk.py",
     "    Vm = float(v[g != 0].sum() + s * s * (gp * gp + gm * gm - 2 * rho * gp * gm))",
     "    Vm = float(v[g != 0].sum() + s * s * (gp * gp + gm * gm - 2 * gp * gm))",
     "Median variance ignores rho"),
    ("X26", "A+", "sw/risk.py",
     "    p = float(1 - Phi((-0.5 - m) / math.sqrt(max(Vm, 1e-300))))",
     "    p = float(1 - Phi((0.5 - m) / math.sqrt(max(Vm, 1e-300))))",
     "Median tie rule (holds at a margin of zero) broken"),
    ("X27", "A+", "sw/risk.py",
     "    Vn = float((w * w * v).sum() + s * s * sw * sw)",
     "    Vn = float((w * w * v).sum())",
     "NTR variance without the shock"),
    ("X28", "A+", "sw/risk.py",
     '    unscored_g = 0.0 if cfg["unscored_in_median"] == "excluded" else -1.0',
     "    unscored_g = -1.0",
     "Unscored counted below under 'excluded'"),
    ("X29", "A+", "sw/risk.py",
     "    z = math.sqrt(2.0) * x",
     "    z = x",
     "Gauss-Hermite node scaling"),
    ("X30", "A+", "sw/risk.py",
     "    if f > 0:\n        q = f * p",
     "    if False:\n        q = f * p",
     "Fractional admits: Bernoulli part dropped in the exact model"),
    ("X31", "A+", "sw/risk.py",
     "    return float(pmf[vals >= goal].sum())",
     "    return float(pmf[vals > goal].sum())",
     "Segment probability uses > instead of >="),
    ("X32", "A+", "sw/trim.py",
     "A * y * np.maximum(0.0, r - f) / np.where(r > 0, r, 1.0)",
     "A * y * np.maximum(0.0, r) / np.where(r > 0, r, 1.0)",
     "Removable enrollment ignores floor_rate"),
    ("X33", "A+", "sw/trim.py",
     "        if protect and below and seg[i] and (mode == \"below_threshold\" or (not np.isnan(s) and s >= floor)):",
     "        if False:",
     "Segment protection off"),
    ("X34", "A+", "sw/trim.py",
     '        tie = 2 if seg[i] else (0 if cells.residency[i] == "out" else 1)',
     '        tie = 2 if seg[i] else (1 if cells.residency[i] == "out" else 0)',
     "Residency tie order reversed"),
    ("X35", "A+", "sw/trim.py",
     "        shortfall = need - R_K",
     "        shortfall = need",
     "Shortfall amount wrong"),
    ("X36", "A+", "sw/trim.py",
     '    t = cfg["score"]["median_thresholds"][0]',
     '    t = cfg["score"]["median_thresholds"][1]',
     "Protection threshold is the second median threshold"),
    ("X37", "A+", "sw/trim.py",
     "        if N > scen.class_cap:",
     "        if False:",
     "Above-cap rows not marked"),
    ("X38", "A+", "sw/strip.py",
     "    Gm = P_[\"Gm\"] + m * Q_[\"Gm\"]",
     "    Gm = P_[\"Gm\"] + Q_[\"Gm\"]",
     "Pool strip G_- does not scale with m"),
    ("X39", "A+", "sw/strip.py",
     "        V = P[\"V\"] + m * Q[\"V\"] + s * s * M * M",
     "        V = P[\"V\"] + Q[\"V\"] + s * s * M * M",
     "Pool strip class variance does not scale with m"),
    ("X40", "A+", "sw/strip.py",
     "replace(scen, pool_multiplier=1.0)",
     "replace(scen, pool_multiplier=1.0, segment_pool_lift_pct=0.0)",
     "Pool strip drops the segment lift"),
    ("X41", "A+", "sw/strip.py",
     "        ntr = float((e * (T - award)).sum()) - need - lc.ntr_const",
     "        ntr = float((e * (T - award)).sum()) - need",
     "Tuition what-if leaves out specialty"),
    ("X42", "A+", "sw/strip.py",
     "    be_class = (scen.class_target - M) / sumA * 100.0 if sumA > 0 else None",
     "    be_class = (scen.class_target - M) / M * 100.0 if sumA > 0 else None",
     "Class break-even denominator"),
    ("X43", "A+", "sw/mc.py",
     "            e = (1 + s * z1)[:, None] * np.ones(len(A))[None, :]",
     "            e = np.ones((m, len(A)))",
     "Simulation without the year shock"),
    ("X44", "A+", "sw/config.py",
     "    if target > cap:",
     "    if False:",
     "Class target above the cap accepted"),
    ("X45", "A+", "sw/config.py",
     "    return unit * float(excel_round0(x / unit))",
     "    return x",
     "Tuition not rounded"),

    # ---- 1.1: Phase 1.1 changes and v0.6.1 recorded choices --------------------------------------------------
    ("N01", "1.1", "sw/trim.py",
     "    return np.where(share > 0, settled, lc.rate)",
     "    return settled",
     "R-05 reverted: integer settling rewrites uncut cells' rates"),
    ("N02", "1.1", "sw/strip.py",
     "(e[below] * scen.award_usd[below])",
     "(e[below] * lc.award_base[below])",
     "R-07 reverted: example award in plan-year dollars (award_base)"),
    ("N03", "1.1", "sw/strip.py",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (e > 0)",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (lc.award > 0) & "
     "(e > 0)",
     "R-07 reverted: example award excludes zero awards"),
    ("N04", "1.1", "sw/ledger.py",
     "SEGMENT_APPROX_BELOW = 30",
     "SEGMENT_APPROX_BELOW = 20",
     "OP-3 reverted: approximate flag below 20"),
    ("N05", "1.1", "sw/ledger.py",
     "            child.award_usd[cells.index(cid)] = float(a)",
     "            child.award_usd[cells.index(cid)] = float(a)\n"
     "            child.full_tuition[cells.index(cid)] = float(a) >= "
     "scenario_tuition(cfg, parent.tuition_increase_pct) - 1e-6",
     "OP-1 reverted: an award override at or above the parent's tuition sets the flag"),
    ("N06", "1.1", "sw/ledger.py",
     '        raise ConfigError("more than one segment is configured; the scenario must name its active segment")',
     '        return cfg["segments"][0]["name"]',
     "OP-5: several segments and none named silently takes the first"),
    ("N07", "1.1", "sw/ledger.py",
     "cells.score_lo >= scen.bonus_min_score",
     "cells.score_lo > scen.bonus_min_score",
     "bonus_min_score exclusive"),
    ("N08", "1.1", "sw/strip.py",
     "    be_class = (scen.class_target - M)",
     "    be_class = (scen.class_cap - M)",
     "Class break-even aims at the cap"),
    ("N09", "1.1", "sw/ledger.py",
     '"plan_year", "segment",',
     '"plan_year",',
     "Validity check drops segment"),
    ("N10", "1.1", "sw/ledger.py",
     '    for arr in ("admit_rate", "award_usd", "full_tuition"):',
     '    for arr in ("admit_rate", "award_usd"):',
     "Validity check drops the full_tuition column"),
    ("N11", "1.1", "sw/risk.py",
     '"class_lo90": max(0.0, M - Z90 * math.sqrt(max(V, 0.0))),',
     '"class_lo90": M - Z90 * math.sqrt(max(V, 0.0)),',
     "R-08b: class lo90 not clipped at zero"),
    ("N12", "1.1", "sw/response.py",
     "    return np.clip(raw, base.floor, base.cap)",
     "    return raw",
     "R-08a: response not clipped before the shift (single clip)"),
    ("N13", "1.1", "sw/response.py",
     '        for lvl in ("residency", "group", "all"):',
     '        for lvl in ("residency", "all"):',
     "R-08c: pooling fallback skips the score group"),
    ("N14", "1.1", "sw/strip.py",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (e > 0)",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (lc.award < t_base - 1e-6) & (e > 0)",
     "P1.1-4 reverted: example-award membership judged on the award after the incentive"),
    ("N15", "1.1", "sw/strip.py",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (e > 0)",
     "        below = (scen.award_usd < t_base - 1e-6) & (e > 0)",
     "Q-5: flagged (full-tuition) cells included in the example award"),
    ("N16", "1.1", "sw/ledger.py",
     "    return np.asarray(scen.full_tuition, bool) & (np.asarray(scen.award_usd, float) != np.asarray(ref, float))",
     "    return np.asarray(scen.full_tuition, bool)",
     "P1.1-1: every flagged cell listed as a conflict"),
    ("N17", "1.1", "sw/ledger.py",
     "        ref = parent.award_usd",
     "        ref = cells.award[:, cells.col(cfg[\"cycle\"][\"base_cycle\"])]",
     "P1.1-1: child conflicts judged against the latest-cohort award, not the parent's"),

    # ---- 2.1: Phase 2.1 Python changes [v0.6.2] ----------------------------------------------------------------
    ("N18", "2.1", "sw/strip.py",
     "        below = (~np.asarray(scen.full_tuition, bool)) & (scen.award_usd < t_base - 1e-6) & (e > 0)",
     "        below = (lc.award_base < lc.tuition - 1e-6) & (e > 0)",
     "Q-5 reverted to the P1.1-4 rule (award_base below plan-year tuition)"),
    ("N19", "2.1", "sw/ledger.py",
     "    changed = (ft != np.asarray(parent.full_tuition, bool)) | ((scen.award_usd != parent.award_usd) & ~ft)",
     "    changed = (ft != np.asarray(parent.full_tuition, bool)) | (scen.award_usd != parent.award_usd)",
     "P2-03: ignored award entries counted as award changes"),
    ("N20", "2.1", "sw/ledger.py",
     '                    "gap": None if a is None else (implied - float(a)) / float(a)})',
     '                    "gap": None if a is None else (float(a) - implied) / float(a)})',
     "Q-8f: history reconciliation gap with the wrong sign"),
    ("N21", "2.1", "sw/narrative.py",
     '        return ["Baseline: no parent scenario.", ("awards_ignored", "ignored")]',
     '        return ["Baseline: no parent scenario."]',
     "Q-6, P2-03: Baseline narrative drops ignored award entries"),
    ("N22", "2.1", "sw/config.py",
     '    "budget_basis": "total_aid",',
     '    "budget_basis": "merit",',
     "Q-8e: budget basis defaults to merit"),
    ("N23", "P21", "sw/build.py",
     '    build_id = _sha("|".join([cfg_h, data_h, scen_h, lock_h, code_h, dict_h]).encode())[:12]',
     '    build_id = _sha("|".join([cfg_h, data_h, scen_h, lock_h, dict_h]).encode())[:12]',
     "P21-03 reverted: build id ignores the generator code (retargeted to the Phase 5 build id)"),
    # ---- P3: Phase 3 (reproduce mode, integer counts, Excel-style rounding) -----------------------------------
    ("N24", "P3", "sw/ledger.py",
     "        yld = np.asarray(scen.yield_loaded, float).copy()",
     "        yld = np.clip(response.yield_at(base, award, case) + shift / 100.0, base.floor, base.cap)",
     "Reproduce mode ignores the loaded yields"),
    ("N25", "P3", "sw/ledger.py",
     "    tuition = float(scen.tuition_loaded_usd) if rep else scenario_tuition(cfg, scen.tuition_increase_pct)",
     "    tuition = scenario_tuition(cfg, scen.tuition_increase_pct)",
     "Reproduce mode ignores the loaded tuition"),
    ("N26", "P3", "sw/ledger.py",
     '        raise ConfigError(f"{scen.name}: reproduce mode needs loaded yields and tuition for every scenario")',
     "        return False",
     "Reproduce mode silently falls back to the response when loaded values are missing"),
    ("N27", "P3", "sw/build.py",
     '    if cfg["mode"] == "live" and (cfg["integer_admits"] or cfg["integer_enrolled"]):',
     '    if cfg["mode"] == "live" and cfg["integer_admits"]:',
     "Live build accepts integer enrolled"),
    ("N28", "P3", "sw/reproduce.py",
     "                    apps = float(round(apps))",
     "                    apps = apps",
     "Loader keeps float noise in implied applications"),
    ("N29", "P3", "sw/reproduce.py",
     "        lo = min(bands)",
     '        lo = float(re.sub(r"\\D", "", sp))',
     "'<N' score labels load at N instead of the lowest band"),
    ("N30", "P3", "sw/reproduce.py",
     '            g = "hi" if float(m.group(1)) >= hi_t - 1e-9 else "lo"',
     '            g = "hi" if float(m.group(1)) > hi_t else "lo"',
     "GPA label at the boundary loads as lo"),
    ("N31", "P3", "sw/reproduce.py",
     '                ev.append(("excluded", t))',
     '                ev.append(("below", t))',
     "Counting-rule detection mislabels 'excluded'"),
    ("N32", "P3", "sw/reproduce.py",
     "    return total - round(cut), ",
     "    return total + round(cut), ",
     "need_total adds the need cut instead of subtracting it"),
    ("N33", "P3", "sw/reproduce.py",
     "            return 1.0 + float(pct) / 100.0",
     "            return 1.0 + float(pct)",
     "Pool multiplier from the description not converted from percent"),
    ("N34", "P3", "sw/reproduce.py",
     "                    parent = cand[0]",
     "                    parent = names[k - 1]",
     "Lineage ignores the parent named in the description"),
    ("N35", "P3", "sw/reproduce.py",
     '            ok = abs(ov - fv) <= 100.0 if key == "ntr" else abs(ov - fv) < 1e-6',
     '            ok = abs(ov - fv) <= 1000.0 if key == "ntr" else abs(ov - fv) < 1e-6',
     "NTR pass tolerance widened from $100"),
    ("N36", "P3", "sw/reproduce.py",
     "                    if abs(alt_v - fv) < 1e-6:",
     "                    if False:",
     "Margin mismatch not attributed to the counting rule"),
    ("N37", "P3", "sw/reproduce.py",
     '            elif other[i] == sd["admits"][i]:',
     "            elif False:",
     "Admits difference not attributed to the other application-rounding rule"),
    ("N38", "P3", "sw/config.py",
     '    x15 = np.vectorize(lambda v: float(f"{v:.15g}") if np.isfinite(v) else v, otypes=[float])(a)',
     "    x15 = a",
     "Ledger rounding without the 15-significant-digit step (floor(x + 0.5))"),
    ("N39", "P3", "sw/labels.py",
     "    d = Decimal(format(v, \".15g\")).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)",
     "    d = Decimal(format(v, \".15g\")).quantize(Decimal(1).scaleb(-nd), rounding=\"ROUND_HALF_EVEN\")",
     "Text rounding half to even (Python's own) instead of Excel's half away from zero"),
    # ---- P3.1: Phase 3 completion (DECISIONS Nov 18; R3-3, R3-4) --------------------------------------------
    ("N40", "P3.1", "sw/ledger.py",
     "        apps = xround(apps)",
     "        apps = apps",
     "Reproduce mode does not round applications after the pool multiplier"),
    ("N41", "P3.1", "sw/config.py",
     '    return cfg.get("mode") == "reproduce" and bool((cfg.get("reproduce") or {}).get("round_apps_after_pool", False))',
     '    return bool((cfg.get("reproduce") or {}).get("round_apps_after_pool", False))',
     "Live mode rounds applications when the reproduce setting is on"),
    ("N42", "P3.1", "sw/reproduce.py",
     "        if len(cands) == 1:",
     "        if len(cands) >= 1:",
     "Unknown applications loaded although several values fit (invented)"),
    ("N43", "P3.1", "sw/reproduce.py",
     '                unknown.append((c["cell_id"], y))',
     "                pass",
     "Unknown applications load as known zeros"),
    ("N44", "P3.1", "sw/reproduce.py",
     "            fv = fv - c_file.get(key, 0.0)",
     "            fv = fv",
     "Non-reproducible cells left in the file's figures"),
    ("N45", "P3.1", "sw/ledger.py",
     "                labels.ABA509_AGREES if abs(grid[key] - v) < 1e-6 else labels.ABA509_DIFFERS)",
     "                labels.ABA509_AGREES if abs(grid[key] - v) < 1.5 else labels.ABA509_DIFFERS)",
     "509 counts agree within one student"),
    ("N46", "P3.1", "sw/ledger.py",
     "        if c > 0 and below <= qn + 1e-9 and below + c >= qn - 1e-9:",
     "        if c > 0 and below < qn and below + c >= qn - 1e-9:",
     "509 quartile on a band boundary allows only the lower band"),
    # ---- P2.2: Phase 2.2 (spec v0.6.3 section 0A: BM-1 to BM-6, item B5) ------------------------------------
    ("N47", "P2.2", "sw/risk.py", "    corr = 1.0 / (2 * pct_lattice_n(q))", "    corr = 0.5",
     "Percentile continuity correction 0.5 in place of 1/(2n) (must fail test 2 at q = 0.10)"),
    ("N48", "P2.2", "sw/risk.py", "    E = q * gp - (1 - q) * gm", "    E = q * gp - q * gm",
     "Percentile expected margin weights below t by q"),
    ("N49", "P2.2", "sw/risk.py",
     "    Vq = float(q * q * v[g > 0].sum() + (1 - q) * (1 - q) * v[g < 0].sum()",
     "    Vq = float(v[g > 0].sum() + v[g < 0].sum()",
     "Percentile binomial variance unweighted"),
    ("N50", "P2.2", "sw/risk.py",
     '        "margin_q_t": q * float(lc.enrolled[g > 0].sum()) - (1 - q) * float(lc.enrolled[g < 0].sum()),',
     '        "margin_q_t": float(lc.enrolled[g > 0].sum()) - float(lc.enrolled[g < 0].sum()),',
     "Percentile margin readout is the median margin"),
    ("N51", "P2.2", "sw/risk.py", "    r05 = cf_pct(lc.admits, lc.yld, g, q, s, 0.5)",
     "    r05 = cf_pct(lc.admits, lc.yld, g, q, s, rho)", "Percentile rho 0.5 line uses the configured rho"),
    ("N52", "P2.2", "sw/risk.py", "PCT_APPROX_BELOW = 20 ", "PCT_APPROX_BELOW = 10 ",
     "Approximate flag below 10 expected instead of 20"),
    ("N53", "P2.2", "sw/risk.py", '    for b in sorted(float(x) for x in cfg["score"]["bands"]):',
     '    for b in sorted((float(x) for x in cfg["score"]["bands"]), reverse=True):',
     "Spread band takes the smallest qualifying bound"),
    ("N54", "P2.2", "sw/risk.py",
     '    uns = float(e[~scored].sum()) if cfg["unscored_in_median"] == "below" else 0.0', "    uns = 0.0",
     "Spread band ignores unscored under 'below'"),
    ("N55", "P2.2", "sw/risk.py", "            k = np.minimum(-((-(n_ - m_) * j) // m_), len(pp))",
     "            k = np.minimum(((n_ - m_) * j) // m_, len(pp))", "Exact percentile event uses floor, not ceil"),
    ("N56", "P2.2", "sw/trim.py", '(mode == "below_threshold" or (not np.isnan(s) and s >= floor))',
     '(mode == "below_threshold" or True)', "above_floor protects segment cells below the floor"),
    ("N57", "P2.2", "sw/trim.py", '    protect = mode in ("below_threshold", "above_floor")',
     '    protect = mode == "below_threshold"', "above_floor protects nothing"),
    ("N58", "P2.2", "sw/trim.py", '"p_class_over_cap": risk.class_probs(lc)["p_class_over_cap"]}',
     '"p_class_over_cap": risk.class_probs(lc)["p_class_in_band"]}',
     "Class-size table P(class > cap) is the band probability"),
    ("N59", "P2.2", "sw/strip.py",
     '    be = {"class": breakeven_m(P["M"] - scen.class_target, Q["M"], grid)}',
     '    be = {"class": breakeven_m(P["M"] - scen.class_cap, Q["M"], grid)}',
     "Break-even pool multiplier aims at the cap, not the target"),
    ("N60", "P2.2", "sw/strip.py", "        be[key] = breakeven_m(e_lo, e_hi, grid)",
     "        be[key] = breakeven_m(-e_lo, e_hi, grid)", "Break-even percentile multiplier sign"),
    ("N61", "P2.2", "sw/strip.py", "    corr = 1.0 / (2 * pct_lattice_n(q))", "    corr = 0.5",
     "Pool-strip percentile correction 0.5"),
    ("N62", "P2.2", "sw/strip.py", "                                                       - 2 * rho * q * (1 - q) * gp * gm)",
     "                                                       - 2 * q * (1 - q) * gp * gm)",
     "Pool-strip percentile ignores rho"),
    ("N63", "P2.2", "sw/strip.py", "if (a + b) / 2 - target <= 1e-9)", "if a - target <= 1e-9)",
     "Growth marker picks the row below, not the nearest"),
    ("N64", "P2.2", "sw/risk.py", "    target = ntr_target_effective(lc.cfg) if target is None else target",
     '    target = lc.cfg.get("ntr_target") if target is None else target',
     "Summary P(ntr_y1) ignores the all_jd effective target"),
    ("N65", "P2.2", "sw/strip.py", "        n = risk.cf_ntr(A, yd, lc.w, s, lc.ntr_const, ntr_target)",
     '        n = risk.cf_ntr(A, yd, lc.w, s, lc.ntr_const, cfg.get("ntr_target"))',
     "Yield-strip probability ignores the effective target"),
    ("N66", "P2.2", "sw/strip.py", "    be_ntr = (ntr_target - mean_ntr) / sumwA * 100.0 if",
     '    be_ntr = (cfg.get("ntr_target") - mean_ntr) / sumwA * 100.0 if',
     "Yield-strip NTR break-even ignores the effective target"),
    ("N67", "P2.2", "sw/config.py", '        return float(target) - float(cfg["continuing_ntr_usd"])',
     "        return float(target)", "Effective target does not subtract continuing revenue"),
    ("N68", "P2.2", "sw/config.py",
     "    start = max([y for y in usd if base < y <= plan_year], default=base)\n",
     '    start = max([y for y in usd if base < y <= plan_year and y not in cfg["tuition_increase_by_year"]], '
     'default=base)\n    usd = {y: v for y, v in usd.items() if y not in cfg["tuition_increase_by_year"]}\n',
     "Tuition increase takes precedence over tuition_by_year_usd"),
    ("N69", "P2.2", "sw/ledger.py",
     '        need_rate = float(xround(float(cfg["need"]["total"]) / float(cfg["need"]["reference_class"])))',
     '        need_rate = float(need_total) / float(cfg["need"]["reference_class"])',
     "Reproduce need rate not rounded to whole dollars (B5)"),
    ("N70", "P2.2", "sw/ledger.py", '    need_lump = float(need_total) - float(cfg["need"]["total"])',
     "    need_lump = 0.0", "Need departure dropped (B5; R4-07)"),
    ("N71", "P2.2", "sw/risk.py", "    r = cf_ntr(lc.admits, lc.yld, lc.w, _s(lc), lc.ntr_const, target)",
     "    r = cf_ntr(lc.admits, lc.yld, lc.w, _s(lc), lc.specialty, target)",
     "NTR distribution leaves out the need departure"),
    ("N72", "P2.2", "sw/strip.py", "    mean_ntr = float((lc.w * A * y).sum()) - lc.ntr_const",
     "    mean_ntr = float((lc.w * A * y).sum()) - lc.specialty",
     "Yield-strip NTR mean leaves out the need departure"),
    ("N73", "P2.2", "sw/config.py",
     '    if cfg["ntr_goal_basis"] == "all_jd" and cfg["continuing_ntr_usd"] is None:', "    if False:",
     "all_jd accepted without continuing_ntr_usd"),
    ("N74", "P2.2", "sw/config.py", "        if abs(q * 100 - round(q * 100)) > 1e-9:", "        if False:",
     "q with three decimals accepted"),
    ("N75", "P2.2", "sw/config.py", '        if t not in bands:\n            raise ConfigError(f"score.percentile_targets',
     '        if False:\n            raise ConfigError(f"score.percentile_targets', "Percentile t outside the bands accepted"),
    ("N76", "P2.2", "sw/strip.py", "        ntr = float((e * (T - award)).sum()) - need - lc.ntr_const",
     "        ntr = float((e * (T - award)).sum()) - need - lc.specialty",
     "Tuition what-if leaves out the need departure"),
    # ---- P4: Phase 4 (Distribution: top-quartile merit share, academic positions) -------------------------------
    ("N77", "P4", "sw/ledger.py", "    q = cls / 4.0\n", "    q = cls / 3.0\n", "Top quartile is a third of the class"),
    ("N78", "P4", "sw/ledger.py", "        f = 0.0 if E <= 0 else min(1.0, max(0.0, (q - cum) / E))",
     "        f = 0.0 if E <= 0 else max(0.0, (q - cum) / E)", "Position fraction not capped at 1"),
    ("N79", "P4", "sw/ledger.py", "        f = 0.0 if E <= 0 else min(1.0, max(0.0, (q - cum) / E))",
     "        f = 0.0 if E <= 0 else min(1.0, (q - cum) / E)", "Position fraction not floored at 0"),
    ("N80", "P4", "sw/ledger.py",
     "        return (1, 0.0, GPA_POSITION.index(g)) if s is None else (0, -s, GPA_POSITION.index(g))",
     "        return (-1, 0.0, GPA_POSITION.index(g)) if s is None else (0, -s, GPA_POSITION.index(g))",
     "Unscored positions ranked first"),
    ("N81", "P4", "sw/ledger.py",
     "        return (1, 0.0, GPA_POSITION.index(g)) if s is None else (0, -s, GPA_POSITION.index(g))",
     "        return (1, 0.0, GPA_POSITION.index(g)) if s is None else (0, -s, -GPA_POSITION.index(g))",
     "GPA order reversed within a score band"),
    ("N82", "P4", "sw/ledger.py", "        cum += E\n", "", "Enrolled above a position not accumulated"),
    ("N83", "P4", "sw/ledger.py",
     "        keys.setdefault((None if np.isnan(s) else float(s), cells.gpa_class[i]), []).append(i)\n\n"
     "    def order(k):\n        s, g = k\n",
     "        keys.setdefault((None if np.isnan(s) else float(s), cells.gpa_class[i], cells.residency[i]), [])"
     ".append(i)\n\n    def order(k):\n        s, g = k[0], k[1]\n",
     "Positions split by residency (order within a position matters; runs without a crash, R4-16)"),
    ("N84", "P4", "sw/ledger.py", '            "top_quartile_merit_share": top / merit if merit > 0 else 0.0,',
     '            "top_quartile_merit_share": top / merit if merit > 0 else 1.0,', "Zero merit gives share 1"),
    ("N85", "P4", "sw/ledger.py", "        M = float((e[idx] * lc.award[idx]).sum())",
     "        M = float((lc.admits[idx] * lc.award[idx]).sum())", "Position merit weighted by admits"),
    # ---- R4: the Phase 4 reviewer's surviving Python mutants (Review_Phase4_Build.md section 3) ------------------
    ("R01", "R4", "sw/strip.py", "if (a + b) / 2 - target <= 1e-9)", "if (a + b) / 2 - target < -1e-9)",
     "Growth marker: a tie goes to the lower row (R4-13)"),
    ("R02", "R4", "sw/risk.py", "        if below / N <= q:", "        if below / N < q:",
     "Spread band: share below t strictly less than q (R4-08, R4-13)"),
    # ---- P4.1: Phase 4 review fix pass (hold, one margin per event, break-even notes, need rule, tuition years) ---
    ("N86", "P4.1", "sw/contract.py", "    for name, prefix, _ in SKT + SKQ + PER_SCENARIO_Q:",
     "    for name, prefix, _ in SKT + PER_SCENARIO_Q:", "Hold leaves the percentile ranges in the dump (R4-06)"),
    ("N87", "P4.1", "sw/contract.py", "        return t in held_ts(cfg)", "        return False",
     "Hold leaves the share at or above a median t (R4-06)"),
    ("N88", "P4.1", "sw/contract.py", '    return col.startswith(("margin", "p_median", "p_pct"))',
     '    return col.startswith(("margin", "p_median"))', "Hold leaves the percentile strip columns (R4-06)"),
    ("N89", "P4.1", "sw/contract.py", "if qt[0] != 0.5]", "if True]",
     "Class-size table keeps q = 0.5 percentile columns (R4-03)"),
    ("N90", "P4.1", "sw/strip.py", "    if m > max(grid):", "    if m > max(grid) + 1:",
     "Break-even above the grid shown as a number (R4-04)"),
    ("N91", "P4.1", "sw/strip.py", "        return labels.POOL_BE_ANY if e_hi > 0 else labels.POOL_BE_NOT_REACHED",
     "        return labels.POOL_BE_ANY", "Break-even below zero always 'holds at any pool size' (R4-04)"),
    ("N92", "P4.1", "sw/config.py", "    start = max([y for y in usd if base < y <= plan_year], default=base)",
     "    start = base", "Tuition years before a dollar figure still need an increase (R4-14)"),
    ("N93", "P4.1", "sw/ledger.py",
     '    need_rate = float(cfg["need"]["total"]) / float(cfg["need"]["reference_class"])',
     '    need_rate = float(need_total) / float(cfg["need"]["reference_class"])',
     "Live need departure scales with class (R4-07)"),
    ("N94", "P4.1", "sw/narrative.py", '        parts += [f": {labels.HOLD_POSITION}. "] if hold else',
     '        parts += [f": {labels.HOLD_POSITION}. "] if False else', "Narrative ignores the hold (R4-06)"),
    # ---- P4.2: Phase 4.2 (Review_Phase4_FixPass.md F-1 to F-4, section 7) -----------------------------------------
    ("N95", "P4.2", "sw/contract.py", '        return cfg["score"]["floor"] in held_ts(cfg)', "        return False",
     "Hold leaves the count below the floor when the floor is a held t (F-1)"),
    ("N96", "P4.2", "sw/contract.py",
     '        return float(cfg["gpa"]["hi_at_or_above"]) == float(cfg["gpa"]["median_threshold"])', "        return False",
     "Hold leaves the GPA-hi count, the GPA median's G+ (F-1)"),
    ("N97", "P4.2", "sw/narrative.py",
     '    parts += (["Students below ", ("floor", "g"), f": {labels.HOLD_POSITION}. "] if floor_held else',
     '    parts += (["Students below ", ("floor", "g"), f": {labels.HOLD_POSITION}. "] if False else',
     "Narrative prints the count below a held floor (F-1)"),
    ("N98", "P4.2", "sw/strip.py",
     '    for t in cfg["score"]["median_thresholds"]:\n        g = risk.median_signs(cells, cfg, "score", t)',
     '    for t in cfg["score"]["median_thresholds"][:1]:\n        g = risk.median_signs(cells, cfg, "score", t)',
     "Pool strip shows the first median only (F-4)"),
    ("N99", "P4.2", "sw/strip.py", "        if q == 0.5:\n            continue\n        gq =",
     "        if False:\n            continue\n        gq =", "Pool strip keeps q = 0.5 percentile entries (F-4)"),
    ("N100", "P4.2", "sw/strip.py", 'mp["hi"]["Gp"] - mp["hi"]["Gm"], grid)', 'mp["hi"]["Gp"] + mp["hi"]["Gm"], grid)',
     "Median break-even: hi part's G- added (F-4)"),
    ("N101", "P4.2", "sw/strip.py", "    if e_hi < 0:\n        return labels.POOL_BE_AT_MOST",
     "    if False:\n        return labels.POOL_BE_AT_MOST", "A ceiling break-even shown as a plain number (F-2)"),
    ("N102", "P4.2", "sw/strip.py", '"nearest_m": None if nearest is None else grid[nearest - 1],',
     '"nearest_m": None if nearest is None else float(nearest),', "Growth to date shows the row index (section 7)"),
    ("N103", "P4.2", "sw/contract.py", "for _, tg in ct_ptargets(run.cfg) for k in CASES]",
     "for tg in risk.pct_targets(run.cfg) for k in CASES]", "Percentile contract ranges keep q = 0.5 (F-4)"),
    ("N104", "P4.2", "sw/contract.py",
     '+ [ps["pool_breakeven_m"][("median", t)] for t in cfg["score"]["median_thresholds"]]',
     '+ [ps["pool_breakeven_m"][("median", t)] for t in cfg["score"]["median_thresholds"][:1]]',
     "Break-even dump carries the first median only (F-4)"),
    ("N105", "P4.2", "sw/contract.py", 'for x in (f"margin_score_{t:g}", f"p_median_score_{t:g}")]',
     'for x in (f"p_median_score_{t:g}", f"margin_score_{t:g}")]', "Pool strip median column names swapped (F-4)"),
    ("N106", "P4.2", "sw/contract.py", 'for x in (r["median"][t]["margin"],', 'for x in (r["median"][t]["p"],',
     "Pool strip dump: median margin replaced by its probability (F-4)"),
    ("N107", "P4.2", "sw/lo.py",
     "and not (cell.alignment is not None and cell.alignment.wrap_text) and c == 1:\n"
     "                # column A may run on into an empty column B; a section title across its whole (empty) row\n"
     "                last = maxc if is_title(cell) else 2",
     "and not (cell.alignment is not None and cell.alignment.wrap_text):\n"
     "                # column A may run on into an empty column B; a section title across its whole (empty) row\n"
     "                last = maxc", "Render: unwrapped text runs on into empty columns, the Nov 20 rule (item 6)"),
    ("N108", "P4.2", "sw/lo.py", "                if over > cap - GAP_PT:", "                if over > cap:",
     "Render: no gap kept before a neighbouring text (colliding headers)"),
    ("N109", "P4.2", "sw/lo.py", "    return [r for r in runs if len(r) >= 2]", "    return []",
     "Render: held strip columns not collapsed (section 7)"),
    ("N110", "P4.2", "sw/lo.py", "        if across > 1:\n            fit_heading_to_ab(ws, header_row, maxc)",
     "        if False:\n            fit_heading_to_ab(ws, header_row, maxc)",
     "Render: a wide section's title and notes cut on continued pages (section 7)"),
    ("N111", "P4.2", "sw/lo.py",
     "    if text_pt(cell.value, bold, size) <= (cap if is_title(cell) else ab):\n        return\n    ws.merge_cells(",
     "    if True:\n        return\n    ws.merge_cells(", "Render: page 1 title cut at the print area"),
    ("N112", "P4.2", "sw/lo.py", "            ws.cell(1, c).fill = copy(t1.fill)", "            pass",
     "Render: title fill on column A only (section 7)"),
    ("N113", "P4.2", "sw/lo.py",
     "        if not any(is_num(ws.cell(x.row, c - 1).value) for x in texts):\n            continue",
     "        if True:\n            continue", "Render: text after a number not padded (section 7)"),
    ("N114", "P4.2", "sw/lo.py", '            if x == float(cond[2:cond.index("]")]):', "            if False:",
     "Render: the lowest band's format read as a number"),
    ("N115", "P4.2", "sw/lo.py", "                if cell.value in (labels.HOLD_POSITION, labels.CT_NOT_APPLICABLE):",
     "                if False:",
     "Render: the collapsed hold column wraps (held strip taller)"),
    ("N116", "P4.2", "sw/lo.py", "    w = _AFM[bool(bold)]", "    w = _AFM[False]",
     "Render: bold text measured as regular"),
    ("N117", "P4.2", "sw/lo.py", "                if c in first and r == src_head:\n                    v = labels.HELD_COLUMNS",
     "                if False:\n                    v = labels.HELD_COLUMNS", "Render: collapsed column keeps a held figure's header"),
    # ---- P5: Phase 5, client presentation (spec v0.6.4 section 0B, CP-1 to CP-6) -----------------------------------
    ("N118", "P5", "sw/dictionary.py", '    return fill(row(rid)["client_label"], **kw)',
     '    return fill(row(rid)["analyst_name"], **kw)', "Workbook prints the code name, not the dictionary label (CP-1)"),
    ("N119", "P5", "sw/workbook.py", '            if DD.tier(rid) == "technical" and sec != "H":',
     "            if False:", "Technical rows stay in their section instead of moving to H (CP-3)"),
    ("N120", "P5", "sw/dictionary.py", "    return (TIER_RANK.get(tier(rid), 9), order(rid), inst)",
     "    return (order(rid), inst)", "Rows sorted by order alone: headline rows not first (CP-3)"),
    ("N121", "P5", "sw/build.py",
     '    build_id = _sha("|".join([cfg_h, data_h, scen_h, lock_h, code_h, dict_h]).encode())[:12]',
     '    build_id = _sha("|".join([cfg_h, data_h, scen_h, lock_h, code_h]).encode())[:12]',
     "Build id ignores dictionary.csv (CP-1)"),
    ("N122", "P5", "sw/workbook.py", "        self.printed.append((sec, rid, lab))\n        write(lab)",
     "        write(lab)", "Definitions leave out the section rows (CP-3)"),
    ("N123", "P5", "sw/dictionary.py", "    return float(v) if v else 1e9", "    return 0.0",
     "Dictionary order ignored (rows in queue order)"),
    # P5.1 (spec 0C): two-part s, the cleanup items and the render fixes
    ("N124", "P5.1", "sw/risk.py",
     '    return {"s_year": s_year, "s_base": s_base, "s": math.sqrt(s_year * s_year + s_base * s_base), "H": H}',
     '    return {"s_year": s_year, "s_base": s_base, "s": s_year, "H": H}', "s is s_year alone (O37)"),
    ("N125", "P5.1", "sw/risk.py", "    s_base = math.sqrt(float(((1 - y) / (A * y)).sum()) / (H * H))",
     "    s_base = math.sqrt(float(((1 - y) / (A * y)).sum()) / H)", "s_base divides by H, not H squared (O37)"),
    ("N126", "P5.1", "sw/risk.py", "    s_base = math.sqrt(float(((1 - y) / (A * y)).sum()) / (H * H))",
     "    s_base = math.sqrt(float(((1 - y) / A).sum()) / (H * H))", "s_base drops the yield from the denominator"),
    ("N127", "P5.1", "sw/risk.py", "def _s(lc):\n    return total_s(lc.cfg, lc.cells)",
     'def _s(lc):\n    return float(lc.cfg["risk"]["common_shock_sd"])', "Closed forms use s_year, not s (O37)"),
    ("N128", "P5.1", "sw/strip.py",
     "    s = risk.total_s(cfg, lc.cells)                 # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)",
     '    s = float(cfg["risk"]["common_shock_sd"])', "Yield strip uses s_year, not s (O37)"),
    ("N129", "P5.1", "sw/strip.py", "    s = risk.total_s(cfg, cells)                    # [v0.6.5, O37]",
     '    s = float(cfg["risk"]["common_shock_sd"])', "Pool strip uses s_year, not s (O37)"),
    ("N130", "P5.1", "sw/ledger.py",
     "    s = risk.total_s(cfg, lc.cells)                 # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)",
     '    s = float(cfg["risk"]["common_shock_sd"])', "Segment variance uses s_year, not s (O37)"),
    ("N131", "P5.1", "sw/labels.py", '    if source == "public":\n        return SHOCK_LABEL.format(',
     '    if False:\n        return SHOCK_LABEL.format(', "Public shock source shows the illustrative label"),
    ("N132", "P5.1", "sw/labels.py", "    if shock_on(shock_source):\n        if p < 0.05:",
     '    if shock_source == "illustrative":\n        if p < 0.05:', "Tail display dropped under public (0C)"),
    ("N133", "P5.1", "sw/narrative.py", '        return POOL_SAME if v == 1 else f"{v:g}{POOL_TIMES}"',
     '        return f"{v:g}{POOL_TIMES}"', "Narrative reads '1 x last year's' (P5-2)"),
    ("N134", "P5.1", "sw/lo.py", "        nrows -= collapse_not_used(ws, maxc, nrows)            # [v0.6.5, P5-2]",
     "        nrows -= 0", "Render: whole-JD-program rows not collapsed (P5-2)"),
    ("N135", "P5.1", "sw/lo.py", "    if 0 < q < cap:\n        return t[:q + 1]", "    if 0 < q < cap:\n        return t[:cap]",
     "Render: long page titles cut mid-phrase (P5-2)"),
    ("N136", "P5.1", "sw/lo.py", "            head = page_title(text, cap=45)", "            head = text",
     "Render: a wide section's whole title squeezed into A:B (P5-2)"),
    ("N137", "P5.1", "sw/ledger.py", '    return money(lc)["ntr_y1"] - money(base_lc)["ntr_y1"]',
     '    return money(base_lc)["ntr_y1"] - money(lc)["ntr_y1"]', "Baseline comparison is Baseline minus scenario (P5-1)"),
    ("N138", "P5.1", "sw/workbook.py", '        note = "\\n".join([note] + extra)', "        note = note",
     "Overview leaves out the middle-case and convention lines (P5-1, P5-4)"),
    ("N139", "P5.1", "sw/workbook.py", '            n3.append(DD.lab("chart_clamp_note"))                     # [v0.6.5, P5-5]',
     "            pass", "Chance chart's note does not say what is set at build (P5-5)"),
    ("N140", "P5.1", "sw/lo.py", "        if oneline:                                 # a one-line text may widen its column past the workbook width\n            w = max(w, width_for_pt(oneline + PAD_PT + GAP_PT))",
     "        if oneline:\n            pass", "Render: the class-table status wraps to three lines (P5-2)"),
    ("N141", "P5.1", "sw/workbook.py", '            "formula: published tuition in the base year",',
     '            "formula: tuition_by_cohort at base_cycle",', "Inputs note carries config keys (P5-3)"),
]

# Excel-formula mutants [v0.6.2, P2-01] (spec section 11, test 20; run with --excel). Each changes one formula string in
# sw/workbook.py; the workbook is rebuilt, recalculated in LibreOffice and run against tests 3, 8, 9 and 18. Sources:
#   XL   the 13 survivors of Review_Phase2_Build.md section 2, reconstructed from its table (the review's own mutant
#        code was not saved); E-number = the review's X-number
#   XL+  the review's 34 caught mutants, reconstructed from its scope (formula strings in sw/workbook.py; their
#        descriptions were not published), numbered in the remaining slots E02 to E46
#   2.1  mutants of the Phase 2.1 workbook changes, E48 to E59
#   P21  the review's X09 as worded in Review_Phase2_1_Fix_Pass.md (override adds instead of replacing), E60 to E62
W = "sw/workbook.py"
EXCEL_MUTANTS = [
    ("E01", "XL", W, '''f"IF({ft_c}=1,{T},MIN({lever},{T}))"''', '''f"IF({ft_c}=1,{T},{lever})"''',
     "Award base not capped at tuition for an unflagged cell (review X01)"),
    ("E02", "XL+", W, '''f'*IF({LVf("bonus_min_score")}="",1,IF(''', '''f'*IF(1,1,IF(''',
     "Incentive eligibility ignores bonus_min_score"),
    ("E03", "XL+", W, '''IF({S_("upper")}=1,{LVf("pool_multiplier")},1)*\'''', '''{LVf("pool_multiplier")}*\'''',
     "Pool multiplier applied below the pool threshold"),
    ("E04", "XL+", W, '''f'(1+{LVf("segment_pool_lift_pct")}/100*{B("in_seg")})')''',
     '''f'(1+{LVf("segment_pool_lift_pct")}/100)')''', "Segment lift applied outside the segment"),
    ("E05", "XL", W,
     '''            yf = (f'MIN({S_("cap")},MAX({S_("floor")},MIN({S_("cap")},MAX({S_("floor")},{S_("y0")}+in_slope_{k}/100*'
                  f'({B("award")}-{S_("a0")})/1000))+{B("shift")}/100))')''',
     '''            yf = (f'MIN({S_("cap")},MAX({S_("floor")},{S_("y0")}+in_slope_{k}/100*'
                  f'({B("award")}-{S_("a0")})/1000))+{B("shift")}/100')''',
     "Yield: outer clip (after the shift) removed (review X05)"),
    ("E06", "XL", W,
     '''            yf = (f'MIN({S_("cap")},MAX({S_("floor")},MIN({S_("cap")},MAX({S_("floor")},{S_("y0")}+in_slope_{k}/100*'
                  f'({B("award")}-{S_("a0")})/1000))+{B("shift")}/100))')''',
     '''            yf = (f'MIN({S_("cap")},MAX({S_("floor")},{S_("y0")}+in_slope_{k}/100*'
                  f'({B("award")}-{S_("a0")})/1000+{B("shift")}/100))')''',
     "Yield: inner clip (response, before the shift) removed (review X06)"),
    ("E07", "XL+", W, '''f'MIN({B("award_base")}+{bonus_usd}*{B("elig")},{T})\'''', '''f'{B("award_base")}+{bonus_usd}*{B("elig")}\'''',
     "Award with incentive not capped at tuition"),
    ("E08", "XL+", W, '''lever = f'IF({LVf("award_scale_with_tuition")}=1,{aw_c}*(1+{P}/100),{aw_c})\'''', '''lever = f'{aw_c}\'''',
     "Awards never scale with tuition"),
    ("E09", "XL", W, '''IF({LVf("yield_shift_pts_in")}<>"",{LVf("yield_shift_pts_in")},\'''', '''IF(0,0,\'''',
     "In-state yield-shift override ignored (review X09)"),
    ("E10", "XL", W, """f'IF({nt}="",0,{nt}-in_need_total)'""", """'"0"'""",
     "need_total override on Levers ignored (review X10; R4-07: the departure)"),
    ("E11", "XL+", W, '''f'IF({B("in_seg")}*({LVf("yield_shift_pts_segment")}<>"")=1,{LVf("yield_shift_pts_segment")},\'''',
     '''f'IF(0,0,\'''', "Segment yield-shift override ignored"),
    ("E12", "XL+", W, '''IF({LVf("yield_shift_pts_out")}<>"",{LVf("yield_shift_pts_out")},\'''', '''IF(0,0,\'''',
     "Out-of-state yield-shift override ignored"),
    ("E13", "XL+", W, '''IF(({B("award")}>={S_("award_lo")}-\'''', '''IF(({B("award")}>={S_("award_lo")}-0*\'''',
     "Evidence tolerance ignored below the observed range"),
    ("E14", "XL+", W, '''f'{T}-{B("award")}-{NR}\'''', '''f'{T}-{B("award")}\'''', "Net tuition weight without need"),
    ("E15", "XL+", W, '''f"ROUND(in_tuition_base*(1+{LVf('tuition_increase_pct')}/100)/in_tuition_rounding_usd,0)"''',
     '''f"ROUND(in_tuition_base*(1+{LVf('tuition_increase_pct')}/100)/in_tuition_rounding_usd+0.5,0)"''',
     "Scenario tuition rounded up instead of to the nearest step"),
    ("E16", "XL+", W, '''return f"1-NORMSDIST(({d['CAP']}+0.5-{M})/{SDV})"''', '''return f"1-NORMSDIST(({d['CAP']}-{M})/{SDV})"''',
     "P(class over cap) without the continuity correction"),
    ("E17", "XL+", W, '''        V = f"(SUMPRODUCT({A},{Y},1-{Y})+{sd}^2*{M}^2)"''', '''        V = f"(SUMPRODUCT({A},{Y},1-{Y}))"''',
     "Class variance without the shock term"),
    ("E18", "XL+", W, '''return f"IF({gross}>0,{aid}/({gross}),0)"''', '''return f"IF({gross}>0,{merit}/({gross}),0)"''',
     "Discount rate counts merit only"),
    ("E19", "XL+", W, '''return f"SUMPRODUCT(({AW}>={d['T']}-0.000001)*{E})"''', '''return f"SUMPRODUCT(({AW}>={d['T']}-10000)*{E})"''',
     "Full-tuition count with a $10,000 tolerance"),
    ("E20", "XL+", W, '''Ca = f"SUMPRODUCT(({I}>0)*(({Ep}<={Es})*{Ep}+({Ep}>{Es})*{Es})*{I})"''',
     '''Ca = f"SUMPRODUCT(({I}>0)*{Ep}*{I})"''', "C_any without the elementwise minimum"),
    ("E21", "XL+", W, '''-{Ep}*{dp['w']}))"''', '''-{Ep}*{d['w']}))"''', "dNTR prices the parent with the child's weights"),
    ("E22", "XL+", W, '''VS = f"(SUMPRODUCT({SEG},{A},{Y},1-{Y})+{sd}^2*{MS}^2)"''', '''VS = f"(SUMPRODUCT({SEG},{A},{Y},1-{Y}))"''',
     "Segment variance without the shock term"),
    ("E23", "XL", W, '''1-NORMSDIST(({ceil_x(gl)}-0.5-{MS})/\'''', '''1-NORMSDIST(({gl}-0.5-{MS})/\'''',
     "Segment goal not rounded up in P(segment goal) (review X23)"),
    ("E24", "XL+", W, '''r_ = rho if name == "p_median_t" else "0.5"''', '''r_ = rho''',
     "rho 0.5 sensitivity uses the configured rho"),
    ("E25", "XL+", W, '''return f"1-NORMSDIST((-0.5-({gp}-{gm}))/SQRT(MAX({vm},1E-300)))"''',
     '''return f"1-NORMSDIST((0-({gp}-{gm}))/SQRT(MAX({vm},1E-300)))"''', "P(median) without the continuity correction"),
    ("E26", "XL+", W, '''es = f"SUMPRODUCT(({d['scored']}=1)*{E})"''', '''es = f"SUM({E})"''',
     "Share at or above t over all enrolled, not enrolled with a score"),
    ("E27", "XL+", W, '''f = (f'IF({c("scored")}=0,IF(in_unscored_in_median="excluded",0,-1),\'''', '''f = (f'IF({c("scored")}=0,-1,\'''',
     "Unscored counted below the score median whatever unscored_in_median says"),
    ("E28", "XL", W, '''for key in ("rate", "award", "ft"))''', '''for key in ("rate", "award"))''',
     "Validity check ignores the full_tuition column (review X28)"),
    ("E29", "XL+", W, '''for f in L.VALIDITY_FIELDS)''', '''for f in L.VALIDITY_FIELDS[:1])''',
     "Validity check compares the pool multiplier only"),
    ("E30", "XL+", W, '''M = f"({P('lo', 'M')}+{m}*{P('hi', 'M')})"''', '''M = f"({P('lo', 'M')}+{P('hi', 'M')})"''',
     "Pool strip: class ignores the multiplier"),
    ("E31", "XL+", W, '''V = f"({P('lo', 'V')}+{m}*{P('hi', 'V')}+{sd}^2*{M}^2)"''', '''V = f"({P('lo', 'V')}+{m}*{P('hi', 'V')})"''',
     "Pool strip: class variance without the shock"),
    ("E32", "XL", W, '''{C(4)}*{C(5)}*MAX(0,{C(3)}-{fr})/{C(3)},0)"''', '''{C(4)}*{C(5)},0)"''',
     "Trim: removable enrollment ignores floor_rate (review X32)"),
    ("E33", "XL+", W, '''({info['M']}-{Nref}-{C(8)})/{C(7)}''', '''({info['M']}-{Nref})/{C(7)}''',
     "Trim: removed share ignores what earlier cells removed"),
    ("E34", "XL", W, '''f"{rL}-({rL}-{fr})*INDEX(''', '''f"{rL}-{rL}*INDEX(''', "Trim: trimmed rate ignores floor_rate (review X34)"),
    ("E35", "XL+", W, '''f = f"SUMPRODUCT(({d['scored']}=1)*({d['score_lo']}={b:g})*({AB}-{AN}))"''',
     '''f = f"SUMPRODUCT(({d['scored']}=1)*({d['score_lo']}={b:g})*({AN}-{AB}))"''', "Class table: admits cut with the wrong sign"),
    ("E36", "XL", W, '''f"IF({sa}>=in_pooling_min_admits,{se}/{sa},''', '''f"IF({sa}>in_pooling_min_admits,{se}/{sa},''',
     "Segment pool needs more than the pool size (review X36)"),
    ("E37", "XL+", W, '''+in_pooling_k*{c('ypool')})/({c('n')}+in_pooling_k),''', '''+in_pooling_k*{c('ypool')})/({c('n')}),''',
     "Partial pooling denominator without k"),
    ("E38", "XL", W, '''-2*in_shock_corr*{Gp}*{Gm}))"''', '''-2*{Gp}*{Gm}))"''', "Pool strip median ignores rho (review X38)"),
    ("E39", "XL+", W, '''self.fx(sheet, r, cc, f'MIN(IF({ft_c}=1,{Tp},MIN({lev},{Tp}))+{bonus_usd}*{B("elig")},{Tp})',''',
     '''self.fx(sheet, r, cc, f'{B("award")}',''', "Tuition what-if: awards not recomputed at T(p)"),
    ("E40", "XL+", W, '''(SUM({E})*{Tp}-{ntr})/(SUM({E})*{Tp})''', '''(SUM({E})*{Tp}-{ntr}-{SP})/(SUM({E})*{Tp})''',
     "Tuition what-if discount column wrong"),
    ("E41", "XL+", W, '''cond = f"({FT}=0)*({LEV}<in_tuition_base-0.000001)*({E}>0)"''',
     '''cond = f"({LEV}<in_tuition_base-0.000001)*({E}>0)"''', "Example award: flagged cells included"),
    ("E42", "XL", W, '''self.s_fx(self.sr, 1, f"SUMPRODUCT(({A}>0)*''', '''self.s_fx(self.sr, 1, f"0*SUMPRODUCT(({A}>0)*''',
     "Yield-strip clip count always 0 (review X42)"),
    ("E43", "XL+", W, '''({d["TGT"]}-SUMPRODUCT({A},{Y}))/SUM({A})*100''', '''({d["CAP"]}-SUMPRODUCT({A},{Y}))/SUM({A})*100''',
     "Class break-even aims at the cap"),
    ("E44", "XL+", W, '''/SUMPRODUCT({W},{A})*100,""))\'''', '''/SUM({A})*100,""))\'''', "NTR break-even with the wrong denominator"),
    ("E45", "XL+", W, '''f"SUMPRODUCT(({Rs}<>{Rp})*1)"''', '''f"SUMPRODUCT(({Rs}<{Rp})*1)"''',
     "Admit rates changed counts decreases only"),
    ("E46", "XL+", W, '''f"IF(({ft}=1)*({aw}<>{refv})=1,1,0)"''', '''f"IF(({ft}=1)=1,1,0)"''',
     "P1.1-1 conflict flag on every flagged cell"),
    ("E47", "XL", W, "f'IF({Mref}-{N}>{RK}+0.000000001,{xs(labels.CT_SHORTFALL",
     "f'IF({Mref}-{N}>{Mref}+0.000000001,{xs(labels.CT_SHORTFALL",
     "Class table never reports the shortfall (review X47)"),
    # ---- 2.1 ----
    ("E48", "2.1", W, '''({LEV}<in_tuition_base-0.000001)''', '''({LEV}<{T}-0.000001)''',
     "Q-5: example award judged against plan-year tuition"),
    ("E49", "2.1", W, '''aw_terms = f"({Fs}<>{Fp})+({As}<>{Ap})*({Fs}=0)"''', '''aw_terms = f"({Fs}<>{Fp})+({As}<>{Ap})"''',
     "P2-03: ignored award entries counted as changes on Levers"),
    ("E50", "2.1", W, '''f"SUMPRODUCT(({Fs}=1)*({As}<>{Aref}))"''', '''f"SUMPRODUCT(({Fs}=1)*1)"''',
     "P2-03: ignored count includes every flagged cell"),
    ("E51", "2.1", W, '''default = "INDEX(in_seg_names,1)" if len(cfg["segments"]) == 1 else '""\'''', '''default = '""\'''',
     "P2-07: blank Levers segment means no segment"),
    ("E52", "2.1", W, '''xr = f'IF(in_budget_basis="merit",{mr},{ar})\'''', '''xr = ar''', "Q-8e: budget_basis ignored"),
    ("E53", "2.1", W, '''TEXT(({imp}-{act})/{act}*100,"0.0")''', '''TEXT(({act}-{imp})/{act}*100,"0.0")''',
     "Q-8f: reconciliation gap with the wrong sign"),
    ("E54", "2.1", W, '''{PL}/SUMPRODUCT({E0},{EL})''', '''{PL}/SUM({E0})''',
     "Q-8d: implied bonus over all Baseline enrolled, not those in scope"),
    ("E55", "2.1", W, '''{stale},{xs(labels.EXACT_CURRENT)})))\'''', '''{xs(labels.EXACT_CURRENT)},{xs(labels.EXACT_CURRENT)})))\'''',
     "P2-06: exact probability never marked stale"),
    ("E56", "2.1", W, '''f'IF({self.inp_list["median_thresholds"][0]}={t0:g},"OK",{rb(f"{t0:g}")})\'''', '''f'"OK"\'''',
     "P2-06: rebuild check on the first median threshold never fires"),
    ("E57", "2.1", W, '''{xs(labels.SCOPE_ERROR)},"OK")\'''', '''"OK","OK")\'''', "P2-07: scope error never shown"),
    ("E58", "2.1", W, '''f'IF(({a1(r, c0 + 2, False)}=1)*({a1(r, c0 + 1, False)}<>{aref})=1,\'''',
     '''f'IF(({a1(r, c0 + 2, False)}=1)=1,\'''', "P2-03: note marks every flagged cell"),
    ("E59", "2.1", W, '''f'IF(in_protect_segment={xs(ps)},"OK",{rb(ps)})\'''', '''f'"OK"\'''',
     "P2-06: rebuild check on protect_segment never fires"),
    # ---- P21: the review's X09 as it was meant [v0.6.2, P21-02] ----
    ("E60", "P21", W, '''IF({LVf("yield_shift_pts_in")}<>"",{LVf("yield_shift_pts_in")},\'''',
     '''IF({LVf("yield_shift_pts_in")}<>"",{LVf("yield_shift_pts_in")}+{LVf("yield_shift_pts")},\'''',
     "In-state override adds to the global shift instead of replacing it (review X09)"),
    ("E61", "P21", W, '''IF({LVf("yield_shift_pts_out")}<>"",{LVf("yield_shift_pts_out")},\'''',
     '''IF({LVf("yield_shift_pts_out")}<>"",{LVf("yield_shift_pts_out")}+{LVf("yield_shift_pts")},\'''',
     "Out-of-state override adds to the global shift"),
    ("E62", "P21", W, '''=1,{LVf("yield_shift_pts_segment")},\'''',
     '''=1,{LVf("yield_shift_pts_segment")}+{LVf("yield_shift_pts")},\'''',
     "Segment override adds to the global shift"),
    # ---- P3: Phase 3 (reproduce builds, integer branches, mode switch) ----------------------------------------
    ("E63", "P3", W, '''                yf = (f'IF(in_mode="Reproduce",{ref("Reproduce", self.r0p + i, self.pblock[s.name] + 2)},{yf})')''',
     "                yf = yf", "Ledger yield ignores the Reproduce sheet in mode Reproduce"),
    ("E64", "P3", W, """            tf = f'IF(in_mode="Reproduce",{ref("Reproduce", self.prow["tuition"], self.pblock[s.name])},{tf})'""",
     "            tf = tf", "Ledger tuition ignores the loaded tuition in mode Reproduce"),
    ("E65", "P3", W, """f'IF(in_integer_admits=1,ROUND({B("apps")}*{B("rate")},0),'""",
     """f'IF(in_integer_admits=1,({B("apps")}*{B("rate")}),'""", "Integer admits not rounded"),
    ("E66", "P3", W, """f'IF(in_integer_enrolled=1,ROUND({B("mu")},0),{B("mu")})'""",
     """f'IF(in_integer_enrolled=1,{B("mu")},{B("mu")})'""", "Integer enrolled not rounded"),
    ("E67", "P3", W, """f'IF(in_integer_admits=1,ROUND({a1f}*{B("rate")},0),{a1f}*{B("rate")})'""",
     """f'IF(in_integer_admits=1,({a1f}*{B("rate")}),{a1f}*{B("rate")})'""", "Admits at pool multiplier 1 not rounded"),
    ("E68", "P3", W, "                nbad = int(sum(int(pyc(run.lcs[s][k]).sum()) for s in S))",
     "                nbad = 0", "Checks expect OK for the integrity counts whatever the ledger holds"),
    ("E69", "P3", W, '''-{self.PR(s.name, 'award')})^2>0.25)*1)"''',
     '''-{self.PR(s.name, 'rate')})^2>0.25)*1)"''', "Reproduce check compares awards with admit rates"),
    ("E70", "P3", W, '''f'IF(in_mode="Live","OK",{xs(labels.MODE_LIVE_BUILD)})', "OK")''',
     '''f'IF(in_mode="Reproduce","OK",{xs(labels.MODE_LIVE_BUILD)})', "OK")''', "Live-build mode check inverted"),
    ("E71", "P3", W, '''self.val("Reproduce", r, c0 + 2, float(ld["yield"][i]), "in_r4")''',
     '''self.val("Reproduce", r, c0 + 2, float(ld["yield"][i]) + 0.01, "in_r4")''', "Reproduce sheet shows other yields than the ledger's"),
    # ---- P3.1: Phase 3 completion (DECISIONS Nov 18; R3-3, R3-4) --------------------------------------------
    ("E72", "P3.1", W, """        return f'IF((in_mode="Reproduce")*(in_round_apps_after_pool=1)=1,ROUND({f},0),{f})'""",
     """        return f'IF((in_mode="Reproduce")*(in_round_apps_after_pool=1)=1,({f}),{f})'""",
     "Ledger applications not rounded in mode Reproduce"),
    ("E73", "P3.1", W, """                         "" if unknown is not None and unknown[i, j] else apps, "n0")""",
     """                         apps, "n0")""", "History shows unknown applications as 0"),
    ("E74", "P3.1", W, """IF(({C}-{A})^2<1E-12,""", """IF(({C}-{A})^2>1E-12,""", "509 count verdict inverted"),
    ("E75", "P3.1", W, """                f'IF({given}=0,{xs(labels.ABA509_NOT_RUN.format(y=y))},""",
     """                f'IF({given}<0,{xs(labels.ABA509_NOT_RUN.format(y=y))},""",
     "509 Checks row never reports 'not run'"),
    # ---- P2.2 (spec v0.6.3 section 0A) ----------------------------------------------------------------------
    ("E76", "P2.2", W, '    return f"1/(2*{f})"', '    return "0.5"', "Excel continuity correction 0.5"),
    ("E77", "P2.2", W, """f'IF({c("score_lo")}>={self.inp_list["pct_t"][j]},1,-1))')""",
     """f'IF({c("score_lo")}>{self.inp_list["pct_t"][j]},1,-1))')""", "Percentile sign: a cell at t counts below"),
    ("E78", "P2.2", W, '            return f"1-NORMSDIST((-{cr}-({q}*{gp}-(1-{q})*{gm}))/SQRT(MAX({vq},1E-300)))"',
     '            return f"1-NORMSDIST((-0.5-({q}*{gp}-(1-{q})*{gm}))/SQRT(MAX({vq},1E-300)))"',
     "Summary percentile probability uses 0.5"),
    ("E79", "P2.2", W, 'return f"{q}*SUMPRODUCT(({G}=1)*{E})-(1-{q})*SUMPRODUCT(({G}=-1)*{E})"',
     'return f"{q}*SUMPRODUCT(({G}=1)*{E})-{q}*SUMPRODUCT(({G}=-1)*{E})"', "Summary percentile margin weights"),
    ("E80", "P2.2", W, '(wrap(f"1-NORMSDIST(({CAP}+0.5-{cls})/SQRT(MAX({Vc},1E-300)))"), row_vals[2])]',
     '(wrap(f"1-NORMSDIST(({CAP}-0.5-{cls})/SQRT(MAX({Vc},1E-300)))"), row_vals[2])]',
     "Class-table P(class > cap) continuity correction"),
    ("E81", "P2.2", W, 'out.append((wrap(f"1-NORMSDIST((-{cr}-({q}*{gp}-(1-{q})*{gm}))/SQRT(MAX({vq},1E-300)))"),',
     'out.append((wrap(f"1-NORMSDIST((-0.5-({q}*{gp}-(1-{q})*{gm}))/SQRT(MAX({vq},1E-300)))"),',
     "Class-table percentile probability uses 0.5"),
    ("E82", "P2.2", W, '-2*in_shock_corr*{q}*(1-{q})"', '-2*{q}*(1-{q})"', "Pool-strip percentile ignores rho"),
    ("E83", "P2.2", W, """be_x(f"({P('lo', 'M')}-{self.LV(s, 'class_target')})", P("hi", "M"))""",
     """be_x(f"({P('lo', 'M')}-{self.LV(s, 'class_cap')})", P("hi", "M"))""",
     "Break-even pool multiplier aims at the cap"),
    ("E84", "P2.2", W, """self.s_fx(self.sr, 2 + len(meds) + c, be_x(elo, ehi), be[1 + len(meds) + c], "r3r")""",
     """self.s_fx(self.sr, 2 + len(meds) + c, be_x(f"(-{elo})", ehi), be[1 + len(meds) + c], "r3r")""",
     "Break-even percentile multiplier sign"),
    ("E85", "P2.2", W, """f'-(1+in_pool_ytd_growth))<=0.000000001)*1)))')""",
     """f'-(in_pool_ytd_growth))<=0.000000001)*1)))')""",
     "Growth marker compares with growth, not 1 + growth"),
    ("E86", "P2.2", W, "IF({self.pool_nearest}={m},", "IF({self.pool_nearest}={m}+0.1,",
     "Growth marker one row off"),
    ("E87", "P2.2", W, """IF(in_ntr_goal_basis="all_jd",in_ntr_target-in_continuing_ntr_usd,'""",
     """IF(in_ntr_goal_basis="all_jd",in_ntr_target,'""", "Effective target ignores continuing revenue"),
    ("E88", "P2.2", W, """f = (f'IF(in_ntr_target_eff="","",1-NORMSDIST((in_ntr_target_eff-""",
     """f = (f'IF(in_ntr_target_eff="","",1-NORMSDIST((in_ntr_target-""",
     "Summary P(ntr_y1) reads ntr_target"),
    ("E89", "P2.2", W, """                   (f'IF(in_ntr_target_eff="","",1-NORMSDIST((in_ntr_target_eff-""",
     """                   (f'IF(in_ntr_target_eff="","",1-NORMSDIST((in_ntr_target-""",
     "Yield-strip P(ntr_y1) reads ntr_target"),
    ("E90", "P2.2", W, """IF(SUMPRODUCT({W},{A})<>0,(in_ntr_target_eff-'""", """IF(SUMPRODUCT({W},{A})<>0,(in_ntr_target-'""",
     "Yield-strip NTR break-even reads ntr_target"),
    ("E91", "P2.2", W, """            f = f'IF({usd}="",{prev},{usd}/in_tuition_base)'""",
     """            f = f'IF({usd}="",{prev},{prev})'""", "Levers tuition ignores tuition_by_year_usd"),
    ("E92", "P2.2", W, """f'IF(SUMPRODUCT((in_score_bands={tr})*1)>0,"OK","target score "&{tr}&" is not a band lower bound")', "OK")""",
     """'"OK"', "OK")""", "Band-bound check never fires"),
    ("E93", "P2.2", W, """f'IF(in_score_floor={fl:g},"OK",{rb(f"{fl:g}")})', "OK")""", """'"OK"', "OK")""",
     "Floor rebuild check never fires"),
    ("E94", "P2.2", W, """f'IF({qr}={q!r},"OK",{rb(f"{q:g}")})', "OK")""", """'"OK"', "OK")""",
     "q rebuild check never fires"),
    ("E95", "P2.2", W, """nrf = f'IF(in_mode="Reproduce",ROUND(in_need_total/in_need_reference_class,0),{nrf})'""",
     """nrf = f'IF(in_mode="Reproduce",in_need_total/in_need_reference_class,{nrf})'""",
     "Reproduce need rate not rounded (B5)"),
    ("E96", "P2.2", W, '        nrf = "in_need_total/in_need_reference_class"',
     """        nrf = f'IF({nt}="",in_need_total,{nt})/in_need_reference_class'""",
     "Need departure also scales with class (the pre-R4-07 live rule)"),
    ("E97", "P2.2", W, """        aid = f"({merit}+{d['NR']}*{cls}+{d['K']})\"""",
     """        aid = f"({merit}+{d['NR']}*{cls}+{d['SPEC']})\"""", "Aid leaves out the need departure"),
    ("E98", "P2.2", W, '*{E})+{U})/{N}<={q},{b},-1)"', '*{E})+{U})/{N}>={q},{b},-1)"',
     "Spread band comparison reversed"),
    ("E99", "P2.2", W, """{c}&" to below "&INDEX(in_score_bands,{k}-1))))')""",
     """{c}&" to below "&INDEX(in_score_bands,{k}+1))))')""", "Spread band text names the band below"),
    ("E100", "P2.2", W, "return f'IF({gm}<{risk.PCT_APPROX_BELOW},", "return f'IF({gm}>{risk.PCT_APPROX_BELOW},",
     "Approximation flag reversed"),
    ("E101", "P2.2", W, """in_continuing_ntr_usd+{gross}-{aid},'""", """{gross}-{aid},'""",
     "Projected JD net tuition leaves out continuing revenue"),
    ("E102", "P2.2", W, '            SP = self.g("middle", s)["K"]', '            SP = "0"',
     "Tuition what-if leaves out specialty"),
    ("E103", "P2.2", W, """(f"{Wm}-{self.g('middle', s)['K']}", row["ntr_mean"])""", """(f"{Wm}", row["ntr_mean"])""",
     "Pool-strip NTR mean leaves out specialty"),
    ("E104", "P2.2", W, """            nrf = f'IF(in_mode="Reproduce",""", """            nrf = f'IF(in_mode="Live",""",
     "Reproduce need rule behind the wrong mode"),
    # ---- P4: Phase 4 (Distribution sheet; section 4 labels in the Summary section notes and on Trim) -----------
    ("E105", "P4", W, 'f"SUM({E})/4"', 'f"SUM({E})/3"', "Distribution: top quartile is a third of the class"),
    ("E106", "P4", W, 'f"IF({Ec}<=0,0,MIN(1,MAX(0,({qref}-{Cc})/{Ec})))"', 'f"IF({Ec}<=0,0,MAX(0,({qref}-{Cc})/{Ec}))"',
     "Distribution: position fraction not capped at 1"),
    ("E107", "P4", W, 'f"IF({Ec}<=0,0,MIN(1,MAX(0,({qref}-{Cc})/{Ec})))"', 'f"IF({Ec}<=0,0,MIN(1,({qref}-{Cc})/{Ec}))"',
     "Distribution: position fraction not floored at 0"),
    ("E108", "P4", W, 'f"IF({Ec}<=0,0,MIN(1,MAX(0,({qref}-{Cc})/{Ec})))"', 'f"MIN(1,MAX(0,({qref}-{Cc})/{Ec}))"',
     "Distribution: no guard for a position with no enrolled"),
    ("E109", "P4", W, 'f"{a1(r - 1, c0 + 2, False)}+{a1(r - 1, c0, False)}"', 'f"{a1(r - 1, c0 + 2, False)}"',
     "Distribution: enrolled above a position not accumulated"),
    ("E110", "P4", W, 'cond = (f"({SC}=0)*({GP}={gcell})" if sc is None', 'cond = (f"({GP}={gcell})" if sc is None',
     "Distribution: unscored position also counts scored cells"),
    ("E111", "P4", W, 'else f"({SC}=1)*({SL}={bcell})*({GP}={gcell})")', 'else f"({SC}=1)*({SL}={bcell})")',
     "Distribution: scored position ignores the GPA class"),
    ("E112", "P4", W, 'f"SUMPRODUCT({cond}*{SP})"', 'f"SUMPRODUCT({cond}*{E})"',
     "Distribution: position merit is enrolled, not dollars"),
    ("E113", "P4", W, 'f"IF({m}>0,{tm}/{m},0)"', 'f"IF({m}>0,{tm}/{m},1)"', "Distribution: zero merit gives share 1"),
    ("E114", "P4", W, "self.r0v + hi_i, cm + j)}-{ref('Levers', self.r0v + lo_i,",
     "self.r0v + lo_i, cm + j)}-{ref('Levers', self.r0v + hi_i,", "Distribution: step size sign reversed"),
    ("E115", "P4", W, "        if shock and self.shock_on:\n            t += ", "        if False:\n            t += ",
     "Summary section notes lose SHOCK_LABEL (test 7)"),
    ("E116", "P4", W, 'Middle case. " + labels.RESPONSE_LABEL + ". "', 'Middle case. "',
     "Trim title loses RESPONSE_LABEL (test 7)"),
    # ---- R4: the Phase 4 reviewer's Excel mutants (Review_Phase4_Build.md section 3; RX01, RX02, RX05 to RX07
    # survived there) ---------------------------------------------------------------------------------------------
    ("RX01", "R4", W, """fp = (f'IF({c("scored")}=0,IF(in_unscored_in_median="excluded",0,-1),'""",
     """fp = (f'IF({c("scored")}=0,0,'""", "Excel percentile sign: unscored always 0 (ignores 'below')"),
    ("RX02", "R4", W, """U = f'IF(in_unscored_in_median="below",SUMPRODUCT(({SC}=0)*{E}),0)'""", 'U = "0"',
     "Excel spread band: unscored term dropped under 'below'"),
    ("RX03", "R4", W, """lambda s: (f'IF(in_ntr_goal_basis="all_jd",in_continuing_ntr_usd,{NU})',""",
     """lambda s: ('in_continuing_ntr_usd',""", "Continuing-revenue row shown under entering_y1"),
    ("RX04", "R4", W, """return f if name == "p_ntr_y1_ge_target" else f'IF(in_ntr_goal_basis="all_jd",{f},"")'""",
     "return f", "P(JD goal) shown under entering_y1"),
    ("RX05", "R4", W, """self.fx("Inputs", rt, VC + i, self.inp_list["median_thresholds"][med_i], t, "inh_int")""",
     """self.val("Inputs", rt, VC + i, t, "in_int")""", "Inputs: a q = 0.5 target's t is a static value"),
    ("RX06", "R4", W, "IF(({c}={lo0:g})*({c}<=0)=1,", "IF(0=1,", "Spread text for the lowest band as '0 to below'"),
    ("RX07", "R4", W,
     """self.fx("Inputs", r, VC + i, f"({self.tuition_factor_x(y)}-1)*100", plan_increase_pct(cfg, y), "pp")""",
     """self.val("Inputs", r, VC + i, plan_increase_pct(cfg, y), "pp")""",
     "Inputs: implied tuition increase is a static value"),
    # ---- P4.1: Phase 4 review fix pass (Excel) -------------------------------------------------------------------
    ("E117", "P4.1", W, "                if held:\n                    self.s_hold_cells(self.sr, 2, len(S), merge=False)",
     "                if False:\n                    self.s_hold_cells(self.sr, 2, len(S), merge=False)",
     "Hold: contract ranges left blank instead of the hold text (R4-06)"),
    ("E118", "P4.1", W, 'self.name(K.range_name("top_quartile_merit_share", "DIST"), sh, r0, 2,',
     'self.name(K.range_name("top_quartile_merit_share", "DIST"), sh, r0 - len(CASES), 2,',
     "DIST_TOP_QUARTILE_MERIT_SHARE over the merit-to-top-quartile rows (R4-05)"),
    ("E119", "P4.1", W, "IF({m}>MAX(in_pool_grid),{ABV}", "IF({m}>MIN(in_pool_grid),{ABV}",
     "Break-even: above the grid tested against the grid's minimum (R4-04)"),
    ("E120", "P4.1", W, "                    f'{xs(labels.NOT_USED)})')", "                    '\"\")')",
     "Projected JD row blank under entering_y1 (R4-12)"),
    ("E121", "P4.1", W, """f'IF((in_ntr_goal_basis="all_jd")*(in_continuing_ntr_usd="")=1,""",
     """f'IF((in_ntr_goal_basis="all_jd")*(in_continuing_ntr_usd="none")=1,""",
     "Checks: all_jd with a blank continuing_ntr_usd not reported (R4-11)"),
    ("E122", "P4.1", W, "                        if c in held:", "                        if False:",
     "Hold: strip columns keep their figures (R4-06)"),
    ("E123", "P4.1", W, "            self.s_hold_cells(self.sr, 2, len(S), merge)",
     '            self.s_txt(self.sr, 2, "")', "Hold: display rows left blank (R4-06)"),
    ("E124", "P4.1", W, "<=0.000000001)*1)))')", "<-0.000000001)*1)))')",
     "Excel growth marker: a tie goes to the lower row (R4-13)"),
    # ---- P4.2: Phase 4.2 (Review_Phase4_FixPass.md F-1 to F-4, section 7) -----------------------------------------
    ("E125", "P4.2", W, "                    if self.hold:                                                     # F-1\n"
     "                        self.s_hold_cells(self.sr, c0 + c, 1, merge=False)\n                    else:\n"
     "                        v = ps[\"med_parts\"]",
     "                    if False:                                                     # F-1\n"
     "                        self.s_hold_cells(self.sr, c0 + c, 1, merge=False)\n                    else:\n"
     "                        v = ps[\"med_parts\"]", "Hold: working values keep the median parts (F-1)"),
    ("E126", "P4.2", W, "                    if self.hold:                                                     # F-1\n"
     "                        self.s_hold_cells(self.sr, c0 + c, 1, merge=False)\n                    else:\n"
     "                        v = ps[\"pct_parts\"]",
     "                    if False:                                                     # F-1\n"
     "                        self.s_hold_cells(self.sr, c0 + c, 1, merge=False)\n                    else:\n"
     "                        v = ps[\"pct_parts\"]", "Hold: working values keep the percentile parts (F-1)"),
    ("E127", "P4.2", W, 'f"-2*in_shock_corr*{Gp}*{Gm}))")', 'f"-2*{Gp}*{Gm}))")',
     "Pool strip medians ignore rho (F-4 columns)"),
    ("E128", "P4.2", W, "Gp = f\"({P('lo', f'Gp_m{i}')}+{m}*{P('hi', f'Gp_m{i}')})\"",
     "Gp = f\"({P('lo', 'Gp_m0')}+{m}*{P('hi', 'Gp_m0')})\"", "Pool strip: every median reads the first's G+ (F-4)"),
    ("E129", "P4.2", W, "INDEX(in_pool_grid,1+SUMPRODUCT(", "(0+1+SUMPRODUCT(",
     "Growth to date shows the row index, not the multiplier (section 7)"),
    ("E130", "P4.2", W, """f'IF({ehi}<0,{xs(pre)}&TEXT({m},"0.000")&{xs(post)},{m})))))')""",
     """f'IF(0,{xs(pre)}&TEXT({m},"0.000")&{xs(post)},{m})))))')""",
     "Excel ceiling break-even shown as a plain number (F-2)"),
    ("E131", "P4.2", W, "ehi = f\"({P('hi', f'Gp_m{i}')}-{P('hi', f'Gm_m{i}')})\"",
     "ehi = f\"({P('hi', f'Gp_m{i}')}+{P('hi', f'Gm_m{i}')})\"", "Excel median break-even: hi part's G- added (F-4)"),
    ("E132", "P4.2", W, "                if self.hold:                                                   # R4-06\n"
     "                    self.s_hold_cells(self.sr, 2, nb - 1, merge=False)",
     "                if False:                                                   # R4-06\n"
     "                    self.s_hold_cells(self.sr, 2, nb - 1, merge=False)",
     "Hold: break-evens for medians and percentiles printed (R4-06, F-4)"),
    ("E133", "P4.2", W, "self._contract_block(S, name, prefix, [j for j, _ in K.ct_ptargets(self.cfg)])",
     "self._contract_block(S, name, prefix, list(range(len(self.ptargets))))",
     "Percentile contract ranges keep q = 0.5 rows (F-4)"),
    ("E134", "P4.2", W, "        r_print, c_print = self.sr, self.sum_maxc\n        self.sw_contract(S)",
     "        self.sw_contract(S)\n        r_print, c_print = self.sr, self.sum_maxc",
     "Contract ranges inside the Summary print area (item 3)"),
    ("E135", "P4.2", W, '        self.f["band"] = F(dict(base, num_format=bf))',
     '        self.f["band"] = F(dict(base, num_format="General"))', "Lowest band printed as 0 (section 7)"),
    ("E136", "P4.2", W, 'heads += [self.head("OUT-127", band=self.band_text(b)) for b in bands]',
     'heads += [self.head("OUT-127", band=b) for b in bands]', "Class-table header 'admits cut, 0' (section 7)"),
    ("E137", "P4.2", W, "items = [(N[k], getattr(labels, k)) for k in", "items = [(k, getattr(labels, k)) for k in",
     "Legend shows the label constant names (section 7)"),
    ("E138", "P4.2", W, 'self.f["hold"] = F(dict(base, text_wrap=True, valign="top", align="left", indent=1))',
     'self.f["hold"] = F(dict(base, text_wrap=True, valign="top"))', "Hold text not padded (section 7)"),
    ("E139", "P4.2", W, '                self.ws["Summary"].write_blank(self.sr, c, None, self.f["sec"])',
     "                pass", "Workbook title fill on column A only (section 7)"),
    ("E140", "P4.2", W, 'NAR.outcome_parts(nt, self.hold, self._held("enrolled_below_floor"))',
     "NAR.outcome_parts(nt, self.hold, False)", "Excel narrative prints the count below a held floor (F-1)"),
    ("E141", "P4.2", W, '            self.ws["Summary"].merge_range(r, 2, r, 1 + max(len(self.S), 6), "", self.f["t"])',
     "            pass", "Summary header's shock label not merged (cut in the render)"),
    ("E142", "P4.2", W, 'state="held" if self.hold else "not held"))]', 'state="not held"))]',
     "Legend says 'not held' on a held build"),
    # ---- P5: Phase 5, client presentation (Overview links, chart references, chart data, the render) -------------
    ("E143", "P5", W, 'self.fx(sh, r, 2 + j, ref("Summary", srow, 2 + j), self.expected[("Summary", srow, 2 + j)],',
     'self.fx(sh, r, 2 + j, ref("Summary", srow + 1, 2 + j), self.expected[("Summary", srow, 2 + j)],',
     "Overview figure reads the next Summary row (CP-4)"),
    ("E144", "P5", W, """f = f'TEXT({clo},"#,##0")&" to "&TEXT({chi},"#,##0")'""",
     """f = f'TEXT({chi},"#,##0")&" to "&TEXT({clo},"#,##0")'""", "Overview likely range written high to low"),
    # [v0.6.5] retargeted Nov 30: Phase 5.1 (P5-2) renamed the Overview hold format "hold" to "hold_ov"; same intent
    ("E145", "P5", W, 'self.fx(sh, r, 2, ref("Summary", srow, 2), labels.HOLD_POSITION, "hold_ov")',
     'self.fx(sh, r, 2, ref("Summary", srow, 3), labels.HOLD_POSITION, "hold_ov")',
     "Overview held row reads a blank cell of the merged hold text"),
    ("E146", "P5", W, 'ch.add_series({"name": DD.label("OUT-008"), "categories": cats, "values": sumrow("OUT-008"),',
     'ch.add_series({"name": DD.label("OUT-008"), "categories": cats, "values": sumrow("OUT-009"),',
     "Class chart draws the low end of the range (CP-5 chart 1)"),
    ("E147", "P5", W, '"y_error_bars": {"type": "custom", "plus_values": Q(*cp), "minus_values": Q(*cm),',
     '"y_error_bars": {"type": "custom", "plus_values": Q(*cm), "minus_values": Q(*cp),',
     "Class chart error bars swapped"),
    ("E148", "P5", W, 'data_row(lab, [num_or_na(ref("Summary", rr, 2 + j), ex(rr, j)) for j in range(nS)], "prob")',
     'data_row(lab, [num_or_na(ref("Summary", rr + 1, 2 + j), ex(rr, j)) for j in range(nS)], "prob")',
     "Chance chart data reads the next Summary row (CP-5 chart 3)"),
    ("E149", "P5", W, "ci_ = 2 + K.strip_columns(cfg)[which].index(col_name)",
     "ci_ = 3 + K.strip_columns(cfg)[which].index(col_name)", "Strip charts read the next strip column"),
    ("E150", "P5", W, "ra, rb = r0_ + j * ng_, r0_ + (j + 1) * ng_ - 1", "ra, rb = r0_, r0_ + ng_ - 1",
     "Every scenario's strip series reads Baseline's rows"),
    ("E151", "P5", W, """f = f"SUMPRODUCT(({d['scored']}=1)*({d['score_lo']}={b:g})*{d['spend']})\"""",
     """f = f"SUMPRODUCT(({d['scored']}=1)*{d['spend']})\"""", "Merit by band ignores the band (CP-5 chart 8)"),
    ("E152", "P5", W, 'ci = 2 + ncols.index("ntr_y1")', 'ci = 2 + ncols.index("discount_entering_y1")',
     "Class-size chart reads the discount column (CP-5 chart 5)"),
    ("E153", "P5", W, '        rg = srow("OUT-042")', '        rg = srow("OUT-041")',
     "Revenue chart's goal line reads the JD goal row, not the entering-class goal"),
    ("E154", "P5", W, "        if not self.hold:\n            for ti in range(len(self.targets)):",
     "        if True:\n            for ti in range(len(self.targets)):", "Held medians drawn in the chance chart"),
    ("E155", "P5", W, "return self.BASE_GREY if j == 0 else", "return self.PALETTE[0] if j == 0 else",
     "Baseline not neutral grey in the charts (CP-5)"),
    ("E156", "P5", "sw/lo.py", 'ws = _transcribe(rc_wb["Overview"], wb, "Overview", cache, clamp=illustrative,',
     'ws = _transcribe(rc_wb["Overview"], wb, "Overview", cache, clamp=False,',
     "Render: Overview probabilities beyond 5% / 95% not clamped"),
    ("E157", "P5", "sw/lo.py", '    CH.draw(wb, ws, spec["inserts"])', "    pass", "Render: the PDF carries no charts"),
    ("E158", "P5", "sw/lo.py", "        ws.hide()", "        pass", "Render: the value sheets print"),
    # P5.1 (spec 0C)
    ("E159", "P5.1", W, 'formula="SQRT(in_common_shock_sd^2+in_s_base^2)")', 'formula="SQRT(in_common_shock_sd^2)")',
     "Excel s leaves out s_base (O37)"),
    ("E160", "P5.1", W, "/{len(terms)}^2)\")", "/{len(terms)})\")", "Excel s_base divides by H (O37)"),
    ("E161", "P5.1", W, '''        sd, rho = "in_s", "in_shock_corr"                         # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)
        M = f"SUM({MU})"''', '''        sd, rho = "in_common_shock_sd", "in_shock_corr"
        M = f"SUM({MU})"''', "Summary and contract variances read s_year (O37)"),
    ("E162", "P5.1", W, '''        sd = "in_s"                                                  # [v0.6.5, O37]''',
     '''        sd = "in_common_shock_sd"''', "Pool strip variances read s_year (O37)"),
    ("E163", "P5.1", W, '''        sd, rho = "in_s", "in_shock_corr"                         # [v0.6.5, O37] s = sqrt(s_year^2 + s_base^2)
        NS = xs(labels.NO_SEGMENT_CELLS)''', '''        sd, rho = "in_common_shock_sd", "in_shock_corr"
        NS = xs(labels.NO_SEGMENT_CELLS)''', "Class-size table variances read s_year (O37)"),
    ("E164", "P5.1", W, '''ref("History", htr, self.hcol["admits"] + j)''', '''ref("History", htr, self.hcol["apps"] + j)''',
     "Excel s_base reads applications, not admits (O37)"),
    ("E165", "P5.1", W, '''"H": str(self.shock["H"]),
            "s": "ROUND(in_s,3)"})''', '''"H": str(self.shock["H"]),
            "s": "ROUND(in_common_shock_sd,3)"})''', "Excel label's total reads s_year (O37)"),
    ("E166", "P5.1", W, "XL_SHOCK_ON = '((in_shock_source=\"illustrative\")+(in_shock_source=\"public\")>0)'",
     "XL_SHOCK_ON = '(in_shock_source=\"illustrative\")'", "Excel clamp and label off under public (0C)"),
    ("E167", "P5.1", "sw/narrative.py", '''IF(({ss}="illustrative")+({ss}="public")>0,IF({r}<0.05''',
     '''IF({ss}="illustrative",IF({r}<0.05''', "Excel narrative probabilities not clamped under public (0C)"),
    ("E168", "P5.1", "sw/narrative.py", "        return f'IF({r}=1,{xs(POOL_SAME)},{r}&{xs(POOL_TIMES)})'",
     "        return f'{r}&{xs(POOL_TIMES)}'", "Excel narrative reads '1 x last year's' (P5-2)"),
    ("E169", "P5.1", W, '''            return f"({self.fm('ntr_y1', k, s)})-({self.fm('ntr_y1', k, self.S[0].name)})"''',
     '''            return f"({self.fm('ntr_y1', k, self.S[0].name)})-({self.fm('ntr_y1', k, s)})"''',
     "Excel Baseline comparison is Baseline minus scenario (P5-1)"),
    ("E170", "P5.1", W, '''            return self.cref("ntr_change_vs_baseline", "middle", s), self.vals["ntr_change_vs_baseline"][s]''',
     '''            return self.cref("ntr_y1", "middle", s), self.vals["ntr_change_vs_baseline"][s]''',
     "Summary comparison row reads revenue, not the change (P5-1)"),
    ("E171", "P5.1", W, "        NU = xs(labels.NOT_USED)", "        NU = xs(labels.NOT_USED_ENTERING)",
     "Excel whole-program rows read the long text (P5-2)"),
    ("E172", "P5.1", "sw/lo.py", "    ws.repeat_rows(2)", "    ws.repeat_rows(3)",
     "Render: the Overview repeats its first section title, not its heading row"),
]

# PD-1 [v0.6.6, spec 0D]: its mutants, and earlier mutants retargeted with the same intent where PD-1 rewrote their
# target text (tests/mutants_pd1.py; each retargeted description says what changed)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mutants_pd1 import PD1_EXCEL_MUTANTS, PD1_MUTANTS, RETARGETED  # noqa: E402


def _retarget(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED:
            o, n, note = RETARGETED[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in PD-1: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget(MUTANTS) + PD1_MUTANTS
EXCEL_MUTANTS = _retarget(EXCEL_MUTANTS) + PD1_EXCEL_MUTANTS

# PD-1.1 [spec 0D, "PD-1.1 fix pass"]: its mutants, and earlier mutants (PD-1's included) retargeted with the same intent
# where PD-1.1 rewrote their target text (tests/mutants_pd11.py)
from mutants_pd11 import PD11_EXCEL_MUTANTS, PD11_MUTANTS, RETARGETED_PD11  # noqa: E402


def _retarget11(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED_PD11:
            o, n, note = RETARGETED_PD11[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in PD-1.1: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget11(MUTANTS) + PD11_MUTANTS
EXCEL_MUTANTS = _retarget11(EXCEL_MUTANTS) + PD11_EXCEL_MUTANTS

# Polish pass [spec 0E]: its mutants, and earlier mutants retargeted with the same intent where the polish pass rewrote
# their target text (tests/mutants_polish.py)
from mutants_polish import POLISH_EXCEL_MUTANTS, POLISH_MUTANTS, RETARGETED_POLISH  # noqa: E402


def _retarget_polish(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED_POLISH:
            o, n, note = RETARGETED_POLISH[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in the polish pass: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget_polish(MUTANTS) + POLISH_MUTANTS
EXCEL_MUTANTS = _retarget_polish(EXCEL_MUTANTS) + POLISH_EXCEL_MUTANTS

# Polish fix pass [spec 0F]: its mutants, and earlier mutants retargeted where the fix pass rewrote their target text
# (tests/mutants_polish_fix.py; N180 redesigned there, PP-14 b)
from mutants_polish_fix import FIX_EXCEL_MUTANTS, FIX_MUTANTS, RETARGETED_FIX  # noqa: E402


def _retarget_fix(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED_FIX:
            o, n, note = RETARGETED_FIX[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in the polish fix pass: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget_fix(MUTANTS) + FIX_MUTANTS
EXCEL_MUTANTS = _retarget_fix(EXCEL_MUTANTS) + FIX_EXCEL_MUTANTS

# Final polish follow-up [spec 0G]: its mutants, and earlier mutants retargeted where this pass rewrote their target
# text (tests/mutants_final.py)
from mutants_final import FINAL_EXCEL_MUTANTS, FINAL_MUTANTS, RETARGETED_FINAL  # noqa: E402


def _retarget_final(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED_FINAL:
            o, n, note = RETARGETED_FINAL[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in the final polish follow-up: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget_final(MUTANTS) + FINAL_MUTANTS
EXCEL_MUTANTS = _retarget_final(EXCEL_MUTANTS) + FINAL_EXCEL_MUTANTS

# Last polish fixes [spec 0H]: its mutants, and earlier mutants retargeted where this pass rewrote their target text
# (tests/mutants_last.py)
from mutants_last import LAST_EXCEL_MUTANTS, LAST_MUTANTS, RETARGETED_LAST  # noqa: E402


def _retarget_last(lst):
    out = []
    for m in lst:
        if m[0] in RETARGETED_LAST:
            o, n, note = RETARGETED_LAST[m[0]]
            m = (m[0], m[1], m[2], o, n, f"{m[5]} [retargeted in the last polish fixes: {note}]")
        out.append(m)
    return out


MUTANTS = _retarget_last(MUTANTS) + LAST_MUTANTS
EXCEL_MUTANTS = _retarget_last(EXCEL_MUTANTS) + LAST_EXCEL_MUTANTS

# Survivors accepted because they cannot change any result on valid input: id -> reason. Empty unless a run shows
# a survivor that meets that bar.
EQUIVALENT = {}


def _copy_tree(dst):
    """Copy the prototype, everything except output/ and caches [v0.6.2, P2-02]: requirements.lock feeds the build id,
    so a partial copy fails test 3's two-builds test in every run."""
    ign = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc", ".DS_Store")
    for name in os.listdir(ROOT):
        if name in ("output", "__pycache__", ".pytest_cache", ".DS_Store"):
            continue
        s, d = os.path.join(ROOT, name), os.path.join(dst, name)
        if os.path.isdir(s):
            shutil.copytree(s, d, ignore=ign)
        else:
            shutil.copy2(s, d)


def _test_files(excel=False):
    if excel:
        return [f"tests/{n}" for n in EXCEL_TESTS]
    names = sorted(f for f in os.listdir(os.path.join(ROOT, "tests")) if f.startswith("test_") and f.endswith(".py"))
    return [f"tests/{n}" for n in names if n not in SLOW_LAST] + [f"tests/{n}" for n in SLOW_LAST if n in names]


def _env(excel=False, count_file=None):
    # Python mode sets SW_SKIP_EXCEL: the workbook tests (3, 8, 9, 10, 18) compare Excel with Python, so any Python
    # mutant would fail them; that mode measures the Python tests only. Excel mode runs the workbook tests.
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    env.pop("SW_SKIP_EXCEL", None)
    if not excel:
        env["SW_SKIP_EXCEL"] = "1"
    if count_file:
        env["SW_COLLECT_COUNT_FILE"] = count_file
    return env


def _first_failure(stdout):
    for ln in stdout.splitlines():
        if ln.startswith(("FAILED", "ERROR")):
            return ln
    return ""


def _test_id(caught_by):
    """'FAILED tests/x.py::test_y - msg' -> 'tests/x.py::test_y'."""
    s = caught_by.split(" ", 1)[1] if " " in caught_by else caught_by
    return s.split(" - ", 1)[0].strip()


def _run_suite(work, excel, timeout, stop_first):
    count_file = os.path.join(work, "collected.txt")
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *(["-x"] if stop_first else []),
           *_test_files(excel), *[a for d in DESELECT for a in ("--deselect", d)]]
    try:
        r = subprocess.run(cmd, cwd=work, env=_env(excel, count_file), capture_output=True, text=True,
                           timeout=timeout)
        code, out = r.returncode, r.stdout
    except subprocess.TimeoutExpired:
        code, out = "timeout", ""
    collected = None
    if os.path.exists(count_file):
        with open(count_file) as f:
            collected = int(f.read().strip() or -1)
    return code, out, collected


def run_one(m, timeout, excel, base_count):
    mid, src, path, old, new, desc = m
    work = tempfile.mkdtemp(prefix=f"sw_mut_{mid}_")
    try:
        _copy_tree(work)
        f = os.path.join(work, path)
        text = open(f).read()
        n = text.count(old)
        if n != 1:
            return {"id": mid, "source": src, "file": path, "description": desc, "status": "not applied",
                    "detail": f"pattern found {n} times"}
        with open(f, "w") as fh:
            fh.write(text.replace(old, new))
        t0 = time.time()
        code, out, collected = _run_suite(work, excel, timeout, stop_first=True)
        secs = round(time.time() - t0, 1)
        status = classify(mid, code, collected, base_count)
        return {"id": mid, "source": src, "file": path, "description": desc, "status": status, "seconds": secs,
                "collected": collected, "caught_by": _first_failure(out) if status == "caught" else "",
                "reason": EQUIVALENT.get(mid, "")}
    finally:
        shutil.rmtree(work, ignore_errors=True)


# [v0.6.8, PP-14] Statuses. A run that reaches the time limit is "timeout", never "caught": no test failed, and a loaded
# machine can cause it as easily as the mutant. A timeout or a survivor is unresolved until a rerun with --only catches
# the mutant by a failing test.
UNRESOLVED = ("survived", "timeout", "not applied", "count mismatch", "not run")   # [v0.6.9, PF-04] "not run"


def classify(mid, code, collected, base_count):
    """A mutant run's status from the suite's exit code ("timeout" when the run hit the limit), the number of tests it
    collected and the baseline's count."""
    if code == "timeout":
        return "timeout"
    if collected != base_count:
        return "count mismatch"
    if code == 0:
        return "equivalent" if mid in EQUIVALENT else "survived"
    return "caught"


def exit_status(results):
    """1 while any mutant in results is unresolved (survived, timeout, not applied, count mismatch); else 0."""
    return 1 if any(r["status"] in UNRESOLVED for r in results) else 0


def combine(full, reruns, defined=None):
    """[v0.6.8, PP-14] The standing of each mutant once the full run and the later reruns (--only) are read, in time
    order: a rerun that catches a mutant by a failing test resolves it; a later rerun's status replaces an earlier one's.
    full and reruns are report dicts (as written by main); reruns of the other mode are ignored. Returns {id: result}
    with a "resolved_by" key on every result a rerun replaced. [v0.6.9, PF-04] defined (the IDs of the mode's mutant
    list): a mutant first run in a rerun counts from that rerun; a defined mutant with no result at all is "not run"
    (unresolved), so a mutant added after the full run cannot be left out of the standing."""
    out = {r["id"]: dict(r) for r in full["results"]}
    for rr in sorted(reruns, key=lambda d: d.get("finished", "")):
        if rr.get("mode") != full.get("mode"):
            continue
        for r in rr["results"]:
            if r["id"] in out or (defined is not None and r["id"] in defined):
                out[r["id"]] = dict(r, resolved_by=rr.get("name", "rerun"))
    if defined is not None:
        for i in defined:
            if i not in out:
                out[i] = {"id": i, "status": "not run"}
        out = {i: r for i, r in out.items() if i in set(defined)}     # a mutant no longer defined has no standing
    return out


def baseline(timeout, excel):
    """The unmutated suite in a scratch copy made the same way as the mutant copies. Returns (ok, summary, count)."""
    work = tempfile.mkdtemp(prefix="sw_mut_base_")
    try:
        _copy_tree(work)
        code, out, collected = _run_suite(work, excel, timeout, stop_first=False)
        line = out.strip().splitlines()[-1] if out.strip() else ""
        return code == 0, line, collected, _first_failure(out)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--only", default="", help="comma-separated mutant IDs")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per suite run")
    ap.add_argument("--excel", action="store_true",
                    help="run the Excel-formula mutants against the workbook tests (EXCEL_TESTS) in LibreOffice")
    ap.add_argument("--deselect", action="append", default=[],
                    help="pytest node-id prefix to leave out of every run, baseline included (repeatable); for "
                         "example the reproduce pass-criterion tests while they report known mismatches")
    ap.add_argument("--standing", action="store_true",
                    help="print the full run's results combined with the later --only reruns of the same mode, and "
                         "exit 1 while any timeout or survivor is unresolved; runs nothing")
    args = ap.parse_args()
    if args.standing:
        sys.exit(standing(args.excel))
    DESELECT.extend(args.deselect)

    pool = EXCEL_MUTANTS if args.excel else MUTANTS
    ids = [m[0] for m in MUTANTS + EXCEL_MUTANTS]
    assert len(ids) == len(set(ids)), "duplicate mutant IDs"
    chosen = pool
    if args.only:
        want = set(args.only.split(","))
        unknown = want - {m[0] for m in pool}
        if unknown:
            sys.exit(f"unknown mutant IDs for this mode: {sorted(unknown)}")
        chosen = [m for m in pool if m[0] in want]

    # Baseline [v0.6.2, P2-02]: always run, in a copy made like the mutant copies; its collected-test count is the
    # count every mutant run must match.
    ok, line, base_count, fail = baseline(args.timeout, args.excel)
    print(f"unmutated suite ({'Excel' if args.excel else 'Python'} mode): {line}; {base_count} tests collected")
    if not ok:
        sys.exit(f"the unmutated suite fails in the scratch copy ({fail}); fix it before running the mutation check")

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        results = list(ex.map(lambda m: run_one(m, args.timeout, args.excel, base_count), chosen))
    wall = round(time.time() - t0, 1)

    print(f"\n{'ID':<5} {'src':<4} {'status':<14} {'sec':>6}  description / caught by")
    for r in results:
        extra = r.get("reason") or r.get("caught_by") or r.get("detail", "")
        if r["status"] == "count mismatch":
            extra = f"collected {r.get('collected')} tests, baseline {base_count}"
        print(f"{r['id']:<5} {r['source']:<4} {r['status']:<14} {r.get('seconds', 0):>6}  {r['description']}"
              + (f"\n{'':<32}{extra}" if extra else ""))
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"\n{len(results)} mutants: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
          + f" ({wall} s, {args.jobs} jobs)")
    # [v0.6.8, PP-14] timeouts on their own line: none of them is a catch
    touts = [r["id"] for r in results if r["status"] == "timeout"]
    print(f"timeouts (not caught; rerun with --only on an idle machine): {len(touts)}"
          + (f" ({', '.join(touts)})" if touts else ""))

    # Which tests catch the mutants; warn when one test accounts for most catches [v0.6.2, P2-02].
    by_test = {}
    for r in results:
        if r["status"] == "caught" and r["caught_by"]:
            by_test[_test_id(r["caught_by"])] = by_test.get(_test_id(r["caught_by"]), 0) + 1
    caught = sum(by_test.values())
    warning = ""
    if caught:
        top, top_n = max(by_test.items(), key=lambda kv: kv[1])
        print(f"catching tests: {len(by_test)}; most catches: {top} ({top_n} of {caught})")
        if caught >= 5 and top_n > caught / 2:
            warning = (f"WARNING: one test accounts for {top_n} of {caught} catches ({top}). Check that it tests the "
                       "mutated logic rather than failing for an unrelated reason.")
            print(warning)

    out_dir = os.path.join(ROOT, "output", "mutation")
    os.makedirs(out_dir, exist_ok=True)
    name = report_name(args.excel, args.only)
    with open(os.path.join(out_dir, name), "w") as f:
        json.dump({"mode": "excel" if args.excel else "python", "rerun_of": args.only or None, "name": name,
                   "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "baseline": line, "baseline_collected": base_count,
                   "deselected": DESELECT, "fixture": os.environ.get("YA_FIXTURE_PATH") is not None,
                   "counts": counts, "timeouts": touts, "catches_by_test": by_test, "warning": warning,
                   "wall_seconds": wall, "jobs": args.jobs, "results": results, "equivalent": EQUIVALENT}, f, indent=1)
    print(f"report: {os.path.relpath(os.path.join(out_dir, name), ROOT)}")
    sys.exit(exit_status(results))


def standing(excel, out_dir=None):
    """[v0.6.8, PP-14] --standing: the full run's report combined with every later rerun report of the same mode
    (combine). Prints the counts and the unresolved mutants; exit status 1 while any is unresolved."""
    import glob
    out_dir = out_dir or os.path.join(ROOT, "output", "mutation")
    base = "report_excel" if excel else "report"
    with open(os.path.join(out_dir, base + ".json")) as f:
        full = json.load(f)
    t_full = full.get("finished", "")
    reruns = []
    for p in sorted(glob.glob(os.path.join(out_dir, base + "_rerun_*.json"))):
        with open(p) as f:
            d = json.load(f)
        if d.get("finished", "") >= t_full and t_full:
            reruns.append(d)
    res = combine(full, reruns, defined=[m[0] for m in (EXCEL_MUTANTS if excel else MUTANTS)])   # [v0.6.9, PF-04]
    counts = {}
    for r in res.values():
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"{'Excel' if excel else 'Python'} mode, full run {t_full or '(no time recorded)'} and {len(reruns)} "
          f"later rerun(s): " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    open_ = sorted(i for i, r in res.items() if r["status"] in UNRESOLVED)
    print(f"defined mutants: {len(res)}")
    print("unresolved: " + (", ".join(f"{i} ({res[i]['status']})" for i in open_) if open_ else "none"))
    return 1 if open_ else 0


def report_name(excel, only, now=None):
    """[v0.6.5, P5-6] report.json / report_excel.json for a full run; a rerun of chosen mutants gets its own name
    (the IDs, up to six, and the time), so it never overwrites a full run's report."""
    base = "report_excel" if excel else "report"
    if not only:
        return base + ".json"
    ids = [x for x in only.split(",") if x]
    tag = "-".join(ids[:6]) + (f"-and{len(ids) - 6}more" if len(ids) > 6 else "")
    stamp = (now or time.strftime("%Y%m%d-%H%M%S"))
    return f"{base}_rerun_{tag}_{stamp}.json"


if __name__ == "__main__":
    main()
