"""Test 31 [v0.6.5, P5-1 to P5-6] (spec 0C): the Phase 5.1 cleanup, without LibreOffice.

1. No config key, code name or review ID in any client label or note on Inputs (item 3): column A and the italic note
   column; the grey setting column keeps the code names (CP-1).
2. The Overview note states the middle case (and Low and High) and the (mean) and (projected) conventions in one line
   each (items 1 and 4); the Notes on method carry the two conventions.
3. The Baseline comparison row is scenario minus Baseline, under its renamed range (item 1).
4. The narrative reads multiplier 1 as "the same as last year" (item 2).
5. The chance chart's note says what follows edits and what is set at build (item 5); the chances chart is tall enough
   for its labels; the class chart's target label sits right of the last point (item 2).
6. The render helpers: the whole-JD-program rows collapse into one line; page titles are never cut mid-phrase; a wide
   section's continued pages carry only the title's question in A:B (item 2).
7. A mutation rerun writes its own report name (item 6).
"""
import os
import re
import sys

import openpyxl
import pytest

from conftest import ROOT
from sw import build, dictionary as DD, labels, lo, narrative

sys.path.insert(0, os.path.join(ROOT, "docs", "data_dictionary"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import build_dictionary as B  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("p51")
    path, info = build.build(os.path.join(ROOT, "config", "synthetic.yaml"), "synthetic",
                             os.path.join(ROOT, "config", "scenarios_synthetic.yaml"), str(out), seed=101)
    return {"path": path, "info": info, "wb": openpyxl.load_workbook(path),
            "vals": openpyxl.load_workbook(path, data_only=True)}          # cached values (R51-01 notes are formulas)


# 1 ---------------------------------------------------------------------------------------------------------------

def test_inputs_labels_and_notes_are_plain(built):
    rows = B.load()
    tokens = B.key_tokens(rows)
    ws = built["wb"]["Inputs"]
    seen = 0
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if not isinstance(v, str) or v.startswith("="):
                continue
            if c.column == 1 or (c.font is not None and c.font.i):
                seen += 1
                bad = B.key_hits(v, tokens) + B.code_hits(v) + B.rid_hits(v)
                assert not bad and ".md" not in v, (c.coordinate, v, bad)
    assert seen >= 100, seen
    # the code names stay in the grey setting column
    settings = [ws.cell(r, 2).value for r in range(1, ws.max_row + 1)]
    assert "score.percentile_targets.q" in settings and "risk.common_shock_sd" in settings


# 2 ---------------------------------------------------------------------------------------------------------------

def test_overview_and_notes_state_the_conventions(built):
    """[v0.6.7, item 2] Key terms state the conventions (middle case, the less and more responsive cases in words,
    likely range, chance, mean); the Notes on method keep Mean and Projected. [v0.6.8, N47, PP-10] Key terms are on
    About These Figures without a dash bullet; the dash legend is the Overview's line above its table."""
    ov = built["vals"]["About These Figures"]
    col_a = [str(ov.cell(r, 1).value or "") for r in range(1, ov.max_row + 1)]
    k0 = col_a.index(DD.lab("key_terms_title"))
    terms = []
    for v in col_a[k0 + 1:]:
        if not v.startswith("- "):
            break
        terms.append(v[2:])
    for key in ("key_term_middle", "key_term_range", "key_term_chance", "key_term_mean"):
        assert DD.lab(key) in terms, key
    assert labels.DASH_LEGEND not in terms
    assert built["vals"]["Overview"].cell(4, 1).value == labels.DASH_LEGEND      # [v0.6.9, JL-4] under the date line
    assert any(t.startswith(DD.lab("key_term_cases", less="\x00", more="\x00").split("\x00")[0]) for t in terms)
    assert not any("(middle case)" in v.lower() for v in col_a)
    ws = built["wb"]["Summary"]
    labs = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, ws.max_row + 1)}
    assert labs.get("Mean") == DD.lab("convention_mean")
    assert labs.get("Projected") == DD.lab("convention_projected")


# 3 ---------------------------------------------------------------------------------------------------------------

def test_baseline_change_is_scenario_minus_baseline(built):
    from sw import ledger as L
    info = built["info"]
    run = info["run"]
    wb = built["wb"]
    assert "SUM_NTR_CHANGE_VS_BASELINE" in wb.defined_names
    assert "SUM_PRICE_OF_TARGET" not in wb.defined_names
    base = run.lcs[run.scenarios[0].name]["middle"]
    exp = info["expected"]
    (sheet, coord), = list(wb.defined_names["SUM_NTR_CHANGE_VS_BASELINE"].destinations)
    grid = wb[sheet][coord.replace("$", "")]                        # rows: cases; columns: scenarios
    from sw import CASES
    assert len(grid) == len(CASES) and len(grid[0]) == len(run.scenarios)
    for k, row in zip(CASES, grid):
        b = L.money(run.lcs[run.scenarios[0].name][k])["ntr_y1"]
        for s, c in zip(run.scenarios, row):
            want = L.money(run.lcs[s.name][k])["ntr_y1"] - b
            assert exp[(sheet, c.row - 1, c.column - 1)] == pytest.approx(want, abs=1e-6), (k, s.name)
            if k == "middle":
                assert info["vals"]["ntr_change_vs_baseline"][s.name] == pytest.approx(want, abs=1e-6)
    assert exp[(sheet, grid[1][0].row - 1, grid[1][0].column - 1)] == 0.0             # Baseline against itself
    del base
    assert DD.label("OUT-049") == "Change in total first-year net tuition revenue compared with Baseline ($)"
    assert DD.row("OUT-049")["analyst_name"] == "ntr_change_vs_baseline"


# 4 ---------------------------------------------------------------------------------------------------------------

def test_narrative_multiplier_one():
    parts = narrative.changes_parts(True)
    ctx = {"shock_source": "public"}
    v = {"pool_multiplier": 1.0, "awards_changed": 0, "rates_changed": 0, "awards_ignored": 0}
    assert narrative.text(parts, v, ctx).startswith("Top-score applications: the same as last year. ")
    v["pool_multiplier"] = 1.2
    assert narrative.text(parts, v, ctx).startswith("Top-score applications: 1.2 x last year's. ")
    f = narrative.formula(parts, {"pool_multiplier": "A1", "awards_changed": "B1", "rates_changed": "C1",
                                  "awards_ignored": "D1"}, {"shock_source": "in_shock_source"})
    assert 'IF(A1=1,"the same as last year",A1&" x last year\'s")' in f


# 5 ---------------------------------------------------------------------------------------------------------------

def test_chart_notes_and_sizes(built):
    meta = {m["title"]: m for m in built["info"]["layout"]["chart_meta"]}
    # [v0.6.7, item 5] the chart notes are one or two sentences; the probability display rule is in Notes on method
    ws = built["wb"]["Summary"]
    labs = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, ws.max_row + 1)}
    assert labs.get("Probability display") == labels.LEGEND_PROB.format(under=labels.PROB_UNDER, over=labels.PROB_OVER)
    from sw import charts as CH
    spec = CH.load(built["path"])
    by_title = {}
    for it in spec["inserts"]:
        title = next(d for n, d in it["chart"]["calls"] if n == "set_title")["name"]
        by_title[title] = it
    ch = by_title[DD.lab("chart_chances")]["chart"]
    size = next(d for n, d in ch["calls"] if n == "set_size")
    assert size["height"] >= 380
    # [v0.6.9, JL-1 c] the chance chart prints a page alone, so its value labels are 7-point
    assert all(s["data_labels"]["font"]["size"] <= 7 and s.get("gap", 150) <= 30 for s in ch["series"])
    cls = by_title[DD.lab("chart_class")]["chart"]           # [v0.6.9, JL-1 b] dot and whisker: one chart
    target = next(s for s in cls["series"] if s["name"] == DD.label("IN-098").split(" (")[0])
    lab = target["data_labels"]
    assert lab["position"] == "right" and lab["custom"][-1] is None
    assert all(x == {"delete": True} for x in lab["custom"][:-1])
    # the note rows hold the notes: a row height at least the lines the note needs, shared by side-by-side charts
    assert spec["print"]["scale"] >= 75


# 6 ---------------------------------------------------------------------------------------------------------------

def test_collapse_not_used_rows():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.cell(1, 1, "B. Revenue and aid")
    ws.cell(2, 1, "figure")
    ws.cell(3, 1, "Revenue goal ($)")
    for c in range(3, 6):
        ws.cell(3, c, 4300000)
    for r, lab in ((4, "a"), (5, "b"), (6, "c")):
        ws.cell(r, 1, lab)
        for c in range(3, 6):
            ws.cell(r, c, labels.NOT_USED)
    ws.cell(7, 1, "Discount rate target (optional)")
    ws.cell(7, 5, 0.45)
    ws.merge_cells("A8:E8")
    ws.cell(8, 1, "a note merged across")
    removed = lo.collapse_not_used(ws, 5, 8)
    assert removed == 2
    assert ws.cell(4, 1).value == DD.lab("jd_rows_collapsed")
    assert ws.cell(4, 3).value == labels.NOT_USED_ENTERING
    assert "C4:E4" in [str(m) for m in ws.merged_cells.ranges]
    assert ws.cell(5, 1).value == "Discount rate target (optional)" and ws.cell(5, 5).value == 0.45
    assert "A6:E6" in [str(m) for m in ws.merged_cells.ranges]       # the merge below moved up with its rows
    assert ws.cell(6, 1).value == "a note merged across"
    # nothing to collapse when a row carries a figure
    ws2 = openpyxl.Workbook().active
    ws2.cell(3, 1, "x")
    ws2.cell(3, 3, labels.NOT_USED)
    ws2.cell(3, 4, 12.0)
    assert lo.collapse_not_used(ws2, 4, 3) == 0


def test_page_title_and_wide_heading():
    long = ("F. What if tuition rises more or less? Results at other tuition increases over the base year (middle "
            "case; class and mix held fixed)")
    assert lo.page_title(long) == "F. What if tuition rises more or less?"
    assert lo.page_title("H. Technical detail") == "H. Technical detail"
    t = "F. " + "word " * 40
    out = lo.page_title(t)
    assert out.endswith(" ...") and len(out) <= 104 and not out[:-4].endswith(" ")
    wb = openpyxl.Workbook()
    ws = wb.active
    for c in range(1, 31):
        ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = 10
    ws.cell(1, 1, "F. What does a smaller class cost? Results at class sizes below the scenario's expected class "
                  "(middle case)")
    ws.cell(2, 1, "Response based on client-input. " + "A long note. " * 20)
    ws.cell(4, 1, "scenario")
    lo.fit_heading_to_ab(ws, 4, 30)
    # [v0.6.9, PF-03] the whole title in A:B (repeated on every page), in order, nothing of it to the right
    assert ws.cell(1, 1).value == ("F. What does a smaller class cost? Results at class sizes below the scenario's "
                                   "expected class (middle case)")
    assert ws.cell(1, 3).value is None
    assert ws.row_dimensions[1].height > lo.LINE_PT * 11 / 9.0           # wrapped over more than one line
    assert ws.cell(2, 1).value is None and ws.cell(2, 3).value.startswith("Response based on client-input.")
    merged = [str(m) for m in ws.merged_cells.ranges]
    assert "A1:B1" in merged
    c1 = next(m for m in ws.merged_cells.ranges if m.min_row == 2)
    assert c1.min_col == 3 and 6 <= c1.max_col < 30                 # across the first page only


# 7 ---------------------------------------------------------------------------------------------------------------

def test_mutation_rerun_report_names():
    import mutation_check as M
    assert M.report_name(False, "") == "report.json"
    assert M.report_name(True, "") == "report_excel.json"
    r = M.report_name(False, "N111,E92", now="20261123-120000")
    assert r == "report_rerun_N111-E92_20261123-120000.json"
    r = M.report_name(True, ",".join(f"E{i}" for i in range(10)), now="t")
    assert r == "report_excel_rerun_E0-E1-E2-E3-E4-E5-and4more_t.json"
    assert re.match(r"report_rerun_N1_\d{8}-\d{6}\.json$", M.report_name(False, "N1"))
