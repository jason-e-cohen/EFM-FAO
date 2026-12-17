"""Test 32: the Richmond pre-delivery pass, part 1 (PD-1; spec v0.6.6 section 0D). Synthetic data only.

BR-1  class.range [lo, hi] (a legacy band loads as [target - band, target + band]); lo <= target <= hi <= cap; the chance
      within the range reads the range, not the scenario's target; the evaluator runs from 100 to 150 on a
      Richmond-shaped synthetic config (cap 150, target 140, range 130 to 148, the five percentile targets), whose
      workbook equals Python after LibreOffice recalculates it (no code assumes target equals cap).
BR-2  Overview tiers: the first median target and the 25th percentile are headline; the other LSAT targets standard.
BR-6  projected admit rate = total projected admits / total projected applications (a readout).
BR-8  prep/segment_shares.py: cell totals preserved, segment totals reproduced per cohort and stage, shares in [0, 1],
      band-level counts replace the share, a feasibility adjustment keeps both parts valid and is reported, and an
      output path inside the repository is refused.
BR-9  client_reported_by_cohort: loader rules, verdicts, the History block and its Checks row.
BR-10 --config-local: deep merge (mappings merge; lists and scalars replace), a local path inside the repository is
      refused, the build id changes with the local file, and RunLog lists paths and hashes, never values.
N4    scenario descriptions: plain text, one line, at most 200 characters.
N7    P(class < lo) beside P(class > cap) everywhere (Summary, class table, pool and yield strips, contract).
R51-01, R51-02  an s_year edit in Excel moves every printed copy of the variation label and marks the exact segment
      chance stale (LibreOffice).
"""
import copy
import json
import os
import shutil
import sys

import numpy as np
import openpyxl
import pandas as pd
import pytest
import yaml

from conftest import PHASE2, ROOT, close, read_range
from sw import build, config, contract as K, labels, ledger as L, response, risk, strip, synth_cells, trim
from sw import dictionary as DD
from sw.config import ConfigError

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")


def _raw():
    with open(SYN) as f:
        return yaml.safe_load(f)


@pytest.fixture
def fake_repo(tmp_path, monkeypatch):
    """A temporary folder with a .git entry, used as the repository by sw.config and prep/segment_shares.py: the
    refusal rules are tested wherever the tree lives (the mutation check runs it in a scratch copy outside git)."""
    root = tmp_path / "repo"
    (root / ".git").mkdir(parents=True)
    monkeypatch.setattr(config, "repo_root", lambda start=None: str(root.resolve()))
    monkeypatch.setattr(SS, "repo_root", lambda start=None: str(root.resolve()))
    return root


def richmond_shaped(tmp):
    """synthetic.yaml with Richmond's committed policy settings (class block, percentile targets, segment label);
    every count and dollar figure stays synthetic. Returns the config path."""
    raw = _raw()
    with open(os.path.join(ROOT, "config", "richmond.yaml")) as f:
        r = yaml.safe_load(f)
    raw["class"] = copy.deepcopy(r["class"])
    raw["class"]["reject_range"] = [90, 165]
    raw["score"]["percentile_targets"] = copy.deepcopy(r["score"]["percentile_targets"])
    raw["segments"][0]["members_label"] = r["segments"][0]["members_label"]
    raw["client"]["id"] = "synthetic_richmond_shaped"
    os.makedirs(tmp, exist_ok=True)
    p = os.path.join(tmp, "richmond_shaped.yaml")
    with open(p, "w") as f:
        f.write("# synthetic.yaml with Richmond's committed policy settings (tests/test_32_pd1.py). Counts and dollars "
                "are synthetic.\n")
        yaml.safe_dump(raw, f, sort_keys=False)
    return p


# ---- BR-1 ---------------------------------------------------------------------------------------------------------

def test_class_range_loader():
    raw = _raw()
    cfg = config.validate(raw)
    assert cfg["class"]["range"] == [132.0, 140.0] and "band" not in cfg["class"]
    assert config.class_range(cfg) == (132.0, 140.0)
    assert config.validate({k: v for k, v in cfg.items() if not k.startswith("_")})["class"]["range"] == [132, 140]
    leg = copy.deepcopy(raw)
    leg["class"] = dict(leg["class"], cap=145, band=4)
    del leg["class"]["range"]
    assert config.validate(leg)["class"]["range"] == [136.0, 144.0]          # [target - band, target + band]
    bad = []
    for cl in ({"band": 4},                                                  # legacy band past the cap (target = cap)
               {"range": [132, 140], "band": 4},                             # both
               {"range": [141, 145], "cap": 150},                            # lo above the target
               {"range": [130, 139]},                                        # hi below the target
               {"range": [130, 145]},                                        # hi above the cap
               {"range": [130]},
               {"plausible_range": [150, 120]}):
        r = copy.deepcopy(raw)
        r["class"].update(cl)
        if "band" in cl and "range" not in cl:
            del r["class"]["range"]
        with pytest.raises(ConfigError):
            config.validate(r)
        bad.append(cl)
    r = copy.deepcopy(raw)
    del r["class"]["range"]
    with pytest.raises(ConfigError, match="class.range"):
        config.validate(r)
    r = copy.deepcopy(raw)
    del r["class"]["plausible_range"]
    assert config.validate(r)["class"]["plausible_range"] is None


def test_range_not_target_is_read(syn_cfg, worlds):
    """P(in range) reads class.range, never the scenario's target; P(below) = Phi((lo - 0.5 - M)/sd)."""
    from scipy.special import ndtr as Phi
    cells = worlds[syn_cfg["generator"]["seeds"][0]]
    base = response.base_yield(cells, syn_cfg)
    b = L.baseline(cells, syn_cfg)
    lo, hi = config.class_range(syn_cfg)
    ps = []
    for T in (110.0, 125.0, 140.0):
        lc = L.evaluate(cells, syn_cfg, L.derive(b, f"T{T:g}", syn_cfg, cells, class_target=T), base, "middle")
        cp = risk.class_probs(lc)
        M = float(lc.mu.sum())
        sd = (float((lc.admits * lc.yld * (1 - lc.yld)).sum()) + risk.total_s(syn_cfg, cells) ** 2 * M * M) ** 0.5
        assert cp["p_class_in_band"] == pytest.approx(float(Phi((hi + 0.5 - M) / sd) - Phi((lo - 0.5 - M) / sd)),
                                                      abs=1e-12)
        assert cp["p_class_below_range"] == pytest.approx(float(Phi((lo - 0.5 - M) / sd)), abs=1e-12)
        ps.append((cp["p_class_in_band"], cp["p_class_below_range"]))
    assert ps[0] == ps[1] == ps[2]


def test_evaluator_from_100_to_150(tmp_path):
    """Richmond-shaped synthetic config: targets 100 to 150 under cap 150 (target below the cap), the class table at
    every what-if size including 145 and 150, P(class > cap) at 150 and P(class < 130)."""
    cfg = config.load(richmond_shaped(str(tmp_path)))
    assert cfg["class"]["cap"] == 150 and cfg["class"]["target"] == 140
    cells = synth_cells.generate(cfg, 101)
    base = response.base_yield(cells, cfg)
    b = L.baseline(cells, cfg)
    assert b.class_cap == 150 and b.class_target == 140
    M = float(L.evaluate(cells, cfg, b, base, "middle").mu.sum())
    for T in (100, 110, 120, 130, 140, 145, 150):
        s = L.derive(b, f"T{T}", cfg, cells, class_target=float(T))
        assert not s.notices
        lc = L.evaluate(cells, cfg, s, base, "middle")
        cf = risk.cf_class(lc.admits, lc.yld, risk.total_s(cfg, cells), 150, 130, 148)
        cp = risk.class_probs(lc)
        for k in ("p_class_over_cap", "p_class_in_band", "p_class_below_range"):
            assert cp[k] == pytest.approx(cf[k], abs=1e-12)
        if T < M:
            tr = trim.trim_rates(lc, T)
            assert float(L.evaluate(cells, cfg, L.with_rates(s, tr["rates"]), base, "middle").mu.sum()) == \
                pytest.approx(T, abs=1e-9)
    ct = trim.class_table(cells, cfg, b, base)["class_table"]
    assert [r["N"] for r in ct] == cfg["class"]["what_if"] and ct[-1]["N"] == 150
    assert all(r["status"] != labels.CT_ABOVE_CAP for r in ct)               # 145 and 150 are at or below the cap
    with pytest.raises(ConfigError):
        L.derive(b, "over", cfg, cells, class_target=151.0)


@pytest.fixture(scope="module")
def rs_wb(lo_profile, tmp_path_factory):
    """The Richmond-shaped synthetic workbook, recalculated by LibreOffice."""
    from conftest import _build_and_recalc
    cp = richmond_shaped(os.path.join(PHASE2, "richmond_shaped_inputs"))
    return _build_and_recalc("richmond_shaped", SCEN, lo_profile, cfg_path=cp)


def test_richmond_shaped_workbook_equals_python(rs_wb):
    from test_03_excel_equals_python import _compare
    count, bad = _compare(rs_wb)
    assert sum(count.values()) > 10_000
    assert not bad, {k: v[:5] for k, v in bad.items()}
    lay = rs_wb["info"]["layout"]
    ct = read_range(rs_wb["values"], "CT_CLASS_TABLE")
    assert len(ct) == 11 * len(rs_wb["info"]["run"].scenarios)              # what_if 100 to 150


# ---- BR-2 and the Overview ----------------------------------------------------------------------------------------

def test_overview_headline_targets(tmp_path):
    p, info = build.build(richmond_shaped(str(tmp_path)), "synthetic", SCEN, str(tmp_path / "b"))
    run = info["run"]
    ov = {k[:2] for k in info["layout"]["overview_cells"]}
    pts = risk.pct_targets(run.cfg)
    i25 = [j for j, (q, _) in enumerate(pts) if q == 0.25]
    assert ("OUT-020", 0) in ov and ("OUT-023", i25[0]) in ov
    assert ("OUT-020", 1) not in ov                                         # the second median (165): standard
    assert not any(k == ("OUT-023", j) for k in ov for j, (q, _) in enumerate(pts) if q in (0.10, 0.75))
    gi = len(risk.median_targets(run.cfg)) - 1
    assert ("OUT-020", gi) in ov                                            # the GPA median keeps its tier
    for rid in (DD.rid("p_class_below_range"), DD.rid("ntr_gap_to_goal"), DD.rid("admit_rate_projected")):
        assert (rid, 0) in ov, rid
    # Summary section C: the headline rows first
    srow = info["layout"]["srow"]
    assert srow[("OUT-020", 0)] < srow[("OUT-020", 1)] and srow[("OUT-023", i25[0])] < srow[("OUT-020", 1)]
    wb = openpyxl.load_workbook(p, data_only=True)
    ws = wb["Summary"]
    # [v0.6.7, PD11-01] the shared range labels carry no numbers; Baseline's own range (Richmond's committed 130 to
    # 148) shows in the section A rows
    assert ws.cell(srow[("OUT-012", 0)] + 1, 1).value == DD.label("OUT-012")
    assert ws.cell(srow[(DD.rid("p_class_below_range"), 0)] + 1, 1).value == DD.lab("p_class_below_range")
    assert not any(ch.isdigit() for ch in DD.label("OUT-012") + DD.lab("p_class_below_range"))
    assert (ws.cell(srow[("IN-144", 0)] + 1, 3).value, ws.cell(srow[("IN-145", 0)] + 1, 3).value) == (130, 148)


# ---- BR-6, N7, N9 --------------------------------------------------------------------------------------------------

def test_admit_rate_and_below_range_in_python(syn_cfg, worlds):
    cells = worlds[syn_cfg["generator"]["seeds"][2]]
    scen = build.scenarios_from_specs(yaml.safe_load(open(SCEN))["scenarios"], cells, syn_cfg)
    run = build.make_run(syn_cfg, cells, scen, {"build_id": "t32"})
    vals = K.compute(run)
    dump = K.dump(run, vals)
    lo = config.class_range(syn_cfg)[0]
    for j, s in enumerate(run.scenarios):
        rates = set()
        for i, k in enumerate(("low", "middle", "high")):
            lc = run.lcs[s.name][k]
            want = float(lc.admits.sum()) / float(lc.apps.sum())
            assert vals["sk"][(s.name, k)]["admit_rate_projected"] == pytest.approx(want, rel=1e-12)
            assert dump["SUM_ADMIT_RATE_PROJECTED"][i][j] == pytest.approx(want, rel=1e-12)
            rates.add(round(want, 12))
            assert dump["SUM_P_CLASS_BELOW_RANGE"][i][j] == pytest.approx(risk.class_probs(lc)["p_class_below_range"])
        assert len(rates) == 1                                              # admits do not depend on the case
        st = vals["strips"][s.name]
        sdev = risk.total_s(syn_cfg, cells)
        for r in st["pool_strip"]["pool_strip"]:
            assert 0 <= r["p_class_below_range"] <= 1
        lcm = run.lcs[s.name]["middle"]
        for r in st["yield_strip"]["yield_strip"]:
            cf = risk.cf_class(lcm.admits, lcm.yld + r["shift_pts"] / 100, sdev, s.class_cap,
                               *config.scenario_class_range(syn_cfg, s))                    # [PD-1.1, C2]
            assert r["p_class_below_range"] == pytest.approx(cf["p_class_below_range"], abs=1e-12)
        for r in st["class_table"]["class_table"]:
            if "class_mean" in r:
                assert 0 <= r["p_class_below_range"] <= 1
    # an admit-rate edit moves the projected admit rate and no yield (BR-6, BR-13)
    b = run.scenarios[0]
    cid = cells.cell_id[int(np.argmax(cells.apps[:, -1]))]
    s2 = L.derive(b, "cut", syn_cfg, cells, admit_rate={cid: 0.0})
    l0, l2 = run.lcs[b.name]["middle"], L.evaluate(cells, syn_cfg, s2, run.base, "middle")
    assert L.kpis(l2)["admit_rate_projected"] < L.kpis(l0)["admit_rate_projected"]
    assert np.array_equal(l0.yld, l2.yld)


# ---- N4 -------------------------------------------------------------------------------------------------------------

def test_descriptions(syn_cfg, worlds):
    specs = yaml.safe_load(open(SCEN))["scenarios"]
    assert all(isinstance(s.get("description"), str) and 0 < len(s["description"]) <= build.DESCRIPTION_MAX
               for s in specs)
    cells = worlds[syn_cfg["generator"]["seeds"][0]]
    for bad in ("x" * 201, "two\nlines", 12):
        sp = copy.deepcopy(specs)
        sp[1]["description"] = bad
        with pytest.raises(ConfigError, match="description"):
            build.scenarios_from_specs(sp, cells, syn_cfg)
    sp = copy.deepcopy(specs)
    sp[0]["description"] = "y" * 200
    del sp[1]["description"]
    out = build.scenarios_from_specs(sp, cells, syn_cfg)
    assert out[0].description == "y" * 200 and out[1].description == out[0].description   # inherited from the parent


# ---- BR-9 -----------------------------------------------------------------------------------------------------------

def test_client_reported(syn_cfg, worlds, tmp_path):
    raw = _raw()
    with pytest.raises(ConfigError, match="history cohort"):
        config.validate(dict(raw, client_reported_by_cohort={2019: {"score_p25": 158}}))
    with pytest.raises(ConfigError, match="allowed keys"):
        config.validate(dict(raw, client_reported_by_cohort={2026: {"gpa_p25": 3.5}}))
    cells = worlds[syn_cfg["generator"]["seeds"][0]]
    rec0 = L.client_reported_reconciliation(cells, syn_cfg)
    assert all(h["summary"] == labels.CLIENT_REPORTED_NOT_RUN.format(y=h["cohort"]) for h in rec0)
    # pick, for 2026, a value inside the allowed band range and one far outside
    rows = {r["key"]: r for r in rec0[-1]["rows"]}
    lo_txt = rows["score_p50"]["cells"]
    inside = float(lo_txt.split(" ")[0].rstrip("+")) if lo_txt[0].isdigit() else 152.0
    cfg = config.validate(dict(raw, client_reported_by_cohort={2026: {"score_p50": inside, "score_p10": 175}}))
    rec = L.client_reported_reconciliation(cells, cfg)
    r26 = {r["key"]: r for r in rec[-1]["rows"]}
    assert r26["score_p50"]["verdict"] == labels.ABA509_CONSISTENT
    assert r26["score_p10"]["verdict"] == labels.ABA509_INCONSISTENT
    assert r26["score_p25"]["verdict"] == labels.ABA509_NOT_GIVEN
    assert rec[-1]["summary"] == labels.CLIENT_REPORTED_SOME_DIFFER.format(k=1, n=2)
    assert all(labels.CLIENT_REPORTED_TAG in r["label"] for r in rec[-1]["rows"])
    # in a build, the History block and the Checks row show it (beside the 509 block)
    p = os.path.join(str(tmp_path), "cr.yaml")
    with open(p, "w") as f:
        # sort_keys=False: the generator follows the order of its weight maps (a sorted dump makes another world)
        yaml.safe_dump(dict(raw, client_reported_by_cohort={2026: {"score_p50": inside, "score_p10": 175}}), f,
                       sort_keys=False)
    path, info = build.build(p, "synthetic", SCEN, str(tmp_path / "b"))
    wb = openpyxl.load_workbook(path, data_only=True)
    hist = [c.value for row in wb["History"].iter_rows() for c in row if isinstance(c.value, str)]
    assert any(labels.CLIENT_REPORTED_TAG in t for t in hist)
    assert any("ABA 509 reconciliation" in t for t in hist)
    ck = [str(c.value) for row in wb["Checks"].iter_rows() for c in row if c.value is not None]
    assert labels.CLIENT_REPORTED_SOME_DIFFER.format(k=1, n=2) in ck


# ---- BR-10 ----------------------------------------------------------------------------------------------------------

def test_deep_merge_rules():
    base = {"a": {"x": 1, "y": [1, 2]}, "b": 2, "c": {"d": {"e": 1}}}
    loc = {"a": {"y": [3]}, "b": None, "c": {"d": {"f": 2}}, "g": 5}
    m = config.deep_merge(base, loc)
    assert m == {"a": {"x": 1, "y": [3]}, "b": None, "c": {"d": {"e": 1, "f": 2}}, "g": 5}
    assert base["a"]["y"] == [1, 2]                                         # the base is not changed


def test_local_config(tmp_path, fake_repo):
    inside = str(fake_repo / "config" / "never.local.yaml")
    with pytest.raises(ConfigError, match="outside the repository"):
        config.check_local_config_path(inside)
    with pytest.raises(ConfigError, match="outside the repository"):
        build.build(SYN, "synthetic", SCEN, str(tmp_path / "x"), config_local=inside)
    assert not os.path.exists(inside)
    loc = tmp_path / "local" / "synthetic.local.yaml"
    loc.parent.mkdir()
    loc.write_text(yaml.safe_dump({"ntr_target": 4444444, "class": {"range": [133, 140]},
                                   "ntr_goal_basis": "all_jd",
                                   "continuing": {"paying_count": 123, "awards_usd": 765432}}))
    p0, i0 = build.build(SYN, "synthetic", SCEN, str(tmp_path / "b0"))
    p1, i1 = build.build(SYN, "synthetic", SCEN, str(tmp_path / "b1"), config_local=str(loc))
    cfg = i1["run"].cfg
    assert cfg["ntr_target"] == 4444444 and cfg["class"]["range"] == [133.0, 140.0]
    assert cfg["class"]["cap"] == 140 and cfg["class"]["plausible_range"] == [120.0, 150.0]   # merged, not replaced
    assert i1["build_id"] != i0["build_id"]
    m = i1["run"].meta
    assert m["config_hash"] == i0["run"].meta["config_hash"]               # the base file's own hash
    assert m["merged_config_hash"] != i0["run"].meta["merged_config_hash"]
    loc.write_text(yaml.safe_dump({"ntr_target": 4444445, "class": {"range": [133, 140]}, "ntr_goal_basis": "all_jd",
                                   "continuing": {"paying_count": 123, "awards_usd": 765432}}))
    p2, i2 = build.build(SYN, "synthetic", SCEN, str(tmp_path / "b2"), config_local=str(loc))
    assert i2["build_id"] != i1["build_id"]
    ws = openpyxl.load_workbook(p2)["RunLog"]
    log = {ws.cell(r, 1).value: str(ws.cell(r, 2).value) for r in range(1, ws.max_row + 1)}
    assert log["config, local (merged over config)"].endswith("synthetic.local.yaml")
    assert len(log["config, local hash (sha256)"]) == 64 and len(log["merged config hash (sha256; in the build id)"]) == 64
    text = " ".join(log.values())
    for v in ("4444445", "4,444,445", "765432", "765,432"):
        assert v not in text                                                # paths and hashes, never values


def test_reproduce_takes_a_local_config(tmp_path, fake_repo):
    """sw.reproduce --config-local: the refusal (the fixture itself is not needed for it)."""
    from sw import reproduce
    with pytest.raises(ConfigError, match="outside the repository"):
        reproduce.from_fixture("unused.xlsx", config_local=str(fake_repo / "x.local.yaml"))


# ---- BR-8 -----------------------------------------------------------------------------------------------------------

sys.path.insert(0, os.path.join(ROOT, "prep"))
import segment_shares as SS  # noqa: E402


def _toy_cells(rng, cohorts=(2024, 2025, 2026)):
    rows = []
    for res in ("in", "out"):
        for b in (166, 158, None):
            for g in ("hi", "lo"):
                cid = f"{res}-{'unscored' if b is None else b}-{g}"
                for c in cohorts:
                    apps = float(rng.integers(40, 120))
                    adm = float(np.floor(apps * rng.uniform(0.3, 0.8)))
                    enr = float(np.floor(adm * rng.uniform(0.15, 0.4)))
                    rows.append({"cell_id": cid, "residency": res, "segment": "", "score_lo": b, "gpa_class": g,
                                 "cohort": c, "apps": apps, "admits": adm, "award_usd": 10000.0, "enrolled": enr})
    return pd.DataFrame(rows, columns=SS.CELL_COLUMNS)


def _toy_states(rng, cohorts=(2024, 2025, 2026)):
    rows = []
    for c in cohorts:
        for st in SS.STAGES:
            base = {"applications": 300, "admits": 160, "enrolled": 45}[st]
            for s_, w in (("NY", 0.18), ("PA", 0.12), ("NJ", 0.3), ("CA", 0.4)):
                rows.append({"cohort": c, "stage": st, "state": s_, "count": float(round(base * w * rng.uniform(0.8, 1.2)))})
            rows.append({"cohort": c, "stage": st, "state": "VA", "count": 999.0})          # in-state: never counted
            rows.append({"cohort": c, "stage": st, "state": "", "count": 7.0})               # no state: not reassigned
    return pd.DataFrame(rows)


def test_segment_shares_allocation():
    rng = np.random.default_rng(32)
    cells, states = _toy_cells(rng), _toy_states(rng)
    out, summ = SS.allocate(cells, states, "priority", ["NY", "PA"], ["VA"])
    sh = SS.shares(states, ["NY", "PA"], ["VA"], "out")
    for (c, st), (seg, tot, s) in sh.items():
        assert 0.0 <= s <= 1.0
        nostate = states[(states["cohort"] == c) & (states["stage"] == st)]
        assert tot == pytest.approx(nostate[nostate["state"].isin(["NY", "PA", "NJ", "CA"])]["count"].sum())
    col = SS.CELL_COL
    for c in sorted(cells["cohort"].unique()):
        for st in SS.STAGES:
            o = out[(out["cohort"] == c) & (out["residency"] == "out")]
            seg_total = float(o[o["segment"] == "priority"][col[st]].sum())
            res_total = float(cells[(cells["cohort"] == c) & (cells["residency"] == "out")][col[st]].sum())
            row = next(x for x in summ["stages"] if x["cohort"] == c and x["stage"] == st)
            # [PD-1.1, PD1-01] the state file's segment count, allocated in proportion to the cells' counts
            assert seg_total == pytest.approx(sh[(int(c), st)][0] + row["adjusted"], abs=1e-9)
            assert row["cells_residency_total"] == pytest.approx(res_total)
            assert row["state_residency_total"] == pytest.approx(sh[(int(c), st)][1])
            assert row["residency_gap"] == pytest.approx(res_total - sh[(int(c), st)][1])
    # every cell's total is preserved at every stage; in-state cells untouched; awards carried
    m = out.copy()
    m["base"] = [cid.replace("out-priority-", "out-") for cid in m["cell_id"]]
    g = m.groupby(["base", "cohort"])[["apps", "admits", "enrolled"]].sum()
    orig = cells.set_index(["cell_id", "cohort"])[["apps", "admits", "enrolled"]]
    for k, r in orig.iterrows():
        assert np.allclose(g.loc[k].to_numpy(), r.to_numpy())
    assert (out["award_usd"] == 10000.0).all()
    assert (out[out["residency"] == "in"]["segment"] == "").all()
    assert ((out["admits"] <= out["apps"] + 1e-9) & (out["enrolled"] <= out["admits"] + 1e-9)).all()
    # the result loads as workbook cells under a config with the segment
    cfg = config.validate(_raw())
    cfg["cycle"]["history"] = [2024, 2025, 2026]
    from sw import cells as C
    loaded = C.from_long(out.assign(score_lo=out["score_lo"]), cfg)
    assert (loaded.segment == "priority").sum() == 6


def _matched_states(cells, rng, members_w=(("NY", 0.18), ("PA", 0.12), ("NJ", 0.3), ("CA", 0.4))):
    """State counts whose out-of-state totals equal the cells' at every cohort and stage (plus in-state and no-state
    rows, which never count)."""
    rows = []
    col = SS.CELL_COL
    for c in sorted(cells["cohort"].unique()):
        o = cells[(cells["cohort"] == c) & (cells["residency"] == "out")]
        for st in SS.STAGES:
            tot = float(o[col[st]].sum())
            w = np.array([x for _, x in members_w]) * rng.uniform(0.8, 1.2, len(members_w))
            w = w / w.sum()
            for (s_, _), x in zip(members_w, w):
                rows.append({"cohort": int(c), "stage": st, "state": s_, "count": tot * x})
            rows.append({"cohort": int(c), "stage": st, "state": "VA", "count": 999.0})
            rows.append({"cohort": int(c), "stage": st, "state": "", "count": 7.0})
    return pd.DataFrame(rows)


def test_segment_shares_unequal_totals():
    """[PD-1.1, PD1-01] Review case B: the cells also hold applicants with no state, coded out of state. The segment
    totals still equal the state file's segment counts (the no-state applicants stay in the non-segment cells); the
    summary gives both residency totals and the gap, and warns above 2%. Case A (equal totals): no gap, no warning."""
    rng = np.random.default_rng(321)
    cells = _toy_cells(rng)
    states = _matched_states(cells, rng)
    col = SS.CELL_COL
    seg_state = {(int(r.cohort), r.stage): 0.0 for r in states.itertuples()}
    for r in states.itertuples():
        if r.state in ("NY", "PA"):
            seg_state[(int(r.cohort), r.stage)] += r.count
    out_a, sa = SS.allocate(cells, states, "priority", ["NY", "PA"], ["VA"])
    assert not sa["warnings"]
    for x in sa["stages"]:
        assert abs(x["residency_gap"]) < 1e-9 and x["adjusted"] == 0.0
        assert x["allocated_segment_total"] == pytest.approx(seg_state[(x["cohort"], x["stage"])], abs=1e-9)
    # case B: 20 applications, 8 admits and 3 enrolled with no state per cohort, added to one out-of-state cell; and a
    # gap under the warning threshold at one stage of one cohort
    cells_b = cells.copy()
    first = cells_b[cells_b["cell_id"] == "out-158-lo"].index
    cells_b.loc[first, "apps"] += 20.0
    cells_b.loc[first, "admits"] += 8.0
    cells_b.loc[first, "enrolled"] += 3.0
    out_b, sb = SS.allocate(cells_b, states, "priority", ["NY", "PA"], ["VA"])
    for x in sb["stages"]:
        key = (x["cohort"], x["stage"])
        o = out_b[(out_b["cohort"] == x["cohort"]) & (out_b["segment"] == "priority")]
        assert float(o[col[x["stage"]]].sum()) == pytest.approx(seg_state[key] + x["adjusted"], abs=1e-9)
        assert x["state_segment_count"] == pytest.approx(seg_state[key])
        assert x["residency_gap"] == pytest.approx({"applications": 20.0, "admits": 8.0, "enrolled": 3.0}[x["stage"]])
        assert x["residency_gap_pct"] == pytest.approx(100 * x["residency_gap"] / x["state_residency_total"])
    big = [x for x in sb["stages"] if abs(x["residency_gap_pct"]) > SS.GAP_WARN_PCT]
    gap_warnings = [w for w in sb["warnings"] if "differs from the state file's" in w and "by +" in w]
    assert big and len(gap_warnings) == len(big)
    # cell totals preserved
    m = out_b.copy()
    m["base"] = [cid.replace("out-priority-", "out-") for cid in m["cell_id"]]
    g = m.groupby(["base", "cohort"])[["apps", "admits", "enrolled"]].sum()
    for k, r in cells_b.set_index(["cell_id", "cohort"])[["apps", "admits", "enrolled"]].iterrows():
        assert np.allclose(g.loc[k].to_numpy(), r.to_numpy())
    # a gap under 2% gives no warning
    cells_c = cells.copy()
    cells_c.loc[first, "apps"] += 0.5
    _, sc_ = SS.allocate(cells_c, states, "priority", ["NY", "PA"], ["VA"])
    assert not [w for w in sc_["warnings"] if "differs from the state file's" in w]
    assert any(abs(x["residency_gap"]) > 0 for x in sc_["stages"])
    # a state segment count larger than the cells can hold is refused
    st_d = states.copy()
    st_d.loc[st_d["state"] == "NY", "count"] *= 50
    with pytest.raises(SS.PrepError, match="does not fit"):
        SS.allocate(cells, st_d, "priority", ["NY", "PA"], ["VA"])


def test_segment_shares_band_counts_and_adjustment():
    rng = np.random.default_rng(33)
    cells, states = _toy_cells(rng), _toy_states(rng)
    band = pd.DataFrame([{"cohort": 2026, "stage": "applications", "score_lo": 166.0, "count": 50.0}])
    out, summ = SS.allocate(cells, states, "priority", ["NY", "PA"], ["VA"], band_counts=band)
    o = out[(out["cohort"] == 2026) & (out["segment"] == "priority") & (out["score_lo"] == 166.0)]
    assert float(o["apps"].sum()) == pytest.approx(50.0)                   # the band count replaces the share there
    # [PD-1.1, PD1-01] the rest of the state file's segment count goes to the other bands, so the total still equals it
    x = next(x for x in summ["stages"] if x["cohort"] == 2026 and x["stage"] == "applications")
    assert x["allocated_segment_total"] == pytest.approx(x["state_segment_count"] + x["adjusted"], abs=1e-9)
    # stage shares that force an adjustment: everyone admitted, a high admit share and a low application share
    cells2 = cells.copy()
    cells2.loc[cells2["residency"] == "out", "admits"] = cells2.loc[cells2["residency"] == "out", "apps"]
    st2 = states.copy()
    st2.loc[(st2["stage"] == "applications") & st2["state"].isin(["NY", "PA"]), "count"] = 1.0
    out2, summ2 = SS.allocate(cells2, st2, "priority", ["NY", "PA"], ["VA"])
    assert any(abs(x["adjusted"]) > 0 for x in summ2["stages"])
    assert ((out2["admits"] <= out2["apps"] + 1e-9) & (out2["enrolled"] <= out2["admits"] + 1e-9)).all()
    assert (out2[["apps", "admits", "enrolled"]] >= -1e-12).all().all()


def test_segment_shares_refuses_in_repo_output(tmp_path, fake_repo):
    rng = np.random.default_rng(34)
    cp, sp = tmp_path / "cells.csv", tmp_path / "states.csv"
    _toy_cells(rng).to_csv(cp, index=False)
    _toy_states(rng).to_csv(sp, index=False)
    inside = str(fake_repo / "output" / "never_cells.csv")
    with pytest.raises(SS.PrepError, match="inside the repository"):
        SS.main(["--cells", str(cp), "--states", str(sp), "--segment", "priority", "--members", "NY,PA",
                 "--in-state", "VA", "--out", inside])
    assert not os.path.exists(inside)
    ok = tmp_path / "out" / "cells_segmented.csv"
    assert SS.main(["--cells", str(cp), "--states", str(sp), "--segment", "priority", "--members", "NY,PA",
                    "--in-state", "VA", "--out", str(ok)]) == 0
    assert ok.exists() and json.load(open(str(ok) + ".summary.json"))["members"] == ["NY", "PA"]
    with pytest.raises(SS.PrepError, match="already carries segment cells"):
        SS.allocate(pd.read_csv(ok), _toy_states(rng), "priority", ["NY", "PA"], ["VA"])


# ---- R51-01, R51-02 (LibreOffice) -----------------------------------------------------------------------------------

def test_s_year_edit_moves_every_label_copy_and_marks_exact_stale(main_wb, lo_profile):
    """Set s_year to 0.20 on Inputs in a copy and recalculate: every printed copy of the variation label carries the
    new figures; the exact segment chance's status reads stale for the scenario with a segment goal; Checks says so."""
    from sw import lo
    info, run = main_wb["info"], main_wb["info"]["run"]
    lay = info["layout"]
    wb = openpyxl.load_workbook(main_wb["path"])
    (sheet, coord), = list(wb.defined_names["in_common_shock_sd"].destinations)
    wb[sheet][coord.replace("$", "")].value = 0.20
    out = os.path.join(PHASE2, "s_year_edit")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    pth = os.path.join(out, "copy.xlsx")
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(pth, os.path.join(out, "recalculated"), profile=lo_profile), data_only=True)
    cfg2 = copy.deepcopy(run.cfg)
    cfg2["risk"]["common_shock_sd"] = 0.20
    new_t, old_t = risk.shock_text(cfg2, run.cells), risk.shock_text(run.cfg, run.cells)
    assert new_t != old_t
    for sh, r, c in lay["shock_copies"] + [lay["shock_cell"]]:
        v = str(got[sh].cell(r + 1, c + 1).value)
        assert new_t.rstrip(".") in v and old_t.rstrip(".") not in v, (sh, r, c, v[:100])
    r = lay["exact_status_row"]
    names = [s.name for s in run.scenarios]
    st = [got["Summary"].cell(r + 1, 3 + j).value for j in range(len(names))]
    goal = [j for j, s in enumerate(run.scenarios) if s.segment_goal is not None]
    assert goal and all(st[j] == labels.EXACT_STALE for j in goal), st
    built = openpyxl.load_workbook(main_wb["recalc_path"], data_only=True)
    assert all(built["Summary"].cell(r + 1, 3 + j).value == labels.EXACT_CURRENT for j in goal)


# ---- BR-8 label; N34 rows ------------------------------------------------------------------------------------------

def test_segment_allocated_label(syn_cfg, worlds):
    """share_source client_counts: the segment block and the narrative carry SEGMENT_ALLOCATED_LABEL, not the
    assumed-share label."""
    from sw import narrative as NAR
    raw = copy.deepcopy({k: v for k, v in syn_cfg.items() if not k.startswith("_")})
    raw["segments"][0]["share_source"] = "client_counts"
    cfg = config.validate(raw)
    cells = worlds[cfg["generator"]["seeds"][0]]
    specs = yaml.safe_load(open(SCEN))["scenarios"]
    run = build.make_run(cfg, cells, build.scenarios_from_specs(specs, cells, cfg), {"build_id": "t32"})
    seg = L.segment(run.lcs["Segment incentive"]["middle"])
    assert labels.SEGMENT_ALLOCATED_LABEL in seg["labels"] and labels.SEGMENT_SHARE_LABEL not in seg["labels"]
    lab = NAR.label_list(run, run.scen("Segment incentive"))
    assert labels.SEGMENT_ALLOCATED_LABEL in lab and labels.SEGMENT_SHARE_LABEL not in lab
    assert NAR.labels_text(run, run.scen("Baseline")).endswith(risk.shock_text(cfg, cells))   # the label comes last


def test_incentive_case_rows_read_their_case(tmp_path):
    """[v0.6.6, N34] Summary section E's less and more responsive rows show the contract's Low and High figures."""
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path))
    ws = openpyxl.load_workbook(path, data_only=True)["Summary"]
    srow, dump = info["layout"]["srow"], info["dump"]
    names = [s.name for s in info["run"].scenarios]
    n = 0
    for nm in ("additional_enrollees", "incentive_paid_anyway", "incentive_paid_anyway_share"):
        for i, k in ((0, "low"), (2, "high")):
            r = srow[(DD.rid(f"{nm}_{k}"), 0)]
            for j in range(len(names)):
                want = dump[K.range_name(nm, "INC")][i][j]
                got = ws.cell(r + 1, 3 + j).value
                # [v0.6.7, item 4 E] no incentive, or a comparison that is not valid: "--"
                sc = info["run"].scenarios[j]
                if dump[K.range_name("incentive_valid", "INC")][1][j] != labels.INCENTIVE_VALID or \
                        not (sc.bonus_usd is not None and sc.bonus_usd > 0):
                    want = None
                if want is None:
                    assert got == labels.DASH                       # [v0.6.7, item 3]
                else:
                    assert close(got, want), (nm, k, names[j])
                    n += 1
    assert n >= 12                       # [v0.6.7] fewer: invalid comparisons print "--"


def test_richmond_shaped_overview_fits_three_pages(rs_wb, lo_profile, tmp_path):
    """[v0.6.6, BR-2] With Richmond's five targets (first median and 25th percentile headline), the Overview of the
    Richmond-shaped build prints within test 10's limit, counted the same way ([v0.6.7, item 2]: three pages;
    [v0.6.8, N47] About These Figures and the Overview together)."""
    from sw import lo
    from test_10_render import _pdf_pages
    book = str(tmp_path / "rs_render_book.xlsx")
    lo.render_summary_pdf(rs_wb["path"], str(tmp_path / "pdf"), profile=lo_profile, keep_render=book)
    only = openpyxl.load_workbook(book)
    for n in list(only.sheetnames):
        if n not in ("About These Figures", "Overview"):
            del only[n]
    p = str(tmp_path / "overview_only.xlsx")
    only.save(p)
    out = lo._convert(p, str(tmp_path / "ov"), "pdf:calc_pdf_Export", profile=lo_profile)
    assert 1 <= _pdf_pages(out) <= 3, _pdf_pages(out)
