"""Regenerate five variables of the TWI replication package (war_variables.dta) from Stata's
default generator, mt64, in the state every freshly launched Stata starts in (seed 123456789).

    python replay.py                      # the excerpt in this repository (firm ids 1-50, 1940-50)
    python replay.py --package DATASETS   # every row of the package's war_variables.dta, plus
                                          # current_assets of app_main_outcomes_yearly.dta and
                                          # share_managers_left of summary_stats_nonapp.dta

DATASETS is the package's `datasets` folder (see README, "How to reproduce"); --package needs pandas.

Session A, runiform(): the panel has 11,575 firms x 21 years (1935-1955) = 243,075 firm-years in
`id year` order. Variable k of RECIPES takes draw  block * 243075 + 21 * (id - 1) + (year - 1935)
(draws counted from 0; firm ids are 1 to 11,575); one 64-bit output per draw.

Session B, rnormal(): share_managers_left (one value per firm) = 0.52 + 0.08 * rnormal(), for firm
ids 1 to 11,575 in order, the draws starting at 64-bit output 385,552 of a fresh session. Firms whose
regenerated value is above 0.73 or below 0.25 carry another value (README, "Not explained").

A value counts as reproduced when |published / generated - 1| < 3e-7, the rounding of a float
(single precision, which is how Stata stores a `gen` variable by default). Writes compare.csv. Exits
1 if any value is not reproduced, except share_managers_left values whose regenerated value lies
outside 0.25-0.73; it also exits 1 if one of those is reproduced. NumPy only (pandas for --package).
"""
import argparse
import csv
import math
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
SHARE = "share_managers_left"
SHARE_START = 385_552     # first 64-bit output of the pass (fresh session)
SHARE_MEAN, SHARE_SD = 0.52, 0.08
SHARE_LO, SHARE_HI = 0.25, 0.73   # regenerated values outside this range are not the stored ones
EXCERPT = "war_variables_excerpt.csv"


# ------------------------------------------------------------------ Stata's mt64 generator
def mt64_words(seed):
    """The raw 64-bit outputs of MT19937-64 after init_genrand64(seed)."""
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
            yield x


def runiform_of(x):
    """Stata's runiform() from one output: the top 53 bits with the lowest set, times 2^-53."""
    return ((x >> 11) | 1) * 2.0 ** -53


def words(n, seed=SEED):
    g = mt64_words(seed)
    return [next(g) for _ in range(n)]


def stream(n_blocks=8):
    """runiform() draws 0 .. n_blocks * 243075 - 1 of a fresh session."""
    return np.array([runiform_of(x) for x in words(n_blocks * PANEL)])


# ------------------------------------------------------------------ Stata's rnormal() on mt64
# Knuth's Algorithm M (Marsaglia, MacLaren and Bray): 31 cells of width 1/8 and a tail beyond
# 3.875, picked through a 64-bucket alias table. Rebuilt from a Stata/MP 19.0 export; equal to
# Stata within 5e-14 (the table constants are recomputed, so the last bits can differ).
H, TAIL = 0.125, 3.875


def _tables():
    phi2 = lambda x: 2 * math.exp(-x * x / 2) / math.sqrt(2 * math.pi)   # half-normal density
    sf2 = lambda x: math.erfc(x / math.sqrt(2))                          # P(|z| > x)
    rect = [H * phi2((i + 1) * H) for i in range(31)]
    wedge = [sf2(i * H) - sf2((i + 1) * H) - rect[i] for i in range(31)]
    kind = ["rect"] * 64
    a, b, t = [0] * 64, [0] * 64, [1.0] * 64
    a[15] = b[15] = 14
    for k in range(1, 15):
        a[k], b[k] = k - 1, k
    for k in range(16, 32):
        a[k], t[k] = k - 1, 64 * rect[k - 1]
    for k in range(32, 63):
        kind[k], a[k], t[k] = "wedge", k - 32, 64 * wedge[k - 32]
    kind[63], t[63] = "tail", 64 * sf2(TAIL)
    b[16:] = [1, 1, 1, 2, 2, 3, 3, 5, 5, 7, 8, 8, 9, 10, 11, 12, 0, 1, 2, 3, 0, 1, 4, 2, 5, 3, 0, 1, 4, 6, 2, 5,
              3, 7, 0, 1, 4, 6, 2, 8, 5, 3, 7, 9, 0, 1, 4, 6]
    share = [0.0] * 31
    for k in range(16, 64):
        share[b[k]] += 1 - t[k]
    share[0] += 1
    share[14] += 1
    for k in range(1, 15):                  # buckets 1-14 by mass balance
        t[k] = 64 * rect[k - 1] - share[k - 1]
        share[k] += 1 - t[k]
    e = [1 / ((c + 1) * H * H) if c < 8 else 1 / math.expm1((((c + 1) * H) ** 2 - (c * H) ** 2) / 2)
         for c in range(31)]
    return kind, a, b, t, e


KIND, A, B, T, E = _tables()


def rnormal(w, p):
    """One rnormal() draw from the outputs w, starting at output p. Returns (z, next output)."""
    negative = w[p] >> 63
    k = int(runiform_of(w[p + 1]) * 64)
    u = runiform_of(w[p + 2])
    p += 3
    t = T[k]
    if u >= t:
        x = (B[k] + (u - t) / (1 - t)) * H
    elif KIND[k] == "rect":
        x = (A[k] + u / t) * H
    elif KIND[k] == "wedge":
        c, s = A[k], (A[k] + 1) * H
        while True:
            u1, u2 = runiform_of(w[p]), runiform_of(w[p + 1])
            p += 2
            x = (c + min(u1, u2)) * H
            if abs(u1 - u2) <= E[c] * math.expm1((s * s - x * x) / 2):
                break
    else:
        while True:
            u1, u2 = runiform_of(w[p]), runiform_of(w[p + 1])
            p += 2
            x = math.sqrt(TAIL * TAIL - 2 * math.log(u2))
            if u1 * x < TAIL:
                break
    return (-x if negative else x), p


def share_draws(w):
    """The 11,575 rnormal() draws of the share_managers_left pass, and the output after the last."""
    z, p = [], SHARE_START
    for _ in range(FIRMS):
        d, p = rnormal(w, p)
        z.append(d)
    return np.array(z), p


def check_generator():
    """Reference values: the Stata manual ([R] set seed) for runiform() at the launch seed; a Stata/MP 19.0
    export for runiform() at seed 42 and for the first rnormal() draws at the launch seed."""
    w = words(40)
    u = [runiform_of(x) for x in w[:2]]
    ok1 = abs(u[0] - 0.348871704556195) < 5e-16 and abs(u[1] - 0.266885709753138) < 5e-16
    u42 = [runiform_of(x) for x in words(2, 42)]
    ok2 = u42 == [0.7551555329545391, 0.6390313938546975]
    ref = [2.025587822749772, 1.0426311244960385, 0.29771235943439134, -1.722131651532008, -0.72919952003246,
           0.8618260782604765]
    z, p = [], 0
    for _ in range(6):
        d, p = rnormal(w, p)
        z.append(d)
    ok3 = max(abs(a - b) for a, b in zip(z, ref)) < 1e-13
    print(f"generator check: runiform() seed 123456789 {u[0]:.15f} {u[1]:.15f} (manual) -> {'ok' if ok1 else 'FAILED'}; "
          f"seed 42 {u42[0]!r} {u42[1]!r} (Stata 19) -> {'ok' if ok2 else 'FAILED'}; "
          f"rnormal() first 6 draws within 1e-13 of Stata 19 -> {'ok' if ok3 else 'FAILED'}")
    return ok1 and ok2 and ok3


def draw_index(block, firm_id, year):
    return block * PANEL + YEARS * (firm_id - 1) + (year - FIRST_YEAR)


# ------------------------------------------------------------------ data
def read_excerpt(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    cols = {"id": np.array([int(r["id"]) for r in rows]), "year": np.array([int(r["year"]) for r in rows])}
    for c in rows[0]:
        if c not in cols:
            cols[c] = np.array([float(r[c]) if r[c] != "" else np.nan for r in rows], dtype=np.float32)
    return cols


def read_dta(path, columns, where=None, extra=()):
    import pandas as pd
    df = pd.read_stata(path, columns=columns + list(extra), convert_categoricals=False)
    if where is not None:
        df = df[where(df)]
    df = df.sort_values(["id", "year"]).reset_index(drop=True)
    out = {"id": df["id"].to_numpy(np.int64), "year": df["year"].to_numpy(np.int64)}
    for c in columns[2:]:
        out[c] = df[c].to_numpy(np.float32)
    return out


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


# ------------------------------------------------------------------ comparisons
def replay(data, u, label, recipes, table):
    ids, years = data["id"], data["year"]
    if ids.min() < 1 or ids.max() > FIRMS or years.min() < FIRST_YEAR or years.max() > FIRST_YEAR + YEARS - 1:
        sys.exit("firm id or year outside the 1-11,575 x 1935-1955 panel")
    print(f"\n{label}: {len(ids):,} firm-years, firm ids {ids.min()}-{ids.max()}, years {years.min()}-{years.max()}")
    total_ok = total_n = 0
    off_rows = []
    for block, var, inp, a, b, ab in recipes:
        pub = data[var]
        x = data[inp].astype(np.float64)
        gen = x * (a + (b - a) * u[draw_index(block, ids, years)])    # what Stata computes, in double precision
        has = np.isfinite(pub) & np.isfinite(x)
        rel = np.full(len(pub), np.nan)
        rel[has] = np.abs(pub[has].astype(np.float64) / gen[has] - 1)
        ok = has & (rel < TOL)
        same = has & (gen.astype(np.float32) == pub)                 # identical to the stored float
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
    return total_ok, total_n


def replay_share(data, z, label, table=None):
    """share_managers_left: one value per firm; every stored row of a firm is compared."""
    ids = data["id"]
    pub = data[SHARE]
    gen = SHARE_MEAN + SHARE_SD * z[ids - 1]
    has = np.isfinite(pub)
    rel = np.full(len(pub), np.nan)
    rel[has] = np.abs(pub[has].astype(np.float64) / gen[has] - 1)
    inside = (gen >= SHARE_LO) & (gen <= SHARE_HI)
    firms = np.unique(ids[has])
    f_ok = np.array([bool(np.all(rel[has & (ids == f)] < TOL)) for f in firms])
    f_same = np.array([bool(np.all(gen[has & (ids == f)].astype(np.float32) == pub[has & (ids == f)])) for f in firms])
    f_in = inside[[int(np.flatnonzero(ids == f)[0]) for f in firms]]
    print(f"  {SHARE} = {SHARE_MEAN} + {SHARE_SD} * rnormal(), outputs from {SHARE_START:,}: "
          f"{int(f_ok.sum()):,} of {len(firms):,} firms reproduced; {int(f_same.sum()):,} identical as stored")
    print(f"    regenerated value inside {SHARE_LO}-{SHARE_HI}: {int(f_in.sum()):,} firms, of which reproduced "
          f"{int((f_in & f_ok).sum()):,}; outside: {int((~f_in).sum()):,} firms, of which reproduced {int((~f_in & f_ok).sum()):,}")
    for f in firms[~f_ok][:3]:
        i = int(np.flatnonzero((ids == f) & has)[0])
        print(f"    not reproduced, e.g. firm id {f}: published {float(pub[i])!r}, generated {float(gen[i])!r}")
    rule_ok = bool(np.all(f_ok == f_in))
    if table is not None:
        table[SHARE] = (pub, gen, has)
    return int(f_ok.sum()), len(firms), rule_ok


def write_compare(path, data, table, variables):
    ids, years = data["id"], data["year"]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "year"] + [f"{v}_{s}" for v in variables for s in ("published", "generated", "diff")])
        for i in range(len(ids)):
            row = [int(ids[i]), int(years[i])]
            for v in variables:
                pub, gen, has = table[v]
                if has[i]:
                    row += [repr(float(pub[i])), repr(float(gen[i])), fmt_diff(float(pub[i]) - float(gen[i]))]
                else:
                    row += ["", "", ""]
            w.writerow(row)
    print(f"  wrote {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--package", metavar="DATASETS", help="the replication package's datasets folder")
    args = ap.parse_args()
    if not check_generator():
        sys.exit(1)
    u = stream()
    w = words(SHARE_START + 4 * FIRMS)
    z, end = share_draws(w)
    print(f"session B: the share_managers_left pass uses outputs {SHARE_START:,}-{end - 1:,}")
    cols = ["id", "year", "annual_sales", "revenues", "investment", "capital", "current_assets", "total_assets", SHARE]
    variables = [r[1] for r in RECIPES] + [SHARE]
    table = {}
    if args.package:
        data = read_dta(f"{args.package}/war_variables.dta", cols)
        if not np.array_equal(np.unique(data["id"]), np.arange(1, FIRMS + 1)):
            sys.exit("war_variables.dta: firm ids are not exactly 1-11,575")
        print(f"war_variables.dta: firm ids are exactly 1-{FIRMS:,}, so a firm's rank in id order is id - 1")
        ok, n = replay(data, u, "war_variables.dta", RECIPES, table)
        s_ok, s_n, rule1 = replay_share(data, z, "war_variables.dta", table)
        write_compare("compare.csv", data, table, variables)
        main_file = read_dta(f"{args.package}/app_main_outcomes_yearly.dta", ["id", "year", "capital", "current_assets"])
        ok2, n2 = replay(main_file, u, "app_main_outcomes_yearly.dta", [RECIPES[2]], {})
        nonapp = read_dta(f"{args.package}/summary_stats_nonapp.dta", ["id", "year", SHARE],
                          where=lambda df: (df.applied == 1) & (df.year == 1939), extra=["applied"])
        print(f"\nsummary_stats_nonapp.dta, applicants (applied == 1), 1939: {len(nonapp['id']):,} firms")
        s2_ok, s2_n, rule2 = replay_share(nonapp, z, "summary_stats_nonapp.dta")
        print(f"\napp_main_outcomes_yearly.dta: {ok2:,} of {n2:,} current_assets values reproduced")
        print(f"summary_stats_nonapp.dta: {s2_ok:,} of {s2_n:,} applicant firms' share_managers_left reproduced")
        print(f"war_variables.dta: {ok:,} of {n:,} balance-sheet values and {s_ok:,} of {s_n:,} firms' "
              f"share_managers_left reproduced")
        sys.exit(0 if ok == n and ok2 == n2 and rule1 and rule2 else 1)
    data = read_excerpt(EXCERPT)
    ok, n = replay(data, u, EXCERPT, RECIPES, table)
    s_ok, s_n, rule = replay_share(data, z, EXCERPT, table)
    write_compare("compare.csv", data, table, variables)
    print(f"{ok + s_ok:,} of {n + s_n:,} values reproduced ({ok:,} of {n:,} balance-sheet values, {s_ok} of {s_n} firms' "
          f"{SHARE}; the other {s_n - s_ok} regenerated outside {SHARE_LO}-{SHARE_HI})")
    sys.exit(0 if ok == n and rule else 1)


if __name__ == "__main__":
    main()
