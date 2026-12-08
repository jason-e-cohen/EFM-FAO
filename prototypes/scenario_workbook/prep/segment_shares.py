"""Segment cells from client state counts (spec v0.6.6 section 0D, BR-8; methodology Appendix F item 29).

Data preparation, outside `sw/`. It reads client files only by path argument and writes only outside the repository: an
output path inside the repository is refused, so nothing taken from a client's files can be committed by mistake.

    ../../.venv/bin/python prep/segment_shares.py --cells CELLS.csv --states STATES.csv --segment target_states \\
        --members NY,PA --in-state VA --out ~/client_data/<client>/<date>_prep/cells_segmented.csv \\
        [--band-counts BAND.csv]

Inputs
  --cells   cell history in the workbook's long format (sw/cells.py COLUMNS), segment column blank
  --states  state counts, long format: cohort, stage, state, count; stage is applications, admits or enrolled; the
            state is the two-letter code of the state of permanent residency. A row with a blank state (or NONE,
            UNKNOWN) counts applicants with no state: they are not reassigned and enter neither side of a share
  --band-counts (optional) segment counts by score band: cohort, stage, score_lo, count (score_lo blank = unscored);
            where given they replace the state share band by band

Rule (per history cohort and stage; PD-1.1, PD1-01)
  The state file's segment count (the segment-member states' count) is allocated across the residency's cells in
  proportion to each cell's count: share = segment count / (the cell file's total for the residency), so the segment
  cells add up to the state file's segment count. The residency is out of state (every state not in --in-state) or in
  state (--in-state), from --residency. Each cell of that residency splits into a segment cell (count x share) and a
  non-segment cell (count x (1 - share)) at each stage; both carry the cell's award. The same share applies in every
  score band and GPA class. A band-level count, where supplied, gives that band its own share: band count / the
  residency cells' total in that band and stage; the rest of the state file's segment count is then allocated across
  the bands without a band count in the same way. Fractional counts are allowed.

Residency totals. The cell file's residency total and the state file's (every state in the residency; rows with no
state excluded) can differ, for example when the cells count applicants with no state. The allocation does not depend on
the state file's residency total, so applicants with no state stay in the non-segment cells; the summary reports the gap
between the two totals for each cohort and stage, and a warning when it exceeds GAP_WARN_PCT percent of the state
file's total.

Feasibility. With a different share at each stage, a split cell could admit more than it receives or enroll more than
it admits. The segment value at each stage is therefore held inside the interval that keeps both parts feasible,
[max(0, x - (u - u_seg)), min(x, u_seg)] (x the cell's count at the stage, u its count at the stage before and u_seg the
segment part there); the interval is never empty. Any adjustment is counted per cohort and stage in the summary, so the
segment totals equal the state file's segment counts exactly when no adjustment is needed (and every band count agrees
with the state file), and the summary says by how much they differ when they do not, with a warning. Cell totals are
preserved in every case.

Outputs (both outside the repository)
  --out       the segmented cell file (segment cells' ids: residency, segment, then the rest of the cell id, as the
              synthetic generator names them; non-segment cells keep their ids)
  <out>.summary.json  per cohort and stage: the state file's segment count and residency total, the cell file's
              residency total and the gap, the share applied, the allocated segment total, its difference from the
              state file's count and any feasibility adjustment; the members, the residency and the warnings (also
              printed)
The config then sets the segment's `share_source: client_counts`, and the workbook labels the segment
"Segment counts allocated from the client's state totals (the same share in every score band)".
"""
import argparse
import json
import math
import os
import sys
import unicodedata

import pandas as pd

STAGES = ("applications", "admits", "enrolled")
CELL_COL = {"applications": "apps", "admits": "admits", "enrolled": "enrolled"}
NO_STATE = {"", "NONE", "UNKNOWN", "NAN"}
GAP_WARN_PCT = 2.0           # [PD-1.1, PD1-01] warn when the two files' residency totals differ by more (percent)
CELL_COLUMNS = ["cell_id", "residency", "segment", "score_lo", "gpa_class", "cohort", "apps", "admits", "award_usd",
                "enrolled"]


class PrepError(ValueError):
    pass


def repo_root(start=None):
    """The git repository holding this script (the nearest directory up with a .git entry), or None."""
    d = os.path.realpath(start or os.path.dirname(os.path.abspath(__file__)))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def _fold(p):
    """A resolved path in the form compared by the refusal: Unicode NFC, case-folded (macOS volumes are
    case-insensitive and normalization-insensitive by default; PD1-02)."""
    return unicodedata.normalize("NFC", p).casefold()


def refuse_in_repo(path):
    """Refuse an output path inside the repository (client-derived counts never enter git). Paths are compared after
    resolving links, case-insensitively [PD-1.1, PD1-02]."""
    root = repo_root()
    p = os.path.realpath(os.path.abspath(os.path.expanduser(path)))
    if root is not None:
        fp, fr = _fold(p), _fold(os.path.realpath(root))
        if fp == fr or fp.startswith(fr + os.sep):
            raise PrepError(f"output {path} is inside the repository ({root}); write client-derived files outside it")
    return p


def shares(states, members, in_state, residency):
    """{(cohort, stage): (segment count, residency count, share)} from the state counts."""
    st = states.copy()
    st["state"] = st["state"].fillna("").astype(str).str.strip().str.upper()
    st = st[~st["state"].isin(NO_STATE)]
    bad = set(st["stage"]) - set(STAGES)
    if bad:
        raise PrepError(f"state file: unknown stage(s) {sorted(bad)}; use {list(STAGES)}")
    ins = {s.upper() for s in in_state}
    mem = {s.upper() for s in members}
    if residency == "out":
        if mem & ins:
            raise PrepError("a segment member is also an in-state state")
        st = st[~st["state"].isin(ins)]
    else:
        if not mem <= ins:
            raise PrepError("an in-state segment's members must be in-state states")
        st = st[st["state"].isin(ins)]
    out = {}
    for (coh, stage), g in st.groupby(["cohort", "stage"]):
        tot = float(g["count"].sum())
        seg = float(g.loc[g["state"].isin(mem), "count"].sum())
        if tot <= 0:
            raise PrepError(f"state file: no {residency}-of-state count for cohort {coh}, stage {stage}")
        out[(int(coh), stage)] = (seg, tot, seg / tot)
    return out


def _band_key(v):
    return None if (v is None or (isinstance(v, float) and math.isnan(v))) else float(v)


def allocate(cells, states, segment, members, in_state, residency="out", band_counts=None):
    """Split the residency's cells into segment and non-segment cells. Returns (DataFrame, summary dict)."""
    cells = cells.copy()
    missing = set(CELL_COLUMNS) - set(cells.columns)
    if missing:
        raise PrepError(f"cell file is missing columns {sorted(missing)}")
    seg_col = cells["segment"].fillna("").astype(str)
    if (seg_col != "").any():
        raise PrepError("the cell file already carries segment cells; give the cells before allocation")
    cells["segment"] = ""
    cells["score_lo"] = pd.to_numeric(cells["score_lo"], errors="coerce")
    sh = shares(states, members, in_state, residency)
    cohorts = sorted(int(c) for c in cells["cohort"].unique())
    for c in cohorts:
        for stage in STAGES:
            if (c, stage) not in sh:
                raise PrepError(f"state file has no counts for cohort {c}, stage {stage}")
    # band-level shares, where supplied: band count / the residency cells' total in that band and stage
    band_share = {}
    res = cells[cells["residency"] == residency]
    cell_tot = {(c, st): float(res[res["cohort"] == c][CELL_COL[st]].sum()) for c in cohorts for st in STAGES}
    if band_counts is not None:
        for r in band_counts.itertuples(index=False):
            key = (int(r.cohort), r.stage, _band_key(r.score_lo))
            if r.stage not in STAGES:
                raise PrepError(f"band-count file: unknown stage {r.stage}")
            sel = res[(res["cohort"] == key[0])]
            sel = sel[sel["score_lo"].isna()] if key[2] is None else sel[sel["score_lo"] == key[2]]
            tot = float(sel[CELL_COL[r.stage]].sum())
            if tot <= 0:
                raise PrepError(f"band-count file: no {residency}-of-state cells in band {key[2]} for {key[0]}, "
                                f"{r.stage}")
            s = float(r.count) / tot
            if not 0.0 <= s <= 1.0:
                raise PrepError(f"band-count file: band {key[2]}, {key[0]}, {r.stage}: count above the residency's "
                                f"total in that band")
            band_share[key] = s
    # [PD-1.1, PD1-01] the share for cells without a band count: the state file's segment count, less the band counts
    # supplied for that cohort and stage, over the cell file's residency total in the other bands
    rest_share = {}
    for c in cohorts:
        sel = res[res["cohort"] == c]
        bands_c = sel["score_lo"].map(_band_key)
        for st in STAGES:
            given = {k[2]: v for k, v in band_share.items() if k[0] == c and k[1] == st}
            has = bands_c.map(lambda b: b in given).astype(bool)
            x = sel[CELL_COL[st]].astype(float)
            given_seg = float((x[has] * bands_c[has].map(lambda b: given[b])).sum())
            rest_cells = float(x[~has].sum())
            rest_seg = sh[(c, st)][0] - given_seg
            if rest_cells <= 0:
                rest_share[(c, st)] = 0.0         # every band has a count; the summary reports any difference
                continue
            share = rest_seg / rest_cells
            if share < -1e-12 or share > 1 + 1e-12:
                raise PrepError(f"cohort {c}, {st}: the state file's segment count ({sh[(c, st)][0]:g}"
                                + (f", less the band counts: {rest_seg:g}" if given else "")
                                + f") does not fit in the cell file's {residency}-of-state total"
                                + (" outside those bands" if given else "") + f" ({rest_cells:g})")
            rest_share[(c, st)] = min(max(share, 0.0), 1.0)
    out_rows, adj = [], {}
    for r in cells.to_dict("records"):
        if r["residency"] != residency:
            out_rows.append(r)
            continue
        coh, b = int(r["cohort"]), _band_key(r["score_lo"])
        s_ = {st: band_share.get((coh, st, b), rest_share[(coh, st)]) for st in STAGES}
        seg = dict(r)
        non = dict(r)
        rest = r["cell_id"][len(residency) + 1:] if str(r["cell_id"]).startswith(residency + "-") else r["cell_id"]
        seg["cell_id"] = f"{residency}-{segment}-{rest}"
        seg["segment"] = segment
        upper, upper_seg = None, None
        for st in STAGES:
            x = float(r[CELL_COL[st]])
            v = x * s_[st]
            if upper is not None:
                lo, hi = max(0.0, x - (upper - upper_seg)), min(x, upper_seg)
                w = min(max(v, lo), hi)
                if abs(w - v) > 1e-12:
                    adj[(coh, st)] = adj.get((coh, st), 0.0) + (w - v)
                v = w
            seg[CELL_COL[st]] = v
            non[CELL_COL[st]] = x - v
            upper, upper_seg = x, v
        out_rows += [seg, non]
    df = pd.DataFrame(out_rows, columns=CELL_COLUMNS)
    if df.duplicated(["cell_id", "cohort"]).any():
        raise PrepError("segment cell ids collide with existing cell ids")
    summary = {"segment": segment, "members": sorted(m.upper() for m in members), "residency": residency,
               "in_state": sorted(s.upper() for s in in_state), "band_counts_used": band_counts is not None,
               "gap_warn_pct": GAP_WARN_PCT, "stages": [], "warnings": []}
    for c in cohorts:
        for st in STAGES:
            seg_t, tot, _ = sh[(c, st)]
            got = float(df[(df["cohort"] == c) & (df["segment"] == segment)][CELL_COL[st]].sum())
            gap = cell_tot[(c, st)] - tot
            gap_pct = 100.0 * gap / tot
            summary["stages"].append({
                "cohort": c, "stage": st, "state_segment_count": seg_t, "state_residency_total": tot,
                "cells_residency_total": cell_tot[(c, st)], "residency_gap": gap, "residency_gap_pct": gap_pct,
                "share": rest_share[(c, st)], "adjusted": adj.get((c, st), 0.0), "allocated_segment_total": got,
                "segment_difference": got - seg_t})
            if abs(gap_pct) > GAP_WARN_PCT:
                summary["warnings"].append(
                    f"cohort {c}, {st}: the cell file's {residency}-of-state total ({cell_tot[(c, st)]:g}) differs from "
                    f"the state file's ({tot:g}) by {gap_pct:+.1f}% (more than {GAP_WARN_PCT:g}%); applicants with no "
                    "state, or a different residency coding, can explain it: check before using the cells")
            if abs(got - seg_t) > 1e-9:
                summary["warnings"].append(
                    f"cohort {c}, {st}: the allocated segment total ({got:g}) differs from the state file's segment "
                    f"count ({seg_t:g}) by {got - seg_t:+g} (feasibility adjustment or band counts)")
    return df, summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="Split cells into segment and non-segment cells from client state "
                                             "counts (BR-8). Writes outside the repository only.")
    ap.add_argument("--cells", required=True)
    ap.add_argument("--states", required=True)
    ap.add_argument("--segment", required=True, help="the segment name in the client config")
    ap.add_argument("--members", required=True, help="member state codes, comma-separated (e.g. NY,PA)")
    ap.add_argument("--in-state", required=True, help="in-state state codes, comma-separated")
    ap.add_argument("--residency", default="out", choices=("in", "out"))
    ap.add_argument("--band-counts", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = refuse_in_repo(a.out)
    summary_path = refuse_in_repo(out + ".summary.json")
    cells = pd.read_csv(a.cells, keep_default_na=True)
    states = pd.read_csv(a.states, keep_default_na=False, dtype={"state": str})
    bands = pd.read_csv(a.band_counts, keep_default_na=True) if a.band_counts else None
    df, summary = allocate(cells, states, a.segment, a.members.split(","), a.in_state.split(","), a.residency, bands)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    df.to_csv(out, index=False, float_format="%.10g")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=1)
    for w in summary["warnings"]:
        print("warning: " + w, file=sys.stderr)
    print(out)
    print(summary_path)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PrepError as e:
        sys.exit(f"segment_shares: {e}")
