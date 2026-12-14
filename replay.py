"""Regenerate four variables of the TWI replication package (war_variables.dta) from Stata's
default generator, mt64, in the state every freshly launched Stata starts in (seed 123456789).

    python replay.py                      # the excerpt in this repository (firm ids 1-50, 1940-50)
    python replay.py --package DATASETS   # every row of the package's war_variables.dta, plus the
                                          # current_assets check on app_main_outcomes_yearly.dta

DATASETS is the package's `datasets` folder (see README, "How to reproduce"); --package needs pandas.

Recipe: the panel has 11,575 firms x 21 years (1935-1955) = 243,075 firm-years in `id year` order.
Variable k of the list below takes draw number  block * 243075 + 21 * (id - 1) + (year - 1935)
(draws counted from 0; firm ids are 1 to 11,575).

A value counts as reproduced when |published / generated - 1| < 3e-7, the rounding of a float
(single precision, which is how Stata stores a `gen` variable by default). Writes compare.csv and
exits 1 if any value is not reproduced. NumPy only; no other package is needed for the excerpt.
"""
import argparse
import csv
import sys

import numpy as np

SEED = 123456789          # Stata's seed at launch ([R] set seed)
FIRMS, YEARS, FIRST_YEAR = 11575, 21, 1935
PANEL = FIRMS * YEARS     # 243,075 draws per variable
TOL = 3e-7
RECIPES = [               # (block, variable, input, a, b, as typed): variable = input * runiform(a, b)
    (4, "revenues", "annual_sales", 2.0, 7.0, "2, 7"),
    (5, "investment", "revenues", 0.10, 0.28, ".10, .28"),
    (6, "current_assets", "capital", 0.10, 0.20, ".10, .20"),
    (7, "total_assets", "capital", 0.45, 0.60, ".45, .60"),
]
EXCERPT = "war_variables_excerpt.csv"


def mt64(seed):
    """Stata's runiform() stream: MT19937-64 (init_genrand64), top 53 bits of each output x 2^-53."""
    mask = (1 << 64) - 1
    n, m = 312, 156
    mt = [seed & mask]
    for i in range(1, n):
        mt.append((6364136223846793005 * (mt[i - 1] ^ (mt[i - 1] >> 62)) + i) & mask)
    while True:
        for i in range(n):
            y = (mt[i] & 0xFFFFFFFF80000000) | (mt[(i + 1) % n] & 0x7FFFFFFF)
            mt[i] = mt[(i + m) % n] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
        for x in mt:
            x ^= (x >> 29) & 0x5555555555555555
            x ^= (x << 17) & 0x71D67FFFEDA60000
            x ^= (x << 37) & 0xFFF7EEE000000000
            x ^= x >> 43
            yield (x >> 11) * 2.0 ** -53


def stream(n_blocks=8):
    g = mt64(SEED)
    return np.array([next(g) for _ in range(n_blocks * PANEL)])


def check_manual():
    """Stata 14 manual, [R] set seed: seed 123456789 gives .348871704556195, .266885709753138."""
    g = mt64(SEED)
    first = [next(g), next(g)]
    ok = abs(first[0] - 0.348871704556195) < 5e-16 and abs(first[1] - 0.266885709753138) < 5e-16
    print(f"generator check: first two draws {first[0]:.15f} {first[1]:.15f} "
          f"(Stata manual: 0.348871704556195 0.266885709753138) -> {'ok' if ok else 'FAILED'}")
    return ok


def draw_index(block, firm_id, year):
    return block * PANEL + YEARS * (firm_id - 1) + (year - FIRST_YEAR)


def read_excerpt(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    cols = {"id": np.array([int(r["id"]) for r in rows]), "year": np.array([int(r["year"]) for r in rows])}
    for c in rows[0]:
        if c not in cols:
            cols[c] = np.array([float(r[c]) if r[c] != "" else np.nan for r in rows], dtype=np.float32)
    return cols


def read_dta(path, columns):
    import pandas as pd
    df = pd.read_stata(path, columns=columns, convert_categoricals=False)
    df = df.sort_values(["id", "year"]).reset_index(drop=True)
    out = {"id": df["id"].to_numpy(np.int64), "year": df["year"].to_numpy(np.int64)}
    for c in columns[2:]:
        out[c] = df[c].to_numpy(np.float32)
    return out


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def replay(data, u, label, recipes, compare_path=None):
    ids, years = data["id"], data["year"]
    if ids.min() < 1 or ids.max() > FIRMS or years.min() < FIRST_YEAR or years.max() > FIRST_YEAR + YEARS - 1:
        sys.exit("firm id or year outside the 1-11,575 x 1935-1955 panel")
    print(f"\n{label}: {len(ids):,} firm-years, firm ids {ids.min()}-{ids.max()}, years {years.min()}-{years.max()}")
    total_ok = total_n = 0
    table = {}
    off_rows = []
    for block, var, inp, a, b, ab in recipes:
        pub = data[var]
        x = data[inp].astype(np.float64)
        idx = draw_index(block, ids, years)
        gen = x * (a + (b - a) * u[idx])                 # what Stata computes, in double precision
        has = np.isfinite(pub) & np.isfinite(x)
        rel = np.full(len(pub), np.nan)
        rel[has] = np.abs(pub[has].astype(np.float64) / gen[has] - 1)
        ok = has & (rel < TOL)
        same = has & (gen.astype(np.float32) == pub)    # identical to the stored single-precision value
        n, k = int(has.sum()), int(ok.sum())
        total_ok += k
        total_n += n
        print(f"  {var} = {inp} * runiform({ab}), draws {block * PANEL:,}-{(block + 1) * PANEL - 1:,}: "
              f"{k:,} of {n:,} reproduced; {int(same.sum()):,} identical as stored; "
              f"largest relative difference among reproduced {np.nanmax(rel[ok]) if k else float('nan'):.1e}")
        for i in np.where(has & ~ok)[0]:
            off_rows.append(f"    not reproduced: {var}, firm id {ids[i]}, {years[i]}: published {float(pub[i])!r}, "
                            f"generated {float(gen[i])!r}")
        table[var] = (pub, gen, has)
    for line in off_rows:
        print(line)
    if compare_path:
        with open(compare_path, "w", newline="") as f:
            w = csv.writer(f)
            vars_ = [r[1] for r in recipes]
            w.writerow(["id", "year"] + [f"{v}_{s}" for v in vars_ for s in ("published", "generated", "diff")])
            for i in range(len(ids)):
                row = [int(ids[i]), int(years[i])]
                for v in vars_:
                    pub, gen, has = table[v]
                    if has[i]:
                        row += [repr(float(pub[i])), repr(float(gen[i])), fmt_diff(float(pub[i]) - float(gen[i]))]
                    else:
                        row += ["", "", ""]
                w.writerow(row)
        print(f"  wrote {compare_path}")
    return total_ok, total_n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--package", metavar="DATASETS", help="the replication package's datasets folder")
    args = ap.parse_args()
    if not check_manual():
        sys.exit(1)
    u = stream()
    cols = ["id", "year", "annual_sales", "revenues", "investment", "capital", "current_assets", "total_assets"]
    if args.package:
        data = read_dta(f"{args.package}/war_variables.dta", cols)
        ids = np.unique(data["id"])
        if not np.array_equal(ids, np.arange(1, FIRMS + 1)):
            sys.exit("war_variables.dta: firm ids are not exactly 1-11,575")
        print(f"war_variables.dta: firm ids are exactly 1-{FIRMS:,}, so a firm's rank in id order is id - 1")
        ok, n = replay(data, u, "war_variables.dta", RECIPES, "compare.csv")
        main_file = read_dta(f"{args.package}/app_main_outcomes_yearly.dta", ["id", "year", "capital", "current_assets"])
        ok2, n2 = replay(main_file, u, "app_main_outcomes_yearly.dta", [RECIPES[2]])
        print(f"\napp_main_outcomes_yearly.dta: {ok2:,} of {n2:,} current_assets values reproduced")
        print(f"war_variables.dta: {ok:,} of {n:,} values reproduced")
        sys.exit(0 if ok == n and ok2 == n2 else 1)
    data = read_excerpt(EXCERPT)
    ok, n = replay(data, u, EXCERPT, RECIPES, "compare.csv")
    print(f"{ok:,} of {n:,} values reproduced")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
