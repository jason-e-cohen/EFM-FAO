"""Test 25 [v0.6.3, BM-4; v0.6.6, BR-4] (Review_Phase2_2_Plan.md section 4, task 5): the revenue goal basis.

entering_y1 reproduces v0.6 everywhere (the three figures that read ntr_target: the Summary probability, the yield-strip
probability and the yield-strip NTR break-even); all_jd with zero continuing inputs equals entering_y1; for any goal G
and continuing revenue C at the scenario's tuition, each of the three figures under all_jd at G equals the entering_y1
figure at G - C. [v0.6.6, BR-4] Continuing revenue is derived: paying_count x T - awards_usd, with T the scenario's
rounded plan-year tuition; the tuition what-if moves it by paying_count x the tuition change; the dump carries
P(continuing + ntr_y1 >= goal), the projected JD net tuition and (N9) the gap to the goal.
"""
import copy

import numpy as np
import pytest

from sw import labels, ledger as L, response, risk, strip
from sw.config import validate


def _cfg(syn_cfg, **over):
    raw = copy.deepcopy({k: v for k, v in syn_cfg.items() if not k.startswith("_")})
    raw.update(over)
    return validate(raw)


def _three(cells, cfg, sc, base):
    lc = L.evaluate(cells, cfg, sc, base, "middle")
    ys = strip.yield_strip(lc)
    return ([risk.ntr(lc)["p_ntr_y1_ge_target"]] + [r["p_ntr_y1_ge_target"] for r in ys["yield_strip"]]
            + [ys["breakeven_shift_ntr"]])


@pytest.fixture(scope="module")
def world(syn_cfg, worlds):
    cells = worlds[syn_cfg["generator"]["seeds"][3]]
    base = response.base_yield(cells, syn_cfg)
    sc = L.derive(L.baseline(cells, syn_cfg), "s", syn_cfg, cells, bonus_usd=5000.0, specialty_usd=20000.0)
    return cells, base, sc


def test_entering_y1_is_v06(syn_cfg, world):
    cells, base, sc = world
    cfg = syn_cfg
    lc = L.evaluate(cells, cfg, sc, base, "middle")
    s = risk.total_s(cfg, cells)                        # [v0.6.5, O37]
    G = cfg["ntr_target"]
    # v0.6: target read as given; constant = specialty (live mode has no need departure)
    assert lc.need_lump == 0.0 and lc.ntr_const == lc.specialty
    v06 = risk.cf_ntr(lc.admits, lc.yld, lc.w, s, lc.specialty, G)["p_ntr_y1_ge_target"]
    assert risk.ntr(lc)["p_ntr_y1_ge_target"] == v06
    ys = strip.yield_strip(lc)
    for r in ys["yield_strip"]:
        yd = lc.yld + r["shift_pts"] / 100.0
        assert r["p_ntr_y1_ge_target"] == risk.cf_ntr(lc.admits, yd, lc.w, s, lc.specialty, G)["p_ntr_y1_ge_target"]
    mean = float((lc.w * lc.admits * lc.yld).sum()) - lc.specialty
    assert ys["breakeven_shift_ntr"] == pytest.approx((G - mean) / float((lc.w * lc.admits).sum()) * 100, rel=1e-12)
    assert strip.tuition(lc)["continuing_note"] == ""


def _cont(P, awards):
    return {"paying_count": P, "awards_usd": awards}


def test_all_jd_with_zero_continuing_equals_entering(syn_cfg, world):
    cells, base, sc = world
    a = _three(cells, syn_cfg, sc, base)
    b = _three(cells, _cfg(syn_cfg, ntr_goal_basis="all_jd", continuing=_cont(0, 0)), sc, base)
    assert a == b


@pytest.mark.parametrize("G,C", [(4_300_000, 1_000_000), (12_000_000, 8_500_000), (9_000_000, 3_250_000.5),
                                 (5_000_000, -250_000)])
def test_all_jd_at_G_equals_entering_at_G_minus_C(syn_cfg, world, G, C):
    """Continuing revenue C at the scenario's tuition T, from 200 paying students and awards 200 T - C."""
    cells, base, sc = world
    T = L.evaluate(cells, syn_cfg, sc, base, "middle").tuition
    jd = _cfg(syn_cfg, ntr_goal_basis="all_jd", continuing=_cont(200, 200 * T - C), ntr_target=G)
    en = _cfg(syn_cfg, ntr_target=G - C)
    a, b = _three(cells, jd, sc, base), _three(cells, en, sc, base)
    assert a == pytest.approx(b, rel=1e-12, abs=1e-12)
    lc = L.evaluate(cells, jd, sc, base, "middle")
    assert strip.tuition(lc)["continuing_note"] == labels.CONTINUING_MOVES


def test_continuing_is_derived_and_moves_with_tuition(syn_cfg, world):
    """[v0.6.6, BR-4] continuing = paying_count x T - awards_usd at the scenario's rounded tuition; across the tuition
    what-if it moves by paying_count x the tuition change, and the JD total is continuing + ntr_y1 at each row. A
    scenario at another tuition gets another effective target."""
    from sw import config
    cells, base, sc = world
    P, AW, G = 180, 2_750_000.0, 11_000_000
    cfg = _cfg(syn_cfg, ntr_goal_basis="all_jd", continuing=_cont(P, AW), ntr_target=G)
    lc = L.evaluate(cells, cfg, sc, base, "middle")
    assert config.continuing_ntr(cfg, lc.tuition) == P * lc.tuition - AW
    assert risk.ntr(lc)["p_ntr_y1_ge_target"] == risk.ntr(lc, target=G - (P * lc.tuition - AW))["p_ntr_y1_ge_target"]
    rows = strip.tuition(lc)["tuition_whatif"]
    for r0, r1 in zip(rows[:-1], rows[1:]):
        assert r1["continuing_ntr"] - r0["continuing_ntr"] == pytest.approx(P * (r1["tuition"] - r0["tuition"]),
                                                                            abs=1e-6)
    for r in rows:
        assert r["continuing_ntr"] == pytest.approx(P * r["tuition"] - AW, abs=1e-6)
        assert r["jd_ntr"] == pytest.approx(r["continuing_ntr"] + r["ntr_y1"], abs=1e-6)
    sc2 = L.derive(sc, "s2", cfg, cells, tuition_increase_pct=sc.tuition_increase_pct + 1.0)
    lc2 = L.evaluate(cells, cfg, sc2, base, "middle")
    assert lc2.tuition != lc.tuition
    assert (config.ntr_target_effective(cfg, lc2.tuition) - config.ntr_target_effective(cfg, lc.tuition)
            == pytest.approx(-P * (lc2.tuition - lc.tuition), abs=1e-6))
    for r in strip.tuition(L.evaluate(cells, syn_cfg, sc, base, "middle"))["tuition_whatif"]:
        assert r["continuing_ntr"] == labels.NOT_USED and r["jd_ntr"] == labels.NOT_USED


def test_dump_carries_the_jd_figures(syn_cfg, world):
    from sw import build, contract as K
    cells, base, sc = world
    for cfg, jd in ((syn_cfg, False), (_cfg(syn_cfg, ntr_goal_basis="all_jd", continuing=_cont(150, 1_000_000),
                                            ntr_target=11_000_000), True)):
        run = build.make_run(cfg, cells, [L.baseline(cells, cfg)], {"build_id": "t25"})
        vals = K.compute(run)
        d = vals["sk"][("Baseline", "middle")]
        T = run.lcs["Baseline"]["middle"].tuition
        if jd:
            assert d["p_jd_ntr_ge_goal"] == d["p_ntr_y1_ge_target"] is not None
            assert d["continuing_ntr"] == pytest.approx(150 * T - 1_000_000, abs=1e-6)
            assert d["jd_ntr"] == pytest.approx(150 * T - 1_000_000 + d["ntr_y1"], abs=1e-6)
            # [v0.6.6, N9] the gap: expected JD net tuition minus the goal
            assert d["ntr_gap_to_goal"] == pytest.approx(d["jd_ntr"] - 11_000_000, abs=1e-6)
        else:
            assert d["p_jd_ntr_ge_goal"] is None and d["jd_ntr"] is None and d["continuing_ntr"] is None
            assert d["ntr_gap_to_goal"] == pytest.approx(d["ntr_y1"] - cfg["ntr_target"], abs=1e-6)
        assert K.dump(run, vals)["SUM_P_JD_NTR_GE_GOAL"][1][0] == d["p_jd_ntr_ge_goal"]
    none = _cfg(syn_cfg, ntr_target=None)
    run = build.make_run(none, cells, [L.baseline(cells, none)], {"build_id": "t25"})
    assert K.compute(run)["sk"][("Baseline", "middle")]["ntr_gap_to_goal"] == labels.NO_GOAL
