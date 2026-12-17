"""Test 35 (spec v0.6 section 0F, the polish fix pass, item 11): the checks 0F adds.

Python builds (cached values are the Python values): the About These Figures sheet before the Overview (N47) and the
Overview's single table page with its freeze; the class-target sentence on and off (PP-13); the plausible-span
sentence present and absent (PP-17); a one-point score band prints its single score (PP-04); no internal citation in
client sheets (PP-12); the growth-to-date marker column blank outside the marker's row and the members label in the
narratives (PP-20); the render's section layout without LibreOffice: footnotes over every page's columns (PP-07), "--"
right-aligned (PP-09), bold runs by position on the live and reproduce builds (PP-05, PP-06). Also: the mutation
harness's statuses, exit rule and rerun standing (PP-14); the small-cell refusal in build and reproduce (PP-02); the
Excel comparison's local-config rules (PP-03); the Checks text client-safe in the dictionary (PP-11).
LibreOffice (skipped without it): the class-target sentence follows a What-If edit; the one-point band in Excel; the
render's page footers, About sheet and bold runs (PP-19, N47, PP-05).
"""
import io
import os
import re
import shutil
import sys
from contextlib import redirect_stdout

import openpyxl
import pytest
import yaml

from conftest import ROOT
from sw import build, config, dictionary as DD, labels
from sw import workbook as WB
from sw.config import ConfigError

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")
ABOUT = "About These Figures"
SMALL = "Smaller class, scaled awards"
CITE = re.compile(r"\bspec\b|DECISIONS|[Mm]ethodology|Jason|Review_|\.md\b|section \d+ item|Appendix|"
                  r"\b[A-Z]{1,3}\d{0,2}-\d+[a-z]?\b")
LIT = re.compile(r'"((?:[^"]|"")*)"')


def _scen_with(tmp, **edit):
    """config/scenarios_synthetic.yaml with fields of one scenario changed (edit: {name: {field: value}})."""
    with open(SCEN) as f:
        sp = yaml.safe_load(f)["scenarios"]
    for s in sp:
        s.update(edit.get(s["name"], {}))
    p = os.path.join(tmp, "scen.yaml")
    with open(p, "w") as f:
        f.write("# synthetic scenarios, edited by test 35. Synthetic.\n" + yaml.safe_dump({"scenarios": sp},
                                                                                         sort_keys=False))
    return p


def _cfg_with(tmp, fn):
    """config/synthetic.yaml changed by fn(raw)."""
    with open(SYN) as f:
        raw = yaml.safe_load(f)
    fn(raw)
    p = os.path.join(tmp, "cfg.yaml")
    with open(p, "w") as f:
        f.write("# synthetic.yaml, edited by test 35. Every value is synthetic.\n" + yaml.safe_dump(raw, sort_keys=False))
    return p


def _load(path):
    return {"path": path, "vals": openpyxl.load_workbook(path, data_only=True), "formulas": openpyxl.load_workbook(path)}


@pytest.fixture(scope="module")
def py_build(tmp_path_factory):
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path_factory.mktemp("fix")), seed=101)
    return dict(_load(path), info=info)


@pytest.fixture(scope="module")
def outside_build(tmp_path_factory):
    """The synthetic scenarios with SMALL's class target at 96, below the supported range (100 to 140), and the
    config without a plausible range."""
    d = str(tmp_path_factory.mktemp("outside"))
    sp = _scen_with(d, **{SMALL: {"class_target": 96}})
    cp = _cfg_with(d, lambda raw: raw["class"].pop("plausible_range", None))
    path, info = build.build(cp, "synthetic", sp, os.path.join(d, "b"), seed=101)
    return dict(_load(path), info=info)


@pytest.fixture(scope="module")
def repro_build(tmp_path_factory):
    from sw import reproduce
    path, info = reproduce.build_synthetic(str(tmp_path_factory.mktemp("repro")), 101)
    return dict(_load(path), info=info)


def _target_sentence(name, target, cfg):
    lo, hi = cfg["class"]["supported_range"]
    return DD.lab("shapes_target_outside", scenario=name, target=f"{target:g}", lo=f"{lo:g}", hi=f"{hi:g}") + " "


def _about_texts(wb):
    ws = wb[ABOUT]
    return [ws.cell(r, 1).value for r in range(1, ws.max_row + 1) if isinstance(ws.cell(r, 1).value, str)]


# ---- N47: About These Figures and the Overview ------------------------------------------------------------------

def test_about_sheet_before_the_overview(py_build):
    """[v0.6.8, N47] About These Figures follows README and precedes the Overview: its title, the label line under
    it, Key terms (no "--" bullet, PP-10), Scenarios and What shapes these figures; the label row repeats on its
    pages."""
    wb = py_build["vals"]
    names = wb.sheetnames
    assert names[:4] == ["README", ABOUT, "Overview", "Charts"], names[:4]
    ws = wb[ABOUT]
    assert ws.cell(1, 1).value == DD.lab("about_title")
    # [v0.6.9, JL-2, JL-4] the date line under the title, then the plain-language statement
    assert str(ws.cell(2, 1).value).startswith(DD.lab("prepared_line", date="\x00").split("\x00")[0])
    assert str(ws.cell(3, 1).value).startswith(DD.lab("stmt_response"))
    texts = _about_texts(wb)
    for key in ("key_terms_title", "scenarios_title", "shapes_title", "key_term_mean"):
        assert any(DD.plain(DD.lab(key))[:30] in t for t in texts), key
    assert not any(labels.DASH_LEGEND in t for t in texts), "dash legend on About though every scenario has a description"
    assert labels.FIXED_PLAN_NOTE in texts
    assert re.match(r"^\$?3:\$?3$", str(ws.print_title_rows)), ws.print_title_rows


def test_overview_one_table_page_with_freeze(py_build):
    """[v0.6.8, N47] The Overview: title, [v0.6.9] date line, statement, the dash legend, then the table's header in
    row 5; no page break; rows 3 to 5 repeat; panes frozen at B6 (the header and column A stay in view)."""
    ws = py_build["vals"]["Overview"]
    assert ws.cell(1, 1).value == DD.lab("overview_title")
    # [v0.6.9, JL-2, JL-4] the date line, then the statement, the legend and the header (row 5)
    assert str(ws.cell(3, 1).value).startswith(DD.lab("stmt_response"))
    assert ws.cell(4, 1).value == labels.DASH_LEGEND
    assert ws.freeze_panes == "B6"
    assert re.match(r"^\$?3:\$?5$", str(ws.print_title_rows)), ws.print_title_rows
    assert not ws.row_breaks.brk
    keys = [ws.cell(r, 1).value for r in range(1, 6)]
    assert DD.lab("key_terms_title") not in keys


# ---- PP-13 and PP-17: the two conditional sentences --------------------------------------------------------------

def test_target_sentence_off_and_plausible_on(py_build):
    """Every synthetic target lies inside the supported range: the class-target row is empty. The config sets a
    plausible range: its sentence prints."""
    cfg = py_build["info"]["run"].cfg
    ws = py_build["vals"][ABOUT]
    r = py_build["info"]["layout"]["about_target_row"] + 1
    assert ws.cell(r, 1).value in (None, "")
    f = py_build["formulas"][ABOUT].cell(r, 1).value
    assert f.startswith("=") and "TRIM" not in f
    plo, phi = cfg["class"]["plausible_range"]
    want = DD.lab("shapes_plausible", plo=f"{plo:g}", phi=f"{phi:g}", lo=f"{cfg['class']['range'][0]:g}",
                  hi=f"{cfg['class']['range'][1]:g}", cap=f"{cfg['class']['cap']:g}")
    assert want in _about_texts(py_build["vals"])


def test_target_sentence_on_and_plausible_off(outside_build):
    """A scenario whose class target (96) lies below the supported range is named in the sentence; with no plausible
    range in the config the plausible sentence is absent (PP-17: no fallback sentence)."""
    cfg = outside_build["info"]["run"].cfg
    r = outside_build["info"]["layout"]["about_target_row"] + 1
    assert outside_build["vals"][ABOUT].cell(r, 1).value == _target_sentence(SMALL, 96, cfg)
    head = DD.lab("shapes_plausible", plo="X", phi="X", lo="X", hi="X", cap="X").split("X")[0]
    assert not any(t.startswith(head) for t in _about_texts(outside_build["vals"]))
    assert cfg["class"]["plausible_range"] is None


# ---- PP-04: a one-point score band ------------------------------------------------------------------------------

def test_one_point_band_in_python():
    lows = [170, 167, 166, 165, 161, 158, 154, 152, 0]
    bw = WB.Book.band_words
    assert bw(lows, 166) == "166" and bw(lows, 165) == "165"
    assert bw(lows, 161) == "161-164" and bw(lows, 167) == "167-169"
    assert bw(lows, 170) == "170 or higher" and bw(lows, 0) == "below 152"


# ---- PP-12: no internal citation in a client sheet --------------------------------------------------------------

@pytest.mark.parametrize("which", ["py_build", "repro_build"])
def test_no_internal_citation(which, request):
    """No review ID, spec, methodology or DECISIONS citation in any cell text or formula literal on a sheet a client
    sees (RunLog, the build record, is not one)."""
    wb = request.getfixturevalue(which)["formulas"]
    hits = []
    for ws in wb:
        if ws.title == "RunLog":
            continue
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if not isinstance(v, str):
                    continue
                for t in (LIT.findall(v) if v.startswith("=") else [v]):
                    m = CITE.search(t)
                    if m:
                        hits.append((ws.title, c.coordinate, m.group(0), t[:80]))
    assert not hits, hits[:10]


# ---- PP-20: the marker column and the members label ------------------------------------------------------------

def test_marker_column_blank_outside_its_row(py_build):
    """The growth-to-date marker's display column holds the marker text in one row of each scenario's pool strip and
    is empty in the others (no "--" down the column)."""
    fs, vs = py_build["formulas"]["Summary"], py_build["vals"]["Summary"]
    cells = [(c.row, c.column) for row in fs.iter_rows() for c in row
             if isinstance(c.value, str) and re.match(r'^=\$?[A-Z]+\$?\d+&""$', c.value)]
    assert cells, "no marker copy cells"
    vals = [vs.cell(r, c).value for r, c in cells]
    filled = [v for v in vals if v not in (None, "")]
    n_scen = len(py_build["info"]["run"].scenarios)
    assert labels.DASH not in vals
    assert 1 <= len(filled) <= n_scen < len(vals), (len(filled), n_scen, len(vals))   # one per scenario's strip
    assert len(set(filled)) == 1


def test_members_label_in_the_narratives(py_build):
    cfg = py_build["info"]["run"].cfg
    members = cfg["segments"][0]["members_label"]
    texts = [c.value for row in py_build["vals"]["Summary"].iter_rows() for c in row if isinstance(c.value, str)]
    assert any(f"; priority segment ({members}): " in t for t in texts), members


# ---- the render's section layout (lo._section_copy, no LibreOffice) ---------------------------------------------

def _sections(vals_wb, rich=None):
    from sw import lo
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    lo._section_copy(vals_wb["Summary"], sec, True, rich=rich)
    return sec


def test_footnotes_over_every_page_columns(py_build):
    """[v0.6.8, PP-07] A section printed across pages: each 8-point footnote below its header prints once over each
    page's figure columns (columns A:B repeat, so a footnote there would print cut on the later pages)."""
    from sw import lo
    sec = _sections(py_build["vals"])
    seen = 0
    for ws in sec.worksheets:
        groups = 1 + len(ws.col_breaks.brk)
        if groups < 2:
            continue
        head = next((r for r in range(2, ws.max_row + 1) if lo._is_header(ws.cell(r, 1))), None)
        notes = {}
        for r in range(head + 1, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                cell = ws.cell(r, c)
                if lo.is_footnote(cell):
                    notes.setdefault((r, cell.value), []).append(c)
        for (r, t), cs in notes.items():
            assert 1 not in cs and len(cs) == groups, (ws.title, r, t[:40], cs, groups)
            seen += 1
    assert seen >= 1


def test_dash_right_aligned_in_figure_columns(py_build):
    """[v0.6.8, PP-09] Every "--" in a figure column (C on) prints right-aligned, like the numbers beside it."""
    sec = _sections(py_build["vals"])
    n = 0
    for ws in sec.worksheets:
        for row in ws.iter_rows(min_col=3):
            for c in row:
                if c.value == labels.DASH:
                    assert c.alignment is not None and c.alignment.horizontal == "right", (ws.title, c.coordinate)
                    n += 1
    assert n >= 1


@pytest.mark.parametrize("which", ["py_build", "repro_build"])
def test_bold_runs_by_position(which, request):
    """[v0.6.8, PP-05, PP-06] The built workbook's bold runs are read by cell position (live and reproduce builds)
    and printed as bold runs in the section copies."""
    from openpyxl.cell.rich_text import CellRichText
    from sw import lo
    b = request.getfixturevalue(which)
    rich = lo.rich_map(b["path"])
    assert rich.get("Summary"), "no bold runs found on the Summary"
    sec = _sections(b["vals"], rich=rich["Summary"])
    bold = [c for ws in sec.worksheets for row in ws.iter_rows() for c in row
            if isinstance(c.value, CellRichText) and any(getattr(getattr(x, "font", None), "b", False) for x in c.value)]
    assert len(bold) >= 1


# ---- PP-14: the mutation harness's statuses ---------------------------------------------------------------------

@pytest.fixture(scope="module")
def harness():
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import mutation_check
    return mutation_check


def test_harness_statuses(harness):
    c = harness.classify
    assert c("X1", "timeout", 0, 10) == "timeout"
    assert c("X1", "timeout", 10, 10) == "timeout"
    assert c("X1", 1, 9, 10) == "count mismatch"
    assert c("X1", 0, 10, 10) == "survived"
    assert c("X1", 1, 10, 10) == "caught"


def test_harness_exit_status(harness):
    e = harness.exit_status
    assert e([{"status": "caught"}, {"status": "equivalent"}]) == 0
    for bad in ("survived", "timeout", "not applied", "count mismatch"):
        assert e([{"status": "caught"}, {"status": bad}]) == 1, bad


def test_harness_rerun_standing(harness):
    full = {"mode": "python", "finished": "t1", "results": [{"id": "A", "status": "timeout"},
                                                              {"id": "B", "status": "survived"},
                                                              {"id": "C", "status": "caught"}]}
    r1 = {"mode": "python", "finished": "t2", "name": "r1", "results": [{"id": "A", "status": "caught"},
                                                                         {"id": "B", "status": "timeout"}]}
    r2 = {"mode": "python", "finished": "t3", "name": "r2", "results": [{"id": "B", "status": "caught"}]}
    other = {"mode": "excel", "finished": "t4", "name": "x", "results": [{"id": "C", "status": "survived"}]}
    out = harness.combine(full, [r2, other, r1])
    assert out["A"]["status"] == "caught" and out["A"]["resolved_by"] == "r1"
    assert out["B"]["status"] == "caught" and out["B"]["resolved_by"] == "r2"
    assert out["C"]["status"] == "caught" and "resolved_by" not in out["C"]
    assert harness.exit_status(list(out.values())) == 0
    assert harness.exit_status(list(harness.combine(full, [r1]).values())) == 1


def test_harness_standing_counts_every_defined_mutant(harness):
    """[v0.6.9, PF-04] A mutant first run in a rerun counts from it; a defined mutant with no result is "not run" and
    unresolved; a result for a mutant no longer defined is dropped."""
    full = {"mode": "python", "finished": "t1", "results": [{"id": "A", "status": "caught"},
                                                              {"id": "Z", "status": "survived"}]}
    r1 = {"mode": "python", "finished": "t2", "name": "r1", "results": [{"id": "B", "status": "caught"}]}
    out = harness.combine(full, [r1], defined=["A", "B", "C"])
    assert set(out) == {"A", "B", "C"}
    assert out["B"]["status"] == "caught" and out["B"]["resolved_by"] == "r1"
    assert out["C"]["status"] == "not run" and "not run" in harness.UNRESOLVED
    assert harness.exit_status(list(out.values())) == 1
    assert harness.exit_status(list(harness.combine(full, [r1], defined=["A", "B"]).values())) == 0


# ---- PP-02: the small-cell refusal ------------------------------------------------------------------------------

def test_small_cell_policy_refused(tmp_path):
    """Any small_cell_policy but 'none' is refused by config load, sw.build and sw.reproduce (before the fixture is
    read): suppression is not built."""
    from sw import reproduce
    cp = _cfg_with(str(tmp_path), lambda raw: raw.setdefault("client", {}).update(small_cell_policy="default"))
    with pytest.raises(ConfigError, match="small-cell suppression is not built"):
        config.load(cp)
    with pytest.raises(ConfigError, match="small-cell suppression is not built"):
        build.build(cp, "synthetic", SCEN, str(tmp_path / "b"), seed=101)
    with pytest.raises(ConfigError, match="small-cell suppression is not built"):
        reproduce.from_fixture(str(tmp_path / "no_such_fixture.xlsx"), cfg_path=cp)
    assert config.load(SYN)["client"]["small_cell_policy"] == "none"
    # [v0.6.9, PF-12] a null or empty policy is refused by the reproduce path before the fixture is read
    for v in (None, "", "  "):
        cp2 = _cfg_with(str(tmp_path), lambda raw, v=v: raw.setdefault("client", {}).update(small_cell_policy=v))
        with pytest.raises(ConfigError, match="small_cell_policy is missing or empty"):
            reproduce.from_fixture(str(tmp_path / "no_such_fixture.xlsx"), cfg_path=cp2)
        with pytest.raises(ConfigError):
            config.load(cp2)


# ---- PP-03: the Excel comparison and a local config -------------------------------------------------------------

def _compare(argv):
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import compare_excel_saved
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = compare_excel_saved.main(argv)
    return rc, buf.getvalue()


def test_compare_refuses_a_local_config_inside_the_repository(py_build, tmp_path, monkeypatch):
    # the prototype stands in for the repository, so the check holds in the mutation harness's copy (no .git there)
    monkeypatch.setattr(config, "repo_root", lambda start=None: os.path.realpath(ROOT))
    rc, out = _compare([py_build["path"], "--config-local", os.path.join(ROOT, "README.md"),
                        "--report", str(tmp_path / "r.json")])
    assert rc == 2 and "refused" in out and "outside the repository" in out, out[-400:]


def test_compare_requires_the_local_config_runlog_names(py_build, tmp_path):
    wb = openpyxl.load_workbook(py_build["path"])
    wb["RunLog"].append(["config, local (merged over config)", "/outside/the/repository/local.yaml"])
    p = str(tmp_path / "with_local.xlsx")
    wb.save(p)
    rc, out = _compare([p, "--config", str(tmp_path / "no_such_config.yaml"), "--report", str(tmp_path / "r.json")])
    assert rc == 2 and "--config-local" in out, out[-400:]


# ---- PP-11: Checks text client-safe --------------------------------------------------------------------------------

def test_checks_text_client_safe(py_build, repro_build):
    """Every Checks row label and every Checks message from sw/labels.py has a dictionary row marked client_safe Y;
    the class-range messages live in sw/labels.py."""
    rows = [r for r in DD.rows() if r["layer"] == "check"]
    assert all(r["client_safe"] == "Y" for r in rows), [r["id"] for r in rows if r["client_safe"] != "Y"]
    for k in ("RANGE_CHECK_ORDER", "RANGE_CHECK_SUPPORTED", "RANGE_CHECK_TARGET", "RANGE_CHECK_CAP"):
        assert getattr(config, k) == getattr(labels, k)
        assert any(r["analyst_name"] == k for r in rows), k
    keys = re.compile(r"\b[a-z]+_[a-z_]+\b|\b[a-z]+\.[a-z_]+\b")
    for b in (py_build, repro_build):
        ws = b["vals"]["Checks"]
        for r in range(3, ws.max_row + 1):
            for c in (1, 3):
                v = ws.cell(r, c).value
                if isinstance(v, str):
                    assert not keys.search(v), (r, c, v)


# [v0.6.9, PF-02] every message, fired or not: a config key (snake_case, or dotted such as continuing.awards_usd) or a
# code name in a message is a slip; template fields ({usd}) are filled in and do not count
_KEYS = re.compile(r"\b[a-z]+_[a-z_]+\b|\b[a-z]+\.[a-z_]+\b|\b[A-Z]+_[A-Z_]+\b")
# constants of sw/labels.py that never reach a client page: the README sheet's analyst note and the build log's notice
_ANALYST_ONLY = {"NEED_DEPARTURE_NOTE": "README sheet (analyst)", "MARGINAL_ADMIT_NOTE": "build log and RunLog notes"}


def _bare(t):
    return re.sub(r"\{[^}]*\}", "", t)


def test_every_message_constant_client_safe():
    """[v0.6.9, PF-02] Every text constant in sw/labels.py, with its template fields taken out, carries no config key or
    code name (the analyst-only constants listed above excepted, each with where it prints); CK-053's message reads as
    0G item 2 gives it."""
    assert labels.CONTINUING_NEGATIVE == ("Continuing revenue is negative: the continuing students' awards exceed what "
                                          "they pay at this tuition.")
    assert WB.CONTINUING_NEGATIVE == labels.CONTINUING_NEGATIVE
    bad = {k: _KEYS.findall(_bare(v)) for k, v in vars(labels).items()
           if k.isupper() and isinstance(v, str) and k not in _ANALYST_ONLY and _KEYS.search(_bare(v))}
    assert not bad, bad
    for k in _ANALYST_ONLY:
        assert hasattr(labels, k), k


def _checks_writer_literals():
    """The text literals of the Checks writer (Book.w_checks and Book._checks_reproduce): Python strings with a space
    and the Excel literals quoted inside formula pieces, less the values a formula compares against ("all_jd")."""
    import ast
    import inspect
    import textwrap
    out = []
    for fn in (WB.Book.w_checks, WB.Book._checks_reproduce):
        tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                continue
            t = node.value
            if '"' in t:
                for m in re.finditer(r'(=|<>)?"((?:[^"]|"")*)"', t):
                    if not m.group(1):
                        out.append(m.group(2))
            elif " " in t and not t.startswith(("IF(", "SUM", "COUNT", "AND(", "OR(")):
                out.append(t)
    return out


def test_every_checks_writer_message_client_safe(py_build):
    """[v0.6.9, PF-02] Every message literal in the Checks writer and every quoted literal in a Checks formula of the
    built workbook (a branch that does not fire in this build included) carries no config key or code name."""
    lits = _checks_writer_literals()
    assert any("within budget" in t for t in lits)                   # the scan reaches the writer's literals
    bad = [t for t in lits if _KEYS.search(_bare(t))]
    assert not bad, bad
    ws = py_build["formulas"]["Checks"]
    seen = 0
    for row in ws.iter_rows(min_row=3):
        for cell in row[:3]:
            v = cell.value
            if not (isinstance(v, str) and v.startswith("=")):
                continue
            for m in re.finditer(r'(=|<>)?"((?:[^"]|"")*)"', v):
                if m.group(1):
                    continue
                seen += 1
                assert not _KEYS.search(_bare(m.group(2))), (cell.coordinate, m.group(2))
    assert seen > 50
    ck = [c.value for row in ws.iter_rows(min_row=3) for c in row[:3] if isinstance(c.value, str)]
    assert any(labels.CONTINUING_NEGATIVE.replace("'", "''")[:40] in v or labels.CONTINUING_NEGATIVE[:40] in v
               for v in ck)                                         # CK-053's branch is in the formula, unfired


# ---- LibreOffice ------------------------------------------------------------------------------------------------

def _what_if_edit(bundle, field, scen, value, out):
    """A copy with one What-If cell edited (rich text kept), its chart specification beside it for the render."""
    from sw import charts as CH
    lay = bundle["info"]["layout"]
    wb = openpyxl.load_workbook(bundle["path"], rich_text=True)
    wb["What-If"].cell(lay["vfield_row"][field] + 1, lay["vblock"][scen] + 1).value = value
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "edited.xlsx")
    wb.save(p)
    shutil.copyfile(CH.sidecar_path(bundle["path"]), CH.sidecar_path(p))
    return p


def test_target_sentence_follows_a_what_if_edit(main_wb, lo_profile, tmp_path):
    """[v0.6.8, PP-13] In LibreOffice: no sentence on the main build; a class target edited to 96 on What-If names the
    scenario; the Python sentence and the Excel sentence agree."""
    from sw import lo
    cfg = main_wb["info"]["run"].cfg
    r = main_wb["info"]["layout"]["about_target_row"] + 1
    assert main_wb["values"][ABOUT].cell(r, 1).value in (None, "")
    p = _what_if_edit(main_wb, "class_target", SMALL, 96, str(tmp_path / "e"))
    got = openpyxl.load_workbook(lo.recalc(p, str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    assert got[ABOUT].cell(r, 1).value == _target_sentence(SMALL, 96, cfg)


def test_one_point_band_in_excel(main_wb, lo_profile, tmp_path):
    """[v0.6.8, PP-04] The band-text formula on a recalculated copy whose band cells are set to 166 (a one-point band),
    161 and 170: "166", "161-164", "170 or higher"."""
    from sw import lo
    fs = openpyxl.load_workbook(main_wb["path"])
    ws = fs["Summary"]
    pat = re.compile(r"MATCH\((\$?[A-Z]+\$?\d+),in_score_bands,0\)")
    targets = []
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("=") and "or higher" in c.value:
                m = pat.search(c.value)
                if m:
                    targets.append((c.coordinate, m.group(1).replace("$", "")))
    assert len(targets) >= 3, targets
    want = {}
    for (coord, src), (v, txt) in zip(targets[:3], [(166, "166"), (161, "161-164"), (170, "170 or higher")]):
        ws[src].value = v
        want[coord] = txt
    p = str(tmp_path / "bands.xlsx")
    fs.save(p)
    got = openpyxl.load_workbook(lo.recalc(p, str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    assert {k: got["Summary"][k].value for k in want} == want


def test_render_about_footers_and_bold_runs(main_wb, lo_profile, tmp_path):
    """The render of a copy with SMALL's target at 96: About These Figures prints first, its class-target row holds
    the sentence at a height for its lines (PP-13); every printed sheet's footer reads 'page n of N' (PP-19); the
    Overview and the section sheets carry bold runs (PP-05)."""
    from openpyxl.cell.rich_text import CellRichText
    from sw import lo
    p = _what_if_edit(main_wb, "class_target", SMALL, 96, str(tmp_path / "e"))
    book = str(tmp_path / "book.xlsx")
    lo.render_summary_pdf(p, str(tmp_path / "pdf"), profile=lo_profile, keep_render=book)
    wb = openpyxl.load_workbook(book, rich_text=True)
    assert wb.sheetnames[0] == ABOUT, wb.sheetnames[:3]
    r = main_wb["info"]["layout"]["about_target_row"] + 1
    ab = wb[ABOUT]
    assert str(ab.cell(r, 1).value).startswith(f"{SMALL}: ")
    assert (ab.row_dimensions[r].height or 0) >= lo.LINE_PT
    printed = [ws for ws in wb.worksheets if ws.sheet_state == "visible"]       # hidden value sheets do not print
    assert len(printed) >= 12
    for ws in printed:
        assert ws.oddFooter.center.text == "page &P of &N", (ws.title, ws.oddFooter.center.text)

    def bold_cells(ws):
        return [c for row in ws.iter_rows() for c in row if isinstance(c.value, CellRichText)
                and any(getattr(getattr(x, "font", None), "b", False) for x in c.value)]
    assert bold_cells(wb["Overview"]), "Overview"
    assert sum(len(bold_cells(ws)) for ws in wb.worksheets if re.match(r"^S\d+$", ws.title)) >= 1


# ---- PP-11: the label review reads its own earlier sheet ------------------------------------------------------------

def test_label_review_since_reads_its_own_sheet(tmp_path):
    """[v0.6.8, PP-11] `--review --since` reads a sheet written by `--since` itself (v3 on: "label now", "definition
    now", "review note"), so v3 gives v4; a sheet built against the current dictionary shows no change, and a row
    reported as dropped is not reported again."""
    sys.path.insert(0, os.path.join(ROOT, "docs", "data_dictionary"))
    import build_dictionary as B
    rows = B.load()
    first = tmp_path / "client_labels_review_v2.xlsx"           # the v1 and v2 layout: id, new label, definition
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["id", "new label", "definition", "Jason"])
    keep = [r for r in rows if r["client_safe"] == "Y"][:5]
    for r in keep:
        ws.append([r["id"], r["client_label"], r["client_definition"], ""])
    ws.append(["ZZ-999", "a row since dropped", "", "ok"])
    wb.save(first)
    v3, _, c3 = B.write_review_since(rows, str(first), path=str(tmp_path / "client_labels_review_v3.xlsx"))
    assert c3["dropped"] == 1 and c3["new row"] > 0, c3
    prev = B.since_labels(v3)
    assert "ZZ-999" not in prev
    assert all(prev[r["id"]][:2] == (r["client_label"], r["client_definition"]) for r in keep)
    v4, _, c4 = B.write_review_since(rows, v3, path=str(tmp_path / "client_labels_review_v4.xlsx"))
    assert c4 == {"label": 0, "definition": 0, "new row": 0, "dropped": 0}, c4
    assert B.next_review_path(v3).endswith("client_labels_review_v4.xlsx")
