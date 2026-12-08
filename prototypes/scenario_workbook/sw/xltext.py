"""Excel's limit on a quoted text piece in a formula (PD-1.1 item 1; DECISIONS Dec 6, PD1-XL).

Excel accepts at most 255 characters in one quoted text constant of a formula. A longer piece is not an error in the
file, but Excel for Mac rewrites the formula with `_xlfn._LONGTEXT` on save, which another Excel version may not read,
and LibreOffice accepts it silently. `split_long_text` is applied to every formula the generator writes
(`workbook.Book.fx` and the narrative cells): each quoted piece longer than LIMIT is cut into pieces of at most LIMIT
characters, preferring a cut after a space, and the pieces are joined with `&`. The joined pieces are wrapped in
parentheses unless the piece already sits between concatenation or argument separators, so the formula's value is
unchanged in every context (for example `x="..."` becomes `x=("..."&"...")`).

Length is counted on the text itself (a doubled quote counts once), in UTF-16 units, as Excel counts it.
"""

LIMIT = 255
MAX_FORMULA = 8192            # Excel's limit on a formula's length (checked by the test, not enforced here)

_SAFE_BEFORE = "(,&"
_SAFE_AFTER = "&),"


def u16(text):
    """Length in UTF-16 code units (Excel's character count)."""
    return len(text.encode("utf-16-le")) // 2


def literal(text):
    """Excel string literal for text (no length check)."""
    return '"' + text.replace('"', '""') + '"'


def chunks(text, limit=LIMIT):
    """Cut text into pieces of at most `limit` UTF-16 units, each cut after the last space that fits when there is
    one (the space stays at the end of the piece), else at the limit."""
    out = []
    while u16(text) > limit:
        k, used = 0, 0
        while k < len(text) and used + u16(text[k]) <= limit:
            used += u16(text[k])
            k += 1
        sp = text.rfind(" ", 0, k)
        cut = sp + 1 if sp > 0 else k
        out.append(text[:cut])
        text = text[cut:]
    out.append(text)
    return out


def _skip_quoted(f, i, q):
    """Index just past the quoted run starting at f[i] == q (a doubled q is an escaped q)."""
    j = i + 1
    while j < len(f):
        if f[j] == q:
            if j + 1 < len(f) and f[j + 1] == q:
                j += 2
                continue
            return j + 1
        j += 1
    raise ValueError(f"unterminated {q} in formula: {f[:80]}...")


def pieces(formula):
    """The text of every quoted piece of a formula, unescaped (sheet names in single quotes are skipped)."""
    out, i = [], 0
    while i < len(formula):
        ch = formula[i]
        if ch == '"':
            j = _skip_quoted(formula, i, '"')
            out.append(formula[i + 1:j - 1].replace('""', '"'))
            i = j
        elif ch == "'":
            i = _skip_quoted(formula, i, "'")
        else:
            i += 1
    return out


def longest_piece(formula):
    return max((u16(p) for p in pieces(formula)), default=0)


def split_long_text(formula, limit=LIMIT):
    """The formula with every quoted piece longer than `limit` split into joined pieces of at most `limit`."""
    if '"' not in formula:
        return formula
    out, i, brace, n = [], 0, 0, len(formula)
    while i < n:
        ch = formula[i]
        if ch == '"':
            j = _skip_quoted(formula, i, '"')
            text = formula[i + 1:j - 1].replace('""', '"')
            if u16(text) <= limit:
                out.append(formula[i:j])
            else:
                if brace:
                    raise ValueError("a text constant over the Excel limit inside an array constant cannot be split")
                joined = "&".join(literal(c) for c in chunks(text, limit))
                k = i - 1
                while k >= 0 and formula[k] == " ":
                    k -= 1
                m = j
                while m < n and formula[m] == " ":
                    m += 1
                before_ok = k < 0 or (k == 0 and formula[0] == "=") or formula[k] in _SAFE_BEFORE
                after_ok = m >= n or formula[m] in _SAFE_AFTER
                out.append(joined if before_ok and after_ok else "(" + joined + ")")
            i = j
        elif ch == "'":
            j = _skip_quoted(formula, i, "'")
            out.append(formula[i:j])
            i = j
        else:
            if ch == "{":
                brace += 1
            elif ch == "}":
                brace -= 1
            out.append(ch)
            i += 1
    return "".join(out)
