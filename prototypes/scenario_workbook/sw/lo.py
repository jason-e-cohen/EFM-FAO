"""LibreOffice helpers for the workbook tests and the Summary render (spec tests 3 and 10).

soffice is resolved from env var SOFFICE_PATH, then config/tools.yaml `soffice_path`, then `soffice` on PATH. Every
call uses a dedicated profile whose registrymodifications.xcu sets
/org.openoffice.Office.Calc/Formula/Load/OOXMLRecalcMode to 0 (always recalculate on load), so cached values in the
file are never trusted.
"""
import os
import shutil
import subprocess
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

XCU = """<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" \
xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse">\
<value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="ODFRecalcMode" oor:op="fuse">\
<value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="UseOpenCL" oor:op="fuse"><value>false</value>\
</prop></item>
<item oor:path="/org.openoffice.Setup/L10N"><prop oor:name="ooLocale" oor:op="fuse"><value>en-US</value></prop></item>
</oor:items>
"""


def soffice_path():
    p = os.environ.get("SOFFICE_PATH")
    if p:
        return p if os.path.exists(p) else None
    tools = os.path.join(ROOT, "config", "tools.yaml")
    if os.path.exists(tools):
        with open(tools) as f:
            p = (yaml.safe_load(f) or {}).get("soffice_path")
        if p and os.path.exists(p):
            return p
    return shutil.which("soffice")


def _tools():
    p = os.path.join(ROOT, "config", "tools.yaml")
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return yaml.safe_load(f) or {}


def acceptance_version():
    """R4-17: the LibreOffice version used for acceptance (config/tools.yaml libreoffice_acceptance_version)."""
    v = _tools().get("libreoffice_acceptance_version")
    return None if v is None else str(v)


def installed_version(exe=None):
    """The version soffice reports (for example '26.8.3.1'), or None."""
    import re
    exe = exe or soffice_path()
    if not exe:
        return None
    prof = make_profile()
    try:
        r = subprocess.run([exe, f"-env:UserInstallation=file://{prof}", "--headless", "--version"],
                           capture_output=True, text=True, timeout=120)
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    m = re.search(r"LibreOffice\s+([0-9][0-9.]*)", r.stdout or "")
    return m.group(1) if m else None


def make_profile(parent=None, recalc=True):
    """A fresh LibreOffice user profile with forced recalculation on load (recalc=False: never recalculate, used only
    to test that the desktop Excel check refuses an unrecalculated copy). Returns its directory."""
    d = tempfile.mkdtemp(prefix="sw_lo_profile_", dir=parent)
    os.makedirs(os.path.join(d, "user"), exist_ok=True)
    xcu = XCU if recalc else XCU.replace("<value>0</value></prop></item>", "<value>1</value></prop></item>", 2)
    with open(os.path.join(d, "user", "registrymodifications.xcu"), "w") as f:
        f.write(xcu)
    return d


def _convert(src, out_dir, target, profile=None, timeout=600):
    exe = soffice_path()
    if not exe:
        raise FileNotFoundError("soffice not found (SOFFICE_PATH, config/tools.yaml, PATH)")
    own = profile is None
    profile = profile or make_profile()
    try:
        os.makedirs(out_dir, exist_ok=True)
        cmd = [exe, f"-env:UserInstallation=file://{profile}", "--headless", "--norestore", "--nologo",
               "--convert-to", target, "--outdir", out_dir, src]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        stem = os.path.splitext(os.path.basename(src))[0]
        ext = target.split(":")[0]
        out = os.path.join(out_dir, f"{stem}.{ext}")
        if r.returncode != 0 or not os.path.exists(out):
            raise RuntimeError(f"soffice conversion failed ({r.returncode}): {r.stdout} {r.stderr}")
        return out
    finally:
        if own:
            shutil.rmtree(profile, ignore_errors=True)


def recalc(xlsx, out_dir, profile=None):
    """Open xlsx in LibreOffice with forced recalculation and save it as xlsx in out_dir. Returns the new path."""
    return _convert(xlsx, out_dir, "xlsx:Calc MS Excel 2007 XML", profile=profile)


# ---------------------------------------------------------------------------------------------------------------
# Summary render (spec test 10; Phase 4; Review_Phase4_Build.md R4-01, R4-02; Phase 4.2, Review_Phase4_FixPass.md
# section 7)
#
# Geometry in points. Text widths come from Arial's glyph widths (the Helvetica metrics, which Arial and Liberation
# Sans share), at the cell's font size and weight. A column of width w (Excel units: the default font's digit width,
# 7 px) is 7w + 5 px = col_pt(w) points. The render leaves PAD_PT for the cell margins and GAP_PT between a text and its
# neighbour, plus INDENT_PT per indent level; wrapped text takes LINE_PT per line (at 9 pt). Text in a figure column
# (C onward) never runs on into the next column: it wraps in its own cell (Phase 4.2). A landscape Letter page at the
# default margins (0.75 in each side) is PAGE_WIDTH_PT wide. Sections that fit at MIN_SCALE or larger print fit to one
# page width; wider sections print at MIN_SCALE and continue across pages, with columns A and B and the section's
# header row repeated, and their title and notes wrapped within A:B so a continued page shows them whole.

LINE_PT = 12.0
PAGE_WIDTH_PT = 684.0
MIN_SCALE = 0.75
MAX_PAGES_ACROSS = 3
PAD_PT = 3.0
GAP_PT = 4.0
INDENT_PT = 9.0
FIG_TEXT_PT = 72.0      # a figure column's text (notes, flags, statuses) wraps past about 16 characters
LO_PAD_PT = 2.8         # LibreOffice's own cell margins, left and right together: it wraps text at the width less these
SKIP_PREFIX = ("Working values", "Interface contract")     # not printed (R4-01; Phase 4.2: the contract ranges)

_ASCII = "".join(chr(c) for c in range(32, 127))
# Helvetica (= Arial) advance widths per 1000 em, for characters 32 to 126
_W_REG = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + \
    [278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
     667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278,
     556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334,
     584]
_W_BOLD = [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + \
    [333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
     667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333,
     611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389,
     584]
_AFM = {False: dict(zip(_ASCII, _W_REG)), True: dict(zip(_ASCII, _W_BOLD))}


def text_pt(t, bold=False, size=9.0):
    """Width of one line of text in points (Arial glyph widths; other characters at a digit's width)."""
    w = _AFM[bool(bold)]
    return sum(w.get(ch, 556) for ch in str(t)) * float(size) / 1000.0


def line_widths(t, cap, bold=False, size=9.0):
    """Widths of the lines a greedy word wrap at cap points makes (a word longer than a line is one line)."""
    sp = text_pt(" ", bold, size)
    out, cur = [], 0.0
    for word in str(t).split():
        n = text_pt(word, bold, size)
        if cur and cur + sp + n <= cap:
            cur += sp + n
        else:
            if cur:
                out.append(cur)
            cur = n
    out.append(cur)
    return out


def lines_pt(t, cap, bold=False, size=9.0):
    """Lines a word-wrapped text takes at cap points a line (a word longer than a line breaks)."""
    sp = text_pt(" ", bold, size)
    lines, cur = 1, 0.0
    cap = max(cap, 1.0)
    for word in str(t).split():
        n = text_pt(word, bold, size)
        if cur == 0:
            cur = n
        elif cur + sp + n <= cap:
            cur += sp + n
        else:
            lines += 1
            cur = n
        while cur > cap:
            lines += 1
            cur -= cap
    return lines


def font_of(cell):
    """(bold, size, indent points) of a cell."""
    bold = bool(cell.font is not None and cell.font.b)
    size = float(cell.font.sz) if cell.font is not None and cell.font.sz else 9.0
    ind = INDENT_PT * float(cell.alignment.indent or 0) if cell.alignment is not None else 0.0
    return bold, size, ind


def col_pt(w):
    return (7.0 * w + 5.0) * 0.75


def width_for_pt(pt):
    """The column width (Excel units) whose col_pt is pt."""
    return (pt / 0.75 - 5.0) / 7.0


def display_text(v, fmt):
    """The text a cell shows (approximately), for width decisions."""
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, bool):
        return str(v)
    x = float(v)
    f = fmt or "General"
    if f.startswith("[="):                      # a conditional section, '[=v]"text";rest' (the lowest score band)
        cond, _, rest = f.partition(";")
        try:
            if x == float(cond[2:cond.index("]")]):
                return cond[cond.index("]") + 1:].strip('"')
        except ValueError:
            pass
        f = rest or "General"
    try:
        if f.startswith("$"):
            return f"${x:,.0f}"
        if f == "#,##0.0":
            return f"{x:,.1f}"
        if f == "#,##0":
            return f"{x:,.0f}"
        if f.endswith("%"):
            nd = f.count("0") - 1
            return f"{100 * x:.{max(nd, 0)}f}%"
        if "E+" in f:
            return f"{x:.2E}"
        if f[0] == "0":
            nd = len(f.split(".")[1]) if "." in f else 0
            return f"{x:.{nd}f}"
    except (ValueError, IndexError):
        pass
    return f"{x:.10g}"


def is_title(c):
    """A section title cell (grey fill): it may run on across its row."""
    return bool(c.fill is not None and c.fill.fgColor is not None
                and str(c.fill.fgColor.rgb).upper().endswith("E8E8E8"))


def _is_labline(c):
    """[v0.6.7, item 1] The label line under a printed page's header (8-point grey text, sw/workbook.py "labline")."""
    f = c.font
    return bool(isinstance(c.value, str) and c.value and f is not None and f.sz and float(f.sz) == 8.0
                and f.color is not None and isinstance(f.color.rgb, str) and f.color.rgb.upper().endswith("404040"))


def is_footnote(c):
    """[v0.6.8, PP-07] A table's footnote (sw/workbook.py "foot": 8-point text, not bold, not the grey label line)."""
    f = c.font
    return bool(isinstance(c.value, str) and c.value and f is not None and f.sz and float(f.sz) == 8.0
                and not f.b and not _is_labline(c))


def _is_header(c):
    return bool(c.font is not None and c.font.b and c.border is not None and c.border.bottom is not None
                and c.border.bottom.style)


def _merged_at(ws):
    """{(row, col): (min_col, max_col)} for the top-left cell of each merged range; and the set of covered cells."""
    top, covered = {}, set()
    for m in ws.merged_cells.ranges:
        top[(m.min_row, m.min_col)] = (m.min_col, m.max_col)
        for r in range(m.min_row, m.max_row + 1):
            for c in range(m.min_col, m.max_col + 1):
                if (r, c) != (m.min_row, m.min_col):
                    covered.add((r, c))
    return top, covered


def merge_held(ws, maxc, nrows):
    """R4-06 in the PDF copy only: a run of two or more adjacent cells in a row that read labels.HOLD_POSITION is shown
    as one merged cell, so a held row stays one or two lines high. The workbook keeps the text in every cell (the
    contract ranges)."""
    from . import labels
    top, covered = _merged_at(ws)
    H = labels.HOLD_POSITION
    for r in range(2, nrows + 1):
        c = 3
        while c <= maxc:
            if ws.cell(r, c).value == H and (r, c) not in top and (r, c) not in covered:
                c1 = c
                while (c1 + 1 <= maxc and ws.cell(r, c1 + 1).value == H and (r, c1 + 1) not in top
                       and (r, c1 + 1) not in covered):
                    c1 += 1
                if c1 > c:
                    for k in range(c + 1, c1 + 1):
                        ws.cell(r, k).value = None
                    ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c1)
                c = c1 + 1
            else:
                c += 1


def held_runs(src_ws, header_row, r1, maxc):
    """Phase 4.2: runs of two or more adjacent figure columns (C onward) in which every table row below the header
    reads labels.HOLD_POSITION (the held median and percentile columns of a strip). [[c, ...], ...]"""
    from . import labels
    H = labels.HOLD_POSITION
    # [v0.6.7, N22] a footnote under the table (text in column A only, merged across) is not a table row
    rows = [r for r in range(header_row + 1, r1 + 1) if src_ws.cell(r, 1).value not in (None, "")
            and any(src_ws.cell(r, c).value not in (None, "") for c in range(3, maxc + 1))]
    if not rows:
        return []
    cols = [c for c in range(3, maxc + 1) if all(src_ws.cell(r, c).value == H for r in rows)]
    runs = []
    for c in cols:
        if runs and runs[-1][-1] == c - 1:
            runs[-1].append(c)
        else:
            runs.append([c])
    return [r for r in runs if len(r) >= 2]


def is_marker(v):
    """[v0.6.8] The growth-to-date marker text (labels.POOL_YTD_MARKER filled in)."""
    from . import labels
    pre = labels.POOL_YTD_MARKER.split("{")[0]
    post = labels.POOL_YTD_MARKER.split("}")[-1]
    return isinstance(v, str) and v.startswith(pre) and v.endswith(post)


def is_breakeven_note(v):
    """[v0.6.8, PP-08] A break-even note printed in place of a multiple."""
    from . import labels
    if not isinstance(v, str):
        return False
    pre = labels.POOL_BE_AT_MOST.split("{")[0]
    return v in (labels.POOL_BE_ANY, labels.POOL_BE_NOT_REACHED, labels.POOL_BE_ABOVE_GRID,
                 labels.POOL_BE_BELOW_GRID) or v.startswith(pre)


def two_line_pt(t, bold=False, size=9.0):
    """The narrowest width (points) at which a greedy word wrap of t takes at most two lines."""
    full = text_pt(t, bold, size)
    lo_, hi_ = max(text_pt(w, bold, size) for w in str(t).split()), full
    while hi_ - lo_ > 0.5:
        mid = (lo_ + hi_) / 2
        if len(line_widths(t, mid, bold, size)) <= 2:
            hi_ = mid
        else:
            lo_ = mid
    return hi_


def fit_columns(ws, maxc, nrows):
    """Narrow each column to its content (never wider than in the workbook): numbers at their formatted width, text that
    would wrap anyway capped at the workbook width (columns A and B) or FIG_TEXT_PT (figure columns), header words kept
    whole, the hold text on one line. Row 1 (the section title) and merged cells do not count."""
    from openpyxl.utils import get_column_letter
    from . import labels
    top, covered = _merged_at(ws)
    for c in range(1, maxc + 1):
        key = get_column_letter(c)
        w0 = ws.column_dimensions[key].width or 10
        need, texts, oneline = 0.0, [], 0.0
        for r in range(2, nrows + 1):
            if (r, c) in top or (r, c) in covered:
                continue
            cell = ws.cell(r, c)
            t = display_text(cell.value, cell.number_format)
            if not t:
                continue
            bold, size, ind = font_of(cell)
            if _is_header(cell):
                # headers wrap by word, in at most about four lines
                need = max([need] + [text_pt(x, True, size) for x in t.split()] + [text_pt(t, True, size) / 4.0])
            elif isinstance(cell.value, str):
                full = text_pt(t, bold, size) + ind
                if cell.value in (labels.HOLD_POSITION, labels.CT_NOT_APPLICABLE) or is_marker(cell.value):
                    # the hold text, the class-table status and [v0.6.8, PP-08] the growth-to-date marker stay on one
                    # line (P5-2), so the marker row is not three lines tall on every page of the table
                    texts.append(full)
                    oneline = max(oneline, full)
                elif is_breakeven_note(cell.value):
                    # [v0.6.8, PP-08] a break-even note wraps to at most two lines; [v0.6.9, PF-01] in any column,
                    # column B (the first figure column of a section copy) included
                    two = two_line_pt(t, bold, size) + ind
                    texts.append(two)
                    oneline = max(oneline, two)
                else:
                    texts.append(min(full, col_pt(w0) if c <= 2 else FIG_TEXT_PT))
                need = max([need] + [min(text_pt(x, bold, size) + ind, col_pt(w0)) for x in t.split()])
            else:
                need = max(need, text_pt(t, bold, size))                    # a number never wraps
        if texts:
            # labels (columns A and B) set the width their longer entries need (the 80th percentile; the rest wraps);
            # in a figure column the longest text sets it
            texts.sort()
            need = max(need, texts[int(0.8 * (len(texts) - 1))] if c <= 2 else texts[-1])
        if need == 0:
            continue
        w = width_for_pt(need + PAD_PT + GAP_PT)
        w = min(w0, max(6.0, w))
        if oneline:                                 # a one-line text may widen its column past the workbook width
            w = max(w, width_for_pt(oneline + PAD_PT + GAP_PT))
        ws.column_dimensions[key].width = round(w + 0.05, 1)


def settle_gaps(ws, maxc, nrows):
    """Phase 4.2 (section 7, colliding headers): a text whose right-hand neighbour also holds text must end at least
    GAP_PT short of its cell's edge on every line LibreOffice lays out (it wraps at the width less LO_PAD_PT, so a line
    can otherwise run to within a hair of the next cell's text). Widen the column until that holds."""
    from openpyxl.utils import get_column_letter
    top, covered = _merged_at(ws)
    for c in range(1, maxc):
        key = get_column_letter(c)
        for _ in range(6):
            w = ws.column_dimensions[key].width or 10
            worst = 0.0
            for r in range(2, nrows + 1):
                cell, nb = ws.cell(r, c), ws.cell(r, c + 1)
                if (r, c) in top or (r, c) in covered or (r, c + 1) in covered:
                    continue
                if not isinstance(cell.value, str) or not cell.value or not isinstance(nb.value, str) or not nb.value:
                    continue
                bold, size, ind = font_of(cell)
                cap = col_pt(w) - LO_PAD_PT - ind
                wrap = cell.alignment is not None and cell.alignment.wrap_text
                lw = line_widths(cell.value, cap, bold, size) if wrap else [text_pt(cell.value, bold, size)]
                over = max(x for x in lw if x <= cap) if any(x <= cap for x in lw) else 0.0
                if over > cap - GAP_PT:
                    worst = max(worst, over + LO_PAD_PT + GAP_PT + ind)
            if not worst:
                break
            ws.column_dimensions[key].width = round(width_for_pt(worst) + 0.1, 1)


def merge_label_ab(ws, nrows, header_row):
    """[v0.6.8, PP-08] A wrapped label in column A of a table row whose column B is empty is merged across A:B, so it
    wraps over both columns and its row is no taller than it needs (column B is the unit or case column, empty where
    it has nothing to say). Not where column C holds left-aligned text (Definitions, notes): there column B keeps the
    two texts apart."""
    top, covered = _merged_at(ws)
    for r in range(2, nrows + 1):
        a, b = ws.cell(r, 1), ws.cell(r, 2)
        if header_row and r <= header_row and not any(ws.cell(r, c).value not in (None, "") for c in range(3, 5)):
            continue                     # above the header only a labelled row with figures (pool growth to date)
        if (r, 1) in top or (r, 1) in covered or (r, 2) in covered or (r, 2) in top:
            continue
        if not isinstance(a.value, str) or not a.value or b.value not in (None, ""):
            continue
        c3 = ws.cell(r, 3)
        if isinstance(c3.value, str) and c3.value and not (c3.alignment is not None
                                                           and c3.alignment.horizontal == "right"):
            continue                     # left-aligned text in C: the empty column B is the gutter between the texts
        if (not (a.alignment is not None and a.alignment.wrap_text) or _is_header(a) or is_title(a)
                or _is_labline(a) or is_footnote(a)):
            continue
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)


def wrap_overflow(ws, maxc, nrows):
    """Wrap every text cell longer than its rendered width (merged cells: the merged width) and give its row a height
    that holds the lines (R4-02). Unwrapped text in column A may run on into an empty column B; text in a figure
    column wraps in its own cell (Phase 4.2)."""
    from copy import copy
    from openpyxl.utils import get_column_letter
    top, covered = _merged_at(ws)
    width = {c: ws.column_dimensions[get_column_letter(c)].width or 10 for c in range(1, maxc + 2)}
    for r in range(2, nrows + 1):
        need_h = 0.0
        for c in range(1, maxc + 1):
            if (r, c) in covered:
                continue
            cell = ws.cell(r, c)
            t = display_text(cell.value, cell.number_format)
            if not t or not isinstance(cell.value, str):
                continue
            c0, c1 = top.get((r, c), (c, c))
            if (r, c) not in top and not (cell.alignment is not None and cell.alignment.wrap_text) and c == 1:
                # column A may run on into an empty column B; a section title across its whole (empty) row
                last = maxc if is_title(cell) else 2
                while c1 + 1 <= last and ws.cell(r, c1 + 1).value in (None, "") and (r, c1 + 1) not in covered \
                        and (r, c1 + 1) not in top:
                    c1 += 1
            bold, size, ind = font_of(cell)
            cap = sum(col_pt(width[k]) for k in range(c0, c1 + 1)) - PAD_PT - GAP_PT - ind
            if text_pt(t, bold, size) > cap:
                al = copy(cell.alignment)
                al.wrap_text = True
                if not _is_header(cell):
                    al.vertical = "top"
                cell.alignment = al
            lines = 1
            if cell.alignment is not None and cell.alignment.wrap_text:
                lines = lines_pt(t, cap, bold, size)
            need_h = max(need_h, LINE_PT * size / 9.0 * lines)
        cur = ws.row_dimensions[r].height
        if not _is_header(ws.cell(r, 1)):
            # the lines the row's text takes at the rendered widths (the workbook's own heights assume its widths)
            ws.row_dimensions[r].height = max(LINE_PT, need_h)
        elif need_h > (cur or LINE_PT):
            ws.row_dimensions[r].height = need_h
        if need_h > LINE_PT and not _is_header(ws.cell(r, 1)):
            # a row with wrapped text reads top-aligned across (label and figures on the same line)
            for c in range(1, maxc + 1):
                cell = ws.cell(r, c)
                if (r, c) not in covered and cell.value is not None:
                    al = copy(cell.alignment)
                    al.vertical = "top"
                    cell.alignment = al


PAGE_HEIGHT_PT = 468.0      # landscape Letter, 8.5 in less the default 1 in top and bottom margins
ROW_PT = 12.75              # a row with no height set (Arial 9)
ORPHAN_SHARE = 0.2          # [v0.6.6, PD-1] a last page holding at most this share of a page is folded back


def section_height_pt(ws, nrows):
    """The printed height of rows 1 .. nrows at 100%, in points."""
    return sum((ws.row_dimensions[r].height or ROW_PT) for r in range(1, nrows + 1))


KEEP_SLACK = 0.06           # [v0.6.9, PF-05] a heading this close to a page's foot (share of the page) moves down too


def heading_rows(ws, first=None, last=None, maxc=None):
    """[v0.6.9, PF-05] The rows of a printed sheet that head the rows below them: a bold text in column A with nothing
    else in the row (Definitions' section letters, the Overview's sections, About's headings), from row `first` on,
    with something in the row below."""
    _, covered = _merged_at(ws)
    maxc = maxc or ws.max_column
    last = last or ws.max_row
    out = set()
    for r in range(first or 2, last):
        a = ws.cell(r, 1)
        if not (isinstance(a.value, str) and a.value.strip() and a.font is not None and a.font.b):
            continue
        if _is_header(a) or _is_labline(a) or is_footnote(a):
            continue
        if any(ws.cell(r, c).value not in (None, "") for c in range(2, maxc + 1) if (r, c) not in covered):
            continue
        if not any(ws.cell(r + 1, c).value not in (None, "") for c in range(1, maxc + 1)):
            continue
        out.add(r)
    return out


def title_rows(ws):
    """The rows (1-based) print_title_rows repeats on every page."""
    import re
    t = ws.print_title_rows
    if not t:
        return []
    nums = [int(x) for x in re.findall(r"\d+", str(t))]
    return list(range(nums[0], nums[-1] + 1))


def _row_h(ws, r, heights=None):
    if heights and r in heights:
        return heights[r]
    if ws.row_dimensions[r].hidden:                     # [v0.6.10, FP-02] a hidden row does not print
        return 0.0
    return ws.row_dimensions[r].height or ROW_PT


def page_last_rows(ws, nrows, scale, breaks=(), reps=None):
    """[v0.6.9, PF-05] The last row of each printed page as LibreOffice fills a page from the top: rows at their heights
    times the scale, the repeated rows at the top of every later page, a manual break after each row in breaks."""
    reps = title_rows(ws) if reps is None else reps
    rep_h = sum(_row_h(ws, r) for r in reps)
    cap = PAGE_HEIGHT_PT / scale
    ends, used = [], 0.0
    for r in range(1, nrows + 1):
        h = _row_h(ws, r)
        if used and used + h > cap:
            ends.append(r - 1)
            used = rep_h
        used += h
        if r in breaks and r < nrows:
            ends.append(r)
            used = rep_h
    return ends


def keep_headings(ws, nrows, scale, first=None, maxc=None, reps=None, heights=None):
    """[v0.6.9, PF-05] A heading never prints as a page's last row: where the page fill (page_last_rows) would leave a
    heading at the foot of a page, with its first row on the next page or within KEEP_SLACK of a page of the foot, the
    page breaks before it, so the heading moves to the next page with its first row. heights: row heights (1-based)
    that override the sheet's. Returns the rows after which a break goes (1-based, as an openpyxl Break id or an
    XlsxWriter h_pagebreak)."""
    heads = heading_rows(ws, first, nrows, maxc)
    reps = title_rows(ws) if reps is None else reps
    rep_h = sum(_row_h(ws, r, heights) for r in reps)
    cap = PAGE_HEIGHT_PT / scale
    slack = KEEP_SLACK * cap
    added, used = [], 0.0
    for r in range(1, nrows + 1):
        h = _row_h(ws, r, heights)
        if used and used + h > cap:
            used = rep_h
        if r in heads and used > rep_h and r < nrows and used + h + _row_h(ws, r + 1, heights) > cap - slack:
            added.append(r - 1)
            used = rep_h
        used += h
    return added


# [v0.6.10, FP-02, FP-10] Page sheets. A printed sheet that runs to more than one page is printed as one sheet per page:
# each shows its top rows (the title, the statement and the table's header row) and that page's rows, the other rows
# hidden; a section printed across pages also hides the other pages' columns. So every page starts with the section
# title, "(continued)" after the first page, and its statement at the left margin. Page ends come from the page model
# (page_last_rows' fill, with FILL of a page used, so LibreOffice's own fill never breaks earlier), never leave a heading
# as a page's last row and never cut a merged block.
FILL_FIT = 1.0               # a page sheet fitted to one page (LibreOffice shrinks it slightly if the model is short)
FILL_FIXED = 0.94            # a page sheet at a fixed scale (a section printed across pages)
XW_PAGE_HEIGHT_PT = 504.0    # an XlsxWriter sheet's printed height: landscape Letter less 0.75 in top and bottom


def continued_title(title):
    """The section title on a page after the first."""
    from . import dictionary as DD
    return DD.lab("continued_title", title=str(title).strip())


def band_ends(ws, nrows, scale, top_first, top_next, breaks=(), heads=(), no_end=(), heights=None,
              fill=FILL_FIT, page_h=PAGE_HEIGHT_PT, first_row=None):
    """[v0.6.10, FP-02] The last row of each page when every page is its own sheet: the first page shows rows 1 to its
    end (rows 1 .. first_row - 1 are its top rows, top_first points high); each later page shows the top rows
    (top_next points high) and the rows after the previous end. breaks: rows after which a page must end (keep_headings).
    A page never ends on a heading (heads) or inside a merged block (no_end: rows whose next row belongs to the same
    block). Returns the end rows of every page but the last."""
    cap = page_h / scale * fill
    first_row = first_row or 2
    h = {r: _row_h(ws, r, heights) for r in range(first_row, nrows + 1)}
    ends, start, used = [], first_row, top_first
    r = first_row
    while r <= nrows:
        if used + h[r] > cap and r > start:
            e = r - 1
            while e > start and (e in heads or e in no_end):
                e -= 1
            if e < start:
                e = r - 1
            ends.append(e)
            start, used, r = e + 1, top_next, e + 1
            continue
        used += h[r]
        if r in breaks and r < nrows:
            ends.append(r)
            start, used = r + 1, top_next
        r += 1
    return ends


def _merge_blocks(ws):
    """Rows whose next row belongs to the same vertical merge."""
    out = set()
    for m in ws.merged_cells.ranges:
        out.update(range(m.min_row, m.max_row))
    return out


def _vis_width(ws, cols):
    from openpyxl.utils import get_column_letter
    return sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in cols)


def _set_text_row(ws, r, text, c_last, cols):
    """Text across columns A..c_last of row r (merged, wrapped, top), its height from the visible width."""
    from copy import copy
    cell = ws.cell(r, 1)
    cell.value = text
    al = copy(cell.alignment)
    al.wrap_text, al.vertical, al.horizontal = True, "top", "left"
    cell.alignment = al
    if c_last > 1:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=c_last)
    bold, size, ind = font_of(cell)
    w = _vis_width(ws, cols) - PAD_PT - GAP_PT - ind
    ws.row_dimensions[r].height = LINE_PT * size / 9.0 * lines_pt(text, w, bold, size) + 2


def _unmerge_row(ws, r, c_from=1):
    for m in list(ws.merged_cells.ranges):
        if m.min_row == r == m.max_row and m.min_col >= c_from:
            ws.unmerge_cells(str(m))


def _group_sheet(ws, g, groups, top, nrows, maxc, title):
    """A copy of section sheet ws (printed across pages) for column group g: columns A, B and the group's columns
    shown, the others hidden; the title, and every text row copied over each page's columns (the statement, notes,
    footnotes), set from column A across the shown columns. Returns (sheet, rows left blank by the hidden columns)."""
    from copy import copy
    from openpyxl.utils import get_column_letter
    wb = ws.parent
    g0, g1 = groups[g]
    gs = wb.copy_worksheet(ws)
    shown = [1, 2] + list(range(g0, g1 + 1))
    for c in range(3, maxc + 1):
        if c not in shown:
            gs.column_dimensions[get_column_letter(c)].hidden = True
    _unmerge_row(gs, 1)
    for c in range(2, maxc + 1):
        gs.cell(1, c).value = None
    _set_text_row(gs, 1, title, g1, shown)
    blank = set()
    starts = [a for a, _ in groups]
    for r in range(2, nrows + 1):
        if any(gs.cell(r, c).value not in (None, "") for c in (1, 2)):
            continue
        texts = {c: gs.cell(r, c).value for c in starts if isinstance(gs.cell(r, c).value, str) and gs.cell(r, c).value}
        if g0 in texts:
            src = gs.cell(r, g0)
            text = texts[g0]
            a1 = gs.cell(r, 1)
            a1.font, a1.fill, a1.alignment = copy(src.font), copy(src.fill), copy(src.alignment)
            _unmerge_row(gs, r, 3)
            for c in range(3, maxc + 1):                   # the copies over the other pages' columns
                gs.cell(r, c).value = None
            _set_text_row(gs, r, text, g1, shown)
        elif r > top and not any(gs.cell(r, c).value not in (None, "") for c in shown):
            blank.add(r)
        elif r <= top and not any(gs.cell(r, c).value not in (None, "") for c in shown) and \
                any(gs.cell(r, c).value not in (None, "") for c in range(3, maxc + 1)):
            blank.add(r)                                   # a note shown over the first page's columns only
    return gs, blank


def _page_sheet_setup(ps, src, nrows, maxc, top, fixed_scale, header, footer):
    from openpyxl.utils import get_column_letter
    ps.print_area = f"A1:{get_column_letter(maxc)}{nrows}"
    from openpyxl.worksheet.pagebreak import ColBreak, RowBreak
    ps.print_title_rows = f"1:{top}"           # only if LibreOffice's fill breaks a page the model did not
    ps.print_title_cols = None
    ps.row_breaks, ps.col_breaks = RowBreak(), ColBreak()     # one page per sheet
    ps.page_setup.orientation = "landscape"
    ps.page_setup.paperSize = ps.PAPERSIZE_LETTER
    if fixed_scale:
        ps.sheet_properties.pageSetUpPr.fitToPage = False
        ps.page_setup.scale = fixed_scale
    else:
        ps.sheet_properties.pageSetUpPr.fitToPage = True
        ps.page_setup.fitToWidth, ps.page_setup.fitToHeight = 1, 1
    ps.oddHeader.center.text = header
    ps.oddFooter.center.text = footer


def paginate_sections(wb, scales):
    """[v0.6.10, FP-02, FP-10] Replace each section sheet of wb (from _section_copy) that prints on more than one page by
    one sheet per page, in reading order (across, then down): the first keeps the sheet's name, the others are named
    "<name>p<k>". scales: {sheet name: print scale} as _section_copy laid them out. Returns
    [(sheet name, title shown, first page of its section)]."""
    from openpyxl.utils import get_column_letter, range_boundaries
    plan = []
    for ws in list(wb.worksheets):
        pa = ws.print_area if isinstance(ws.print_area, str) else ws.print_area[0]
        _, _, maxc, nrows = range_boundaries(pa.split("!")[-1].replace("$", ""))
        title = str(ws.cell(1, 1).value or "")
        scale = scales.get(ws.title, 1.0)
        across = bool(ws.print_title_cols)
        reps = title_rows(ws)
        top = reps[-1] if reps else 1
        header, footer = ws.oddHeader.center.text, ws.oddFooter.center.text
        if across:
            cb = sorted(b.id for b in ws.col_breaks.brk)
            groups, g0 = [], 3
            for b in cb:
                groups.append((g0, b))
                g0 = b + 1
            groups.append((g0, maxc))
        else:
            groups = [(1, maxc)]
        breaks = {b.id for b in ws.row_breaks.brk}
        heads = heading_rows(ws, top + 1, nrows, maxc)
        no_end = _merge_blocks(ws)
        # the sheets of the first row of pages: one per column group
        if across:
            firsts = [_group_sheet(ws, g, groups, top, nrows, maxc, title if g == 0 else continued_title(title))
                      for g in range(len(groups))]
        else:
            firsts = [(ws, set())]
        # the model's row heights: the tallest over the groups; the top rows on the first and on later pages
        heights = {}
        for gs, blank in firsts:
            for r in range(1, nrows + 1):
                h = 0.0 if r in blank else _row_h(gs, r)
                heights[r] = max(heights.get(r, 0.0), h)
        top_first = max(sum(0.0 if r in blank else _row_h(gs, r) for r in range(1, top + 1)) for gs, blank in firsts)
        cont_h = []
        for gs, blank in firsts:
            bold, size, _ = font_of(gs.cell(1, 1))
            m1 = next((m for m in gs.merged_cells.ranges if m.min_row == 1 and m.min_col == 1), None)
            cols = range(1, (m1.max_col if m1 else maxc) + 1)
            w = sum(_vis_width(gs, [c]) for c in cols if not gs.column_dimensions[get_column_letter(c)].hidden)
            w -= PAD_PT + GAP_PT
            h1 = LINE_PT * size / 9.0 * lines_pt(continued_title(title), w, bold, size) + 2
            cont_h.append(max(h1, _row_h(gs, 1)) + sum(0.0 if r in blank else _row_h(gs, r) for r in range(2, top + 1)))
        top_next = max(cont_h)
        fixed = int(MIN_SCALE * 100) if across else None
        bend = lambda f: band_ends(ws, nrows, scale, top_first, top_next, breaks=breaks, heads=heads,  # noqa: E731
                                   no_end=no_end, heights=heights, fill=f, first_row=top + 1)
        ends = bend(FILL_FIXED if across else FILL_FIT)
        if ends and not across:
            # [v0.6.6, PD-1] a last page holding a sliver (ORPHAN_SHARE of a page or less) is folded back: the pages
            # are filled fuller, and LibreOffice prints each fitted to its page, so no smaller than MIN_SCALE
            last_h = sum(heights.get(r, 0.0) for r in range(ends[-1] + 1, nrows + 1))
            if last_h * scale <= ORPHAN_SHARE * PAGE_HEIGHT_PT:
                f = FILL_FIT
                while f <= scale / MIN_SCALE:
                    e2 = bend(f)
                    if len(e2) < len(ends):
                        ends = e2
                        break
                    f += 0.01
        if not ends and len(groups) == 1:
            plan.append((ws.title, title, True))
            continue
        bands = []
        s = top + 1
        for e in ends + [nrows]:
            bands.append((s, e))
            s = e + 1
        # every page's sheet copied from the untouched first-row sheets before any of them is changed
        sheet = {(b, g): (gs if b == 0 else wb.copy_worksheet(gs))
                 for b in range(len(bands)) for g, (gs, _) in enumerate(firsts)}
        pages = []
        for b, (s, e) in enumerate(bands):
            for g, (_, blank) in enumerate(firsts):
                ps = sheet[(b, g)]
                if b and not across:
                    ps.cell(1, 1).value = continued_title(title)
                    m1 = next((m for m in ps.merged_cells.ranges if m.min_row == 1 and m.min_col == 1), None)
                    if m1 is None:
                        fit_title(ps, maxc)
                    else:
                        bold, size, _ = font_of(ps.cell(1, 1))
                        w = _vis_width(ps, range(1, m1.max_col + 1)) - PAD_PT - GAP_PT
                        ps.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(ps.cell(1, 1).value, w, bold,
                                                                                    size) + 2
                elif b and across and g == 0:
                    _unmerge_row(ps, 1)
                    shown = [1, 2] + list(range(groups[0][0], groups[0][1] + 1))
                    _set_text_row(ps, 1, continued_title(title), groups[0][1], shown)
                for r in range(2, nrows + 1):
                    if r in blank or (r > top and not s <= r <= e):
                        ps.row_dimensions[r].hidden = True
                _page_sheet_setup(ps, ws, nrows, maxc, top, fixed, header, footer)
                pages.append((ps, str(ps.cell(1, 1).value)))
        # replace ws by its pages, in reading order
        idx = wb.worksheets.index(ws)
        name = ws.title
        keep = {id(p) for p, _ in pages}
        if id(ws) not in keep:
            wb.remove(ws)
        for p, _ in pages:
            wb._sheets.remove(p)
        for k, (p, shown_title) in enumerate(pages):
            p.title = name if k == 0 else f"{name}p{k + 1}"
            wb._sheets.insert(idx + k, p)
            plan.append((p.title, shown_title, k == 0))
    return plan


def page_setup(ws, maxc, header_row, nrows=None):
    """Fit to one page width when that leaves the scale at MIN_SCALE or above; otherwise print at MIN_SCALE across
    several pages with columns A:B repeated. The section's header row repeats on every page. [v0.6.6, PD-1] A section
    printed one page across whose last page would hold only a sliver (ORPHAN_SHARE or less of a page) is fitted to one
    page fewer, when that keeps the scale at MIN_SCALE or above. Returns (scale, pages across)."""
    import math
    from openpyxl.utils import get_column_letter
    total = sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(1, maxc + 1))
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    if header_row:
        ws.print_title_rows = f"{header_row}:{header_row}"
    fit = PAGE_WIDTH_PT / total
    if fit >= MIN_SCALE:
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        sc = min(1.0, fit)
        if nrows:
            pages = section_height_pt(ws, nrows) * sc / PAGE_HEIGHT_PT
            full = math.floor(pages)
            if full >= 1 and 0 < pages - full <= ORPHAN_SHARE and sc * full / pages >= MIN_SCALE:
                ws.page_setup.fitToHeight = full
                sc = sc * full / pages
        return sc, 1
    ws.sheet_properties.pageSetUpPr.fitToPage = False
    ws.page_setup.scale = int(MIN_SCALE * 100)
    ws.print_title_cols = "A:B"
    ws.page_setup.pageOrder = "overThenDown"
    ab = col_pt(ws.column_dimensions["A"].width or 10) + col_pt(ws.column_dimensions["B"].width or 10)
    rest = total - ab
    per_page = PAGE_WIDTH_PT / MIN_SCALE - ab
    return MIN_SCALE, max(1, math.ceil(rest / per_page))


def page_title(t, cap=100):
    """[v0.6.5, P5-2] A section title for the page header: whole when it is short; otherwise the question it opens with
    (up to its '?'), or its first words, so a long title is never cut mid-phrase."""
    t = t.strip()
    if len(t) <= cap:
        return t
    q = t.find("?")
    if 0 < q < cap:
        return t[:q + 1]
    cut = t[:cap].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + " ..."


def fit_heading_to_ab(ws, header_row, maxc=None):
    """A section printed across pages repeats columns A and B on every page. [v0.6.9, PF-03] Columns A:B carry the whole
    title, wrapped, so every page shows it whole and in order; the notes above the header row sit to the right, merged
    from column C across the first page's columns (the label line over each page's columns), so the first page shows
    them whole on a few lines."""
    from copy import copy
    from openpyxl.utils import get_column_letter
    last = (header_row or 2) - 1
    wcol = lambda c: col_pt(ws.column_dimensions[get_column_letter(c)].width or 10)  # noqa: E731
    ab = wcol(1) + wcol(2) - PAD_PT - GAP_PT
    # the first page's columns: A and B, then as many as fit at MIN_SCALE, with room to spare (LibreOffice draws columns
    # somewhat wider than these widths, so a merge sized to the full page can run past its edge)
    room, c1 = 0.85 * PAGE_WIDTH_PT / MIN_SCALE - wcol(1) - wcol(2), 2
    while c1 < (maxc or ws.max_column) and room - wcol(c1 + 1) >= 0:
        room -= wcol(c1 + 1)
        c1 += 1
    # [v0.6.7, item 1] the pages' columns, balanced: as many pages as the greedy fill needs, each about as wide, with
    # explicit breaks, so the label line is copied over each page's columns (the repeated columns A:B hold only the
    # title) and no page is left with a sliver that would make the copy many lines tall
    last_c = maxc or ws.max_column
    cap_w = 0.85 * PAGE_WIDTH_PT / MIN_SCALE - wcol(1) - wcol(2)
    n_pages, c, used = 1, 3, 0.0
    while c <= last_c:
        if used and used + wcol(c) > cap_w:
            n_pages, used = n_pages + 1, 0.0
        used += wcol(c)
        c += 1
    total_w = sum(wcol(x) for x in range(3, last_c + 1))
    bounds, cum, g0 = [], 0.0, 3
    for x in range(3, last_c + 1):
        mid = cum + wcol(x) / 2
        k = min(n_pages - 1, int(mid / (total_w / n_pages))) if total_w else 0
        if k > len(bounds) and x > g0:
            bounds.append((g0, x - 1))
            g0 = x
        cum += wcol(x)
    bounds.append((g0, last_c))
    c1 = bounds[0][1] if n_pages > 1 else c1
    groups = bounds[1:] if n_pages > 1 else []
    right = sum(wcol(x) for x in range(3, c1 + 1)) - PAD_PT - GAP_PT
    if groups:
        from openpyxl.worksheet.pagebreak import Break
        for _, g1 in [(3, c1)] + groups[:-1]:
            ws.col_breaks.append(Break(id=g1))
    for m in list(ws.merged_cells.ranges):
        if m.min_row <= last and m.min_col == 1:
            if m.max_col == 2 and any(ws.cell(m.min_row, c).value not in (None, "") for c in range(3, 5)):
                continue                                   # a labelled row with figures keeps its A:B label
            ws.unmerge_cells(str(m))
    for r in range(1, last + 1):
        cell = ws.cell(r, 1)
        if not isinstance(cell.value, str) or not cell.value:
            continue
        if any(ws.cell(r, c).value not in (None, "") for c in range(2, 4)):
            continue                                       # a labelled row with figures (pool growth to date)
        bold, size, _ = font_of(cell)
        text = cell.value
        if r == 1:
            # [v0.6.9, PF-03] the whole title in A:B, wrapped: columns A:B repeat on every page, so the title reads
            # whole and in order on the first page and on each continued page (the page header carries the date line)
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=2)
            al = copy(cell.alignment)
            al.wrap_text, al.vertical = True, "top"
            cell.alignment = al
            ws.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(text, ab, bold, size) + 2
            continue
        if c1 < 3:
            continue
        lab = _is_labline(cell)
        cell.value = None
        if lab:
            for g0, g1 in groups:
                gc = ws.cell(r, g0, text)
                gc.font, gc.fill = copy(cell.font), copy(cell.fill)
                gal = copy(cell.alignment)
                gal.wrap_text, gal.vertical = True, "top"
                gc.alignment = gal
                if g1 > g0:
                    ws.merge_cells(start_row=r, start_column=g0, end_row=r, end_column=g1)
        rc = ws.cell(r, 3, text)
        rc.font, rc.fill = copy(cell.font), copy(cell.fill)
        al = copy(cell.alignment)
        al.wrap_text, al.vertical = True, "top"
        rc.alignment = al
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=c1)
        narrow = min([right] + [sum(wcol(x) for x in range(g0, g1 + 1)) - PAD_PT - GAP_PT for g0, g1 in groups]
                     if lab else [right])
        ws.row_dimensions[r].height = LINE_PT * size / 9.0 * lines_pt(text, narrow, bold, size) + 2
    # [v0.6.8, PP-07] a footnote under the table (8-point text in column A, merged past column B) is copied over every
    # page's columns, like the label line: in columns A:B, which repeat, it would print cut on the later pages
    if c1 >= 3 and header_row:
        for m in list(ws.merged_cells.ranges):
            r = m.min_row
            cell = ws.cell(r, 1)
            if not (r > header_row and m.min_col == 1 and m.max_col > 2 and is_footnote(cell)):
                continue
            text = cell.value
            bold, size, _ = font_of(cell)
            ws.unmerge_cells(str(m))
            cell.value = None
            lines = 1
            for g0, g1 in [(3, c1)] + groups:
                gc = ws.cell(r, g0, text)
                gc.font, gc.fill = copy(cell.font), copy(cell.fill)
                gal = copy(cell.alignment)
                gal.wrap_text, gal.vertical = True, "top"
                gc.alignment = gal
                if g1 > g0:
                    ws.merge_cells(start_row=r, start_column=g0, end_row=r, end_column=g1)
                w = sum(wcol(x) for x in range(g0, g1 + 1)) - PAD_PT - GAP_PT
                lines = max(lines, lines_pt(text, w, bold, size))
            ws.row_dimensions[r].height = LINE_PT * size / 9.0 * lines + 2


def collapse_not_used(ws, maxc, nrows):
    """[v0.6.5, P5-2] Under the entering-class goal the three whole-JD-program rows read labels.NOT_USED in every figure
    column. Shown as one short line: the first row takes the label of the dictionary row jd_rows_collapsed and
    labels.NOT_USED_ENTERING, merged across the figure columns; the other rows are deleted. Returns the rows removed."""
    from copy import copy
    from . import dictionary as DD
    from . import labels
    removed = 0
    r = 2
    while r <= nrows - removed:
        def all_nu(rr):
            vals = [ws.cell(rr, c).value for c in range(3, maxc + 1)]
            vals = [v for v in vals if v not in (None, "")]
            return bool(vals) and all(v == labels.NOT_USED for v in vals)
        if not all_nu(r):
            r += 1
            continue
        k = r
        while k + 1 <= nrows - removed and all_nu(k + 1):
            k += 1
        ws.cell(r, 1).value = DD.lab("jd_rows_collapsed")
        for c in range(3, maxc + 1):
            ws.cell(r, c).value = None
        nu = ws.cell(r, 3)
        nu.value = labels.NOT_USED_ENTERING
        # [v0.6.9, PF-07] merged over the figure columns that carry a header only, left-aligned and wrapped, so the
        # text stays inside the table (right-aligned across the section's spare columns it ran past the right edge)
        hr = next((h for h in range(1, r) if _is_header(ws.cell(h, 1))), None)
        c_end = max([c for c in range(3, maxc + 1) if hr and ws.cell(hr, c).value not in (None, "")] or [maxc])
        al = copy(nu.alignment)
        al.horizontal, al.wrap_text, al.vertical, al.indent = "left", True, "top", 0
        nu.alignment = al
        if c_end > 3:
            ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=c_end)
        if k > r:
            n = k - r
            below = [m for m in ws.merged_cells.ranges if m.min_row > k]
            for m in below:
                ws.merged_cells.remove(m)
            ws.delete_rows(r + 1, n)                      # moves values and styles, not merged ranges
            for m in below:
                m.shift(row_shift=-n)
                ws.merged_cells.add(m)
            removed += n
        r += 1
    return removed


def merge_note_row(ws, maxc, nrows):
    """[v0.6.10, FP-11] A row whose only figure-column text is labels.NOT_USED_ENTERING or labels.CONTINUING_MOVES (the
    tuition what-if's continuing-student row) has that text merged over the figure columns that carry a header,
    left-aligned and wrapped, as collapse_not_used does (PF-07), so it does not wrap down one column."""
    from copy import copy
    from . import labels
    top, covered = _merged_at(ws)
    merged = covered | set(top)
    texts = (labels.NOT_USED_ENTERING, labels.CONTINUING_MOVES)
    for r in range(2, nrows + 1):
        cells = [c for c in range(3, maxc + 1) if ws.cell(r, c).value not in (None, "")]
        # a row already merged (the collapsed whole-JD row, PF-07) keeps the layout collapse_not_used gave it
        if len(cells) != 1 or ws.cell(r, cells[0]).value not in texts or (r, cells[0]) in merged:
            continue
        c0 = cells[0]
        hr = next((h for h in range(r - 1, 0, -1) if _is_header(ws.cell(h, 1))), None)
        if hr is None:
            continue
        c_end = max([c for c in range(c0, maxc + 1) if ws.cell(hr, c).value not in (None, "")] or [c0])
        nu = ws.cell(r, c0)
        al = copy(nu.alignment)
        al.horizontal, al.wrap_text, al.vertical = "left", True, "top"
        al.indent = 0
        nu.alignment = al
        if c_end > c0:
            ws.merge_cells(start_row=r, start_column=c0, end_row=r, end_column=c_end)


def date_line_one_line(ws, maxc, nrows, header=None):
    """[v0.6.10, FP-08] The date line under the Summary's title runs across its row (merged over the section's columns),
    so it prints on one line; where even that is too narrow it breaks at its separator, never mid-phrase."""
    from copy import copy
    from openpyxl.utils import get_column_letter
    from . import dictionary as DD
    pre = DD.lab("prepared_line", date="{d}").split("{d}")[0]
    _, covered = _merged_at(ws)
    for r in range(2, min(nrows, 4) + 1):
        cell = ws.cell(r, 1)
        v = cell.value
        if not (isinstance(v, str) and (v == header or v.startswith(pre))) or (r, 1) in covered:
            continue
        if any(ws.cell(r, c).value not in (None, "") for c in range(2, maxc + 1)):
            continue
        if maxc > 1:
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=maxc)
        bold, size, ind = font_of(cell)
        cap = sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(1, maxc + 1))
        cap -= PAD_PT + GAP_PT + ind
        al = copy(cell.alignment)
        al.vertical = "top"
        if text_pt(v, bold, size) > cap and " | " in v:
            cell.value = v.replace(" | ", "\n")
            al.wrap_text = True
            ws.row_dimensions[r].height = LINE_PT * size / 9.0 * (v.count(" | ") + 1) + 2
        cell.alignment = al


def pad_after_numbers(ws, maxc, nrows):
    """Phase 4.2 (section 7): in a figure column where a left-aligned text follows a number (a status after a count, a
    flag after a dollar figure, the hold text after a probability), every left-aligned text is indented one level, so
    none sits against the number to its left and the column reads aligned."""
    from copy import copy

    def is_num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    for c in range(4, maxc + 1):
        cells = [ws.cell(r, c) for r in range(2, nrows + 1)]
        texts = [x for x in cells if isinstance(x.value, str) and x.value and not _is_header(x)
                 and (x.alignment is None or x.alignment.horizontal in (None, "general", "left"))]
        if not any(is_num(ws.cell(x.row, c - 1).value) for x in texts):
            continue
        for x in texts:
            al = copy(x.alignment)
            if not al.indent:
                al.horizontal, al.indent = "left", 1          # an indent shows only on a left-aligned cell
                x.alignment = al


def dash_right(ws, maxc, nrows):
    """[v0.6.8, PP-09] In the printed copy "--" is right-aligned in every row, so it lines up with the figures; other
    text values keep their own (left) alignment. Columns C onward."""
    from copy import copy
    from . import labels
    for r in range(2, nrows + 1):
        for c in range(3, maxc + 1):
            cell = ws.cell(r, c)
            if cell.value == labels.DASH and not _is_header(cell):
                al = copy(cell.alignment)
                al.horizontal, al.indent = "right", 0
                cell.alignment = al
                nb = ws.cell(r, c + 1) if c < maxc else None
                if (nb is not None and isinstance(nb.value, str) and nb.value and nb.value != labels.DASH
                        and (nb.alignment is None or nb.alignment.horizontal in (None, "general", "left"))
                        and not (nb.alignment is not None and nb.alignment.indent)):
                    al = copy(nb.alignment)                 # a text after a right-aligned "--" is padded, as after a
                    al.horizontal, al.indent = "left", 1    # number (pad_after_numbers)
                    nb.alignment = al


def fit_title(ws, maxc):
    """Phase 4.2: the section title (row 1) merged across the section's columns and wrapped, so a title longer than the
    section (the Summary title on page 1) is not cut at the print area."""
    from copy import copy
    from openpyxl.utils import get_column_letter
    cell = ws.cell(1, 1)
    if not isinstance(cell.value, str) or (1, 1) in _merged_at(ws)[0]:
        return
    bold, size, _ = font_of(cell)
    cap = sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(1, maxc + 1))
    cap -= PAD_PT + GAP_PT
    ab = sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in (1, 2)) - PAD_PT - GAP_PT
    # Phase 5: a title without the grey fill (the workbook title) may run on only into column B, so it is merged
    # across the section once it is wider than A:B; a grey section title runs across its empty row
    if text_pt(cell.value, bold, size) <= (cap if is_title(cell) else ab):
        return
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=maxc)
    al = copy(cell.alignment)
    al.wrap_text, al.vertical = True, "top"
    cell.alignment = al
    ws.row_dimensions[1].height = LINE_PT * size / 9.0 * lines_pt(cell.value, cap, bold, size) + 2


def date_line_of(wb):
    """[v0.6.9, JL-7] The date line the build recorded on RunLog (row "date line"), for the printed page headers; ""
    when the workbook has none."""
    if "RunLog" not in wb.sheetnames:
        return ""
    ws = wb["RunLog"]
    for r in range(1, ws.max_row + 1):
        if ws.cell(r, 1).value == "date line":
            return str(ws.cell(r, 2).value or "")
    return ""


def _section_copy(src_ws, wb_out, shock_illustrative, rich=None, header=None):
    """Copy Summary (values and formats) into one sheet per section of wb_out. Each section is laid out on its own:
    columns narrowed to their content, overflowing text wrapped with row heights that hold it, the header row and (for
    wide sections) columns A:B repeated on every page, printed landscape at MIN_SCALE or larger (R4-01, R4-02). The
    sections titled with SKIP_PREFIX are left out. Probability cells (format 0%) show 'under 5%' and 'over 95%'
    while the shock label shows (illustrative or public; the workbook does this with conditional formats, which a values-only copy cannot
    carry). Phase 4.2: the title's grey fill runs across the section; adjacent held columns (every table row reads
    labels.HOLD_POSITION) collapse into one column headed labels.HELD_COLUMNS, so a held strip prints no wider than
    the unheld one. rich [v0.6.8, PP-05]: the Summary's bold runs by position (rich_map), written into the section
    cells once the layout is done. Returns [(sheet name, section title, scale, pages across)]."""
    from copy import copy
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.pagebreak import Break
    from . import labels
    rows = list(range(1, src_ws.max_row + 1))
    starts = [r for r in rows if (src_ws.cell(r, 1).fill is not None and src_ws.cell(r, 1).fill.fgColor is not None
                                  and str(src_ws.cell(r, 1).fill.fgColor.rgb).upper().endswith("E8E8E8"))]
    bounds = [1] + starts[1:] + [src_ws.max_row + 1]
    merges = [m for m in src_ws.merged_cells.ranges]
    layout = []
    for si in range(len(bounds) - 1):
        r0, r1 = bounds[si], bounds[si + 1] - 1
        title = src_ws.cell(bounds[si], 1).value or "Summary"
        if str(title).startswith(SKIP_PREFIX):
            continue
        ws = wb_out.create_sheet(f"S{si + 1:02d}")
        src_head = next((r for r in range(r0 + 1, r1 + 1) if _is_header(src_ws.cell(r, 1))), None)
        runs = held_runs(src_ws, src_head, r1, src_ws.max_column) if src_head else []
        drop = {c for run in runs for c in run[1:]}
        first = {run[0]: run for run in runs}
        cmap, k = {}, 0
        for c in range(1, src_ws.max_column + 2):
            if c in drop:
                continue
            k += 1
            cmap[c] = k
        maxc = 1
        header_row = None
        marks = {}
        for r in range(r0, r1 + 1):
            for c in range(1, src_ws.max_column + 1):
                if c in drop:
                    continue
                sc = src_ws.cell(r, c)
                if sc.value is None and not sc.has_style:
                    continue
                v = sc.value
                if c in first and r == src_head:
                    v = labels.HELD_COLUMNS
                clamped = False
                if (shock_illustrative and isinstance(v, (int, float)) and not isinstance(v, bool)
                        and sc.number_format == "0%"):
                    clamped = v < 0.05 or v > 0.95
                    v = labels.PROB_UNDER if v < 0.05 else labels.PROB_OVER if v > 0.95 else v
                dc = ws.cell(r - r0 + 1, cmap[c], v)
                if rich and (r, c) in rich and isinstance(v, str) and v == "".join(t for t, _ in rich[(r, c)]):
                    marks[id(dc)] = (dc, rich[(r, c)])
                if sc.has_style:
                    dc.font, dc.fill, dc.border = copy(sc.font), copy(sc.fill), copy(sc.border)
                    dc.alignment, dc.number_format = copy(sc.alignment), sc.number_format
                if clamped:
                    # the clamp text replaces a number: keep it right-aligned with the other percentages (Phase 4
                    # render review)
                    dc.alignment = Alignment(horizontal="right", vertical=dc.alignment.vertical)
                if sc.value not in (None, ""):
                    maxc = max(maxc, cmap[c])
            if header_row is None and r > r0 and _is_header(src_ws.cell(r, 1)):
                header_row = r - r0 + 1
            if src_ws.row_dimensions[r].height:
                ws.row_dimensions[r - r0 + 1].height = src_ws.row_dimensions[r].height
        for m in merges:
            if r0 <= m.min_row <= r1:
                c0 = next(cmap[c] for c in range(m.min_col, src_ws.max_column + 2) if c in cmap)
                c1 = max(cmap[c] for c in range(1, m.max_col + 1) if c in cmap)
                if c1 > c0 or m.max_row > m.min_row:
                    ws.merge_cells(start_row=m.min_row - r0 + 1, start_column=c0, end_row=m.max_row - r0 + 1,
                                   end_column=c1)
                maxc = max(maxc, c1)
        for key, dim in src_ws.column_dimensions.items():
            nd = ws.column_dimensions[key]
            nd.width, nd.min, nd.max = dim.width, dim.min, dim.max
        nrows = r1 - r0 + 1
        nrows -= collapse_not_used(ws, maxc, nrows)            # [v0.6.5, P5-2]
        merge_note_row(ws, maxc, nrows)                         # [v0.6.10, FP-11]
        _split_column_dims(ws, maxc, src_ws, cmap, first)
        pad_after_numbers(ws, maxc, nrows)
        dash_right(ws, maxc, nrows)                            # [v0.6.8, PP-09] before the widths are fitted
        merge_held(ws, maxc, nrows)
        fit_columns(ws, maxc, nrows)
        date_line_one_line(ws, maxc, nrows, header)            # [v0.6.10, FP-08]
        merge_label_ab(ws, nrows, header_row)
        wrap_overflow(ws, maxc, nrows)
        settle_gaps(ws, maxc, nrows)
        wrap_overflow(ws, maxc, nrows)
        ws.print_area = f"A1:{ws.cell(1, maxc).column_letter}{nrows}"
        scale, across = page_setup(ws, maxc, header_row, nrows)
        # [v0.6.7, item 1] the label line repeats with the header row on every page the section prints on
        lab_row = next((r for r in range(1, (header_row or min(nrows, 4)) + 1) if _is_labline(ws.cell(r, 1))), None)
        if lab_row:                               # a section without a table header repeats the label line alone
            ws.print_title_rows = f"{lab_row}:{header_row or lab_row}"
        if across > 1:
            fit_heading_to_ab(ws, header_row, maxc)
        else:
            fit_title(ws, maxc)
        # [v0.6.9, PF-05] no heading as a page's last row: page breaks before such a heading (a section fitted to
        # fewer pages to fold a sliver is unfolded first, so the breaks are not squeezed back onto the pages)
        brk = keep_headings(ws, nrows, scale, first=(header_row or 1) + 1, maxc=maxc)
        if brk and ws.sheet_properties.pageSetUpPr.fitToPage and ws.page_setup.fitToHeight:
            ws.page_setup.fitToHeight = 0
            tot = sum(col_pt(ws.column_dimensions[get_column_letter(c)].width or 10) for c in range(1, maxc + 1))
            scale = min(1.0, PAGE_WIDTH_PT / tot)
            brk = keep_headings(ws, nrows, scale, first=(header_row or 1) + 1, maxc=maxc)
        for b_ in brk:
            ws.row_breaks.append(Break(id=b_))
        ws.sw_scale = scale
        t1 = ws.cell(1, 1)
        for c in range(2, maxc + 1):                       # the title's grey fill across the section
            ws.cell(1, c).fill = copy(t1.fill)
        # [v0.6.9, JL-7] the page header carries the date line, not the section title again
        ws.oddHeader.center.text = page_title(str(title)) if header is None else header
        ws.oddFooter.center.text = "page &P of &N"
        _apply_rich(ws, marks)
        layout.append((ws.title, str(title), scale, across))
    return layout


def _split_column_dims(ws, maxc, src_ws=None, cmap=None, first=None):
    """Give each column up to maxc its own width entry (a copied range entry such as C:AO would otherwise be resized
    as one). With cmap (source column -> section column), widths come from the source columns; a collapsed held run
    (first: its first source column -> the run) takes the run's total width."""
    from openpyxl.utils import get_column_letter
    widths = {}
    dims = src_ws.column_dimensions if src_ws is not None else ws.column_dimensions
    for key, dim in list(dims.items()):
        lo_, hi_ = dim.min or 0, dim.max or 0
        for c in range(max(lo_, 1), hi_ + 1):
            widths[c] = dim.width
    inv = {v: k for k, v in (cmap or {}).items()}
    for c in range(1, maxc + 1):
        key = get_column_letter(c)
        sc = inv.get(c, c)
        w = widths.get(sc) or ws.column_dimensions[key].width or 10
        if first and sc in first:
            w = sum(widths.get(x) or 10 for x in first[sc])
        d = ws.column_dimensions[key]
        d.min, d.max, d.width = c, c, w


# ---------------------------------------------------------------------------------------------------------------
# Spec v0.6.4 section 0B (CP-4, CP-5): the PDF opens with the Overview and the charts, then the Summary sections. Without
# a PDF library the parts cannot be joined after conversion, so one XlsxWriter workbook carries them all: the Overview
# and the Charts sheet copied from the recalculated workbook (values and formats), the charts drawn again from the
# build's chart specification (sw/charts.py) on those values, and the Summary sections copied from the section
# workbook below. Summary and Distribution values sit in hidden sheets that the charts read; LibreOffice does not print
# hidden sheets.

def _rgb(color):
    if color is None or color.type != "rgb" or not isinstance(color.rgb, str):
        return None
    v = color.rgb[-6:]
    return None if color.rgb.upper() in ("00000000",) else "#" + v


def _xw_format(wb, cache, cell, num_format=None, align=None):
    """An XlsxWriter format equal to an openpyxl cell's font, fill, bottom border, alignment and number format."""
    f, fl, al, bd = cell.font, cell.fill, cell.alignment, cell.border
    d = {}
    if f is not None:
        d.update({"font_name": f.name or "Arial", "font_size": f.sz or 9, "bold": bool(f.b), "italic": bool(f.i),
                  "font_strikeout": bool(f.strike)})
        c = _rgb(f.color)
        if c and c.upper() != "#000000":
            d["font_color"] = c
    if fl is not None and fl.fill_type == "solid":
        c = _rgb(fl.fgColor)
        if c:
            d["bg_color"] = c
    if bd is not None and bd.bottom is not None and bd.bottom.style:
        d["bottom"] = 1
    if bd is not None and bd.top is not None and bd.top.style:          # [v0.6.7, N38] the rule above a block
        d["top"] = 1
    al = align or al
    if al is not None:
        if al.horizontal and al.horizontal != "general":
            d["align"] = {"centerContinuous": "center_across"}.get(al.horizontal, al.horizontal)
        if al.vertical:
            d["valign"] = {"center": "vcenter"}.get(al.vertical, al.vertical)
        if al.wrap_text:
            d["text_wrap"] = True
        if al.indent:
            d["indent"] = int(al.indent)
    nf = num_format if num_format is not None else cell.number_format
    if nf and nf != "General":
        d["num_format"] = nf
    key = tuple(sorted((k, str(v)) for k, v in d.items()))
    if key not in cache:
        cache[key] = wb.add_format(d)
    return cache[key]


def _col_widths(src_ws):
    from openpyxl.utils import column_index_from_string
    widths = {}
    for key, dim in src_ws.column_dimensions.items():
        lo_, hi_ = dim.min, dim.max
        if not lo_:
            lo_ = hi_ = column_index_from_string(key)
        for c in range(lo_, (hi_ or lo_) + 1):
            if dim.width:
                widths[c] = dim.width
    return widths


def _hidden_cols(src_ws):
    """The hidden columns (1-based) of an openpyxl sheet [v0.6.10, FP-02]."""
    from openpyxl.utils import column_index_from_string
    out = set()
    for key, dim in src_ws.column_dimensions.items():
        if dim.hidden:
            lo_, hi_ = dim.min or column_index_from_string(key), dim.max or column_index_from_string(key)
            out.update(range(lo_, hi_ + 1))
    return out


def _xw_pages(wb, cache, src, name, rows, cols, scale, top_first, top_next, next_rows, first_row, breaks=(),
              heads=(), heights=None, rich=None, clamp=False):
    """[v0.6.10, FP-02] An XlsxWriter copy of src (About These Figures, the Overview) per printed page: the first page
    rows 1 .. its end; each later page its title "(continued)", the rows in next_rows (the statement and the rows
    repeated with it) and its own rows, the others hidden. Returns [(sheet, hidden rows (1-based), first page?)]."""
    ends = band_ends(src, rows, scale, top_first, top_next, breaks=set(breaks), heads=set(heads),
                     no_end=_merge_blocks(src), heights=heights, page_h=XW_PAGE_HEIGHT_PT, first_row=first_row)
    out, s = [], first_row
    for b, e in enumerate(ends + [rows]):
        nm = name if b == 0 else f"{name} p{b + 1}"
        ws = _transcribe(src, wb, nm, cache, clamp=clamp, rows=rows, cols=cols, rich=rich)
        hid = set(range(e + 1, rows + 1))
        if b:
            hid |= {r for r in range(2, first_row) if r not in next_rows} | set(range(first_row, s))
            ws.write_string(0, 0, continued_title(src.cell(1, 1).value), _xw_format(wb, cache, src.cell(1, 1)))
        out.append((ws, hid, b == 0))
        s = e + 1
    return out


def _hide_rows(ws, src, hid, heights=None):
    for r in sorted(hid):
        h = (heights or {}).get(r) or src.row_dimensions[r].height or ROW_PT
        ws.set_row(r - 1, h, None, {"hidden": True})


def rich_map(xlsx):
    """[v0.6.7, N12; v0.6.8, PP-05, PP-06] Bold runs in the built workbook (labels with bold markup, written as rich
    strings), by position: {sheet: {(row, col): [(piece, bold)]}} (1-based). Keyed by cell, not by text, so a header
    that reads like a label does not pick up its runs; every render path (with or without an Overview) carries them."""
    import openpyxl
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    out = {}
    wb = openpyxl.load_workbook(xlsx, rich_text=True)
    for name in ("Summary", "Overview", "About These Figures"):
        if name not in wb.sheetnames:
            continue
        m = out.setdefault(name, {})
        for row in wb[name].iter_rows():
            for cell in row:
                v = cell.value
                if isinstance(v, CellRichText):
                    runs = [(b.text, bool(b.font is not None and b.font.b)) if isinstance(b, TextBlock) else (str(b), False)
                            for b in v]
                    runs = [(t, bd) for t, bd in runs if t]
                    if any(bd for _, bd in runs):
                        m[(cell.row, cell.column)] = runs
    return out


def _rich_text(runs):
    """An openpyxl rich string for [(piece, bold)], Arial 9."""
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    return CellRichText([TextBlock(InlineFont(rFont="Arial", sz=9, b=bool(b)), t) for t, b in runs])


def _apply_rich(ws, marks):
    """[v0.6.8, PP-05] Write the bold runs into a laid-out section sheet. marks: {id(cell): (cell, runs)}, recorded when
    the cell was copied (openpyxl moves the cell object itself when rows are deleted, so the mark follows it). A cell
    whose text no longer equals the runs' text (cut or moved by the layout) keeps its plain text."""
    for cell, runs in marks.values():
        if isinstance(cell.value, str) and cell.value == "".join(t for t, _ in runs):
            cell.value = _rich_text(runs)


def _runs_of(v, rich, r, c):
    """The bold runs for a transcribed cell: from an openpyxl rich string (the section workbook) or from the position
    map of the sheet (rich: {(row, col): runs}, the Overview and About These Figures). None when it has none."""
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    if isinstance(v, CellRichText):
        runs = [(b.text, bool(b.font is not None and b.font.b)) if isinstance(b, TextBlock) else (str(b), False)
                for b in v]
        runs = [(t, bd) for t, bd in runs if t]
        return runs if any(bd for _, bd in runs) else None
    if rich and (r, c) in rich and isinstance(v, str) and v == "".join(t for t, _ in rich[(r, c)]):
        return rich[(r, c)]
    return None


def _write_runs(wb, ws, cache, r, c, runs, fmt):
    """Write [(piece, bold)] as an XlsxWriter rich string (Arial 9) at (r, c), 0-based."""
    bfmt = cache.setdefault(("rich_bold",), wb.add_format({"bold": True, "font_name": "Arial", "font_size": 9}))
    pfmt = cache.setdefault(("rich_plain",), wb.add_format({"font_name": "Arial", "font_size": 9}))
    parts = []
    for t, b in runs:
        parts += [bfmt if b else pfmt, t]
    ws.write_rich_string(r, c, *parts, fmt)


def _transcribe(src_ws, wb, name, cache, clamp=False, rows=None, cols=None, values_only=False, rich=None):
    """Copy src_ws (openpyxl) into a new XlsxWriter sheet: values, formats, merges, widths and heights. clamp: show
    probability cells (format 0%) as 'under 5%' / 'over 95%' beyond those bounds, right-aligned (as _section_copy)."""
    from openpyxl.styles import Alignment
    from . import labels
    ws = wb.add_worksheet(name)
    r_max = rows or src_ws.max_row
    c_max = cols or src_ws.max_column
    merged = {}
    covered = set()
    if not values_only:
        for m in src_ws.merged_cells.ranges:
            if m.min_row > r_max:
                continue
            merged[(m.min_row, m.min_col)] = m
            for r in range(m.min_row, m.max_row + 1):
                for c in range(m.min_col, m.max_col + 1):
                    covered.add((r, c))
        hid_c = _hidden_cols(src_ws)
        for c, w in _col_widths(src_ws).items():
            if c <= c_max + 1:
                ws.set_column(c - 1, c - 1, w, None, {"hidden": True} if c in hid_c else {})
        for r in range(1, r_max + 1):
            h = src_ws.row_dimensions[r].height
            if src_ws.row_dimensions[r].hidden:            # [v0.6.10, FP-02] a page sheet's rows of other pages
                ws.set_row(r - 1, h or ROW_PT, None, {"hidden": True})
            elif h:
                ws.set_row(r - 1, h)
    for row in src_ws.iter_rows(min_row=1, max_row=r_max, max_col=c_max):
        for cell in row:
            r, c = cell.row, cell.column
            if (r, c) in covered and (r, c) not in merged:
                continue
            v = cell.value
            fmt = None
            if not values_only and cell.has_style:
                nf, al = None, None
                if (clamp and isinstance(v, (int, float)) and not isinstance(v, bool) and cell.number_format == "0%"
                        and (v < 0.05 or v > 0.95)):
                    v = labels.PROB_UNDER if v < 0.05 else labels.PROB_OVER
                    al = Alignment(horizontal="right", vertical=cell.alignment.vertical if cell.alignment else None)
                fmt = _xw_format(wb, cache, cell, nf, al)
            if (r, c) in merged:
                m = merged[(r, c)]
                if m.max_row > m.min_row or m.max_col > m.min_col:
                    runs = _runs_of(v, rich, r, c)
                    if v is not None and not isinstance(v, (str, int, float, bool)):
                        v = str(v)                                  # an openpyxl rich string without bold runs
                    ws.merge_range(m.min_row - 1, m.min_col - 1, m.max_row - 1, m.max_col - 1,
                                   "" if (v is None or runs) else v, fmt)
                    if runs and len(runs) > 1:                      # [v0.6.8, PP-05] bold runs in a merged cell
                        _write_runs(wb, ws, cache, r - 1, c - 1, runs, fmt)
                    elif runs:
                        ws.write_string(r - 1, c - 1, runs[0][0], fmt)
                    continue
            if v is None:
                if fmt is not None:
                    ws.write_blank(r - 1, c - 1, None, fmt)
            elif isinstance(v, bool):
                ws.write_boolean(r - 1, c - 1, v, fmt)
            elif isinstance(v, (int, float)):
                ws.write_number(r - 1, c - 1, v, fmt)
            elif _runs_of(v, rich, r, c):
                runs = _runs_of(v, rich, r, c)
                if len(runs) > 1:
                    _write_runs(wb, ws, cache, r - 1, c - 1, runs, fmt)
                else:                               # XlsxWriter needs two runs; one run is written as plain text
                    ws.write_string(r - 1, c - 1, runs[0][0], fmt)
            else:
                ws.write_string(r - 1, c - 1, str(v), fmt)
    return ws


def _header_text(t):
    return (t or "").replace("&", "&&")


def _page_from(src_ws, ws):
    """Carry an openpyxl section sheet's print setup to the XlsxWriter copy."""
    import re
    ws.set_landscape()
    ws.set_paper(1)
    pm = src_ws.page_margins
    ws.set_margins(left=pm.left, right=pm.right, top=pm.top, bottom=pm.bottom)
    if src_ws.print_area:
        pa = src_ws.print_area if isinstance(src_ws.print_area, str) else src_ws.print_area[0]
        ws.print_area(pa.split("!")[-1].replace("$", ""))
    if src_ws.print_title_rows:
        nums = [int(x) for x in re.findall(r"\d+", src_ws.print_title_rows)]
        ws.repeat_rows(nums[0] - 1, nums[-1] - 1)
    if src_ws.print_title_cols:
        ws.repeat_columns("A:B")
    if src_ws.col_breaks.brk:                       # [v0.6.7] a section printed across pages: its column breaks
        ws.set_v_pagebreaks([b.id for b in src_ws.col_breaks.brk])
    if src_ws.row_breaks.brk:                       # [v0.6.9, PF-05] breaks that keep a heading with its first row
        ws.set_h_pagebreaks([b.id for b in src_ws.row_breaks.brk])
    if src_ws.sheet_properties.pageSetUpPr is not None and src_ws.sheet_properties.pageSetUpPr.fitToPage:
        ws.fit_to_pages(src_ws.page_setup.fitToWidth or 1, src_ws.page_setup.fitToHeight or 0)
    elif src_ws.page_setup.scale:
        ws.set_print_scale(int(src_ws.page_setup.scale))
    if src_ws.page_setup.pageOrder == "overThenDown":
        ws.print_across()
    ws.set_header("&C" + _header_text(src_ws.oddHeader.center.text), {"margin": pm.header})
    ws.set_footer("&C" + (src_ws.oddFooter.center.text or ""), {"margin": pm.footer})


# [v0.6.8, PP-19] one footer on every page of the PDF: LibreOffice numbers the pages of all printed sheets in one
# sequence, so &P and &N count over the whole PDF
PAGE_FOOTER = "&Cpage &P of &N"


def _render_book(path, rc_wb, sections_wb, spec, illustrative, rich=None, header=""):
    """The combined render workbook: Overview, Charts, the Summary sections, then hidden value sheets."""
    import xlsxwriter
    from . import charts as CH
    wb = xlsxwriter.Workbook(path, {"strings_to_numbers": False, "strings_to_formulas": False,
                                    "strings_to_urls": False})
    cache = {}
    ov_rows, ov_cols = spec["overview_print_rows"], spec["overview_cols"]
    if spec.get("about_sheet") in rc_wb.sheetnames:        # [v0.6.8, N47] About These Figures, before the Overview
        ab = rc_wb[spec["about_sheet"]]
        ab_rows = spec["about_print_rows"]
        # the paragraphs are formulas: each row is fitted to its recalculated text (an empty sentence, such as the
        # class-target sentence with every target in range, takes a thin row)
        cap = sum(col_pt(w) for w in spec["overview_widths"]) - PAD_PT - GAP_PT
        ab_h = {}
        for r in spec.get("about_paras", []):
            cell = ab.cell(r + 1, 1)
            t = "" if cell.value is None else str(cell.value)
            bold, size, ind = font_of(cell)
            ab_h[r + 1] = LINE_PT * size / 9.0 * lines_pt(t, cap - ind - 6, bold, size) + 2 if t.strip() else 3
        # [v0.6.9, PF-05] no heading as a page's last row
        ab_sc = min(1.0, PAGE_WIDTH_PT / (cap + PAD_PT + GAP_PT))
        lr_ab = spec.get("about_print", {}).get("label_row", 1)
        ab_brk = keep_headings(ab, ab_rows, ab_sc, first=lr_ab + 2, maxc=ov_cols, reps=[lr_ab + 1], heights=ab_h)
        # [v0.6.10, FP-02] one sheet per printed page, each with the title (continued after the first) and statement
        th = lambda rows_: sum(_row_h(ab, r, ab_h) for r in rows_)  # noqa: E731
        for ws, hid, first in _xw_pages(wb, cache, ab, spec["about_sheet"], ab_rows, ov_cols, ab_sc,
                                        th(range(1, lr_ab + 2)), th([1, lr_ab + 1]), {lr_ab + 1}, lr_ab + 2,
                                        breaks=ab_brk, heads=heading_rows(ab, lr_ab + 2, ab_rows, ov_cols),
                                        heights=ab_h, rich=(rich or {}).get(spec["about_sheet"])):
            for c, w in enumerate(spec["overview_widths"]):
                ws.set_column(c, c, w)
            for r, h in ab_h.items():
                ws.set_row(r - 1, h)
            _hide_rows(ws, ab, hid, ab_h)
            ws.set_landscape()
            ws.set_paper(1)
            ws.fit_to_pages(1, 1)
            ws.repeat_rows(lr_ab)
            ws.print_area(0, 0, ab_rows - 1, ov_cols - 1)
            ws.set_header("&C" + _header_text(header))                 # [v0.6.9, JL-7]
            ws.set_footer(PAGE_FOOTER)
    op = spec["overview_print"]              # [v0.6.8, N47] the label line, legend and header repeated on each page
    ov = rc_wb["Overview"]
    # [v0.6.9, PF-05] no section heading as a page's last row
    ov_sc = min(1.0, PAGE_WIDTH_PT / sum(col_pt(w) for w in spec["overview_widths"]))
    reps = list(range(op["label_row"] + 1, op["head_row"] + 2))
    ov_brk = keep_headings(ov, ov_rows, ov_sc, first=op["head_row"] + 2, maxc=ov_cols, reps=reps)
    # [v0.6.10, FP-02] one sheet per printed page: the title (continued after the first), the statement, legend and
    # table header on each
    th = lambda rows_: sum(_row_h(ov, r) for r in rows_)  # noqa: E731
    for ws, hid, first in _xw_pages(wb, cache, ov, "Overview", ov_rows, ov_cols, ov_sc, th(range(1, op["head_row"] + 2)),
                                    th([1] + reps), set(reps), op["head_row"] + 2, breaks=ov_brk,
                                    heads=heading_rows(ov, op["head_row"] + 2, ov_rows, ov_cols),
                                    rich=(rich or {}).get("Overview"), clamp=illustrative):
        for c, w in enumerate(spec["overview_widths"]):  # the build's widths (LibreOffice saves its own units)
            ws.set_column(c, c, w)
        _hide_rows(ws, ov, hid)
        ws.set_landscape()
        ws.set_paper(1)
        ws.fit_to_pages(1, 1)
        ws.repeat_rows(op["label_row"], op["head_row"])
        ws.print_area(0, 0, ov_rows - 1, ov_cols - 1)
        ws.set_header("&C" + _header_text(header))
        ws.set_footer(PAGE_FOOTER)
    pr = spec["print"]
    ws = _transcribe(rc_wb["Charts"], wb, "Charts", cache)
    ws.set_column(0, pr["cols"] - 1, pr["col_width"])    # the build's widths, so the charts keep their size
    CH.draw(wb, ws, spec["inserts"])
    ws.set_landscape()
    ws.set_paper(1)
    ws.print_area(0, 0, pr["rows"] - 1, pr["cols"] - 1)
    ws.set_h_pagebreaks(pr["breaks"])
    ws.set_print_scale(pr["scale"])
    if pr.get("margins"):                                  # [v0.6.10, FP-05]
        ws.set_margins(**pr["margins"])
    ws.set_header("&C" + _header_text(header))
    ws.set_footer(PAGE_FOOTER)
    for sw_ in sections_wb.worksheets:
        ws = _transcribe(sw_, wb, sw_.title, cache)           # the section cells carry their own rich text
        _page_from(sw_, ws)
    for name in ("Summary", "Distribution"):              # the values the charts read; hidden, not printed
        ws = _transcribe(rc_wb[name], wb, name, cache, values_only=True)
        ws.hide()
    wb.close()


def render_summary_pdf(xlsx, out_dir, profile=None, keep_sections=None, keep_render=None):
    """Spec test 10: recalculate, copy Summary's values and formats into one page group per section, convert to PDF.
    A live build (one with an Overview sheet and a chart specification beside it) opens the PDF with the Overview and
    the charts (spec v0.6.4, CP-4 and CP-5). The workbook itself is unchanged. keep_sections: a path where the section
    workbook is saved, for test 10's layout checks; keep_render: a path for the combined render workbook. Returns the
    PDF path."""
    import openpyxl
    from . import charts as CH
    tmp = tempfile.mkdtemp(prefix="sw_pdf_")
    try:
        prof = profile or make_profile(tmp)
        rc = recalc(xlsx, os.path.join(tmp, "recalc"), profile=prof)
        wb = openpyxl.load_workbook(rc, data_only=True)
        (sh, coord), = list(wb.defined_names["in_shock_source"].destinations)
        # [v0.6.5, O37] the clamp applies whenever the label shows (illustrative or public)
        from . import labels as LB
        illustrative = LB.shock_on(wb[sh][coord.replace("$", "")].value)
        out = openpyxl.Workbook()
        out.remove(out.active)
        rich = rich_map(xlsx)
        header = date_line_of(wb)                                 # [v0.6.9, JL-7]
        layout = _section_copy(wb["Summary"], out, illustrative, rich=rich.get("Summary"), header=header)
        scales = {name: sc for name, _, sc, _ in layout}
        stem = os.path.splitext(os.path.basename(xlsx))[0]
        only = os.path.join(tmp, f"{stem}_Summary.xlsx")
        out.save(only)
        if keep_sections:
            shutil.copyfile(only, keep_sections)
        # [v0.6.10, FP-02, FP-10] a section that prints on more than one page: one sheet per page
        sections = openpyxl.load_workbook(only, rich_text=True)
        paginate_sections(sections, scales)
        paged = os.path.join(tmp, f"{stem}_Summary_pages.xlsx")
        sections.save(paged)
        spec = CH.load(xlsx)
        if spec is not None and "Overview" in wb.sheetnames:
            src = os.path.join(tmp, f"{stem}_render.xlsx")
            sections = openpyxl.load_workbook(paged, rich_text=True)
            _render_book(src, wb, sections, spec, illustrative, rich=rich, header=header)
            if keep_render:
                shutil.copyfile(src, keep_render)
            pdf = _convert(src, out_dir, "pdf:calc_pdf_Export", profile=prof)
            final = os.path.join(out_dir, f"{stem}_Summary.pdf")
            shutil.move(pdf, final)
            return final
        pdf = _convert(paged, out_dir, "pdf:calc_pdf_Export", profile=prof)
        final = os.path.join(out_dir, f"{stem}_Summary.pdf")
        shutil.move(pdf, final)
        return final
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
