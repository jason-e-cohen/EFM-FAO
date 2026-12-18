"""Test 36 (spec v0.6 section 0G, the final polish follow-up): the checks 0G adds.

Python builds (cached values are the Python values): the date line in place of the build id (JL-3, JL-4, JL-7: the
default and an explicit --prepared date, a bad value refused, the build id absent from client pages and kept on README
and RunLog, the date line in every client page header, the build id unchanged by the date); the plain-language
statement once per printed client page and no analyst label text on client pages outside Notes on method (JL-2);
Scenario Descriptions and the parent-scenario text (JL-5, JL-6); the chart axes, page layout and plot heights from the
chart XML (JL-1); the render's print rules without LibreOffice: the break-even note's two lines in any column (PF-01),
the wide-section title whole and in order (PF-03), no section heading as a page's last line (PF-05), the collapsed
whole-JD row inside the figure columns (PF-07).
LibreOffice (skipped without it): a What-If edit that moves a plotted value past its fixed axis is flagged on Checks
(JL-1 d); a What-If class target above the cap or outside its range is flagged (0G item 9); an empty members label
prints the same text in Excel as in Python (PF-13).
"""
import datetime as dt
import os
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET

import openpyxl
import pytest
import yaml

from conftest import ROOT
from sw import build, dictionary as DD, labels, lo
from sw import workbook as WB

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")
ABOUT = "About These Figures"
CLIENT = (ABOUT, "Overview", "Charts", "Summary")
SMALL = "Smaller class, scaled awards"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PLOT_MIN_PT = 150.0          # the smallest printed plot area (inner plot height on the page), in points [0H, FP-05]
AXIS_MARGIN = 0.35           # the axis spans the plotted values with at most this share of the axis left empty


def _words(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def _cfg_with(tmp, fn):
    with open(SYN) as f:
        raw = yaml.safe_load(f)
    fn(raw)
    p = os.path.join(tmp, "cfg.yaml")
    with open(p, "w") as f:
        f.write("# synthetic.yaml, edited by test 36. Every value is synthetic.\n" + yaml.safe_dump(raw, sort_keys=False))
    return p


def _load(path, info):
    return {"path": path, "info": info, "vals": openpyxl.load_workbook(path, data_only=True),
            "formulas": openpyxl.load_workbook(path)}


@pytest.fixture(scope="module")
def dated(tmp_path_factory):
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path_factory.mktemp("dated")), seed=101,
                             prepared="2026-12-10")
    return _load(path, info)


@pytest.fixture(scope="module")
def today(tmp_path_factory):
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path_factory.mktemp("today")), seed=101)
    return _load(path, info)


def _runlog(wb):
    ws = wb["RunLog"]
    return {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, ws.max_row + 1)}


def _print_rows(ws):
    """The last printed row (1-based) of a sheet's print area, or its last row."""
    pa = ws.print_area
    if not pa:
        return ws.max_row
    pa = pa if isinstance(pa, str) else pa[0]
    return int(re.findall(r"\d+", pa.split("!")[-1])[-1])


def _client_texts(wb, notes=False):
    """(sheet, row, text) for every text cell in the printed part of the client pages; Notes on method left out unless
    notes is set (it keeps the analyst wording)."""
    notes_title = DD.lab("notes_title")
    out = []
    for name in CLIENT:
        ws = wb[name]
        last = _print_rows(ws)
        stop = last
        if name == "Summary" and not notes:
            stop = next((r - 1 for r in range(1, last + 1) if ws.cell(r, 1).value == notes_title), last)
        for row in ws.iter_rows(min_row=1, max_row=stop):
            for c in row:
                if isinstance(c.value, str) and c.value:
                    out.append((name, c.row, c.value))
    return out


# ---- JL-3, JL-4, JL-7: the date line --------------------------------------------------------------------------------

def test_date_line_explicit_and_default(dated, today):
    cfg = dated["info"]["run"].cfg
    want = DD.lab("prepared_line", date="December 10, 2026")
    if cfg.get("pool_ytd_as_of"):
        want = DD.lab("ytd_line", prepared=want, date=_words(str(cfg["pool_ytd_as_of"])))
    for name in (ABOUT, "Overview", "Summary"):
        assert dated["vals"][name].cell(2, 1).value == want, name
    assert _runlog(dated["vals"]).get("date line") == want
    t = dt.date.today().isoformat()
    assert today["vals"]["Overview"].cell(2, 1).value.startswith(DD.lab("prepared_line", date=_words(t)))
    assert str(_runlog(today["vals"]).get("prepared (--prepared; not in the build id)")) == t
    # the date is not part of the build id
    assert dated["info"]["build_id"] == today["info"]["build_id"]


def test_prepared_bad_value_refused():
    assert build.prepared_date("2026-12-10") == "2026-12-10"
    with pytest.raises(SystemExit):
        build.prepared_date("2026-13-01")
    with pytest.raises(SystemExit):
        build.prepared_date("Dec 10")


def test_build_id_only_on_readme_and_runlog(dated):
    bid = dated["info"]["build_id"]
    for name, r, t in _client_texts(dated["vals"], notes=True):
        assert bid not in t, (name, r, t[:80])
    for name in ("README", "RunLog"):
        ws = dated["vals"][name]
        assert any(isinstance(c.value, str) and bid in c.value for row in ws.iter_rows() for c in row), name


def test_page_headers_carry_the_date_line(dated):
    line = dated["vals"]["Overview"].cell(2, 1).value
    for name in CLIENT:
        h = dated["formulas"][name].oddHeader.center.text
        assert h == line.replace("&", "&&"), (name, h)


# ---- JL-2: the statement --------------------------------------------------------------------------------------------

def _stmt_rows(wb, name):
    s = DD.lab("stmt_response")
    ws = wb[name]
    return [r for r in range(1, _print_rows(ws) + 1)
            if any(isinstance(ws.cell(r, c).value, str) and ws.cell(r, c).value.startswith(s)
                   for c in range(1, ws.max_column + 1))]


def test_statement_once_per_printed_page(dated):
    vals, lay = dated["vals"], dated["info"]["layout"]
    assert len(_stmt_rows(vals, ABOUT)) == 1
    assert len(_stmt_rows(vals, "Overview")) == 1
    # Charts: one statement per page, at each page's first row
    pages = sorted({m["page"] for m in lay["chart_meta"]})
    rows = _stmt_rows(vals, "Charts")
    assert len(rows) == len(pages) == len(lay["chart_label_rows"])
    assert [r - 1 for r in rows] == sorted(lay["chart_label_rows"])
    # Summary: one per printed section (each section prints as its own sheet), each right under the section title
    ws = vals["Summary"]
    secs = [r for r in range(1, _print_rows(ws) + 1) if ws.cell(r, 1).font is not None
            and ws.cell(r, 1).font.sz and float(ws.cell(r, 1).font.sz) > 10 and ws.cell(r, 1).value]
    srows = _stmt_rows(vals, "Summary")
    assert len(srows) >= 8 and len(set(srows)) == len(srows)
    for r in srows:
        assert r - 1 in secs or r == 4, r


def test_statement_parts(dated):
    vals = dated["vals"]
    resp, ch = DD.lab("stmt_response"), DD.lab("stmt_chances")
    about = vals[ABOUT].cell(_stmt_rows(vals, ABOUT)[0], 1).value
    assert about.startswith(resp) and ch not in about                    # About prints no chance or range
    ov = vals["Overview"].cell(_stmt_rows(vals, "Overview")[0], 1).value
    assert ov.startswith(resp + " " + ch)
    seg = dated["info"]["run"].cfg["segments"]
    if seg:
        assert "Priority segment" in ov
    for t in (resp, ch, DD.lab("stmt_assumption")):
        assert len(t) <= 255


ANALYST = [labels.RESPONSE_LABEL, labels.ASSUMPTION_LABEL, labels.SEGMENT_SHARE_LABEL,
           labels.SEGMENT_ALLOCATED_LABEL, labels.SHOCK_LABEL.split("{")[0].strip(),
           labels.SHOCK_LABEL_ILLUSTRATIVE.split("(")[0].strip()]


def test_no_analyst_label_on_client_pages(dated):
    for name, r, t in _client_texts(dated["vals"]):
        for a in ANALYST:
            assert a not in t, (name, r, a, t[:100])


def test_notes_keep_the_analyst_wording(dated):
    texts = [t for name, r, t in _client_texts(dated["vals"], notes=True) if name == "Summary"]
    assert any(labels.RESPONSE_LABEL in t for t in texts)


# ---- JL-5, JL-6: Scenario Descriptions -------------------------------------------------------------------------------

def test_scenario_descriptions_and_parent_text(dated):
    texts = [t for _, _, t in _client_texts(dated["vals"])]
    assert DD.label("OUT-256") == "Scenario Descriptions"
    assert any(t.startswith("Scenario Descriptions") for t in texts)
    assert not any("Scenarios in words" in t for t in texts)
    root = next(s.name for s in dated["info"]["run"].scenarios if dated["info"]["run"].parents[s.name] is None)
    want = DD.lab("root_scenario_desc", scenario=root)
    assert any(want in t for t in texts)


# ---- JL-1: charts ---------------------------------------------------------------------------------------------------

def _charts_xml(path):
    """{chart title: (value-axis min, max, major unit, plot-area layout height share, chart height px)}."""
    out = {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if not re.match(r"xl/charts/chart\d+\.xml$", n):
                continue
            root = ET.fromstring(z.read(n))
            title = "".join(t.text or "" for t in root.find(f"{C}chart/{C}title").iter(f"{A}t"))
            # the value axis: the vertical one (a scatter chart's horizontal axis is a value axis too); the chance
            # chart's bars run across, so its value axis is the horizontal one
            vax = list(root.iter(f"{C}valAx"))
            ax = next((v for v in vax if v.find(f"{C}axPos").get("val") in ("l", "r")), vax[0])
            sc = ax.find(f"{C}scaling")
            get = lambda el, tag: (None if el.find(f"{C}{tag}") is None  # noqa: E731
                                   else float(el.find(f"{C}{tag}").get("val")))
            lay = root.find(f".//{C}plotArea/{C}layout/{C}manualLayout")
            out[title] = {"min": get(sc, "min"), "max": get(sc, "max"), "step": get(ax, "majorUnit"),
                          "h": None if lay is None else get(lay, "h")}
    return out


def test_chart_axes_fitted_to_their_data(dated):
    meta = dated["info"]["layout"]["chart_meta"]
    xml = _charts_xml(dated["path"])
    assert len(xml) == len(meta)
    for m in meta:
        x, a = xml[m["title"]], m["axis"]
        assert (x["min"], x["max"], x["step"]) == (a["min"], a["max"], a["step"]), m["title"]
        if m["key"] == 2:                                        # chances: 0 to 100%
            assert (x["min"], x["max"]) == (0.0, 1.0)
            continue
        v = [float(y) for y in a["values"]]
        assert v, m["title"]
        lo_, hi_ = min(v), max(v)
        assert x["min"] <= lo_ and hi_ <= x["max"], m["title"]
        if m["key"] == 8:                                        # bars keep a zero base
            assert x["min"] == 0.0
        else:
            assert (lo_ - x["min"]) + (x["max"] - hi_) <= AXIS_MARGIN * (x["max"] - x["min"]) + 1e-9, m["title"]
        n = round((x["max"] - x["min"]) / x["step"])
        assert 5 <= n <= 8, (m["title"], n)


def test_charts_two_per_page_at_most_and_plot_height(dated):
    meta = dated["info"]["layout"]["chart_meta"]
    xml = _charts_xml(dated["path"])
    per = {}
    for m in meta:
        per.setdefault(m["page"], []).append(m)
    for p, ms in per.items():
        assert len(ms) <= 2, p
    scale = dated["info"]["layout"].get("chart_scale", 75) / 100.0
    for m in meta:
        h_pt = m["height_px"] * 0.75 * xml[m["title"]]["h"] * scale
        assert h_pt >= PLOT_MIN_PT, (m["title"], round(h_pt))
    # the class chart draws one dot series per scenario and a whisker on each
    cls = next(m for m in meta if m["key"] == 0)
    assert len(cls["refs"]["dots"]) == len(dated["info"]["run"].scenarios)


def test_axis_note_where_the_axis_leaves_zero(dated):
    note = DD.lab("chart_axis_note")
    for m in dated["info"]["layout"]["chart_meta"]:
        assert (note in m["note"]) == (m["axis"] is not None and m["axis"]["min"] != 0), m["title"]


def test_nice_axis():
    a = WB.Book.nice_axis([129.1, 148.6, 99, 182, 140])
    assert a["min"] <= 99 and a["max"] >= 182 and 5 <= round((a["max"] - a["min"]) / a["step"]) <= 8
    b = WB.Book.nice_axis([0.2, 0.97], lo_clip=0.0, hi_clip=1.0)
    assert 0.0 <= b["min"] and b["max"] <= 1.0
    z = WB.Book.nice_axis([5e5, 1.9e6], zero_base=True)
    assert z["min"] == 0.0


# ---- PF-01, PF-03, PF-05, PF-07: the render's print rules (no LibreOffice) -------------------------------------------

def _sections(vals_wb):
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    lo._section_copy(vals_wb["Summary"], sec, True)
    return sec


def test_breakeven_note_two_lines_in_any_column(dated):
    """[PF-01] A break-even note prints on at most two lines wherever it sits, column B included."""
    from openpyxl.utils import get_column_letter
    seen = 0
    for ws in _sections(dated["vals"]).worksheets:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if lo.is_breakeven_note(c.value):
                    bold, size, ind = lo.font_of(c)
                    w = lo.col_pt(ws.column_dimensions[get_column_letter(c.column)].width or 10)
                    assert lo.lines_pt(c.value, w - lo.PAD_PT - lo.GAP_PT - ind, bold, size) <= 2, \
                        (ws.title, c.coordinate, c.value)
                    seen += 1
    assert seen >= 1


def test_wide_section_title_whole_in_columns_a_b(dated):
    """[PF-03] A section printed across pages carries its whole title in columns A:B, which repeat on every page, so
    the title reads whole and in order on its first and continued pages; nothing of it sits to the right."""
    n = 0
    titles = {t for _, _, t in _client_texts(dated["vals"])}
    for ws in _sections(dated["vals"]).worksheets:
        if not ws.print_title_cols:
            continue
        t = ws.cell(1, 1).value
        assert t in titles, (ws.title, t)
        assert all(ws.cell(1, c).value in (None, "") for c in range(3, ws.max_column + 1)), ws.title
        n += 1
    assert n >= 1


def test_no_heading_as_last_line_of_a_page(dated):
    """[PF-05] On every printed sheet the render's page breaks never leave a section heading as a page's last row."""
    sec = _sections(dated["vals"])
    n = nb = 0
    for ws in sec.worksheets:
        heads = lo.heading_rows(ws)
        brk = {x.id for x in ws.row_breaks.brk}
        for b in brk:
            assert b not in heads and b + 1 in heads, (ws.title, b)
        for r in lo.page_last_rows(ws, ws.max_row, ws.sw_scale, brk):
            assert r not in heads, (ws.title, r)
        n += len(heads)
        nb += len(brk)
    assert n >= 5 and nb >= 1           # the synthetic Definitions moves at least one heading to the next page


def test_collapsed_jd_row_inside_figure_columns(dated):
    """[PF-07] The collapsed whole-JD row's "not used" text wraps inside the figure columns."""
    seen = 0
    for ws in _sections(dated["vals"]).worksheets:
        for m in ws.merged_cells.ranges:
            c = ws.cell(m.min_row, m.min_col)
            if c.value == labels.NOT_USED_ENTERING:
                al = c.alignment
                assert al is not None and al.wrap_text and al.horizontal == "left", ws.title
                hr = next(r for r in range(1, m.min_row) if lo._is_header(ws.cell(r, 1)))
                last_fig = max(cc for cc in range(3, ws.max_column + 1) if ws.cell(hr, cc).value not in (None, ""))
                assert m.max_col == last_fig, (ws.title, m.max_col, last_fig)
                seen += 1
    if not seen:
        pytest.skip("no collapsed whole-JD row in this build (goal basis is the whole program)")


# ---- LibreOffice ----------------------------------------------------------------------------------------------------

def _what_if_edit(bundle, edits, out):
    from sw import charts as CH
    lay = bundle["info"]["layout"]
    wb = openpyxl.load_workbook(bundle["path"], rich_text=True)
    for field, scen, value in edits:
        wb["What-If"].cell(lay["vfield_row"][field] + 1, lay["vblock"][scen] + 1).value = value
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "edited.xlsx")
    wb.save(p)
    shutil.copyfile(CH.sidecar_path(bundle["path"]), CH.sidecar_path(p))
    return p


def _checks(wb):
    ws = wb["Checks"]
    return [tuple(ws.cell(r, c).value for c in range(1, 6)) for r in range(1, ws.max_row + 1)]


def test_axis_check_after_a_what_if_edit(main_wb, lo_profile, tmp_path):
    """[JL-1 d] The main build's Checks read OK on every chart axis; a What-If yield shift large enough to carry the
    class past its axis is flagged."""
    rows = [x for x in _checks(main_wb["values"]) if DD.label("CK-062") in [str(v) for v in x]]
    assert rows and all(labels.CHART_AXIS_OUT not in [str(v) for v in x] for x in rows)
    p = _what_if_edit(main_wb, [("yield_shift_pts", SMALL, 25)], str(tmp_path / "e"))
    got = openpyxl.load_workbook(lo.recalc(p, str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    assert any(labels.CHART_AXIS_OUT in [str(v) for v in x] for x in _checks(got))


def test_what_if_class_target_flagged(main_wb, lo_profile, tmp_path):
    """[0G item 9] A What-If class target above the cap, and one outside the scenario's range, are flagged on Checks
    after recalculation."""
    cap = main_wb["info"]["run"].cfg["class"]["cap"]
    p = _what_if_edit(main_wb, [("class_target", SMALL, cap + 5)], str(tmp_path / "e"))
    got = _checks(openpyxl.load_workbook(lo.recalc(p, str(tmp_path / "rc"), profile=lo_profile), data_only=True))
    flat = [str(v) for x in got for v in x]
    assert "class target above the cap" in flat
    assert labels.RANGE_CHECK_TARGET in flat
    base = [str(v) for x in _checks(main_wb["values"]) for v in x]
    assert "class target above the cap" not in base and labels.RANGE_CHECK_TARGET not in base


def test_empty_members_label_same_in_excel(lo_profile, tmp_path):
    """[PF-13] With an empty members label, the narratives print the same text after recalculation as in Python."""
    from conftest import _build_and_recalc
    cp = _cfg_with(str(tmp_path), lambda raw: [s.update({"members_label": ""}) for s in raw.get("segments") or []])
    b = _build_and_recalc("final_empty_members", SCEN, lo_profile, cfg_path=cp)
    py = openpyxl.load_workbook(b["path"], data_only=True)["Summary"]
    xl = b["values"]["Summary"]
    diffs = [(c.coordinate, c.value, xl[c.coordinate].value) for row in py.iter_rows() for c in row
             if isinstance(c.value, str) and c.value != xl[c.coordinate].value and "()" in str(xl[c.coordinate].value)]
    assert not diffs, diffs[:3]
