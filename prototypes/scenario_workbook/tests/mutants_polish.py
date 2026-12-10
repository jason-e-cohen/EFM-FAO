"""Mutants of the polish pass (spec v0.6.7 section 0E; DECISIONS Dec 3 to Dec 8), for tests/mutation_check.py.

POLISH_MUTANTS (Python mode, IDs N176 on) and POLISH_EXCEL_MUTANTS (Excel mode, IDs E195 on) have the harness's
format: (id, source, file, old, new, description); `old` must occur exactly once in the file.

RETARGETED_POLISH: mutants of earlier passes whose target text the polish pass rewrote, retargeted with the same intent
(or, where 0E removed the feature, the nearest rule that replaced it, said in the note): id -> (old, new, note). The
harness applies them after the PD-1.1 retargets, to every list.
"""
W = "sw/workbook.py"
LO = "sw/lo.py"

POLISH_MUTANTS = [
    # item 1: labels once per printed page
    ("N176", "0E", W, '        t = labels.RESPONSE_LABEL + "."\n        if chances:',
     '        t = ""\n        if chances:', "Label lines leave out RESPONSE_LABEL (item 1)"),
    ("N177", "0E", W, "        elif assumption is None:\n            t += SEG_ASM",
     "        elif assumption is None:\n            pass",
     "Label lines never carry ASSUMPTION_LABEL for scenarios with a shift or lift (item 1)"),
    ("N178", "0E", W, '        v = any(getattr(s, k) not in (None, 0, 0.0) for s in self.run.scenarios for k in self.ASSUME_FIELDS)',
     '        v = False', "Python value of the live assumption clause always off (item 1)"),
    ("N179", "0E", LO, "            for g0, g1 in groups:\n                gc = ws.cell(r, g0, text)",
     "            for g0, g1 in groups[:0]:\n                gc = ws.cell(r, g0, text)",
     "A section printed across pages: no copy of the label line over the later pages' columns (item 1)"),
    # item 3: "--", bold runs, sub-headings
    ("N180", "0E", W, '    def s_subhead(self, text, n):', '    def s_subhead_unused(self, text, n):',
     "Section H sub-headings not merged: blank figure cells in a client table (item 3)"),
    # item 4: Summary
    ("N181", "0E", W, '        self.ct_hidden = [i for i, c in enumerate(cc) if c.startswith("cut_") and i not in keep]',
     '        self.ct_hidden = []', "Class-size table prints every band-cut column (item 4 F, N42)"),
    ("N182", "0E", W, '        m = self.cfg["score"]["measure"]\n        return m if m.strip().lower() == "score" else f"{m} score"',
     '        m = self.cfg["score"]["measure"]\n        return m', "Section C rows print the measure without 'score' (item 4 C)"),
    ("N183", "0E", W,
     '            if v == labels.UNDER_HALF:\n                v = labels.MORE_THAN.format(',
     '            if False:\n                v = labels.MORE_THAN.format(',
     "Under half an additional student: Python value is the bare note, not 'more than $X' (item 4 E)"),
    ("N184", "0E", W,
     '            "OK" if clip_v == 0 else f"{clip_v} group(s) across the scenarios where the yield floor or cap would bind")',
     '            "OK")', "Python Checks value never reports groups past the yield floor or cap (item 4 H)"),
    # item 2: Overview
    ("N185", "0E", W, 'DD.lab("key_term_range"), DD.lab("key_term_chance"), DD.lab("key_term_mean"), labels.DASH_LEGEND]',
     'DD.lab("key_term_range"), DD.lab("key_term_chance"), labels.DASH_LEGEND]',
     "Overview Key terms leave out the mean (item 2)"),
    # item 10: C7
    ("N186", "0E", "sw/config.py", "    if cap is not None and hi > float(cap):", "    if False:",
     "Python range check misses a high end above the cap (C7)"),
]

POLISH_EXCEL_MUTANTS = [
    # item 3: dash rules
    ("E195", "0E", W, '        self.q_row("IN-111", self._lv("discount_target"), "pct1", ref=True)',
     '        self.q_row("IN-111", self._lv("discount_target"), "pct1")',
     "A blank discount target shows empty in Excel, '--' in Python (item 3)"),
    # item 4 E: the incentive rules
    ("E196", "0E", W, '''        return f"{self.LV(s, 'bonus_usd')}<=0", ''', '''        return f"{self.LV(s, 'bonus_usd')}<-1E9", ''',
     "Excel guard: a scenario without an incentive prints its figures (item 4 E)"),
    ("E197", "0E", W, '            more = NAR.template_formula(labels.MORE_THAN, {"x": f\'"$"&TEXT(2*MAX(({mc}),-({mc})),"#,##0")\'})',
     '            more = NAR.template_formula(labels.MORE_THAN, {"x": f\'"$"&TEXT(MAX(({mc}),-({mc})),"#,##0")\'})',
     "'More than $X' uses the change in aid, not twice it (item 4 E)"),
    # item 4 C: band words
    ("E198", "0E", W, '''IF({k}=1,{c}&" or higher",''', '''IF({k}=2,{c}&" or higher",''',
     "Band text: the top band reads as a 'low-high' band (item 4 C)"),
    # item 4 F and H, R51-08: Checks rows
    ("E199", "0E", W, '            terms = [f"(MAX({R})>1E-9)+(MIN({R})<-1E-9)"',
     '            terms = [f"(MAX({R})>1E9)+(MIN({R})<-1E9)"', "Band-cut Checks row blind to a cut (N42)"),
    ("E200", "0E", W, '        lst = "&".join(f\'IF({cd},{"IF(" + "+".join(conds[:j]) + ">0,\\", \\",\\"\\")&" if j else ""}"{c}","")\'',
     '        lst = "&".join(f\'IF({cd},"","{c}")\'', "History Checks row names the wrong classes (R51-08)"),
    ("E201", "0E", W, '            formula=f"IF({bad}>0,{NC},SQRT(in_common_shock_sd^2+in_s_base^2))")',
     '            formula=f"SQRT(in_common_shock_sd^2+in_s_base^2)")',
     "Excel s gives an error value, not the message, when a past class has no admits (R51-08)"),
    # item 10: PD11-02, C7
    ("E202", "0E", W, '        x = f"({RLO}>{RHI})+({RLO}<{slo})+({RHI}>{shi})+({RHI}>{CAP})+({TGT}<{RLO})+({TGT}>{RHI})>0"',
     '        x = f"({RLO}>{RHI})+({RLO}<{slo})+({RHI}>{shi})+({RHI}>{CAP})+({TGT}<{RLO})>0"',
     "A range without the class target still prints its chances in Excel (PD11-02)"),
    ("E203", "0E", W, "                f'IF({RHI}>{CAPv},{xs(CFG_RANGE_CHECK_CAP)},'",
     "                f'IF({RHI}>{CAPv}+1000,{xs(CFG_RANGE_CHECK_CAP)},'", "Checks: a high end above the cap not flagged (C7)"),
    # item 1: the live assumption clause
    ("E204", "0E", W, '''                parts.append(f'IF({x}>0,{xs(" " + labels.ASSUMPTION_LABEL + ".")},"")')''',
     '''                parts.append(f'IF({x}>1000,{xs(" " + labels.ASSUMPTION_LABEL + ".")},"")')''',
     "Excel label lines drop ASSUMPTION_LABEL while scenarios set a shift (item 1)"),
]

RETARGETED_POLISH = {
    "E183": ('        self.s_fx(self.sr, 1, "in_shock_label", self.shock_txt, "mergew")',
             '        self.s_fx(self.sr, 1, xs(self.shock_txt), self.shock_txt, "mergew")',
             "0E item 1 removed the narratives' label list (and its dead formula); the mutant fixes the Notes on "
             "method copy of the variation label at build"),
    "E172": ('    ws.repeat_rows(op["label_row"], op["head_row"])', '    ws.repeat_rows(op["head_row"])',
             "the Overview's print titles are the label line through the heading row (item 2); the mutant repeats the "
             "heading row alone"),
    "E122": ("                        if c in held:            # R4-06",
             "                        if False:            # R4-06",
             "section F prints display copies; the printed held cells carry the hold text there (item 4 F)"),
    "E114": ("self.r0v + hi_i, cm + j)}-{ref(LEVERS, self.r0v + lo_i,",
             "self.r0v + lo_i, cm + j)}-{ref(LEVERS, self.r0v + hi_i,",
             "the What-If sheet is named by the LEVERS constant (N46)"),
    "N122": ("        self.printed.append((sec, rid, lab, kw or {}))\n        write(lab)", "        write(lab)",
             "printed entries carry the label's template values (item 4)"),
    "N138": ('                  ("Probability display", labels.LEGEND_PROB.format(under=labels.PROB_UNDER, '
             'over=labels.PROB_OVER)),', "",
             "0E moved the conventions to Key terms and Notes on method; the mutant drops the probability-display note"),
    "N139": ('DD.lab("key_term_range"), DD.lab("key_term_chance"), DD.lab("key_term_mean"), labels.DASH_LEGEND]',
             'DD.lab("key_term_range"), DD.lab("key_term_chance"), DD.lab("key_term_mean")]',
             "0E removed the chance chart's clamp note; the mutant drops the dash legend from Key terms (item 2)"),
    "N162": ("                self.q_case(DD.rid(rn), nm, fmt, k, guard=cmp_)",
             '                self.q_case(DD.rid(rn), nm, fmt, "middle", guard=cmp_)', "the rows carry a guard (item 4 E)"),
    "N173": ('        self.q_cref("OUT-012", "p_class_in_band", "prob", guard=self.range_guard)',
             '        self.q_cref("OUT-012", "p_class_in_band", "prob")',
             "PD11-01 removed numbers from the shared labels; the mutant drops the PD11-02 guard on the in-range row"),
    "E42": ('            clip.append(f"SUMPRODUCT(({A}>0)*', '            clip.append(f"0*SUMPRODUCT(({A}>0)*',
            "the clip count moved from section H to a Checks row (item 4 H)"),
    "E99": ('{c}&"-"&(INDEX(in_score_bands,{k}-1)-1))))\')', '{c}&"-"&(INDEX(in_score_bands,{k}+1)-1))))\')',
            "band text reads 'low-high' (item 4 C)"),
    "E115": ("        if shock:                                  # R51-01: a formula on the Inputs label cell (live)\n"
             "            t += ", "        if False:\n            t += ", "the label cell moved to Inputs (item 1)"),
    "E141": ('            last = 1 + max(len(self.S), 6)\n            v = self.write_note("Summary", self.sr, 0, self.sr, last, '
             'text, "labline")', '            last = 0\n            v = self.write_note("Summary", self.sr, 0, self.sr, '
             'last, text, "labline")', "the Summary header's label is the label line (item 1)"),
    "E159": ('formula=f"IF({bad}>0,{NC},SQRT(in_common_shock_sd^2+in_s_base^2))")',
             'formula=f"IF({bad}>0,{NC},SQRT(in_common_shock_sd^2))")', "s carries the R51-08 guard"),
    "E160": ("/{len(terms)}^2))\")", "/{len(terms)}))\")", "s_base carries the R51-08 guard"),
    "E164": ('(1-{ref("History", htr, self.hcol["yield"] + j)})/({ref("History", htr, self.hcol["admits"] + j)}',
             '(1-{ref("History", htr, self.hcol["yield"] + j)})/({ref("History", htr, self.hcol["apps"] + j)}',
             "admits are also read by the R51-08 guard; the mutant targets the s_base terms"),
}
