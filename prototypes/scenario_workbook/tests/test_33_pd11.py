"""Test 33: the PD-1.1 fix pass (spec v0.6.6 section 0D, "PD-1.1 fix pass"; DECISIONS Dec 6). Synthetic data only.

Item 1  Excel's text limit: no quoted text piece in any formula is longer than 255 characters (Excel for Mac rewrote
        longer ones with _xlfn._LONGTEXT, PD1-XL). The splitter (sw/xltext.py) on hand cases, and a scan of every
        formula of every sheet (cell formulas, conditional formats, data validations, defined names) in the main,
        edge, edge-below, hold and reproduce builds (LibreOffice fixtures) and the Richmond-shaped build. Each
        formula also stays within Excel's 8,192 characters.
Item 2  C2: a scenario's own acceptable class range (`class_range: [lo, hi]`, inherited; Baseline takes class.range):
        loader rules, the Python readers, the label placeholders, the What-If cells, a live edit in LibreOffice (the
        chances follow; the Checks row flags lo > hi, a range outside supported_range and a target outside the
        range; the Trim sheet does not move).
Item 4  PD1-02: the in-repository refusals compare paths case-insensitively and after resolving links.
Item 5  PD1-07: a Checks row warns when derived continuing revenue is negative (Python and LibreOffice).
The PD1-01 allocation tests are in test 32 (spec: "Test 32 adds unequal totals").
"""
import copy
import os
import shutil
import sys

import openpyxl
import pytest
import yaml

from conftest import PHASE2, ROOT, close, read_range
from sw import CASES, build, config, labels, risk
from sw import dictionary as DD
from sw import workbook as WB
from sw import xltext as XT
from sw.config import ConfigError

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")
OWN = "Smaller class, scaled awards"           # the synthetic scenario with its own range, [112, 128]


# ---- item 1: the splitter ------------------------------------------------------------------------------------------

def _join(f):
    """The text a formula of joined literals spells (for checking that a split keeps the text)."""
    return "".join(XT.pieces(f))


def test_split_keeps_short_formulas_and_cuts_long_pieces():
    short = '="a"&B1&"' + "x" * 255 + '"'
    assert XT.split_long_text(short) == short                       # exactly 255: unchanged
    long_text = ("word " * 120).strip()                             # 599 characters
    f = '="' + long_text + '"&B1'
    g = XT.split_long_text(f)
    assert XT.longest_piece(g) <= 255 and _join(g) == long_text
    assert g.startswith('="word') and "(" not in g                  # a concatenation context needs no parentheses
    assert all(p.endswith(" ") for p in XT.pieces(g)[:-1])          # cut after a space where one fits
    nospace = "y" * 600
    h = XT.split_long_text(f'=IF(A1,"{nospace}","")')
    assert [len(p) for p in XT.pieces(h)] == [255, 255, 90, 0] and _join(h) == nospace


def test_split_keeps_value_in_every_context():
    t = "z" * 300
    # a comparison binds looser than &: the joined pieces are wrapped, so the comparison sees the whole text
    assert XT.split_long_text(f'=A1="{t}"') == f'=A1=("{"z" * 255}"&"{"z" * 45}")'
    assert XT.split_long_text(f'="{t}"=A1').startswith('=("')
    # an argument, or a piece between & operators, needs no parentheses
    assert XT.split_long_text(f'=LEN("{t}")') == f'=LEN("{"z" * 255}"&"{"z" * 45}")'
    assert XT.split_long_text(f'=A1&"{t}"&B1') == f'=A1&"{"z" * 255}"&"{"z" * 45}"&B1'


def test_split_counts_a_doubled_quote_once_and_never_cuts_it():
    t = 'say ""hi"" ' * 40                                          # 280 characters as text, 360 in the formula
    text = t.replace('""', '"')
    g = XT.split_long_text('="' + t + '"')
    assert XT.longest_piece(g) <= 255 and _join(g) == text
    assert XT.u16("\U0001F600") == 2                                # counted in UTF-16 units, as Excel counts


def test_split_skips_sheet_names_and_refuses_array_constants():
    f = "='What-If'!A1&\"" + "w" * 260 + "\""
    g = XT.split_long_text(f)
    assert g.startswith("='What-If'!A1&\"") and XT.longest_piece(g) <= 255
    with pytest.raises(ValueError, match="array constant"):
        XT.split_long_text('=SUM({"' + "q" * 300 + '"})')


# ---- item 1: every formula of every build --------------------------------------------------------------------------

def scan(path):
    """(longest quoted piece, where), (longest formula, where), [pieces over the limit], [formulas over 8192]."""
    wb = openpyxl.load_workbook(path)
    lp, lf, over, too_long = (0, None), (0, None), [], []

    def see(f, where):
        nonlocal lp, lf
        if not isinstance(f, str):
            f = getattr(f, "text", None)
            if not isinstance(f, str):
                return
        n = XT.longest_piece(f)
        if n > lp[0]:
            lp = (n, where)
        if len(f) > lf[0]:
            lf = (len(f), where)
        if n > XT.LIMIT:
            over.append((where, n))
        if len(f) > XT.MAX_FORMULA:
            too_long.append((where, len(f)))

    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith("=") or hasattr(v, "text"):
                    see(v, f"{ws.title}!{c.coordinate}")
        for rng, rules in ws.conditional_formatting._cf_rules.items():
            for r in rules:
                for fm in r.formula or []:
                    see(fm, f"{ws.title} conditional format {rng.sqref}")
        for dv in ws.data_validations.dataValidation:
            for fm in (dv.formula1, dv.formula2):
                if fm:
                    see(fm, f"{ws.title} validation {dv.sqref}")
    for nm, dn in wb.defined_names.items():
        see(dn.attr_text or "", f"name {nm}")
    return lp, lf, over, too_long


@pytest.mark.parametrize("fixture", ["main_wb", "edge_wb", "edge_below_wb", "hold_wb", "repro_syn_wb"])
def test_no_quoted_piece_over_the_excel_limit(fixture, request):
    b = request.getfixturevalue(fixture)
    lp, lf, over, too_long = scan(b["path"])
    assert not over, over
    assert not too_long, too_long
    assert lp[0] > 200, lp                    # the long notes are present (split), so the scan read the formulas


def test_no_quoted_piece_over_the_excel_limit_richmond_shaped(tmp_path):
    """The Richmond-shaped synthetic build (Richmond's committed policy settings, synthetic counts; built without
    LibreOffice, so this runs in the Python mutation mode too)."""
    from test_32_pd1 import richmond_shaped
    path, _ = build.build(richmond_shaped(str(tmp_path / "in")), "synthetic", SCEN, str(tmp_path / "b"))
    lp, lf, over, too_long = scan(path)
    assert not over and not too_long, (over, too_long)
    assert lp[0] > 200


# ---- item 2: C2, the scenario's acceptable class range -------------------------------------------------------------

def _specs():
    with open(SCEN) as f:
        return yaml.safe_load(f)["scenarios"]


def _run(cfg, cells, specs):
    return build.make_run(cfg, cells, build.scenarios_from_specs(specs, cells, cfg), {"build_id": "t33"})


def test_scenario_class_range_loader(syn_cfg, worlds):
    cells = worlds[syn_cfg["generator"]["seeds"][0]]
    sc = {s.name: s for s in build.scenarios_from_specs(_specs(), cells, syn_cfg)}
    lo, hi = syn_cfg["class"]["range"]
    assert (sc["Baseline"].class_range_lo, sc["Baseline"].class_range_hi) == (lo, hi)
    assert (sc[OWN].class_range_lo, sc[OWN].class_range_hi) == (112.0, 128.0)
    assert (sc["Larger pool, softer yield"].class_range_lo, sc["Larger pool, softer yield"].class_range_hi) == (lo, hi)
    # a child inherits its parent's own range
    specs = _specs() + [{"name": "Child of smaller", "parent": OWN, "description": "inherits the range"}]
    sc2 = {s.name: s for s in build.scenarios_from_specs(specs, cells, syn_cfg)}
    assert (sc2["Child of smaller"].class_range_lo, sc2["Child of smaller"].class_range_hi) == (112.0, 128.0)
    for bad, msg in (([130, 120], "low end above"), ([120], r"\[lo, hi\]"), ("120-130", r"\[lo, hi\]"),
                     ([120, "x"], "two numbers")):
        sp = copy.deepcopy(_specs())
        sp[1]["class_range"] = bad
        with pytest.raises(ConfigError, match=msg):
            build.scenarios_from_specs(sp, cells, syn_cfg)
    sp = copy.deepcopy(_specs())
    sp[1]["class_range_lo"] = 120
    with pytest.raises(ConfigError, match="give class_range"):
        build.scenarios_from_specs(sp, cells, syn_cfg)
    sp = copy.deepcopy(_specs())
    sp[0]["class_range"] = [120, 130]
    with pytest.raises(ConfigError, match="Baseline takes its levers"):
        build.scenarios_from_specs(sp, cells, syn_cfg)


def test_check_class_range_verdicts(syn_cfg):
    assert config.check_class_range(syn_cfg, 112, 128, 120) == "OK"
    assert config.check_class_range(syn_cfg, 128, 112, 120) == config.RANGE_CHECK_ORDER
    slo, shi = syn_cfg["class"]["supported_range"]
    sup = config.RANGE_CHECK_SUPPORTED.format(lo=f"{slo:g}", hi=f"{shi:g}")
    assert config.check_class_range(syn_cfg, slo - 1, 128, 120) == sup
    assert config.check_class_range(syn_cfg, 112, shi + 1, 120) == sup
    assert config.check_class_range(syn_cfg, 112, 118, 120) == config.RANGE_CHECK_TARGET


def test_python_reads_the_scenario_range(syn_cfg, worlds):
    """The chances within and below the range read the scenario's own range in the Summary figures, both strips and
    the class-size table rows; the trim target and every other figure do not move with it."""
    from sw import contract as K, strip, trim
    cells = worlds[syn_cfg["generator"]["seeds"][0]]
    run = _run(syn_cfg, cells, _specs())
    s = risk.total_s(syn_cfg, cells)
    for k in CASES:
        lc = run.lcs[OWN][k]
        own = risk.cf_class(lc.admits, lc.yld, s, lc.scenario.class_cap, 112.0, 128.0)
        cfgr = risk.cf_class(lc.admits, lc.yld, s, lc.scenario.class_cap, *syn_cfg["class"]["range"])
        cp = risk.class_probs(lc)
        assert cp["p_class_in_band"] == pytest.approx(own["p_class_in_band"], abs=1e-15)
        assert cp["p_class_below_range"] == pytest.approx(own["p_class_below_range"], abs=1e-15)
        assert abs(own["p_class_in_band"] - cfgr["p_class_in_band"]) > 1e-3       # the range matters here
    lc = run.lcs[OWN]["middle"]
    ys = strip.yield_strip(lc)
    d0 = next(r for r in ys["yield_strip"] if r["shift_pts"] == 0)
    assert d0["p_class_in_band"] == pytest.approx(risk.class_probs(lc)["p_class_in_band"], abs=1e-12)
    ps = strip.pool_strip(cells, syn_cfg, run.scen(OWN), run.base)["pool_strip"]
    m1 = next(r for r in ps if r["pool_multiplier"] == 1)
    assert m1["p_class_below_range"] == pytest.approx(risk.class_probs(lc)["p_class_below_range"], abs=1e-9)
    # the contract (named ranges) carries the scenario's own range
    dump = K.dump(run)
    j = [x.name for x in run.scenarios].index(OWN)
    for i, k in enumerate(CASES):
        cp = risk.class_probs(run.lcs[OWN][k])
        assert dump["SUM_P_CLASS_IN_BAND"][i][j] == pytest.approx(cp["p_class_in_band"], abs=1e-15)
        assert dump["SUM_P_CLASS_BELOW_RANGE"][i][j] == pytest.approx(cp["p_class_below_range"], abs=1e-15)
    # the same scenarios with no class_range: only the range readouts change; the class-size table's trimmed classes
    # (the trim target and the shrink path) do not, and its below-range chance reads each range
    sp = copy.deepcopy(_specs())
    for x in sp:
        x.pop("class_range", None)
    run0 = _run(syn_cfg, cells, sp)
    assert run.scen(OWN).class_target == run0.scen(OWN).class_target
    t_own = trim.class_table(cells, syn_cfg, run.scen(OWN), run.base)["class_table"]
    t_cfg = trim.class_table(cells, syn_cfg, run0.scen(OWN), run0.base)["class_table"]
    n_rows = 0
    for a, b in zip(t_own, t_cfg):
        assert a["status"] == b["status"]
        if "class_mean" not in a:
            continue
        n_rows += 1
        assert a["class_mean"] == pytest.approx(b["class_mean"]) and a["ntr_y1"] == pytest.approx(b["ntr_y1"])
        assert a["p_class_over_cap"] == pytest.approx(b["p_class_over_cap"])
        if abs(a["class_mean"] - 120) < 30:
            assert a["p_class_below_range"] != pytest.approx(b["p_class_below_range"], abs=1e-6)
    assert n_rows >= 3


def _label(path, layout, rid):
    ws = openpyxl.load_workbook(path)["Summary"]
    return ws.cell(layout["srow"][(rid, 0)] + 1, 1).value


def test_range_labels(tmp_path):
    """[v0.6.7, PD11-01] The range labels shared by all scenarios carry no numbers, whether the scenarios share one
    range or not; each scenario's range prints in section A's range rows."""
    p1, i1 = build.build(SYN, "synthetic", SCEN, str(tmp_path / "own"))
    sp = _specs()
    for x in sp:
        x.pop("class_range", None)
    sp_path = tmp_path / "same.yaml"
    sp_path.write_text("# scenarios_synthetic.yaml without class_range (test 33). Synthetic.\n"
                       + yaml.safe_dump({"scenarios": sp}, sort_keys=False))
    p2, i2 = build.build(SYN, "synthetic", str(sp_path), str(tmp_path / "same"))
    for p_, i_ in ((p1, i1), (p2, i2)):
        assert _label(p_, i_["layout"], "OUT-012") == DD.label("OUT-012")
        assert _label(p_, i_["layout"], DD.rid("p_class_below_range")) == DD.lab("p_class_below_range")
    assert not any(ch.isdigit() for ch in DD.label("OUT-012") + DD.lab("p_class_below_range"))
    # each scenario's range is echoed in section A, read from Levers
    ws = openpyxl.load_workbook(p1)["Summary"]
    names = [s.name for s in i1["run"].scenarios]
    r_lo, r_hi = i1["layout"]["srow"][("IN-144", 0)], i1["layout"]["srow"][("IN-145", 0)]
    j = names.index(OWN)
    assert ws.cell(r_lo + 1, 3 + j).value.startswith("=") and "'What-If'!" in ws.cell(r_lo + 1, 3 + j).value
    wv = openpyxl.load_workbook(p1, data_only=True)["Summary"]
    assert (wv.cell(r_lo + 1, 3 + j).value, wv.cell(r_hi + 1, 3 + j).value) == (112, 128)


def test_levers_cells(main_wb):
    """Baseline's range cells read Inputs; a scenario that sets its own range holds inputs; children inherit by
    formula."""
    lay, run = main_wb["info"]["layout"], main_wb["info"]["run"]
    ws = main_wb["formulas"]["What-If"]
    vf, vb = lay["vfield_row"], lay["vblock"]
    for f, src in (("class_range_lo", "in_class_range_lo"), ("class_range_hi", "in_class_range_hi")):
        assert ws.cell(vf[f] + 1, vb["Baseline"] + 1).value == "=" + src
        assert ws.cell(vf[f] + 1, vb[OWN] + 1).value in (112, 128)
        child = ws.cell(vf[f] + 1, vb["Larger pool, softer yield"] + 1).value
        assert isinstance(child, str) and child.startswith("=")


def _checks(wb, label):
    ws = wb["Checks"]
    return {r[1].value: r[2].value for r in ws.iter_rows() if r[0].value == label}


RANGE_CHECK = ("Acceptable class range in order, inside the supported range, within the cap and holding the class "
               "target")                                                  # [v0.6.7, C7]
CONT_CHECK = ("Revenue goal: continuing revenue not negative (all_jd; paying count x the scenario's tuition less their "
              "award total)")


def test_live_range_edit(main_wb, lo_profile):
    """[v0.6.7, item 10] Edit What-If ranges in a copy and recalculate: a valid edit to one scenario's range moves its
    section A range rows and its chances within and below the range (the labels stay without numbers); a range the
    Checks row flags (order, supported range, target; a child follows its parent) prints "--" for both printed chances
    (PD11-02) while the contract ranges keep the figures; the Trim sheet does not move."""
    from sw import lo
    info, run = main_wb["info"], main_wb["info"]["run"]
    lay = info["layout"]
    vf, vb = lay["vfield_row"], lay["vblock"]
    edits = {OWN: (114, 126), "Out-of-state incentive": (135, 150), "Segment incentive": (130, 120),
             "Baseline": (120, 130)}
    wb = openpyxl.load_workbook(main_wb["path"])
    for s, (a, b) in edits.items():
        wb["What-If"].cell(vf["class_range_lo"] + 1, vb[s] + 1).value = a
        wb["What-If"].cell(vf["class_range_hi"] + 1, vb[s] + 1).value = b
    out = os.path.join(PHASE2, "range_edit")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    pth = os.path.join(out, "copy.xlsx")
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(pth, os.path.join(out, "recalculated"), profile=lo_profile),
                                 data_only=True)
    rng_ = dict(edits)
    rng_["Larger pool, softer yield"] = edits["Out-of-state incentive"]          # inherits by formula
    flagged = {"Out-of-state incentive", "Larger pool, softer yield", "Segment incentive", "Baseline"}
    s_ = risk.total_s(run.cfg, run.cells)
    names = [s.name for s in run.scenarios]
    inb, below = read_range(got, "SUM_P_CLASS_IN_BAND"), read_range(got, "SUM_P_CLASS_BELOW_RANGE")
    ws = got["Summary"]
    srow = lay["srow"]
    assert ws.cell(srow[("OUT-012", 0)] + 1, 1).value == DD.label("OUT-012")
    n_ok = 0
    for j, nm in enumerate(names):
        lo_, hi_ = rng_[nm]
        assert (ws.cell(srow[("IN-144", 0)] + 1, 3 + j).value, ws.cell(srow[("IN-145", 0)] + 1, 3 + j).value) == \
            (lo_, hi_), nm
        # the contract ranges keep the figures at each scenario's (edited) range
        for i, k in enumerate(CASES):
            lc = run.lcs[nm][k]
            want = risk.cf_class(lc.admits, lc.yld, s_, lc.scenario.class_cap, lo_, hi_)
            assert close(inb[i][j], want["p_class_in_band"]), (nm, k)
            assert close(below[i][j], want["p_class_below_range"]), (nm, k)
        # the printed rows (section A, middle case): the figure, or "--" where Checks flags the range (PD11-02)
        lc = run.lcs[nm]["middle"]
        want = risk.cf_class(lc.admits, lc.yld, s_, lc.scenario.class_cap, lo_, hi_)
        for rid, key in (("OUT-012", "p_class_in_band"), (DD.rid("p_class_below_range"), "p_class_below_range")):
            v = ws.cell(srow[(rid, 0)] + 1, 3 + j).value
            if nm in flagged:
                assert v == labels.DASH, (nm, rid)
            else:
                assert close(v, want[key]), (nm, rid)
                n_ok += 1
    assert n_ok == 2
    ck = _checks(got, RANGE_CHECK)
    slo, shi = run.cfg["class"]["supported_range"]
    assert ck[OWN] == "OK" and ck["Baseline"] == config.RANGE_CHECK_TARGET
    assert ck["Out-of-state incentive"] == ck["Larger pool, softer yield"] == \
        config.RANGE_CHECK_SUPPORTED.format(lo=f"{slo:g}", hi=f"{shi:g}")
    assert ck["Segment incentive"] == config.RANGE_CHECK_ORDER
    built = openpyxl.load_workbook(main_wb["recalc_path"], data_only=True)
    assert set(_checks(built, RANGE_CHECK).values()) == {"OK"}
    for r0, r1 in zip(built["Trim"].iter_rows(values_only=True), got["Trim"].iter_rows(values_only=True)):
        assert all(close(a, b) for a, b in zip(r0, r1))


def test_range_check_cap(main_wb):
    """[v0.6.7, C7] The Checks formula carries the cap condition (Python: tests/test_34_polish.py)."""
    ws = main_wb["formulas"]["Checks"]
    fx = [r[2].value for r in ws.iter_rows() if r[0].value == RANGE_CHECK]
    assert fx and all(isinstance(f, str) and config.RANGE_CHECK_CAP in f for f in fx)


# ---- item 4: PD1-02 ------------------------------------------------------------------------------------------------

@pytest.fixture
def cased_repo(tmp_path, monkeypatch):
    """A temporary repository folder 'Repo' (a .git entry inside), used as the repository by sw.config and the prep
    tool."""
    sys.path.insert(0, os.path.join(ROOT, "prep"))
    import segment_shares as SS
    root = tmp_path / "Repo"
    (root / ".git").mkdir(parents=True)
    monkeypatch.setattr(config, "repo_root", lambda start=None: str(root.resolve()))
    monkeypatch.setattr(SS, "repo_root", lambda start=None: str(root.resolve()))
    return root, SS


def test_refusals_ignore_letter_case_and_follow_links(cased_repo, tmp_path):
    root, SS = cased_repo
    variants = [root / "x.local.yaml", root.parent / "rEPO" / "x.local.yaml", root.parent / "REPO" / "sub" / "x.csv",
                str(root).upper() + os.sep + "x.csv"]
    link = tmp_path / "link_to_repo"
    os.symlink(root, link)
    variants.append(tmp_path / "LINK_TO_REPO" / "x.csv")             # a link, spelled in another case
    for v in variants:
        assert config.inside_repo(str(v)), v
        with pytest.raises(ConfigError, match="outside the repository"):
            config.check_local_config_path(str(v))
        with pytest.raises(SS.PrepError, match="inside the repository"):
            SS.refuse_in_repo(str(v))
    outside = tmp_path / "Repository_not" / "x.csv"                  # a sibling whose name starts the same
    assert not config.inside_repo(str(outside))
    assert SS.refuse_in_repo(str(outside))


# ---- item 5: PD1-07 ------------------------------------------------------------------------------------------------

def _all_jd_raw(paying, awards):
    with open(SYN) as f:
        raw = yaml.safe_load(f)
    raw["ntr_goal_basis"] = "all_jd"
    raw["continuing"] = {"paying_count": paying, "awards_usd": awards}
    return raw


def test_negative_continuing_revenue_warns_in_python(tmp_path):
    for paying, awards, neg in ((20, 300000, False), (10, 5_000_000, True)):
        p = tmp_path / f"c{paying}.yaml"
        p.write_text("# synthetic.yaml under all_jd (test 33). Every value is synthetic.\n"
                     + yaml.safe_dump(_all_jd_raw(paying, awards), sort_keys=False))
        path, info = build.build(str(p), "synthetic", SCEN, str(tmp_path / f"b{paying}"))
        ck = _checks(openpyxl.load_workbook(path, data_only=True), CONT_CHECK)
        run = info["run"]
        assert set(ck) == {s.name for s in run.scenarios}
        for s in run.scenarios:
            c = config.continuing_ntr(run.cfg, run.lcs[s.name]["middle"].tuition)
            assert (c < 0) == neg
            want = WB.CONTINUING_NEGATIVE.format(usd=f"{labels.xl(c):,.0f}") if neg else "OK"
            assert ck[s.name] == want, (s.name, ck[s.name])


def test_negative_continuing_revenue_warns_in_excel(main_wb, lo_profile):
    """Switch the main build to all_jd on Inputs with an award total above paying count x tuition, recalculate: every
    scenario's row carries the warning with its own figure; back at entering_y1 the rows read OK."""
    from sw import lo
    run = main_wb["info"]["run"]
    wb = openpyxl.load_workbook(main_wb["path"])

    def put(name, v):
        (sheet, coord), = list(wb.defined_names[name].destinations)
        wb[sheet][coord.replace("$", "")].value = v

    put("in_ntr_goal_basis", "all_jd")
    put("in_continuing_paying_count", 10)
    put("in_continuing_awards_usd", 5_000_000)
    out = os.path.join(PHASE2, "continuing_edit")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    pth = os.path.join(out, "copy.xlsx")
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(pth, os.path.join(out, "recalculated"), profile=lo_profile),
                                 data_only=True)
    ck = _checks(got, CONT_CHECK)
    cfg2 = copy.deepcopy(run.cfg)
    cfg2["ntr_goal_basis"] = "all_jd"
    cfg2["continuing"] = {"paying_count": 10, "awards_usd": 5_000_000}
    for s in run.scenarios:
        c = config.continuing_ntr(cfg2, run.lcs[s.name]["middle"].tuition)
        assert c < 0
        assert ck[s.name] == WB.CONTINUING_NEGATIVE.format(usd=f"{labels.xl(c):,.0f}"), ck[s.name]
    built = openpyxl.load_workbook(main_wb["recalc_path"], data_only=True)
    assert set(_checks(built, CONT_CHECK).values()) == {"OK"}
