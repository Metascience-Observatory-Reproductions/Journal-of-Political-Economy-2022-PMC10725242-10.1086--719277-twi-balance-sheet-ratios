"""Two more variables of the TWI replication package from the same launch-seed runiform() stream as
replay.py (found 2026-12-15): the yearly share of drafted employees and inventory.

    python replay_more.py                      # the excerpt in this repository (firm ids 1-50)
    python replay_more.py --package DATASETS   # every row of the package (needs pandas)
    python replay_more.py --package DATASETS --write-excerpt

share_drafted_year = runiform(.03, .085): draws 0 - 46,299 of a fresh session, one per firm-year
with a value (firm ids 1 to 11,575 in order, years 1942-1945): draw 4 * (id - 1) + (year - 1942).
share_drafted_tot is the sum of a firm's four yearly values.

inventory = capital * runiform(.10, .15): draw 5,623,419 + 21 * (id - 1) + (year - 1935), the layout
of replay.py's four variables. It holds for every firm-year of firms with treatment_full == 0 and for
trained firms before the year of training (README, "Not explained").

A value counts as reproduced when |published / generated - 1| < 3e-7 (float rounding). Exits 1 if
any share_drafted_year or share_drafted_tot value is not reproduced, or more than one inventory value
of the firms with treatment_full == 0 (one is 4e-7 away, just outside the tolerance). Takes about a minute: the generator is plain Python.
"""
import argparse
import csv
import sys

import numpy as np

from replay import TOL, check_generator, runiform_of, words

DRAFT_A, DRAFT_B = 0.03, 0.085
INV_A, INV_B, INV_START = 0.10, 0.15, 5_623_419
EXCERPT = "drafted_inventory_excerpt.csv"
COLS = ["id", "year", "treatment_full", "share_drafted_year", "share_drafted_tot", "capital", "inventory"]


def close(published, generated):
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.abs(published / generated - 1) < TOL


def report(d, u, label):
    ok_all = True
    print(f"\n{label}")
    if "share_drafted_year" in d:
        has = np.isfinite(d["share_drafted_year"])
        gen = DRAFT_A + (DRAFT_B - DRAFT_A) * u[4 * (d["id"][has] - 1) + (d["year"][has] - 1942)]
        pub = d["share_drafted_year"][has].astype(np.float64)
        hit = close(pub, gen)
        print(f"  share_drafted_year = runiform(.03, .085), draws 0-46,299: {hit.sum():,} of {has.sum():,} reproduced; "
              f"{(gen.astype(np.float32) == d['share_drafted_year'][has]).sum():,} identical as stored; "
              f"years {d['year'][has].min()}-{d['year'][has].max()}")
        ok_all &= bool(hit.all())
        shifted = DRAFT_A + (DRAFT_B - DRAFT_A) * u[4 * (d["id"][has] - 1) + (d["year"][has] - 1942) + 1]
        print(f"    control, one draw later: {close(pub, shifted).sum():,} reproduced")
    if "share_drafted_tot" in d:
        ids = np.unique(d["id"])
        tot = sum(DRAFT_A + (DRAFT_B - DRAFT_A) * u[4 * (ids - 1) + k] for k in range(4))
        gen = tot[np.searchsorted(ids, d["id"])]
        has = np.isfinite(d["share_drafted_tot"])
        hit = close(d["share_drafted_tot"][has].astype(np.float64), gen[has])
        firms = len(np.unique(d["id"][has]))
        print(f"  share_drafted_tot = sum of the firm's four yearly draws: {hit.sum():,} of {has.sum():,} rows "
              f"reproduced ({firms:,} firms); generated values {tot.min():.4f} to {tot.max():.4f}, "
              f"mean {tot.mean():.4f}, SD {tot.std(ddof=1):.4f}")
        ok_all &= bool(hit.all())
    if "inventory" in d:
        has = np.isfinite(d["inventory"]) & np.isfinite(d["capital"])
        i = INV_START + 21 * (d["id"] - 1) + (d["year"] - 1935)
        gen = d["capital"].astype(np.float64) * (INV_A + (INV_B - INV_A) * u[i])
        hit = close(d["inventory"].astype(np.float64), gen) & has
        same = (gen.astype(np.float32) == d["inventory"]) & has
        print(f"  inventory = capital * runiform(.10, .15), draws {i[has].min():,}-{i[has].max():,}: "
              f"{hit.sum():,} of {has.sum():,} reproduced; {same.sum():,} identical as stored")
        if "treatment_full" in d:
            for t, name in ((0, "treatment_full == 0"), (1, "treatment_full == 1")):
                g = has & (d["treatment_full"] == t)
                print(f"    {name}: {(hit & g).sum():,} of {g.sum():,} firm-years reproduced")
            g0 = has & (d["treatment_full"] == 0)
            for j in np.flatnonzero(g0 & ~hit):
                print(f"      not reproduced: firm id {d['id'][j]}, {d['year'][j]}: published {d['inventory'][j]:,.0f}, "
                      f"generated {gen[j]:,.1f} (relative difference {d['inventory'][j] / gen[j] - 1:.1e})")
            ok_all &= int((g0 & ~hit).sum()) <= 1
            if "time" in d:
                g = has & (d["treatment_full"] == 1)
                pre, post = g & (d["time"] < 0), g & (d["time"] >= 0)
                print(f"    treatment_full == 1, years before training (time < 0): {(hit & pre).sum():,} of {pre.sum():,}; "
                      f"from the year of training on: {(hit & post).sum():,} of {post.sum():,}")
        for sh in (1, 243075):
            other = d["capital"].astype(np.float64) * (INV_A + (INV_B - INV_A) * u[i + sh])
            print(f"    control, {sh:,} draw(s) later: {(close(d['inventory'].astype(np.float64), other) & has).sum():,} reproduced")
        k = np.flatnonzero(hit)[:3]
        for j in k:
            print(f"    e.g. firm id {d['id'][j]}, {d['year'][j]}: draw {i[j]:,}, u = {u[i[j]]:.9f}, capital "
                  f"{d['capital'][j]:,.0f} -> generated {gen[j]:,.1f}, published {d['inventory'][j]:,.0f}")
    return ok_all


def read_csv(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    d = {c: np.array([int(r[c]) for r in rows]) for c in ("id", "year", "treatment_full")}
    for c in COLS[3:]:
        d[c] = np.array([float(r[c]) if r[c] != "" else np.nan for r in rows], dtype=np.float32)
    return d


def read_dta(path, columns):
    import pandas as pd
    df = pd.read_stata(path, columns=columns, convert_categoricals=False).sort_values(["id", "year"])
    d = {c: df[c].to_numpy(np.int64) for c in ("id", "year", "treatment_full", "time") if c in columns}
    d.update({c: df[c].to_numpy(np.float32) for c in columns if c not in d})
    return d, df


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--package", metavar="DATASETS", help="the replication package's datasets folder")
    ap.add_argument("--write-excerpt", action="store_true", help=f"write {EXCERPT} from the package")
    a = ap.parse_args()
    if not check_generator():
        sys.exit(1)
    u = np.array([runiform_of(x) for x in words(INV_START + 2 * 243075 + 1)])
    if not a.package:
        ok = report(read_csv(EXCERPT), u, f"{EXCERPT}: firm ids 1-50, years 1940-1950")
    else:
        d, df = read_dta(f"{a.package}/war_variables.dta", COLS)
        ok = report(d, u, "war_variables.dta (11,575 applicant firms, 1940-1950)")
        m, _ = read_dta(f"{a.package}/app_main_outcomes_yearly.dta", ["id", "year", "treatment_full", "time", "capital", "inventory"])
        ok &= report(m, u, "app_main_outcomes_yearly.dta (the main analysis file, 1935-1955)")
        s, _ = read_dta(f"{a.package}/summary_stats_nonapp.dta", ["id", "year", "applied", "share_drafted_tot"])
        keep = s["applied"] == 1
        ok &= report({k: v[keep] for k, v in s.items() if k != "applied"}, u,
                     "summary_stats_nonapp.dta, applied == 1 (the file behind Table 1 keeps no firm id)")
        if a.write_excerpt:
            ex = df[df.id <= 50]
            with open(EXCERPT, "w") as f:
                f.write(",".join(COLS) + "\n")
                for r in ex.itertuples(index=False):
                    vals = [str(int(r.id)), str(int(r.year)), str(int(r.treatment_full))]
                    vals += ["" if np.isnan(getattr(r, c)) else repr(float(np.float32(getattr(r, c)))) for c in COLS[3:]]
                    f.write(",".join(vals) + "\n")
            print(f"\nwrote {EXCERPT}: {len(ex)} rows")
    print("\nall checked values reproduced" if ok else "\nNOT all checked values reproduced")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
