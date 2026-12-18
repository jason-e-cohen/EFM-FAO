"""Test 37 (spec v0.6 section 0H, the last polish fixes): the checks 0H adds.

Python builds (cached values are the Python values): every chart's gridline labels print their exact values (FP-01:
each value axis's bounds, step and number format read from the chart XML; a count axis steps in whole students); the
tuition chart's horizontal labels fall at the plotted tuition increases (FP-07); the reference lines (class cap, class
target, revenue goal) are named in the legend, not by labels on the plot (FP-04); paired charts' plots at least
PLOT_MIN_PT high in print (FP-05); the Charts notice is empty as built (FP-03); the combined variation as a percentage
with its meaning (FP-09); the render's page sheets (FP-02, FP-10): every printed page of a section starts with the
section title, "(continued)" after the first, and the statement at the left margin; the date line on one line or
broken at its separator (FP-08); the tuition what-if's "not used" row merged across the figure columns (FP-11).
LibreOffice (skipped without it): a What-If edit that moves a plotted value past its axis shows the Charts notice after
recalculation (FP-03).
"""
import os
import random
import re
import zipfile
import xml.etree.ElementTree as ET

import openpyxl
import pytest

from conftest import ROOT
from sw import build, dictionary as DD, labels, lo
from sw import workbook as WB

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")
SMALL = "Smaller class, scaled awards"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


@pytest.fixture(scope="module")
def last(tmp_path_factory):
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path_factory.mktemp("last")), seed=101,
                             prepared="2026-12-17")
    return {"path": path, "info": info, "vals": openpyxl.load_workbook(path, data_only=True),
            "formulas": openpyxl.load_workbook(path)}


# ---- FP-01: gridline labels print their exact values ----------------------------------------------------------------

_FMT = re.compile(r'^(?:"([^"]*)")?([#0]+(?:,[#0]{3})*)(?:\.(0+))?(,*)(?:"([^"]*)")?(%)?$')


def label_of(code, v):
    """The text a number format prints for v (the formats the charts use: a quoted prefix, digits with or without
    thousands separators, decimals, thousands scaling by trailing commas, a quoted suffix, a percent sign)."""
    m = _FMT.match(code)
    assert m, f"format not understood by the test: {code}"
    pre, digits, dec, scale, suf, pct = m.groups()
    x = v / (1000.0 ** len(scale or ""))
    if pct:
        x *= 100
    d = len(dec or "")
    body = format(labels.xl(x, d), f"{',' if ',' in digits else ''}.{d}f")        # Excel rounds half away from zero
    return f"{pre or ''}{body}{suf or ''}{pct or ''}"


def value_of(code, text):
    """The number a reader takes from a label printed in format code (the inverse of label_of)."""
    m = _FMT.match(code)
    pre, digits, dec, scale, suf, pct = m.groups()
    t = text[len(pre or ""):]
    t = t[:len(t) - len((suf or "") + (pct or ""))]
    x = float(t.replace(",", ""))
    if pct:
        x /= 100
    return x * (1000.0 ** len(scale or ""))


def gridline_mismatches(code, lo_, hi_, step):
    """(value, label) for each gridline whose label does not equal its value."""
    out = []
    n = round((hi_ - lo_) / step)
    for i in range(n + 1):
        v = lo_ + i * step
        lab = label_of(code, v)
        if abs(value_of(code, lab) - v) > 1e-9 * max(1.0, abs(v)):
            out.append((v, lab))
    return out


def chart_value_axes(path):
    """[(chart title, axis position, min, max, major unit, format code)] for every value axis of every chart."""
    out = []
    with zipfile.ZipFile(path) as z:
        for n in sorted(z.namelist()):
            if not re.match(r"xl/charts/chart\d+\.xml$", n):
                continue
            root = ET.fromstring(z.read(n))
            title = "".join(t.text or "" for t in root.find(f"{C}chart/{C}title").iter(f"{A}t"))
            for ax in root.iter(f"{C}valAx"):
                sc = ax.find(f"{C}scaling")
                g = lambda el, tag: (None if el.find(f"{C}{tag}") is None  # noqa: E731
                                     else float(el.find(f"{C}{tag}").get("val")))
                nf = ax.find(f"{C}numFmt")
                out.append((title, ax.find(f"{C}axPos").get("val"), g(sc, "min"), g(sc, "max"), g(ax, "majorUnit"),
                            None if nf is None else nf.get("formatCode")))
    return out


def test_label_helpers():
    assert label_of('"$"#,##0.0,,"M"', 250000) == "$0.3M"
    assert value_of('"$"#,##0.0,,"M"', "$0.3M") == 300000
    assert gridline_mismatches('"$"#,##0.0,,"M"', 0, 1750000, 250000)           # the FP-01 merit axis
    assert not gridline_mismatches('"$"#,##0.00,,"M"', 0, 1750000, 250000)
    assert label_of("#,##0", 1250) == "1,250" and label_of("0%", 0.25) == "25%" and label_of("0.0", 5.5) == "5.5"
    assert gridline_mismatches("0%", 0, 0.1, 0.025) and not gridline_mismatches("0.0%", 0, 0.1, 0.025)


def test_gridline_labels_print_their_values(last):
    """[FP-01] Every value axis of every chart (the vertical ones and the scatter charts' horizontal ones) has fixed
    bounds and a step, and its format prints every gridline at its exact value."""
    axes = chart_value_axes(last["path"])
    assert len(axes) >= 9
    for title, pos, lo_, hi_, step, code in axes:
        assert None not in (lo_, hi_, step, code), (title, pos)
        assert not gridline_mismatches(code, lo_, hi_, step), (title, pos, code, step)


def test_count_axes_step_in_whole_students(last):
    """[FP-01] An axis of students steps in whole students and prints no decimals."""
    for m in last["info"]["layout"]["chart_meta"]:
        if m["key"] in (0, 3, 7):
            assert float(m["axis"]["step"]).is_integer(), m["title"]


@pytest.mark.parametrize("kind,base", [("count", 0), ("usd_m", 1), ("usd_m", 2), ("pct", 0), ("plain", 1)])
def test_axis_format_agrees_with_step(kind, base):
    """[FP-01] nice_axis and axis_format agree on many value sets: every gridline label equals its value."""
    rnd = random.Random(37)
    sc = WB.Book.AXIS_SCALE[kind]
    for _ in range(400):
        mag = 10 ** rnd.uniform(-1.5, 2.5)
        lo_ = rnd.uniform(-1, 5) * mag
        vals = [lo_ + rnd.uniform(0, 3) * mag for _ in range(6)]
        if kind == "pct":
            vals = [min(1.0, max(0.0, rnd.uniform(0, 1) * rnd.choice((0.05, 0.3, 1.0)))) for _ in range(5)]
        else:
            vals = [v * sc for v in vals]
        kw = {"whole": kind == "count"}
        if kind == "pct":
            kw.update(lo_clip=0.0, hi_clip=1.0)
        a = WB.Book.nice_axis(vals, **kw)
        code = WB.Book.axis_format(kind, a, base)
        assert not gridline_mismatches(code, a["min"], a["max"], a["step"]), (kind, a, code)
        if kind == "count":
            assert float(a["step"]).is_integer() and "." not in code


def test_grid_axis_falls_on_the_grid():
    """[FP-07] The horizontal axis of a what-if chart has a label at every grid value."""
    for grid in ([5.0, 5.5, 6.0, 6.5], [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], [-3, -2, -1, 0, 1, 2, 3],
                 [2.0, 3.5, 4.0]):
        a = WB.Book.grid_axis(grid)
        for g in grid:
            k = (g - a["min"]) / a["step"]
            assert abs(k - round(k)) < 1e-9, (grid, a)
        assert a["min"] == min(grid) and a["max"] == max(grid)


def test_tuition_axis_labels_at_the_plotted_increases(last):
    """[FP-07] The tuition chart's horizontal axis runs from the first to the last tuition increase with a label at
    each, printed exactly."""
    grid = last["info"]["run"].cfg["risk"]["tuition_grid"]
    title = DD.label(DD.rid("chart_tuition"))
    ax = [a for a in chart_value_axes(last["path"]) if a[0] == title and a[1] in ("b", "t")]
    assert len(ax) == 1
    _, _, lo_, hi_, step, code = ax[0]
    assert (lo_, hi_) == (min(grid), max(grid))
    for g in grid:
        k = (g - lo_) / step
        assert abs(k - round(k)) < 1e-9
        assert abs(value_of(code, label_of(code, g)) - g) < 1e-9


# ---- FP-02, FP-10: the render's page sheets (no LibreOffice) --------------------------------------------------------

def _pages(bundle):
    """The section workbook as the render lays it out (lo._section_copy), then split into page sheets."""
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    lay = lo._section_copy(bundle["vals"]["Summary"], sec, True)
    titles = {name: t for name, t, _, _ in lay}
    plan = lo.paginate_sections(sec, {name: sc for name, _, sc, _ in lay})
    return sec, titles, plan


def _section_of(name):
    return re.sub(r"p\d+$", "", name)


def _shown_rows(ws, top):
    return [r for r in range(top + 1, ws.max_row + 1) if not ws.row_dimensions[r].hidden]


def test_every_page_sheet_starts_with_its_title(last):
    """[FP-02] Every page of a section printed on more than one page is its own sheet whose first row is the section
    title: whole on the first page, with "(continued)" on every later one (across and down)."""
    sec, titles, plan = _pages(last)
    assert len(plan) == len(sec.worksheets)
    cont = 0
    for ws in sec.worksheets:
        base = titles[_section_of(ws.title)]
        first = ws.title == _section_of(ws.title)
        want = base if first else lo.continued_title(base)
        assert str(ws.cell(1, 1).value) == want, (ws.title, ws.cell(1, 1).value)
        cont += not first
    assert cont >= 10                       # C, the yield, pool and class-size what-ifs, Definitions, ...
    assert lo.continued_title("X") == "X (continued)"


def test_page_sheets_split_rows_and_columns(last):
    """[FP-02] A section's page sheets show its rows once each, in order, every page with the top rows (title,
    statement, header row); a section printed across pages hides the other pages' columns and repeats no columns."""
    sec, titles, plan = _pages(last)
    by = {}
    for ws in sec.worksheets:
        by.setdefault(_section_of(ws.title), []).append(ws)
    multi = 0
    for name, sheets in by.items():
        if len(sheets) == 1:
            continue
        multi += 1
        tops = [lo.title_rows(ws)[-1] if lo.title_rows(ws) else 1 for ws in sheets]
        assert len(set(tops)) == 1, name
        top = tops[0]
        hidden_cols = [lo._hidden_cols(ws) for ws in sheets]
        groups = len({frozenset(h) for h in hidden_cols})
        rows = []
        for ws in sheets:
            assert not ws.print_title_cols and not ws.col_breaks.brk and not ws.row_breaks.brk, ws.title
            assert all(not ws.row_dimensions[r].hidden for r in range(1, 2)), ws.title
            if frozenset(lo._hidden_cols(ws)) == frozenset(hidden_cols[0]):
                rows += _shown_rows(ws, top)
        shown = [r for r in rows if any(sheets[0].cell(r, c).value not in (None, "") for c in (1, 2))]
        assert shown == sorted(set(shown)), name          # each row on one page only, in order
        if groups > 1:
            assert all(h for h in hidden_cols[1:]), name
    assert multi >= 5


def test_statement_at_the_left_margin_on_every_page(last):
    """[FP-10] On every page sheet the statement starts in column A (merged across the shown columns), and the title
    row is merged from column A where the section prints across pages."""
    sec, _, _ = _pages(last)
    stmt = DD.lab("stmt_response")
    n = 0
    for ws in sec.worksheets:
        hits = [(r, c) for r in range(1, 6) for c in range(1, ws.max_column + 1)
                if isinstance(ws.cell(r, c).value, str) and ws.cell(r, c).value.startswith(stmt)
                and c not in lo._hidden_cols(ws)]
        assert hits and all(c == 1 for _, c in hits), (ws.title, hits)
        n += 1
        if lo._hidden_cols(ws):
            m1 = next(m for m in ws.merged_cells.ranges if m.min_row == 1)
            assert m1.min_col == 1 and m1.max_col > 2, ws.title
    assert n >= 30


def test_band_ends_keep_headings_and_blocks():
    """[FP-02] The page model for page sheets: a page never ends on a heading or inside a merged block, and a later
    page carries the top rows' height."""
    ws = openpyxl.Workbook().active
    for r in range(1, 61):
        ws.row_dimensions[r].height = 20
    # a page of 468 points at scale 1: the first page holds the 2 top rows (40) and 21 rows (3 to 23); a later page
    # the top rows again (60 here) and 20 rows
    ends = lo.band_ends(ws, 60, 1.0, 40.0, 60.0, fill=1.0, first_row=3)
    assert ends[:2] == [23, 43]
    assert lo.band_ends(ws, 60, 1.0, 40.0, 60.0, heads={23}, fill=1.0, first_row=3)[0] == 22
    assert lo.band_ends(ws, 60, 1.0, 40.0, 60.0, no_end={22, 23}, fill=1.0, first_row=3)[0] == 21
    assert lo.band_ends(ws, 60, 1.0, 40.0, 60.0, breaks={10}, fill=1.0, first_row=3)[0] == 10


# ---- FP-03: the Charts notice ---------------------------------------------------------------------------------------

def test_charts_notice_empty_as_built(last):
    """[FP-03] The live line at the top of the Charts sheet (D1, beside the title) reads the chart-axis rows on Checks
    and is empty while every plotted value lies inside its axis."""
    f = last["formulas"]["Charts"]["D1"].value
    assert isinstance(f, str) and f.startswith("=") and "Checks!" in f
    assert last["vals"]["Charts"]["D1"].value in (None, "")
    assert len(DD.lab("charts_notice")) <= 255


def test_charts_notice_after_a_what_if_edit(main_wb, lo_profile, tmp_path):
    """[FP-03] After a What-If edit that carries a plotted value past its chart's axis, the Charts sheet's top line
    prints the notice (LibreOffice recalculation); as built it is empty."""
    from test_36_final_polish import _what_if_edit
    assert main_wb["values"]["Charts"]["D1"].value in (None, "")
    p = _what_if_edit(main_wb, [("yield_shift_pts", SMALL, 25)], str(tmp_path / "e"))
    got = openpyxl.load_workbook(lo.recalc(p, str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    assert got["Charts"]["D1"].value == DD.lab("charts_notice")


# ---- FP-04: reference lines named in the legend ---------------------------------------------------------------------

def _chart_series(path):
    """{chart title: {"series": [(name, has a shown series-name label)], "legend": bool, "deleted": {idx}}}."""
    out = {}
    with zipfile.ZipFile(path) as z:
        for n in sorted(z.namelist()):
            if not re.match(r"xl/charts/chart\d+\.xml$", n):
                continue
            root = ET.fromstring(z.read(n))
            title = "".join(t.text or "" for t in root.find(f"{C}chart/{C}title").iter(f"{A}t"))
            ser = []
            for s in root.iter(f"{C}ser"):
                nm = "".join(v.text or "" for v in s.find(f"{C}tx").iter(f"{C}v")) if s.find(f"{C}tx") is not None else ""
                dl = s.find(f"{C}dLbls")
                shown = dl is not None and dl.find(f"{C}showSerName") is not None and \
                    dl.find(f"{C}showSerName").get("val") == "1"
                ser.append((nm, shown))
            lg = root.find(f"{C}chart/{C}legend")
            deleted = set() if lg is None else {int(e.find(f"{C}idx").get("val")) for e in lg.iter(f"{C}legendEntry")
                                                 if e.find(f"{C}delete") is not None}
            out[title] = {"series": ser, "legend": lg is not None, "deleted": deleted}
    return out


def test_reference_lines_named_in_the_legend(last):
    """[FP-04] The class cap, class target and revenue goal carry no label on the plot (where it could sit on a dot, a
    line or the legend); each chart that draws one names it in its legend, which leaves out the per-scenario dots."""
    refs = {DD.label("IN-099").split(" (")[0], DD.label("IN-098").split(" (")[0], DD.label("OUT-042").split(" (")[0]}
    charts = _chart_series(last["path"])
    seen = 0
    for title, ch in charts.items():
        for i, (nm, shown) in enumerate(ch["series"]):
            if nm in refs:
                seen += 1
                assert not shown, (title, nm)
                assert ch["legend"] and i not in ch["deleted"], (title, nm)
    assert seen >= 4                     # cap and target on the class chart, the goal, the cap on two what-ifs
    nS = len(last["info"]["run"].scenarios)
    cls = charts[DD.label(DD.rid("chart_class"))]
    assert cls["deleted"] == set(range(nS))


# ---- FP-08, FP-11: the date line and the tuition what-if's note row in the render ----------------------------------

def _sections_dated(bundle):
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    line = bundle["vals"]["Summary"].cell(2, 1).value
    lo._section_copy(bundle["vals"]["Summary"], sec, True, header=line)
    return sec, line


def test_date_line_on_one_line(last):
    """[FP-08] Under the Summary's title the date line runs across the section's row and fits on one line there."""
    from openpyxl.utils import get_column_letter
    sec, line = _sections_dated(last)
    ws = sec.worksheets[0]
    cell = ws.cell(2, 1)
    assert cell.value == line
    m = next(m for m in ws.merged_cells.ranges if m.min_row == 2 and m.min_col == 1)
    bold, size, ind = lo.font_of(cell)
    cap = sum(lo.col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(1, m.max_col + 1))
    assert lo.text_pt(line, bold, size) <= cap - lo.PAD_PT - lo.GAP_PT - ind


def test_date_line_breaks_at_its_separator():
    """[FP-08] Where the row is too narrow for one line, the date line breaks at its separator only."""
    ws = openpyxl.Workbook().active
    line = "Prepared December 17, 2026 | Applications to date as of November 15, 2026"
    ws.cell(2, 1, line)
    for c in "ABC":
        ws.column_dimensions[c].width = 12
    lo.date_line_one_line(ws, 3, 5, line)
    assert ws.cell(2, 1).value == line.replace(" | ", "\n") and ws.cell(2, 1).alignment.wrap_text


def test_tuition_note_row_across_the_figure_columns(last):
    """[FP-11] The tuition what-if's continuing-student row prints its text merged over the headed figure columns,
    left-aligned and wrapped (as PF-07 does for the collapsed whole-JD rows)."""
    sec, _ = _sections_dated(last)
    seen = 0
    for ws in sec.worksheets:
        for m in ws.merged_cells.ranges:
            c = ws.cell(m.min_row, m.min_col)
            if c.value in (labels.NOT_USED_ENTERING, labels.CONTINUING_MOVES) and m.min_col == 3:
                hr = next(r for r in range(m.min_row - 1, 0, -1) if lo._is_header(ws.cell(r, 1)))
                last_fig = max(cc for cc in range(3, ws.max_column + 1) if ws.cell(hr, cc).value not in (None, ""))
                if ws.cell(m.min_row, 1).value == DD.label("OUT-082"):
                    assert m.max_col == last_fig and c.alignment.wrap_text and c.alignment.horizontal == "left"
                    seen += 1
    assert seen == 1


# ---- FP-09: the combined variation for leadership -------------------------------------------------------------------

def test_variation_as_a_percentage_with_its_meaning(last):
    """[FP-09] About These Figures states the combined year-to-year variation as a whole percentage with its meaning,
    from the computed s; the bare figure is gone from the client page and stays in Notes on method."""
    ws = last["vals"]["About These Figures"]
    texts = [str(c.value) for row in ws.iter_rows() for c in row if isinstance(c.value, str)]
    hit = [t for t in texts if t.startswith(DD.lab("shapes_variation", pct="{p}").split("{p}")[0])]
    assert len(hit) == 1
    m = re.search(r"about (\d+)% up or down from one year to the next, beyond enrollment chance", hit[0])
    assert m, hit[0]
    f = last["formulas"]["About These Figures"]
    form = [c.value for row in f.iter_rows() for c in row if isinstance(c.value, str) and 'TEXT(in_s,"0%")' in c.value]
    assert len(form) == 1
    sv = float(last["vals"]["Inputs"][next(iter(last["formulas"].defined_names["in_s"].destinations))[1]
                                      .replace("$", "")].value)
    assert int(m.group(1)) == round(labels.xl(sv, 2) * 100)
    assert f"{sv:.3f}" not in hit[0]


def test_figure_column_text_wraps_in_its_own_cell():
    """[v0.6.10] Since FP-11 merges the tuition note row, the seed-101 build has no lone long text in a figure column, so
    the Nov 20 rule (Phase 4.2) is checked on a small sheet: unwrapped text in column A may run on into an empty column
    B, but text in a figure column wraps in its own cell even when the columns to its right are empty."""
    wb = openpyxl.Workbook()
    ws = wb.active
    for col, w in zip("ABCDE", (15, 12, 12, 12, 12)):
        ws.column_dimensions[col].width = w
    a_text = "A label a bit wider than A"
    c_text = "A note wider than its own column"
    ws.cell(2, 1, a_text)
    ws.cell(3, 3, c_text)
    a_cap = lo.col_pt(15) - lo.PAD_PT - lo.GAP_PT
    ab_cap = lo.col_pt(15) + lo.col_pt(12) - lo.PAD_PT - lo.GAP_PT
    c_cap = lo.col_pt(12) - lo.PAD_PT - lo.GAP_PT
    cde_cap = 3 * lo.col_pt(12) - lo.PAD_PT - lo.GAP_PT
    assert a_cap < lo.text_pt(a_text) < ab_cap and c_cap < lo.text_pt(c_text) < cde_cap   # the case is the right one
    lo.wrap_overflow(ws, 5, 3)
    assert not (ws.cell(2, 1).alignment.wrap_text)          # column A runs on into the empty B
    assert ws.cell(3, 3).alignment.wrap_text                # the figure column wraps in its own cell
    assert (ws.row_dimensions[3].height or 0) > 15
