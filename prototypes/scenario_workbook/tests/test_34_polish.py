"""Test 34 (spec v0.6 section 0E, the polish pass, item 8): the checks 0E adds that tests 7, 10, 28 and 29 do not hold.

Python builds (cached values are the Python values): no blank cell in a printed client table's figure columns
(item 3); bold markup in a dictionary label prints as a bold run (item 3); the class-size table prints a band-cut
column only where the build has a cut, and the Checks row watching the others reads them (item 4 F, N42); the yield
what-if's floor-and-cap count moved to a Checks row (item 4 H); the History Checks row (R51-08). LibreOffice (skipped
without it): a past class with no admitted students gives a message in s_base and s and the Checks row names the
class; the render repeats the label line on every printed page (item 1). Also: a flagged scenario range prints
"--" in the Python values (PD11-02); the render pads texts after a number (section 7) and widens a column for an
unmerged hold text (P5-2), whose earlier checks went with the class table's status column.
"""
import os
import re

import openpyxl
import pytest

from conftest import PHASE2, ROOT
from sw import build, dictionary as DD, labels

SYN = os.path.join(ROOT, "config", "synthetic.yaml")
SCEN = os.path.join(ROOT, "config", "scenarios_synthetic.yaml")
CK054 = "Class-size table: no cut in a score band left off the print"
CK055 = "Yield what-if: no group's yield pushed past its floor or cap at the largest change"
CK056 = "History: every past class has admitted and enrolled students"


@pytest.fixture(scope="module")
def py_build(tmp_path_factory):
    path, info = build.build(SYN, "synthetic", SCEN, str(tmp_path_factory.mktemp("polish")), seed=101)
    return {"path": path, "info": info, "vals": openpyxl.load_workbook(path, data_only=True),
            "formulas": openpyxl.load_workbook(path), "rich": openpyxl.load_workbook(path, rich_text=True)}


def _covered(ws):
    cov = set()
    for m in ws.merged_cells.ranges:
        for r in range(m.min_row, m.max_row + 1):
            for c in range(m.min_col, m.max_col + 1):
                if (r, c) != (m.min_row, m.min_col):
                    cov.add((r, c))
    return cov


def _checks(wb, label):
    return {r[1].value: r[2].value for r in wb["Checks"].iter_rows() if r[0].value == label}


def test_no_blank_figure_cell_in_a_client_table(py_build):
    """[v0.6.7, item 3] Every printed client table on the Summary: each figure column (a column whose header cell is
    filled; column A holds the labels) has no empty cell; an intentional blank prints labels.DASH. [v0.6.8, PP-20]
    Except the growth-to-date marker column, blank outside the marker's row (a copy formula of the marker cell)."""
    ws = py_build["vals"]["Summary"]
    fs = py_build["formulas"]["Summary"]
    cov = _covered(ws)
    tables = py_build["info"]["layout"]["client_tables"]
    assert len(tables) >= 12
    n_cells, n_dash = 0, 0
    for r0, r1, c0, c1 in tables:
        head = r0                                      # the header row is the row above the table (1-based r0)
        if ws.cell(head, 1).value not in ("Figure", "Scenario"):
            continue                                   # a list without figure columns (Definitions, Notes)
        figs = [c for c in range(c0 + 2, c1 + 2) if ws.cell(head, c).value not in (None, "")]
        assert figs, (r0, ws.cell(head, 1).value)
        for r in range(r0 + 1, r1 + 2):
            for c in figs:
                if (r, c) in cov:
                    continue
                v = ws.cell(r, c).value
                if v in (None, "") and re.match(r'^=\$?[A-Z]+\$?\d+&""$', str(fs.cell(r, c).value)):
                    continue                           # the marker column (PP-20)
                assert v not in (None, ""), (ws.cell(r, 1).value, ws.cell(head, c).value)
                n_cells += 1
                n_dash += v == labels.DASH
    assert n_cells > 500 and n_dash > 0, (n_cells, n_dash)


def _tre(piece):
    """A label piece as a regex: its {placeholders} match any text."""
    return re.sub(r"\\\{[^{}]*\\\}", ".+?", re.escape(piece))


def test_bold_markup_prints_as_bold_runs(py_build):
    """[v0.6.7, item 3] A dictionary label with **bold** markup prints as rich text: the bold runs are the marked words
    (filled in), and the text with the markup removed equals the plain label."""
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    marked = [r for r in DD.rows() if DD.MARK in r["client_label"]]
    assert marked
    ws = py_build["rich"]["Summary"]
    seen = 0
    for row in ws.iter_rows(max_col=1):
        v = row[0].value
        if not isinstance(v, CellRichText):
            continue
        text = "".join(b.text if isinstance(b, TextBlock) else str(b) for b in v)
        bold = [b.text for b in v if isinstance(b, TextBlock) and b.font is not None and b.font.b]
        assert bold, text
        assert DD.MARK not in text
        ok = False
        for r in marked:
            pieces = DD.runs(r["client_label"])
            if not re.fullmatch("".join(_tre(p_) for p_, _ in pieces), text):
                continue
            want = [p_ for p_, b in pieces if b]
            ok = len(want) == len(bold) and all(re.fullmatch(_tre(w), g) for w, g in zip(want, bold))
            if ok:
                break
        assert ok, (text, bold)
        seen += 1
    assert seen >= 5, seen


def test_band_cut_columns_and_their_check(py_build):
    """[v0.6.7, item 4 F; N42] The printed class-size table leaves out every band-cut column with no cut in the build;
    those columns stay in the contract table (all zero), and the Checks row reads them (MAX and MIN over each, so a
    text cell is ignored) and reads OK."""
    info = py_build["info"]
    lay = info["layout"]
    hidden = lay["ct_hidden"]
    assert hidden, "the synthetic build has score bands without a cut"
    from sw import contract as K
    cols = K.strip_columns(info["run"].cfg)["class_table"]
    r0, r1, _ = lay["strip_pos"]["class_table"]
    ws = py_build["vals"]["Summary"]
    cut_head = DD.label("OUT-127", band="")
    printed = [str(c.value) for row in ws.iter_rows(max_row=lay["summary_print_rows"], min_col=2) for c in row
               if isinstance(c.value, str) and c.value.startswith(cut_head)]          # headers, not Definitions
    for i in hidden:
        assert cols[i].startswith("cut_")
        assert all(ws.cell(r + 1, 3 + i).value in (0, 0.0) for r in range(r0, r1 + 1)), cols[i]
    n_cut = sum(c.startswith("cut_") for c in cols)
    assert len(printed) == n_cut - len(hidden)
    f = _checks(py_build["formulas"], CK054)
    assert _checks(py_build["vals"], CK054) == {"Summary": "OK"}
    (fx,) = f.values()
    assert fx.count("MAX(") == fx.count("MIN(") == 2 * len(hidden) and "ISNUMBER" not in fx    # test and message


def test_yield_clip_and_history_checks_in_python(py_build):
    """[v0.6.7, item 4 H] The groups where the yield floor or cap would bind at the largest change are counted on
    Checks (the section H table is gone); [R51-08] the History row reads every past class."""
    vals, f = py_build["vals"], py_build["formulas"]
    clip = sum(int(py_build["info"]["vals"]["strips"][s.name]["yield_strip"]["clip_count"])
               for s in py_build["info"]["run"].scenarios)
    want = "OK" if clip == 0 else f"{clip} group(s) across the scenarios where the yield floor or cap would bind"
    assert _checks(vals, CK055) == {"Summary": want}
    assert "MAX(in_yield_shift_grid)" in list(_checks(f, CK055).values())[0]
    ws = vals["Summary"]
    assert not any(isinstance(c.value, str) and "floor or cap would bind" in c.value
                   for row in ws.iter_rows(max_row=py_build["info"]["layout"]["summary_print_rows"]) for c in row)
    assert _checks(vals, CK056) == {"History": "OK"}
    fx = list(_checks(f, CK056).values())[0]
    for a, y in py_build["info"]["layout"]["history_zero_refs"]:
        assert a in fx and y in fx


def test_history_class_without_admits_in_excel(main_wb, lo_profile):
    """[v0.6.7, R51-08] Edit one past class's admitted total to 0 in a copy and recalculate: s_base and s show
    labels.S_BASE_NOT_COMPUTED (no error value), and the History Checks row names that class."""
    from sw import lo
    lay = main_wb["info"]["layout"]
    refs, cohorts = lay["history_zero_refs"], lay["cohorts"]
    wb = openpyxl.load_workbook(main_wb["path"])
    sheet, coord = refs[0][0].split("!")
    wb[sheet][coord.replace("$", "")].value = 0
    out = os.path.join(PHASE2, "history_zero")
    os.makedirs(out, exist_ok=True)
    pth = os.path.join(out, "copy.xlsx")
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(pth, os.path.join(out, "recalculated"), profile=lo_profile),
                                 data_only=True)
    for name in ("in_s_base", "in_s"):
        (sh, c), = list(got.defined_names[name].destinations)
        assert got[sh][c.replace("$", "")].value == labels.S_BASE_NOT_COMPUTED, name
    assert _checks(got, CK056) == {"History": labels.HISTORY_ZERO.format(years=f"{cohorts[0]}")}


def test_label_line_on_every_printed_page(main_wb, lo_profile, tmp_path):
    """[v0.6.7, item 1] In the render workbook every printed sheet repeats a label line with its header rows (or starts
    each page with one): each Summary section sheet's repeated rows hold the line once, and a section printed across
    pages carries one copy over each page's columns; the Overview's table pages repeat the line; each Charts page
    starts with one."""
    from sw import lo
    book = str(tmp_path / "book.xlsx")
    lo.render_summary_pdf(main_wb["path"], str(tmp_path / "pdf"), profile=lo_profile, keep_render=book)
    wb = openpyxl.load_workbook(book)
    n = 0
    for name in wb.sheetnames:
        ws = wb[name]
        if not re.match(r"^S\d+$", name):
            continue
        m = re.match(r"^\$(\d+):\$(\d+)$", str(ws.print_title_rows))
        assert m, (name, ws.print_title_rows)
        rows = range(int(m.group(1)), int(m.group(2)) + 1)
        lines = [(r, c) for r in rows for c in range(1, ws.max_column + 1)
                 if isinstance(ws.cell(r, c).value, str) and ws.cell(r, c).value.startswith(labels.RESPONSE_LABEL)]
        groups = 1 + len(ws.col_breaks.brk)
        assert len(lines) == groups, (name, lines, groups)
        assert len({r for r, _ in lines}) == 1, name
        n += 1
    assert n >= 10
    ov = wb["Overview"]
    lr = int(re.match(r"^\$(\d+):", str(ov.print_title_rows)).group(1))
    assert str(ov.cell(lr, 1).value).count(labels.RESPONSE_LABEL) == 1
    assert str(ov.cell(2, 1).value).count(labels.RESPONSE_LABEL) == 1           # the first page, under the title
    ch = wb["Charts"]
    starts = [1] + [b.id + 1 for b in ch.row_breaks.brk]
    for r in starts:
        hit = [r_ for r_ in (r, r + 1) if str(ch.cell(r_, 1).value or "").startswith(labels.RESPONSE_LABEL)]
        assert hit, ("Charts", r)


# ---- Python-mode coverage of the polish formulas and texts (tests/mutants_polish.py) --------------------------------

def _labline_rows(ws):
    return [r for r in range(1, ws.max_row + 1) if lo_is_labline(ws.cell(r, 1))]


def lo_is_labline(c):
    from sw import lo
    return lo._is_labline(c)


def test_label_lines_in_python(py_build):
    """[v0.6.7, item 1] Every Summary label line (above the print area) carries RESPONSE_LABEL once; the narratives'
    line carries ASSUMPTION_LABEL (a synthetic scenario sets a yield shift); the Overview's first page and each Charts
    page start with a line."""
    wb, lay = py_build["vals"], py_build["info"]["layout"]
    ws = wb["Summary"]
    rows = [r for r in _labline_rows(ws) if r <= lay["summary_print_rows"]]
    assert len(rows) >= 12
    for r in rows:
        assert str(ws.cell(r, 1).value).count(labels.RESPONSE_LABEL) == 1, r
    narr = next(r for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value == DD.lab("narratives_title"))
    assert labels.ASSUMPTION_LABEL in str(ws.cell(narr + 1, 1).value)
    assert str(wb["Overview"].cell(2, 1).value).count(labels.RESPONSE_LABEL) == 1
    for r in lay["chart_label_rows"]:
        assert str(wb["Charts"].cell(r + 1, 1).value).count(labels.RESPONSE_LABEL) == 1


def test_section_pages_each_carry_the_label_line(py_build):
    """[v0.6.7, item 1] The render's section layout (lo._section_copy, without LibreOffice): a section printed across
    pages has explicit column breaks and one copy of the label line over each page's columns, in one row that the
    print titles repeat."""
    import re as re_
    from sw import lo
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    lo._section_copy(py_build["vals"]["Summary"], sec, True)
    across = 0
    for ws in sec.worksheets:
        m = re_.match(r"^\$(\d+):\$(\d+)$", str(ws.print_title_rows))
        rows = range(int(m.group(1)), int(m.group(2)) + 1) if m else range(1, 4)
        hits = [(r, c) for r in rows for c in range(1, ws.max_column + 1)
                if isinstance(ws.cell(r, c).value, str) and ws.cell(r, c).value.startswith(labels.RESPONSE_LABEL)]
        groups = 1 + len(ws.col_breaks.brk)
        assert len(hits) == groups, (ws.title, hits, groups)
        across += groups > 1
    assert across >= 1


def test_score_name_in_section_c(tmp_path):
    """[v0.6.7, item 4 C] With a measure named for its test (score.measure "LSAT"), section C's title and rows say
    "LSAT score"."""
    import yaml
    raw = yaml.safe_load(open(SYN))
    raw["score"]["measure"] = "LSAT"
    cp = tmp_path / "cfg.yaml"
    cp.write_text("# synthetic.yaml with score.measure LSAT (test 34). Synthetic.\n" + yaml.safe_dump(raw, sort_keys=False))
    path, info = build.build(str(cp), "synthetic", SCEN, str(tmp_path / "b"))
    m = info["run"].cfg["score"]["measure"]
    assert m.lower() != "score"
    ws = openpyxl.load_workbook(path, data_only=True)["Summary"]
    col_a = [str(ws.cell(r, 1).value or "") for r in range(1, info["layout"]["summary_print_rows"] + 1)]
    assert DD.lab("sec_title_C", measure=f"{m} score") in col_a
    assert sum(f"{m} score" in a for a in col_a) >= 5


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    """The synthetic scenarios plus a child of Baseline with a $100 incentive to the priority segment: fewer than half
    an additional student, so the aid per additional student reads 'more than $X'."""
    import yaml
    out = tmp_path_factory.mktemp("tiny")
    with open(SCEN) as f:
        sp = yaml.safe_load(f)["scenarios"]
    sp.append({"name": "Tiny incentive", "parent": "Baseline", "description": "100 incentive to the segment",
               "bonus_usd": 100, "bonus_scope": "segment"})
    p = out / "scen.yaml"
    p.write_text("# synthetic scenarios plus a tiny incentive (test 34). Synthetic.\n"
                 + yaml.safe_dump({"scenarios": sp}, sort_keys=False))
    path, info = build.build(SYN, "synthetic", str(p), str(out / "b"), seed=101)
    return path, info


def _more_than(info):
    from sw import ledger as L
    run = info["run"]
    s = run.scen("Tiny incentive")
    inc = L.incentive(run.lcs[s.name]["middle"], run.lcs["Baseline"]["middle"])
    assert inc["aid_per_additional"] == labels.UNDER_HALF
    return labels.MORE_THAN.format(x=f"${labels.xl(2 * abs(inc['merit_change'])):,.0f}")


def test_more_than_text_in_python(tiny):
    """[v0.6.7, item 4 E] Under half an additional student: 'more than $X', X twice the change in aid."""
    path, info = tiny
    want = _more_than(info)
    ws = openpyxl.load_workbook(path, data_only=True)["Summary"]
    j = [s.name for s in info["run"].scenarios].index("Tiny incentive")
    assert ws.cell(info["layout"]["srow"][("OUT-070", 0)] + 1, 3 + j).value == want


def test_more_than_text_in_excel(tiny, lo_profile, tmp_path):
    from sw import lo
    path, info = tiny
    got = openpyxl.load_workbook(lo.recalc(path, str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    j = [s.name for s in info["run"].scenarios].index("Tiny incentive")
    assert got["Summary"].cell(info["layout"]["srow"][("OUT-070", 0)] + 1, 3 + j).value == _more_than(info)


def test_yield_clip_check_on_the_edge_build(tmp_path):
    """[v0.6.7, item 4 H] The edge build (tests/edge.py) pushes groups past the yield floor and cap: the Checks row
    counts them across the scenarios."""
    import edge
    cp, sp = edge.write(str(tmp_path / "in"))
    path, info = build.build(cp, "synthetic", sp, str(tmp_path / "b"), seed=edge.SEED)
    n = sum(int(info["vals"]["strips"][s.name]["yield_strip"]["clip_count"]) for s in info["run"].scenarios)
    assert n > 0
    got = _checks(openpyxl.load_workbook(path, data_only=True), CK055)
    assert got == {"Summary": f"{n} group(s) across the scenarios where the yield floor or cap would bind"}


def test_range_check_cap_in_python(syn_cfg):
    """[v0.6.7, C7] The range check flags a high end above the scenario's cap, after order and the supported range and
    before the target."""
    from sw import config
    assert config.check_class_range(syn_cfg, 112, 128, 120, 125) == config.RANGE_CHECK_CAP
    assert config.check_class_range(syn_cfg, 112, 128, 120, 128) == "OK"
    assert config.check_class_range(syn_cfg, 112, 128, 130, 125) == config.RANGE_CHECK_CAP
    assert config.check_class_range(syn_cfg, 112, 128, 130, 128) == config.RANGE_CHECK_TARGET


def test_flagged_range_prints_dash_in_python(tmp_path):
    """[v0.6.7, PD11-02] A scenario whose acceptable range misses its class target (a Checks row, not a load error):
    its in-range and below-range chances print "--" in the Python values; Baseline's keep their figures."""
    import yaml
    with open(SCEN) as f:
        sp = yaml.safe_load(f)["scenarios"]
    sp.append({"name": "Range misses target", "parent": "Baseline", "description": "range without the class target",
               "class_range": [120, 130]})
    p = tmp_path / "scen.yaml"
    p.write_text("# synthetic scenarios plus a range without the target (test 34). Synthetic.\n"
                 + yaml.safe_dump({"scenarios": sp}, sort_keys=False))
    path, info = build.build(SYN, "synthetic", str(p), str(tmp_path / "b"), seed=101)
    names = [s.name for s in info["run"].scenarios]
    ws = openpyxl.load_workbook(path, data_only=True)["Summary"]
    for rid in ("OUT-012", DD.rid("p_class_below_range")):
        r = info["layout"]["srow"][(rid, 0)] + 1
        assert ws.cell(r, 3 + names.index("Range misses target")).value == labels.DASH, rid
        assert ws.cell(r, 3 + names.index("Baseline")).value not in (None, "", labels.DASH), rid


def test_texts_after_a_number_are_padded(py_build):
    """[Phase 4.2, section 7; v0.6.7] The render's section layout (lo._section_copy, without LibreOffice): in a column
    where a left-aligned text follows a number, every left-aligned text is indented. 0E item 3 right-aligns the figure
    cells, so the rule now acts on the text columns beside figures (the pool what-if's growth-to-date marker)."""
    from sw import lo
    sec = openpyxl.Workbook()
    sec.remove(sec.active)
    lo._section_copy(py_build["vals"]["Summary"], sec, True)
    checked = 0
    for ws in sec.worksheets:
        for c in range(4, ws.max_column + 1):
            texts = [ws.cell(r, c) for r in range(2, ws.max_row + 1)]
            texts = [x for x in texts if isinstance(x.value, str) and x.value and not lo._is_header(x)
                     and x.alignment.horizontal in (None, "general", "left")]
            if any(isinstance(ws.cell(x.row, c - 1).value, (int, float)) for x in texts):
                checked += 1
                assert all(x.alignment.indent for x in texts), (ws.title, c)
    assert checked >= 1


def test_an_unmerged_hold_text_widens_its_column():
    """[P5-2; v0.6.7] lo.fit_columns: a hold text standing alone (not in a merged run, as in a one-scenario held build)
    widens its column to print on one line, past the workbook width. In the synthetic builds every held run is merged,
    so this rule is checked directly."""
    from openpyxl.styles import Font
    from sw import lo
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.cell(1, 1).value = "Title"
    ws.cell(2, 1).value = "Figure"
    ws.cell(3, 1).value = "A row"
    ws.cell(3, 3).value = 0.5
    ws.cell(3, 4).value = labels.HOLD_POSITION
    for c in range(1, 5):
        ws.cell(3, c).font = Font(size=9)
    ws.column_dimensions["D"].width = 8
    lo.fit_columns(ws, 4, 3)
    bold, size, ind = lo.font_of(ws.cell(3, 4))
    one_line = lo.width_for_pt(lo.text_pt(labels.HOLD_POSITION, bold, size) + ind + lo.PAD_PT + lo.GAP_PT)
    assert ws.column_dimensions["D"].width >= one_line - 0.1


def test_live_cut_and_cap_checks_in_excel(main_wb, lo_profile, tmp_path):
    """[v0.6.7, N42 and C7] Edit What-If in a copy and recalculate: a pool multiplier of 2 on every scenario makes the
    trim cut score bands whose columns the build left off the print, and Checks CK-054 counts them; one scenario's cap
    below its range's high end gives the cap verdict (in the synthetic config the supported range ends at the cap, so
    only a scenario cap below it reaches this verdict)."""
    from sw import config, lo
    info = main_wb["info"]
    lay = info["layout"]
    vf, vb = lay["vfield_row"], lay["vblock"]
    names = [s.name for s in info["run"].scenarios]
    own = "Smaller class, scaled awards"                     # range [112, 128], target 120 (scenarios_synthetic.yaml)
    wb = openpyxl.load_workbook(main_wb["path"])
    for s in names:
        wb["What-If"].cell(vf["pool_multiplier"] + 1, vb[s] + 1).value = 2.0
    wb["What-If"].cell(vf["class_cap"] + 1, vb[own] + 1).value = 125
    pth = tmp_path / "copy.xlsx"
    wb.save(pth)
    got = openpyxl.load_workbook(lo.recalc(str(pth), str(tmp_path / "rc"), profile=lo_profile), data_only=True)
    r0, r1, _ = lay["strip_pos"]["class_table"]
    ws = got["Summary"]
    cut = [i for i in lay["ct_hidden"]
           if any(isinstance(ws.cell(r + 1, 3 + i).value, (int, float)) and abs(ws.cell(r + 1, 3 + i).value) > 1e-9
                  for r in range(r0, r1 + 1))]
    assert cut, "a pool multiplier of 2 cuts at least one left-out band"
    assert _checks(got, CK054) == {"Summary": f"{len(cut)} score band(s) with a cut whose column the class-size "
                                              f"table does not print"}
    rng = _checks(got, "Acceptable class range in order, inside the supported range, within the cap and holding the "
                       "class target")
    assert rng[own] == config.RANGE_CHECK_CAP
    assert all(v == "OK" for k, v in rng.items() if k != own), rng
