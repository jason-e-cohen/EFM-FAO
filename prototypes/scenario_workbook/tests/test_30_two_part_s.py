"""Test 30 [v0.6.5, O37] (spec 0C): two-part year-to-year variation.

s_year = risk.common_shock_sd (public); s_base from the History cohorts, s_base^2 = (1 / H^2) x sum_h (1 - y_h) /
(A_h x y_h), A_h the cohort's admits and y_h its class yield, all cells; s = sqrt(s_year^2 + s_base^2) in every
variance.

1. s_base and s against hand computations: the toy history (tests/toy.py, 4/375) and a synthetic world worked from its
   cohort totals in the 1/E - 1/A form; a cohort with no enrolled is an error.
2. s is used consistently: every Python variance (class, NTR, median, percentile, segment, yield strip, pool strip, the
   exact segment probability) equals its formula at the total s and differs from it at s_year alone.
3. The labels: the public text with s_year, s_base, H and s; the illustrative text; none under client; the tail display
   under illustrative and public.
4. Excel: Inputs shows s_year, s_base and s (formulas for the last two); every variance formula reads in_s and no
   formula other than in_s and the label reads in_common_shock_sd; after an edit to a History enrolled cell and a
   LibreOffice recalculation (one base-cycle enrolled cell set to 0), s_base, s, the label and the class, revenue, median, segment and strip figures equal a Python run on the
   edited cells.
"""
import copy
import math
import os
import re

import numpy as np
import openpyxl
import pytest

from conftest import PHASE2, ROOT, close
from sw import config, dictionary as DD, labels, ledger as L, response, risk, strip, synth_cells
from sw.config import ConfigError
from toy import TOY_S, TOY_S_BASE, TOY_S_YEAR, toy_cells, toy_cfg


# 1 ---------------------------------------------------------------------------------------------------------------

def test_s_base_toy_by_hand():
    cfg = toy_cfg()
    p = risk.shock_parts(cfg, toy_cells(cfg))
    assert p["H"] == 3
    assert p["s_year"] == TOY_S_YEAR == 0.11
    assert p["s_base"] == pytest.approx(TOY_S_BASE, abs=1e-15)          # sqrt(4/375) = 0.103280
    assert p["s_base"] == pytest.approx(0.1032795559, abs=1e-10)
    assert p["s"] == pytest.approx(TOY_S, abs=1e-15)                    # 0.150886
    assert p["s"] == pytest.approx(0.1508862706, abs=1e-10)
    assert risk.total_s(cfg, toy_cells(cfg)) == p["s"]


def test_s_base_synthetic_from_cohort_totals(syn_cfg, worlds):
    """(1 - y) / (A y) = 1/E - 1/A for each cohort's totals; seed 101 also against the figures written out."""
    assert syn_cfg["risk"]["common_shock_sd"] == 0.11 and syn_cfg["risk"]["shock_source"] == "public"
    for seed, cells in list(worlds.items())[:5]:
        A = cells.admits.sum(axis=0)
        E = cells.enrolled.sum(axis=0)
        H = len(syn_cfg["cycle"]["history"])
        hand = math.sqrt(sum(1.0 / e - 1.0 / a for a, e in zip(A, E)) / H ** 2)
        p = risk.shock_parts(syn_cfg, cells)
        assert p["s_base"] == pytest.approx(hand, rel=1e-12), seed
        assert p["s"] == pytest.approx(math.sqrt(0.11 ** 2 + hand ** 2), rel=1e-12), seed
    c = worlds[101]
    assert list(c.admits.sum(axis=0).round(6)) == [665, 652, 653]
    assert list(c.enrolled.sum(axis=0).round(6)) == [141, 138, 138]
    # (1/141 - 1/665) + (1/138 - 1/652) + (1/138 - 1/653) = 0.0170164; / 9; sqrt
    assert risk.shock_parts(syn_cfg, c)["s_base"] == pytest.approx(0.043482, abs=5e-7)
    assert risk.total_s(syn_cfg, c) == pytest.approx(0.118282, abs=5e-7)


def test_s_base_needs_enrolled_in_every_cohort():
    cfg = toy_cfg()
    cells = toy_cells(cfg)
    cells.enrolled[:, 1] = 0.0
    with pytest.raises(ConfigError, match="s_base"):
        risk.shock_parts(cfg, cells)


# 2 ---------------------------------------------------------------------------------------------------------------

def _scenario(cfg, cells):
    b = L.baseline(cells, cfg)
    return L.derive(b, "S", cfg, cells, pool_multiplier=1.2, bonus_usd=6000.0, bonus_scope="residency_out",
                    segment_goal=20)


@pytest.mark.parametrize("seed", [101, 104])
def test_every_variance_uses_the_total_s(syn_cfg, worlds, seed):
    cfg, cells = syn_cfg, worlds[seed]
    p = risk.shock_parts(cfg, cells)
    s, s_year = p["s"], p["s_year"]
    assert s > s_year + 0.005                       # the check can tell the two apart
    base = response.base_yield(cells, cfg)
    sc = _scenario(cfg, cells)
    lc = L.evaluate(cells, cfg, sc, base, "middle")
    A, y, mu = lc.admits, lc.yld, lc.mu
    v = A * y * (1 - y)
    M = float(mu.sum())

    def both(f):
        return f(s), f(s_year)

    # class
    sd, sd_y = both(lambda x: math.sqrt(v.sum() + x * x * M * M))
    assert risk.class_dist(lc)["class_sd"] == pytest.approx(sd, rel=1e-12)
    assert abs(sd - sd_y) > 1e-3
    # revenue
    sw_ = float((lc.w * mu).sum())
    nsd, _ = both(lambda x: math.sqrt((lc.w ** 2 * v).sum() + x * x * sw_ * sw_))
    assert risk.ntr(lc)["ntr_sd"] == pytest.approx(nsd, rel=1e-12)
    # median and percentile at every configured target
    rho = cfg["risk"]["shock_corr_above_below"]
    for meas, t in risk.median_targets(cfg):
        g = risk.median_signs(cells, cfg, meas, t)
        assert risk.median(lc, meas, t)["p_median_t"] == pytest.approx(risk.cf_median(A, y, g, s, rho)["p"], abs=1e-14)
        assert risk.median(lc, meas, t)["p_median_t_rho05"] == pytest.approx(risk.cf_median(A, y, g, s, 0.5)["p"],
                                                                             abs=1e-14)
    for q, t in risk.pct_targets(cfg):
        g = risk.median_signs(cells, cfg, "score", t)
        assert risk.pct(lc, q, t)["p_pct_q_t"] == pytest.approx(risk.cf_pct(A, y, g, q, s, rho)["p"], abs=1e-14)
    # segment block and its exact probability
    m = lc.in_segment
    Ms = float(mu[m].sum())
    blk = L.segment(lc)
    assert blk["segment_v"] == pytest.approx(float(v[m].sum()) + s * s * Ms * Ms, rel=1e-12)
    vals, pmf = risk.exact_pmf(A[m], y[m], np.ones(int(m.sum()), int), s)
    assert blk["p_segment_goal"] == pytest.approx(float(pmf[vals >= 20].sum()), abs=1e-12)
    vals_y, pmf_y = risk.exact_pmf(A[m], y[m], np.ones(int(m.sum()), int), s_year)
    assert abs(float(pmf[vals >= 20].sum()) - float(pmf_y[vals_y >= 20].sum())) > 1e-4
    # yield strip and pool strip
    ys = strip.yield_strip(lc)
    for d, row in zip(cfg["risk"]["yield_shift_grid"], ys["yield_strip"]):
        cf = risk.cf_class(A, y + d / 100, s, sc.class_cap, *cfg["class"]["range"])
        assert row["p_class_over_cap"] == pytest.approx(cf["p_class_over_cap"], abs=1e-14)
    ps = strip.pool_strip(cells, cfg, sc, base)
    row1 = next(r for r in ps["pool_strip"] if r["pool_multiplier"] == 1.2)
    assert row1["p_class_over_cap"] == pytest.approx(risk.class_probs(lc)["p_class_over_cap"], abs=1e-12)


# 3 ---------------------------------------------------------------------------------------------------------------

def test_labels_by_source(syn_cfg, worlds):
    cells = worlds[101]
    p = risk.shock_parts(syn_cfg, cells)
    text = risk.shock_text(syn_cfg, cells)
    assert text == ("Year-to-year variation included: 0.11 from public ABA data on law school yields (fall 2011 to "
                    "2025 entering classes) plus 0.043 for the uncertainty in a starting point built from 3 of your "
                    "past classes; combined 0.118.")
    assert risk.shock_labels(syn_cfg, cells) == [text.rstrip(".")]
    raw = copy.deepcopy({k: v for k, v in syn_cfg.items() if not k.startswith("_")})
    raw["risk"]["shock_source"] = "illustrative"
    ill = config.validate(copy.deepcopy(raw))
    assert risk.shock_text(ill, cells) == f"Year-to-year variation assumed (s = {labels.s3(p['s'])}), not yet calibrated"
    raw["risk"]["shock_source"] = "client"
    cl = config.validate(raw)
    assert risk.shock_labels(cl, cells) == [] and risk.shock_text(cl, cells) == ""
    # the s itself does not depend on the source
    assert risk.total_s(ill, cells) == risk.total_s(cl, cells) == p["s"]
    for src, clamped in (("illustrative", True), ("public", True), ("client", False)):
        assert (labels.fmt_prob(0.01, src) == labels.PROB_UNDER) == clamped
        assert (labels.fmt_prob(0.99, src) == labels.PROB_OVER) == clamped


# 4 ---------------------------------------------------------------------------------------------------------------

def _cell(wb, name):
    (sheet, coord), = list(wb.defined_names[name].destinations)
    return wb[sheet][coord.replace("$", "")]


def test_inputs_rows_and_formulas(main_wb):
    run = main_wb["info"]["run"]
    p = risk.shock_parts(run.cfg, run.cells)
    f, v = main_wb["formulas"], main_wb["values"]
    assert _cell(f, "in_common_shock_sd").value == 0.11
    # [v0.6.7, R51-08] both carry a message in place of the figure when a past class has no admitted or enrolled
    # students
    fb, fs = str(_cell(f, "in_s_base").value), str(_cell(f, "in_s").value)
    assert fb.startswith("=IF(") and ",SQRT(" in fb and "History!" in fb and labels.S_BASE_NOT_COMPUTED[:40] in fb
    assert fs.startswith("=IF(") and fs.endswith(",SQRT(in_common_shock_sd^2+in_s_base^2))")
    assert labels.S_BASE_NOT_COMPUTED[:40] in fs
    assert close(_cell(v, "in_s_base").value, p["s_base"]) and close(_cell(v, "in_s").value, p["s"])
    # plain labels beside each (column A), the code name in the setting column
    from sw import dictionary as DD
    for name, rid in (("in_common_shock_sd", "IN-041"), ("in_s_base", "INT-064"), ("in_s", "INT-065")):
        c = _cell(f, name)
        assert f[c.parent.title].cell(c.row, 1).value == DD.label(rid)
    # every variance reads in_s; in_common_shock_sd only in in_s and in the label formulas
    n_s = 0
    for ws in f.worksheets:
        for row in ws.iter_rows():
            for c in row:
                t = c.value
                if not (isinstance(t, str) and t.startswith("=")):
                    continue
                n_s += len(re.findall(r"\bin_s\^2", t))
                if "in_common_shock_sd" in t:
                    assert t == fs or "Year-to-year variation" in t, \
                        (ws.title, c.coordinate)
    assert n_s >= 100, n_s


def test_excel_follows_an_edit_to_history(main_wb, lo_profile):
    from sw import build, contract as K, lo
    info, run = main_wb["info"], main_wb["info"]["run"]
    lay = info["layout"]
    cells = copy.deepcopy(run.cells)
    j = cells.col(run.cfg["cycle"]["base_cycle"])
    i = int(np.argmax(cells.enrolled[:, j]))
    cells.enrolled[i, j] = 0.0                      # large enough to move the label's rounded figures
    wb = openpyxl.load_workbook(main_wb["path"])
    cell = wb["History"].cell(lay["r0h"] + i + 1, lay["hcol"]["enrolled"] + j + 1)
    assert cell.value == run.cells.enrolled[i, j]
    cell.value = float(cells.enrolled[i, j])
    out = os.path.join(PHASE2, "history_edit")
    os.makedirs(out, exist_ok=True)
    pth = os.path.join(out, "copy.xlsx")
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(pth, os.path.join(out, "recalculated"), profile=lo_profile), data_only=True)
    # Python on the edited cells: the same scenario specs, rebuilt
    import yaml
    with open(os.path.join(ROOT, "config", "scenarios_synthetic.yaml")) as fh:
        specs = yaml.safe_load(fh)["scenarios"]
    scen = build.scenarios_from_specs(specs, cells, run.cfg)
    run2 = build.make_run(run.cfg, cells, scen, dict(run.meta))
    p0, p2 = risk.shock_parts(run.cfg, run.cells), risk.shock_parts(run.cfg, cells)
    assert abs(p2["s_base"] - p0["s_base"]) > 1e-4
    assert close(_cell(got, "in_s_base").value, p2["s_base"])
    assert close(_cell(got, "in_s").value, p2["s"])
    dump = K.dump(run2, K.compute(run2))
    for name in ("SUM_CLASS_MEAN", "SUM_CLASS_LO90", "SUM_CLASS_HI90", "SUM_P_CLASS_OVER_CAP", "SUM_NTR_Y1",
                 "SUM_P_NTR_Y1_GE_TARGET", "SUM_P_MEDIAN_T", "SUM_P_MEDIAN_T_RHO05", "SEG_SEGMENT_HI90", "PS_POOL_STRIP",
                 "YS_YIELD_STRIP"):
        (sheet, coord), = list(got.defined_names[name].destinations)
        rng = got[sheet][coord.replace("$", "")]
        rows = rng if isinstance(rng, tuple) else ((rng,),)
        rows = rows if isinstance(rows[0], tuple) else (rows,)
        want = dump[name]
        for rr, wr in zip(rows, want):
            for c, w in zip(rr, wr):
                assert close(c.value, w), (name, c.coordinate, c.value, w)
    # [v0.6.9, JL-2] the analyst label prints in Notes on method (and the technical notes), not on the client pages'
    # statements; it follows the edit there
    summ = [str(c.value) for row in got["Summary"].iter_rows() for c in row if isinstance(c.value, str)]
    assert any(risk.shock_text(run.cfg, cells) in t for t in summ)
    assert not any(risk.shock_text(run.cfg, run.cells) in t for t in summ)
    # About These Figures gives the combined figure in one plain sentence, live from Inputs
    about = [str(c.value) for row in got["About These Figures"].iter_rows() for c in row if isinstance(c.value, str)]
    # [v0.6.10, FP-09] the combined s prints as a whole percentage (TEXT(in_s,"0%"), Excel's rounding)
    assert DD.lab("shapes_variation", pct=f"{labels.xl(p2['s'], 2) * 100:.0f}%") in about
    # R51-01 [v0.6.6, PD-1]: every copy that remains follows: each is a formula on the Summary label cell
    copies = lay["shock_copies"]
    assert len(copies) >= 1 and not {c[0] for c in copies} & {"Overview", "Charts", "About These Figures"}
    new_t, old_t = risk.shock_text(run.cfg, cells), risk.shock_text(run.cfg, run.cells)
    for sh, r, c in copies:
        v = str(got[sh].cell(r + 1, c + 1).value)
        assert new_t in v and old_t not in v, (sh, r, c, v[:120])
