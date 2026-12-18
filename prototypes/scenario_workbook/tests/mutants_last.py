"""Mutants of the last polish fixes (spec v0.6.10 section 0H; DECISIONS Dec 17), for tests/mutation_check.py.

LAST_MUTANTS (Python mode, IDs N234 onward) and LAST_EXCEL_MUTANTS (Excel mode, IDs E216 onward) have the harness's
format: (id, source, file, old, new, description); `old` must occur exactly once in the file.

RETARGETED_LAST: mutants of earlier passes whose target text this pass rewrote, retargeted with the same intent: id ->
(old, new, note). The harness applies them after the final follow-up's retargets, to every list.
"""
W = "sw/workbook.py"
LO = "sw/lo.py"
NAR = "sw/narrative.py"
LB = "sw/labels.py"

LAST_MUTANTS = [
    # item 1 (FP-01, FP-07): gridline labels print their exact values
    ("N234", "0H", W, '''        d = max([base_dec] + [cls.axis_decimals(float(a[k]) / sc) for k in ("min", "max", "step")])''',
     '''        d = base_dec''', "An axis's format ignores its step: a $0.25M gridline prints as $0.3M (FP-01)"),
    ("N235", "0H", W, '''        if whole:
            cands = [st for st in cands if st >= 1 and abs(st - round(st)) < 1e-9] or [1.0]''',
     '''        if False:
            cands = [st for st in cands if st >= 1 and abs(st - round(st)) < 1e-9] or [1.0]''',
     "An axis of students may step in fractions of a student (FP-01)"),
    ("N236", "0H", W, '''                          "min": xa["min"], "max": xa["max"], "major_unit": xa["step"]})''',
     '''                          "min": xa["min"], "max": xa["max"]})''',
     "A what-if chart's horizontal axis picks its own steps again (FP-01, FP-07)"),
    # item 2 (FP-02, FP-10): every printed page carries its section title; the statement at the left margin
    ("N237", "0H", LO, '''                if b and not across:
                    ps.cell(1, 1).value = continued_title(title)''', '''                if b and not across:
                    pass''', "A page that continues a section down the page shows no section title (FP-02)"),
    ("N238", "0H", LO, "                    if r in blank or (r > top and not s <= r <= e):",
     "                    if r in blank:", "Every page sheet prints the whole section again (FP-02)"),
    ("N239", "0H", LO, "        if g0 in texts:", "        if False:",
     "On a section printed across pages the statement starts right of columns A:B again (FP-10)"),
    ("N240", "0H", LO, '''    return DD.lab("continued_title", title=str(title).strip())''', '''    return str(title).strip()''',
     "Later pages repeat the title without '(continued)' (FP-02)"),
    # item 4 (FP-04): reference lines named in the legend, never labelled on the plot
    ("N241", "0H", W, '''                lg["delete_series"] = list(legend_skip)''', "                pass",
     "The class and revenue legends list every scenario's dot again (FP-04)"),
    ("N242", "0H", W, '''                           "marker": {"type": "none"}})                     # [v0.6.10, FP-04] named in the legend''',
     '''                           "marker": {"type": "none"}, "data_labels": {"series_name": True}})''',
     "The revenue goal is labelled on the plot again, where it can sit on a dot (FP-04)"),
    # item 5 (FP-05): paired charts' plots at least about 150 pt in print
    ("N243", "0H", W, '''PLOT_PAIRED = {"y": 0.11, "height": 0.73}''', '''PLOT_PAIRED = {"y": 0.11, "height": 0.50}''',
     "Paired charts' plots print well under 150 pt (FP-05)"),
    # item 7 (FP-08, FP-11): the date line on one line; the tuition what-if's note row across the figure columns
    ("N244", "0H", LO, "        date_line_one_line(ws, maxc, nrows, header)            # [v0.6.10, FP-08]", "        pass",
     "The Summary's date line wraps mid-phrase again (FP-08)"),
    ("N245", "0H", LO, '''            cell.value = v.replace(" | ", "\\n")''', "            pass",
     "A date line too wide for its row wraps mid-phrase instead of at its separator (FP-08)"),
    ("N246", "0H", LO, "        merge_note_row(ws, maxc, nrows)                         # [v0.6.10, FP-11]", "        pass",
     "The tuition what-if's 'not used' text wraps down one column again (FP-11)"),
    # item 8 (FP-09): the combined variation as a percentage with its meaning
    ("N247", "0H", W, '''                         DD.lab("shapes_variation", pct=f"{labels.xl(sv, 2) * 100:.0f}%")), last=last)''',
     '''                         DD.lab("shapes_variation", pct=f"{labels.xl(sv, 3):.3f}")), last=last)''',
     "About These Figures gives leadership the bare variation figure again (FP-09)"),
]

LAST_EXCEL_MUTANTS = [
    # item 2 (FP-02): the render prints each page of a multi-page section as its own titled sheet
    ("E216", "0H", LO, "        paginate_sections(sections, scales)", "        pass",
     "The render prints multi-page sections without a title on their later pages (FP-02)"),
    ("E217", "0H", LO, '''            ws.write_string(0, 0, continued_title(src.cell(1, 1).value), _xw_format(wb, cache, src.cell(1, 1)))''',
     "            pass", "The Overview's later page repeats its title without '(continued)' (FP-02)"),
    # item 3 (FP-03): the Charts notice when a plotted value leaves its axis
    ("E218", "0H", W, """            self.fx("Charts", 0, 3, f'IF(SUMPRODUCT(--({ck}={xs(labels.CHART_AXIS_OUT)}))>0,'""",
     """            self.fx("Charts", 0, 3, f'IF(SUMPRODUCT(--({ck}={xs(labels.CHART_AXIS_OUT)}))>9,'""",
     "The Charts sheet says nothing when a chart's axis cuts off a value after an edit (FP-03)"),
    # item 8 (FP-09): the live sentence prints the percentage
    ("E219", "0H", W, '''{"pct": 'TEXT(in_s,"0%")'}''', '''{"pct": 'TEXT(in_s,"0.000")'}''',
     "Excel prints the bare variation figure on About These Figures (FP-09)"),
]

RETARGETED_LAST = {
    "N225": ('''            return {"min": a["min"], "max": a["max"], "major_unit": a["step"],''',
             '''            return {"max": a["max"], "major_unit": a["step"],''',
             "the format argument moved to the next line (FP-01); same intent"),
    "N228": ("CHART_ROWS_TWO, CHART_ROWS_ONE = 19, 30", "CHART_ROWS_TWO, CHART_ROWS_ONE = 8, 30",
             "paired charts are 19 rows now (FP-05); same intent"),
    "E156": ('''                                    rich=(rich or {}).get("Overview"), clamp=illustrative):''',
             '''                                    rich=(rich or {}).get("Overview"), clamp=False):''',
             "the Overview is transcribed once per printed page now (FP-02); same intent"),
    "E211": ("                ws.set_row(r - 1, h)\n            _hide_rows(ws, ab, hid, ab_h)",
             "                ws.set_row(r - 1, 3)\n            _hide_rows(ws, ab, hid, ab_h)",
             "About is transcribed once per printed page now (FP-02); same intent"),
}
