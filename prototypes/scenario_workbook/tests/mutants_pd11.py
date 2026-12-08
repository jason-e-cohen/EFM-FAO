"""Mutants of the PD-1.1 fix pass (spec v0.6.6 section 0D, "PD-1.1 fix pass"; DECISIONS Dec 6), for
tests/mutation_check.py.

PD11_MUTANTS (Python mode, IDs N164 to N175) and PD11_EXCEL_MUTANTS (Excel mode, IDs E189 to E194) have the harness's
format: (id, source, file, old, new, description); `old` must occur exactly once in the file.

RETARGETED_PD11: mutants of earlier passes whose target text PD-1.1 rewrote, retargeted with the same intent: id ->
(old, new, note). The harness applies them after the PD-1 retargets, to every list.
"""
W = "sw/workbook.py"
X = "sw/xltext.py"
SS = "prep/segment_shares.py"

PD11_MUTANTS = [
    # item 1: Excel's text limit (PD1-XL)
    ("N164", "PD1.1", X, "LIMIT = 255", "LIMIT = 1000",
     "Excel text limit raised: a quoted piece of up to 1,000 characters written whole (PD1-XL)"),
    ("N165", "PD1.1", X, '                out.append(joined if before_ok and after_ok else "(" + joined + ")")',
     "                out.append(joined)",
     "Split pieces never wrapped: a comparison with a long text would read its first piece only (PD1-XL)"),
    # item 2: C2
    ("N170", "PD1.1", "sw/config.py", "    if lo is None or hi is None:\n        return class_range(cfg)",
     "    if True:\n        return class_range(cfg)", "Every scenario reads class.range, not its own range (C2)"),
    ("N171", "PD1.1", "sw/build.py", "    if lo > hi:\n        raise ConfigError(f\"scenario {name!r}: class_range",
     "    if False:\n        raise ConfigError(f\"scenario {name!r}: class_range",
     "Scenario class_range with lo above hi accepted (C2)"),
    ("N172", "PD1.1", "sw/config.py", "    if not lo <= target <= hi:\n        return RANGE_CHECK_TARGET",
     "    if False:\n        return RANGE_CHECK_TARGET", "Range check misses a target outside the range (C2, PD1-03)"),
    ("N173", "PD1.1", W, "        if len(rs) == 1:", "        if True:",
     "Shared labels print one scenario's range when the ranges differ (C2)"),
    ("N175", "PD1.1", "sw/build.py", "        given = set(sp) & set(RANGE_FIELDS)", "        given = set()",
     "Scenario file sets class_range_lo directly, bypassing the [lo, hi] check (C2)"),
    # item 3: PD1-01
    ("N168", "PD1.1", SS, "            share = rest_seg / rest_cells", "            share = rest_seg / sh[(c, st)][1]",
     "Segment share over the state file's residency total, the PD-1 rule (PD1-01)"),
    ("N169", "PD1.1", SS, "            if abs(gap_pct) > GAP_WARN_PCT:", "            if False:",
     "No warning when the two files' residency totals differ by more than 2% (PD1-01)"),
    # item 4: PD1-02
    ("N166", "PD1.1", "sw/config.py", '    return unicodedata.normalize("NFC", p).casefold()', "    return p",
     "--config-local refusal compares paths case-sensitively (PD1-02)"),
    ("N167", "PD1.1", SS, '    return unicodedata.normalize("NFC", p).casefold()', "    return p",
     "Prep output refusal compares paths case-sensitively (PD1-02)"),
    # item 5: PD1-07
    ("N174", "PD1.1", W,
     '            v = (CONTINUING_NEGATIVE.format(usd=f"{labels.xl(c):,.0f}") if c is not None and c < 0 else "OK")',
     '            v = "OK"', "Python Checks value never warns of negative continuing revenue (PD1-07)"),
]

PD11_EXCEL_MUTANTS = [
    ("E189", "PD1.1", W,
     "        formula = XT.split_long_text(formula)          # PD-1.1 item 1: no quoted piece over Excel's 255 characters",
     "        formula = formula", "Formulas written with quoted pieces over 255 characters (PD1-XL)"),
    ("E190", "PD1.1", W,
     '        d["RLO"], d["RHI"] = self.LV(s, "class_range_lo"), self.LV(s, "class_range_hi")    # [PD-1.1, C2] per scenario',
     '        d["RLO"], d["RHI"] = "in_class_range_lo", "in_class_range_hi"',
     "Levers link: the chances read Inputs' range, not the scenario's Levers cells (C2)"),
    ("E191", "PD1.1", W, '"class_range_lo": "in_class_range_lo",', '"class_range_lo": "in_class_range_hi",',
     "Baseline's Levers low end reads the high end on Inputs (C2)"),
    ("E192", "PD1.1", W, "f'IF({RLO}>{RHI},{xs(CFG_RANGE_CHECK_ORDER)},", "f'IF({RLO}>{RHI}+1000,{xs(CFG_RANGE_CHECK_ORDER)},",
     "Checks: a range out of order not flagged (C2, PD1-03)"),
    ("E193", "PD1.1", W, "IF({self.cont_x(T)}<0,", "IF({self.cont_x(T)}<-1E+12,",
     "Checks: negative continuing revenue not flagged in Excel (PD1-07)"),
    ("E194", "PD1.1", W, 'CAP, RLO = self.LV(s, "class_cap"), self.LV(s, "class_range_lo")',
     'CAP, RLO = self.LV(s, "class_cap"), "in_class_range_lo"',
     "Pool strip P(class < lo) reads Inputs' range, not the scenario's (C2)"),
]

RETARGETED_PD11 = {
    "N157": ("        if fp == fr or fp.startswith(fr + os.sep):", "        if False:",
             "the refusal compares folded paths (PD1-02)"),
    "N158": ("        s_ = {st: band_share.get((coh, st, b), rest_share[(coh, st)]) for st in STAGES}",
             "        s_ = {st: rest_share[(coh, st)] for st in STAGES}", "the share without a band count (PD1-01)"),
    "E173": ('return f"NORMSDIST(({RHI}+0.5-{M})/{SDV})-NORMSDIST(({RLO}-0.5-{M})/{SDV})"',
             'return f"NORMSDIST(({RHI}+0.5-{M})/{SDV})-NORMSDIST(({RLO}+0.5-{M})/{SDV})"',
             "the range is the scenario's Levers cells (C2)"),
    "E174": ('return f"NORMSDIST(({RLO}-0.5-{M})/{SDV})"', 'return f"NORMSDIST(({RLO}+0.5-{M})/{SDV})"',
             "the range is the scenario's Levers cells (C2)"),
    "E175": ('(f"NORMSDIST(({d[\'RLO\']}-0.5-{M})/{SDV})", row["p_class_below_range"])',
             '(f"NORMSDIST(({d[\'RHI\']}-0.5-{M})/{SDV})", row["p_class_below_range"])',
             "the range is the scenario's Levers cells (C2)"),
    "E176": ('(f"NORMSDIST(({RLO}-0.5-{M})/SQRT(MAX({V},1E-300)))", row["p_class_below_range"])',
             '(f"NORMSDIST(({CAP}-0.5-{M})/SQRT(MAX({V},1E-300)))", row["p_class_below_range"])',
             "the range is the scenario's Levers cells (C2)"),
    "E177": ('(wrap(f"NORMSDIST(({d[\'RLO\']}-0.5-{cls})/SQRT(MAX({Vc},1E-300)))"), row_vals[3])',
             '(wrap(f"NORMSDIST(({d[\'RLO\']}+0.5-{cls})/SQRT(MAX({Vc},1E-300)))"), row_vals[3])',
             "the range is the scenario's Levers cells (C2)"),
    "E188": ('("&IF(({Mr}>={RLO})*\'', '("&IF(({Mr}>={RHI})*\'', "the range is the scenario's Levers cells (C2)"),
}
