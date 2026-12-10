"""Mutants of the polish fix pass (spec v0.6.8 section 0F; DECISIONS Dec 9), for tests/mutation_check.py.

FIX_MUTANTS (Python mode, IDs N187 to N204, N213, N214) and FIX_EXCEL_MUTANTS (Excel mode, IDs E205 to E212) have
the harness's format: (id, source, file, old, new, description); `old` must occur exactly once in the file.

RETARGETED_FIX: mutants of earlier passes whose target text the fix pass rewrote, retargeted with the same intent (or
the nearest rule that replaced it, said in the note): id -> (old, new, note). The harness applies them after the polish
retargets, to every list. N180 is redesigned here (PP-14 (b)): it now leaves a sub-heading merged over A:B only, so
the blank-cell test (test 34) must catch the blank figure cells, where the earlier mutant crashed the build.
"""
W = "sw/workbook.py"
LO = "sw/lo.py"
NAR = "sw/narrative.py"
CFG = "sw/config.py"
MC = "tests/mutation_check.py"
CMP = "tests/compare_excel_saved.py"
BD = "docs/data_dictionary/build_dictionary.py"

FIX_MUTANTS = [
    # items 1 to 3: About These Figures, the Overview, the two conditional sentences
    ("N187", "0F", W, '        if pr:\n            fields = {"plo"', '        if pr and False:\n            fields = {"plo"',
     "The plausible-span sentence never prints, even when the config sets the span (PP-17)"),
    ("N188", "0F", W, "            if not lo <= sc.class_target <= hi:\n                vals.append(",
     "            if False:\n                vals.append(",
     "Python value of the class-target sentence always empty (PP-13)"),
    ("N189", "0F", W, "        if lows[k + 1] - 1 == b:", "        if False:",
     "A one-point band prints as 'b-b' in Python (PP-04)"),
    ("N201", "0F", W, "        ws.freeze_panes(hr + 1, 1)", "        ws.freeze_panes(hr, 1)",
     "The Overview freezes above its header row (N47)"),
    ("N204", "0F", W, '        if any(not getattr(sc, "description", None) for sc in self.S):', "        if True:",
     "About prints the dash legend though every scenario has a description (N47, PP-10)"),
    ("N202", "0F", W,
     'CONTRACT_TITLE = "Interface contract ranges (named ranges read by other tools), every case (not printed)"',
     'CONTRACT_TITLE = "Interface contract ranges (spec section 15 item 11), every case (not printed)"',
     "A client sheet cites the spec again (PP-12)"),
    # PP-20: the marker column and the members label
    ("N199", "0F", W, "                            self.copy_marker(self.sr, 2 + j, (src_r, 2 + c))",
     "                            self.copy_cell(self.sr, 2 + j, (src_r, 2 + c), fmts[c])",
     "The marker column prints '--' outside the marker's row (PP-20)"),
    ("N203", "0F", NAR, '        return f" ({v})" if v else ""', '        return ""',
     "Narratives leave out the segment's members label in Python (PP-20)"),
    # PP-14: the harness
    ("N190", "0F", MC, '    if code == "timeout":\n        return "timeout"', '    if code == "timeout":\n        return "caught"',
     "A timed-out mutant counts as caught (PP-14)"),
    ("N191", "0F", MC, '    return 1 if any(r["status"] in UNRESOLVED for r in results) else 0',
     '    return 1 if any(r["status"] == "survived" for r in results) else 0',
     "The harness exits 0 with timeouts unresolved (PP-14)"),
    ("N192", "0F", MC, '        if rr.get("mode") != full.get("mode"):\n            continue',
     '        if False:\n            continue', "A rerun of the other mode resolves a mutant (PP-14)"),
    # PP-02, PP-03
    ("N193", "0F", CFG, "    if str(v).strip().lower() != SMALL_CELL_SHOWN:", "    if False:",
     "A small-cell policy other than none is accepted though nothing suppresses (PP-02)"),
    ("N194", "0F", "sw/reproduce.py", "    check_small_cell_policy(cfg_raw)              # [v0.6.8, PP-02]",
     "    pass              # [v0.6.8, PP-02]", "Reproduce reads the fixture before refusing the policy (PP-02)"),
    ("N195", "0F", CMP, "            check_local_config_path(args.config_local)\n        except ConfigError as e:",
     "            pass\n        except ConfigError as e:",
     "The Excel comparison takes a local config inside the repository (PP-03)"),
    ("N196", "0F", CMP, '    elif log.get("config, local (merged over config)"):', "    elif False:",
     "The Excel comparison rebuilds without the local config RunLog names (PP-03)"),
    # the render's section layout
    ("N197", "0F", LO, "            for g0, g1 in [(3, c1)] + groups:", "            for g0, g1 in [(3, c1)]:",
     "A footnote prints over the first page's columns only (PP-07)"),
    ("N198", "0F", LO, "        dash_right(ws, maxc, nrows)", "        pass",
     "'--' left-aligned in the figure columns (PP-09)"),
    ("N200", "0F", LO, "                    if any(bd for _, bd in runs):", "                    if False:",
     "The render finds no bold run (PP-05, PP-06)"),
    # PP-11: the label review reads its own earlier sheet (found by the end-of-pass --since v3 run)
    ("N213", "0F", BD, '    lab = col("revised label", "new label", "label now")',
     '    lab = col("revised label", "new label")',
     "--review --since cannot read a sheet written by --since (v3 to v4) (PP-11)"),
    ("N214", "0F", BD, '        if not r or not r[0] or str(r[lab] or "") == "(dropped)":',
     "        if not r or not r[0]:", "A row reported as dropped is reported again (PP-11)"),
]

FIX_EXCEL_MUTANTS = [
    ("E205", "0F", W, "parts.append(f'IF(({tgt}<{slo})+({tgt}>{shi})>0,{sent}&\" \",\"\")')",
     "parts.append(f'IF(({tgt}<{slo})+({tgt}>{shi})>1,{sent}&\" \",\"\")')",
     "Excel class-target sentence blind to a target outside the range (PP-13)"),
    ("E206", "0F", W, "self.s_fx(r, c, f'{a1(*src)}&\"\"', \"\", \"t\")", "self.s_fx(r, c, f'{a1(*src)}&\"x\"', \"\", \"t\")",
     "Excel marker column not blank (PP-20)"),
    ("E207", "0F", W, 'IF(INDEX(in_score_bands,{k}-1)-1={c},{c}&"",', 'IF(INDEX(in_score_bands,{k}-1)-1={c}+1000,{c}&"",',
     "Excel one-point band prints 'b-b' (PP-04)"),
    ("E208", "0F", NAR, "        return f'IF({r}=\"\",\"\",{xs(\" (\")}&INDEX(in_seg_members,MATCH({r},in_seg_names,0))&{xs(\")\")})'",
     "        return '\"\"'", "Excel narratives leave out the members label (PP-20)"),
    ("E209", "0F", LO, "        rich = rich_map(xlsx)", "        rich = {}", "The render drops the bold runs (PP-05)"),
    ("E210", "0F", LO, 'PAGE_FOOTER = "&Cpage &P of &N"', 'PAGE_FOOTER = "&Cpage &P"',
     "About, Overview and Charts footers lose the page count (PP-19)"),
    ("E211", "0F", LO,
     "            ws.set_row(r, LINE_PT * size / 9.0 * lines_pt(t, cap - ind - 6, bold, size) + 2 if t.strip() else 3)",
     "            ws.set_row(r, 3)", "About's paragraphs print in thin rows (N47, PP-13)"),
    ("E212", "0F", LO, "        if isinstance(c3.value, str) and c3.value and not (c3.alignment is not None",
     "        if False and isinstance(c3.value, str) and c3.value and not (c3.alignment is not None",
     "A label merged across A:B runs into left-aligned text in column C (PP-08)"),
]

RETARGETED_FIX = {
    "N115": ("                if cell.value in (labels.HOLD_POSITION, labels.CT_NOT_APPLICABLE) or is_marker(cell.value):",
             "                if is_marker(cell.value):",
             "the marker text joined the hold texts kept on one line (PP-20)"),
    "N139": ('ws.merge_range(2, 0, 2, last, labels.DASH_LEGEND, self.f["foot"])',
             'ws.merge_range(2, 0, 2, last, "", self.f["foot"])',
             "the dash legend left Key terms (PP-10); the mutant drops it from the Overview line above the table"),
    "N185": ('DD.lab("key_term_chance"), DD.lab("key_term_mean")]', 'DD.lab("key_term_chance")]',
             "Key terms moved to About These Figures without the dash bullet (N47, PP-10)"),
    "E99": ('{c}&"-"&(INDEX(in_score_bands,{k}-1)-1)))))\')', '{c}&"-"&(INDEX(in_score_bands,{k}+1)-1)))))\')',
            "the band text carries the one-point branch (PP-04)"),
    "N180": ('self.ws["Summary"].merge_range(self.sr, 0, self.sr, 1 + n, text, self.f["hl"])',
             'self.ws["Summary"].merge_range(self.sr, 0, self.sr, 1, text, self.f["hl"])',
             "redesigned (PP-14 b): the sub-heading merged over A:B only, its figure cells left blank"),
}
