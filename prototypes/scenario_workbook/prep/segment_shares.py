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

Rule (per history cohort and stage)
  share = (segment-member states' count) / (count of every state in the segment's residency)
  The residency is out of state (every state not in --in-state) or in state (--in-state), from --residency. Each cell of
  that residency splits into a segment cell (count x share) and a non-segment cell (count x (1 - share)) at each stage;
  both carry the cell's award. The same share applies in every score band and GPA class. A band-level count, where
  supplied, gives that band its own share: band count / the residency cells' total in that band and stage. Fractional
  counts are allowed.

Feasibility. With a different share at each stage, a split cell could admit more than it receives or enroll more than
it admits. The segment value at each stage is therefore held inside the interval that keeps both parts feasible,
[max(0, x - (u - u_seg)), min(x, u_seg)] (x the cell's count at the stage, u its count at the stage before and u_seg the
segment part there); the interval is never empty. Any adjustment is counted per cohort and stage in the summary, so the
segment totals are reproduced exactly when no adjustment is needed and the summary says by how much they differ when one
is. Cell totals are preserved in every case.

Outputs (both outside the repository)
  --out       the segmented cell file (segment cells' ids: residency, segment, then the rest of the cell id, as the
              synthetic generator names them; non-segment cells keep their ids)
  <out>.summary.json  per cohort and stage: the share, the allocated segment total and any feasibility adjustment;
              the members and residency
The config then sets the segment's `share_source: client_counts`, and the workbook labels the segment
"Segment counts allocated from the client's state totals (the same share in every score band)".
"""
import argparse
import json
import math
import os
import sys

import pandas as pd

STAGES = ("applications", "admits", "enrolled")
CELL_COL = {"applications": "apps", "admits": "admits", "enrolled": "enrolled"}
NO_STATE = {"", "NONE", "UNKNOWN", "NAN"}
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


def refuse_in_repo(path):
    """Refuse an output path inside the repository (client-derived counts never enter git)."""
    root = repo_root()
    p = os.path.realpath(os.path.abspath(os.path.expanduser(path)))
    if root is not None and (p == root or p.startswith(root + os.sep)):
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
    out_rows, adj = [], {}
    for r in cells.to_dict("records"):
        if r["residency"] != residency:
            out_rows.append(r)
            continue
        coh, b = int(r["cohort"]), _band_key(r["score_lo"])
        s_ = {st: band_share.get((coh, st, b), sh[(coh, st)][2]) for st in STAGES}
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
               "stages": []}
    for c in cohorts:
        for st in STAGES:
            seg_t, tot, s = sh[(c, st)]
            got = float(df[(df["cohort"] == c) & (df["segment"] == segment)][CELL_COL[st]].sum())
            summary["stages"].append({"cohort": c, "stage": st, "share": s, "adjusted": adj.get((c, st), 0.0),
                                      "allocated_segment_total": got})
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
    print(out)
    print(summary_path)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PrepError as e:
        sys.exit(f"segment_shares: {e}")
