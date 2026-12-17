"""Mutants of the final polish follow-up (spec v0.6.9 section 0G; DECISIONS Dec 10), for tests/mutation_check.py.

FINAL_MUTANTS (Python mode, IDs N215 onward) and FINAL_EXCEL_MUTANTS (Excel mode, IDs E213 onward) have the harness's
format: (id, source, file, old, new, description); `old` must occur exactly once in the file.

RETARGETED_FINAL: mutants of earlier passes whose target text this pass rewrote, retargeted with the same intent (or
the nearest rule that replaced it, said in the note): id -> (old, new, note). The harness applies them after the fix
pass's retargets, to every list.
"""
W = "sw/workbook.py"
LO = "sw/lo.py"
NAR = "sw/narrative.py"
CFG = "sw/config.py"
LB = "sw/labels.py"
MC = "tests/mutation_check.py"
REP = "sw/reproduce.py"
BLD = "sw/build.py"

FINAL_MUTANTS = [
    # item 2 (PF-02): no config key or code name in a Checks message
    ("N215", "0G", LB, '''CONTINUING_NEGATIVE = ("Continuing revenue is negative: the continuing students' awards exceed what they pay at this "''',
     '''CONTINUING_NEGATIVE = ("Continuing revenue is negative: continuing.awards_usd exceeds what they pay at this "''',
     "CK-053's message carries a config key again (PF-02)"),
    ("N216", "0G", W, '''{rb(labels.PROTECT_WORDS.get(ps, ps))}''', '''{rb(ps)}''',
     "CK-038's rebuild message prints the config value (PF-02)"),
    # item 4 (PF-04): --standing counts every defined mutant
    ("N217", "0G", MC, '''                out[i] = {"id": i, "status": "not run"}''', '''                pass''',
     "--standing leaves out a defined mutant that never ran (PF-04)"),
    # item 8 (PF-12): the reproduce path refuses an empty small-cell policy before the fixture
    ("N218", "0G", REP, "    check_small_cell_policy(cfg_raw, missing_ok=False)", "    check_small_cell_policy(cfg_raw)",
     "Reproduce reads the fixture before refusing a null small-cell policy (PF-12)"),
    # item 15 (JL-6): the scenario with no parent
    ("N219", "0G", NAR, '        return [root_text, ("awards_ignored", "ignored")]',
     '        return ["Baseline: no parent scenario.", ("awards_ignored", "ignored")]',
     "The scenario with no parent reads the old analyst text (JL-6)"),
    # item 3 (PF-01, PF-03, PF-06): the break-even note's two lines in any column; the wide title whole in A:B
    ("N220", "0G", LO, "                elif is_breakeven_note(cell.value):",
     "                elif c > 2 and is_breakeven_note(cell.value):",
     "The break-even note's two-line rule skips column B again (PF-01)"),
    ("N221", "0G", LO, '''            ws.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(text, ab, bold, size) + 2
            continue''',
     '''            cell.value = page_title(text, cap=45).replace(" ...", "")
            ws.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(text, ab, bold, size) + 2
            continue''',
     "A wide section's A:B carries only the title's opening words (PF-03)"),
    # item 5 (PF-05): no heading as a page's last row
    ("N222", "0G", LO, "        if r in heads and used > rep_h and r < nrows and used + h + _row_h(ws, r + 1, heights) > cap - slack:",
     "        if False:", "A heading may print as a page's last row (PF-05)"),
    # item 6 (PF-07): the collapsed whole-JD row inside the figure columns
    ("N223", "0G", LO, '        al.horizontal, al.wrap_text, al.vertical, al.indent = "left", True, "top", 0',
     '        al.horizontal, al.wrap_text, al.vertical, al.indent = "right", False, "bottom", 0',
     "'not used' prints right-aligned and unwrapped again (PF-07)"),
    ("N224", "0G", LO, '        c_end = max([c for c in range(3, maxc + 1) if hr and ws.cell(hr, c).value not in (None, "")] or [maxc])',
     "        c_end = maxc", "'not used' merges past the last figure column again (PF-07)"),
    # item 12 (JL-1): fitted axes, readable steps, chart size, the axis note
    ("N225", "0G", W, '            return {"min": a["min"], "max": a["max"], "major_unit": a["step"], "num_format": num_format,',
     '            return {"max": a["max"], "major_unit": a["step"], "num_format": num_format,',
     "A chart's value axis is not fitted at its low end (JL-1 a)"),
    ("N226", "0G", W, "AXIS_PAD, AXIS_STEPS_TARGET, AXIS_STEPS_MIN, AXIS_STEPS_MAX = 0.05, 6, 5, 8",
     "AXIS_PAD, AXIS_STEPS_TARGET, AXIS_STEPS_MIN, AXIS_STEPS_MAX = 0.5, 6, 5, 8",
     "The fitted axis leaves too much empty room (JL-1 a)"),
    ("N227", "0G", W, "AXIS_PAD, AXIS_STEPS_TARGET, AXIS_STEPS_MIN, AXIS_STEPS_MAX = 0.05, 6, 5, 8",
     "AXIS_PAD, AXIS_STEPS_TARGET, AXIS_STEPS_MIN, AXIS_STEPS_MAX = 0.05, 3, 2, 3",
     "Too few gridline steps on a fitted axis (JL-1 a)"),
    ("N228", "0G", W, "CHART_ROWS_TWO, CHART_ROWS_ONE = 14, 30", "CHART_ROWS_TWO, CHART_ROWS_ONE = 8, 30",
     "Charts printed too small to read (JL-1 c)"),
    ("N229", "0G", W, '            if fitted and k in self.chart_axes and self.chart_axes[k]["min"] != 0:', "            if False:",
     "A chart whose axis leaves zero does not say so (JL-1 a)"),
    # item 13 (JL-2): the statement
    ("N230", "0G", W, '            t += " " + DD.lab("stmt_chances")', "            pass",
     "The statement drops its chances part where chances print (JL-2)"),
    # item 14 (JL-3, JL-4, JL-7): the date line
    ("N231", "0G", W, '            t = DD.lab("ytd_line", prepared=t, date=words(a))', "            pass",
     "The date line drops the applications-to-date date (JL-4)"),
    ("N232", "0G", W, '        self.ws[sheet].set_header("&C" + self.date_line().replace("&", "&&"))',
     '        self.ws[sheet].set_header("&C" + sheet)', "The page header repeats the page title (JL-7)"),
    ("N233", "0G", W, '''            t = DD.lab("ytd_line", prepared=t, date=words(a))
        return t''', '''            t = DD.lab("ytd_line", prepared=t, date=words(a))
        return t + " Build " + str(self.run.meta.get("build_id"))''',
     "The build id prints on client pages again (JL-3)"),
]

FINAL_EXCEL_MUTANTS = [
    # item 8 (PF-13): an empty members label prints "" in Excel as in Python
    ("E213", "0G", NAR, '''        return f'IF({r}="","",IF({m}="","",{xs(" (")}&{m}&{xs(")")}))\'''',
     '''        return f'IF({r}="","",{xs(" (")}&{m}&{xs(")")})\'''',
     "Excel prints ' ()' for an empty members label (PF-13)"),
    # item 9: a What-If class target above the cap is flagged on Checks
    ("E214", "0G", W, '''f'IF({self.LV(s, "class_target")}<={self.LV(s, "class_cap")},"OK","class target above the cap")',''',
     '''f'IF({self.LV(s, "class_target")}<={self.LV(s, "class_cap")}+1000,"OK","class target above the cap")',''',
     "Checks misses a What-If class target above the cap (0G item 9)"),
    # item 12 (JL-1 d): a plotted value outside its fixed axis is flagged
    ("E215", "0G", W, """                f'IF(({lo_x}<{ax["min"]!r})+({hi_x}>{ax["max"]!r})>0,{xs(labels.CHART_AXIS_OUT)},"OK")',""",
     """                f'IF(({lo_x}<{ax["min"]!r})+({hi_x}>{ax["max"]!r})>9,{xs(labels.CHART_AXIS_OUT)},"OK")',""",
     "Checks misses a plotted value outside its chart's axis after a What-If edit (JL-1 d)"),
]

RETARGETED_FINAL = {
    "N194": ("    check_small_cell_policy(cfg_raw, missing_ok=False)", "    pass",
             "the call now also refuses a null policy (PF-12)"),
    "E59": ("""f'IF(in_protect_segment={xs(ps)},"OK",{rb(labels.PROTECT_WORDS.get(ps, ps))})'""", """f'"OK"'""",
            "the rebuild message gives the protection in words (PF-02)"),
    "E208": ("""        return f'IF({r}="","",IF({m}="","",{xs(" (")}&{m}&{xs(")")}))'""", """        return '""'""",
             "an empty members label is caught inside the formula now (PF-13)"),
    "N21": ('        return [root_text, ("awards_ignored", "ignored")]', '        return [root_text]',
            "the parent-scenario text is the dictionary's now (JL-6)"),
    "N204": ('        if any(not getattr(sc, "description", None) and self.run.parents[sc.name] is not None '
             'for sc in self.S):', "        if True:",
             "the legend's condition now leaves out the scenario with no parent, which has product text (JL-6)"),
    # [0G] earlier mutants whose text the statement and chart edits rewrote
    "N176": ('        t = DD.lab("stmt_response")\n        if chances:', '        t = ""\n        if chances:',
             "the statement replaced the label line (JL-2); the mutant drops its response part"),
    "N139": ('ws.merge_range(lr + 1, 0, lr + 1, last, labels.DASH_LEGEND, self.f["foot"])',
             'ws.merge_range(lr + 1, 0, lr + 1, last, "", self.f["foot"])',
             "the Overview's legend row moved below the statement (JL-2, JL-4)"),
    "E146": ('[(ref("Summary", rm, 2 + i) if i == j else "NA()"', '[(ref("Summary", rm + 1, 2 + i) if i == j else "NA()"',
             "the dots read one row per scenario now (JL-1 b); the mutant draws the next Summary row"),
    "E147": ('"y_error_bars": {"type": "custom", "plus_values": plus, "minus_values": minus,',
             '"y_error_bars": {"type": "custom", "plus_values": minus, "minus_values": plus,',
             "the error bars sit on each scenario's own dot series (JL-1 b); swapped"),
    "E204": ("""                parts.append(f'IF({x}>0,{xs(part)},"")')""",
             """                parts.append(f'IF({x}>1000,{xs(part)},"")')""",
             "the live What-If part is the statement's plain words now (JL-2)"),
    "N136": ("            ws.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(text, ab, bold, size) + 2",
             "            ws.row_dimensions[1].height = LINE_PT + 2",
             "the wide title is whole in A:B now (PF-03); the mutant gives it one line's height, so it prints cut"),
    "E211": ("            ws.set_row(r, ab_h[r + 1])", "            ws.set_row(r, 3)",
             "About's row heights are kept for the page model now (PF-05); same intent"),
}
