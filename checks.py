"""Checks on the five reproduced variables, most of which need no generator.

    python checks.py                      # the excerpt in this repository (firm ids 1-50, 1940-50)
    python checks.py --package DATASETS   # the package's datasets folder (needs pandas); the README's numbers

1. Each ratio (variable / input) stays inside the round bounds of its recipe, in every year.
2. Each ratio is flat between the bounds: Kolmogorov-Smirnov distance from a uniform on the bounds,
   excess kurtosis (uniform: -1.2) and SD / ((b - a) / sqrt 12) (uniform: 1).
3. Each ratio is redrawn every year: correlation of a firm's ratio with its ratio the year before.
4. Capital is larger than total assets in every firm-year.
5. Control: the same test as replay.py against the neighbouring blocks of draws.
Package only:
6. Inventory is larger than current assets in a quarter of firm-years.
7. current_assets / capital in app_main_outcomes_yearly.dta, 1935-1955 (checks 1-3).
8. Table 1 of the paper (1939) and summary_stats.dta: which of its values are the reproduced ones.
9. investment in app_main_outcomes_yearly.dta equals war_variables.dta's, and ln_investment = log(investment).
10. The draws before block 4 and after block 7: no stored variable, and no ratio of two stored
   variables, lines up with them.
share_managers_left (11-12 also on the excerpt):
11. One value per firm; the cut-offs between the firms that are reproduced and the 41 that are not;
    where the pass lies when the session is read as rnormal() draws from output 0.
12. Control: the same test against the rnormal() draws 12,000 later.
13. Nonapplicant firms (summary_stats_nonapp.dta) against the continuation of the stream.
14. The paper's range (4% to 73%) and Figure A10's tertiles (median_managers in app_main_outcomes_yearly.dta).
"""
import argparse
import sys

import numpy as np

import replay

RATIOS = [(var, inp, a, b, block) for block, var, inp, a, b, _ in replay.RECIPES]


def ks_uniform(x, a, b):
    z = np.sort((x - a) / (b - a))
    n = len(z)
    i = np.arange(1, n + 1)
    return max(np.max(i / n - z), np.max(z - (i - 1) / n))


def excess_kurtosis(x):
    d = x - x.mean()
    return np.mean(d ** 4) / np.mean(d ** 2) ** 2 - 3


def lag_corr(ids, years, r):
    """Correlation of a firm's value with its value in the previous year (consecutive years only)."""
    order = np.lexsort((years, ids))
    i, y, v = ids[order], years[order], r[order]
    same = (i[1:] == i[:-1]) & (y[1:] == y[:-1] + 1) & np.isfinite(v[1:]) & np.isfinite(v[:-1])
    return np.corrcoef(v[1:][same], v[:-1][same])[0, 1], int(same.sum())


def ratio_checks(data, ratios, label):
    print(f"\n{label}")
    ids, years = data["id"], data["year"]
    for var, inp, a, b, _ in ratios:
        r = data[var].astype(np.float64) / data[inp].astype(np.float64)
        ok = np.isfinite(r)
        x = r[ok]
        yrs = years[ok]
        inside = all(a * (1 - 3e-7) <= x[yrs == y].min() and x[yrs == y].max() <= b * (1 + 3e-7) for y in np.unique(yrs))
        sd_ratio = x.std() / ((b - a) / np.sqrt(12))
        c, npairs = lag_corr(ids, years, r)
        print(f"  {var} / {inp}: n = {len(x):,}; min {x.min():.6f}, max {x.max():.6f} (bounds {a:g}, {b:g}); "
              f"inside the bounds in every one of {len(np.unique(yrs))} years: {'yes' if inside else 'NO'}")
        print(f"      KS distance from uniform({a:g}, {b:g}) = {ks_uniform(x, a, b):.4f} "
              f"(1% critical value {1.63 / np.sqrt(len(x)):.4f}); excess kurtosis {excess_kurtosis(x):.3f}; "
              f"SD / ((b - a) / sqrt 12) = {sd_ratio:.3f}; year-to-year correlation {c:.3f} ({npairs:,} pairs)")


def capital_vs_total_assets(data):
    ok = np.isfinite(data["capital"]) & np.isfinite(data["total_assets"])
    cap, ta = data["capital"][ok].astype(np.float64), data["total_assets"][ok].astype(np.float64)
    q = cap / ta
    print(f"\n4. capital > total_assets in {int((cap > ta).sum()):,} of {int(ok.sum()):,} firm-years; "
          f"capital / total_assets runs from {q.min():.3f} to {q.max():.3f}")


def control(data, u):
    print("\n5. Control: share of rows within 3e-7 when each variable is tested against another block of draws")
    for block, var, inp, a, b, ab in replay.RECIPES:
        pub, x = data[var].astype(np.float64), data[inp].astype(np.float64)
        ok = np.isfinite(pub) & np.isfinite(x)
        out = []
        for k in (block - 1, block, block + 1):
            g = x * (a + (b - a) * u[replay.draw_index(k, data["id"], data["year"])])
            share = np.mean(np.abs(pub[ok] / g[ok] - 1) < replay.TOL)
            out.append(f"block {k}: {share * 100:.3f}%")
        print(f"  {var}: " + "; ".join(out) + f"  (block {block} is the recipe's)")


def package_checks(d, u):
    import pandas as pd
    w = pd.read_stata(f"{d}/war_variables.dta", columns=["id", "year", "inventory", "current_assets"],
                      convert_categoricals=False)
    m = pd.read_stata(f"{d}/app_main_outcomes_yearly.dta", columns=["id", "year", "inventory", "current_assets", "capital"],
                      convert_categoricals=False)
    print("\n6. inventory > current_assets (the paper treats inventory as part of current assets)")
    for name, df in (("war_variables.dta", w), ("app_main_outcomes_yearly.dta", m)):
        ok = df.inventory.notna() & df.current_assets.notna()
        over = ok & (df.inventory > df.current_assets)
        firms = df.loc[over, "id"].nunique()
        print(f"  {name}: {int(over.sum()):,} of {int(ok.sum()):,} firm-years ({over.sum() / ok.sum() * 100:.1f}%), "
              f"{firms:,} of {df.id.nunique():,} firms at least once")

    data = {"id": m.id.to_numpy(np.int64), "year": m.year.to_numpy(np.int64),
            "current_assets": m.current_assets.to_numpy(np.float32), "capital": m.capital.to_numpy(np.float32)}
    ratio_checks(data, [RATIOS[2]], "7. app_main_outcomes_yearly.dta, 1935-1955 (checks 1-3)")

    print("\n8. Table 1 (1939) and summary_stats.dta (no firm id; 1939-1945)")
    s = pd.read_stata(f"{d}/summary_stats.dta", columns=["year", "current_assets", "total_assets"], convert_categoricals=False)
    s39 = s[s.year == 1939]
    for c in ("current_assets", "total_assets"):
        v = s39[c].to_numpy(np.float64)
        print(f"  {c}, 1939: n = {len(v):,}, mean {v.mean():.2f}, SD {v.std(ddof=1):.2f}, min {v.min():.2f}, "
              f"max {v.max():.2f} (millions)")
    wt = pd.read_stata(f"{d}/war_variables.dta", columns=["year", "total_assets"], convert_categoricals=False)
    for y in range(1939, 1946):
        sv = s[s.year == y]
        mv = set((m.loc[(m.year == y) & m.current_assets.notna(), "current_assets"].to_numpy(np.float64) / 1e6)
                 .astype(np.float32).tolist())
        hit = sum(x in mv for x in sv.current_assets.to_numpy(np.float32).tolist())
        line = (f"  {y}: current_assets: {hit:,} of {len(sv):,} values equal (as stored) a value of "
                f"app_main_outcomes_yearly.dta / 1e6, which has {len(mv):,} distinct non-missing values that year")
        if y >= 1940:
            tv = set((wt.loc[(wt.year == y) & wt.total_assets.notna(), "total_assets"].to_numpy(np.float64) / 1e6)
                     .astype(np.float32).tolist())
            th = sum(x in tv for x in sv.total_assets.to_numpy(np.float32).tolist())
            line += f"; total_assets: {th:,} of {len(sv):,} equal a value of war_variables.dta / 1e6"
        print(line)

    print("\n9. investment in app_main_outcomes_yearly.dta (the file behind appendix Table A6, 'Log investment')")
    a = pd.read_stata(f"{d}/app_main_outcomes_yearly.dta", columns=["id", "year", "investment", "ln_investment"],
                      convert_categoricals=False)
    wi = pd.read_stata(f"{d}/war_variables.dta", columns=["id", "year", "investment"], convert_categoricals=False)
    j = wi.merge(a, on=["id", "year"], suffixes=("_war", "_main"))
    ok = j.investment_war.notna() & j.investment_main.notna()
    same = int((j.investment_war[ok] == j.investment_main[ok]).sum())
    pos = a.investment > 0
    logs = int((np.abs(a.ln_investment[pos] - np.log(a.investment[pos].astype(np.float64))) < 1e-5).sum())
    print(f"  firm-years in both files with investment: {int(ok.sum()):,}; identical: {same:,}")
    print(f"  ln_investment = log(investment) within 1e-5 in {logs:,} of {int(pos.sum()):,} firm-years with investment > 0")

    print("\n10. Other blocks of draws: largest |correlation| of draw u with any stored float variable v, or any")
    print("   ratio v / y of two of them (war_variables.dta, rows in id-year order; a recipe v = y * runiform(a, b)")
    print("   or v = runiform(a, b) gives 1.000)")
    full = pd.read_stata(f"{d}/war_variables.dta", convert_categoricals=False)
    cols = [c for c in full.columns if full[c].dtype.kind == "f" and full[c].nunique() > 1000]
    V = full[cols].to_numpy(np.float64)
    idx0 = replay.YEARS * (full.id.to_numpy(np.int64) - 1) + (full.year.to_numpy(np.int64) - replay.FIRST_YEAR)
    print(f"   {len(cols)} float variables with more than 1,000 distinct values; {len(cols):,} levels and "
          f"{len(cols) * (len(cols) - 1):,} ratios per block")
    blocks = list(range(12))
    Ub = np.stack([u[k * replay.PANEL + idx0] for k in blocks], axis=1)          # rows x blocks
    best = {k: (0.0, "") for k in blocks}
    for j in range(-1, len(cols)):
        with np.errstate(divide="ignore", invalid="ignore"):
            R = V if j < 0 else V / V[:, [j]]
        M = np.isfinite(R)
        if j >= 0:
            M[:, j] = False
        n = M.sum(0)
        keep = n >= 1000
        Rm = np.where(M, R, 0.0)
        mean = Rm.sum(0) / np.maximum(n, 1)
        Rc = np.where(M, R - mean, 0.0)
        sd = np.sqrt((Rc ** 2).sum(0) / np.maximum(n, 1))
        keep &= sd > 0
        Rc = Rc / np.where(sd > 0, sd, 1.0)
        Mf = M.astype(np.float64)
        Su, Suu, Sru = Mf.T @ Ub, Mf.T @ Ub ** 2, Rc.T @ Ub                       # columns x blocks
        varu = Suu - Su ** 2 / np.maximum(n, 1)[:, None]
        with np.errstate(divide="ignore", invalid="ignore"):
            corr = np.nan_to_num(np.abs(Sru) / np.sqrt(n[:, None] * np.maximum(varu, 1e-300)))
        corr[~keep, :] = 0.0
        for b in blocks:
            i = int(np.argmax(corr[:, b]))
            if corr[i, b] > best[b][0]:
                best[b] = (float(corr[i, b]), cols[i] + ("" if j < 0 else " / " + cols[j]))
    for k in blocks:
        c, where = best[k]
        print(f"  block {k:2d} (draws {k * replay.PANEL:,}-{(k + 1) * replay.PANEL - 1:,}): {c:.3f} ({where})")


def share_checks(d, w):
    """11-14: share_managers_left (session B: rnormal() from 64-bit output 385,552)."""
    S = replay.SHARE
    if d:
        data = replay.read_dta(f"{d}/war_variables.dta", ["id", "year", S])
    else:
        data = replay.read_excerpt(replay.EXCERPT)
    ids, x = data["id"], data[S]
    firms = np.unique(ids)
    vals = [np.unique(x[(ids == f) & np.isfinite(x)]) for f in firms]
    print(f"\n11. {S}: {sum(len(v) == 1 for v in vals):,} of {len(firms):,} firms have one value in every year "
          f"with data")
    fx = np.array([v[0] for v in vals], dtype=np.float32)
    zall, p = [], replay.SHARE_START
    for _ in range(12_000 + replay.FIRMS):
        z1, p = replay.rnormal(w, p)
        zall.append(z1)
    zall = np.array(zall)
    z = zall[firms - 1]
    g = replay.SHARE_MEAN + replay.SHARE_SD * z
    ok = g.astype(np.float32) == fx
    print(f"  reproduced (identical as stored): {int(ok.sum()):,} of {len(firms):,} firms")
    print(f"  regenerated value of reproduced firms: {g[ok].min():.8f} to {g[ok].max():.8f} "
          f"(z {z[ok].min():.6f} to {z[ok].max():.6f})")
    hi, lo = ~ok & (g > replay.SHARE_MEAN), ~ok & (g < replay.SHARE_MEAN)
    if hi.any():
        print(f"  not reproduced, regenerated above: {int(hi.sum())} firms, {g[hi].min():.8f} to {g[hi].max():.8f} "
              f"(z {z[hi].min():.6f} to {z[hi].max():.6f})")
    if lo.any():
        print(f"  not reproduced, regenerated below: {int(lo.sum())} firms, {g[lo].min():.8f} to {g[lo].max():.8f} "
              f"(z {z[lo].min():.6f} to {z[lo].max():.6f})")
    if (~ok).any():
        print(f"  stored values of the firms not reproduced: {fx[~ok].min():.6f} to {fx[~ok].max():.6f}; "
              f"firm ids {', '.join(str(int(f)) for f in firms[~ok])}")
    starts, q = set(), 0                                  # parse from output 0 up to the pass
    while q <= replay.SHARE_START:
        starts.add(q)
        _, q = replay.rnormal(w, q)
    print(f"  read as rnormal() draws from output 0, a draw starts at output {replay.SHARE_START:,}: "
          f"{replay.SHARE_START in starts} (draw {sorted(starts).index(replay.SHARE_START):,})")
    worst = 0
    for s0 in range(1, 2001):                             # other starting outputs fall into step
        q, k = s0, 0
        while q not in starts:
            _, q = replay.rnormal(w, q)
            k += 1
        worst = max(worst, k)
    print(f"  parses starting at outputs 1-2,000 fall into step with the parse from output 0 within {worst} draws")
    zc = zall[12_000 + firms - 1]
    gc = (replay.SHARE_MEAN + replay.SHARE_SD * zc).astype(np.float32)
    print(f"\n12. Control: the same test with the draws 12,000 later: {int((gc == fx).sum())} of {len(firms):,} firms "
          f"identical, {int((np.abs(fx / gc - 1) < replay.TOL).sum())} within 3e-7")
    if not d:
        return
    import pandas as pd
    n = pd.read_stata(f"{d}/summary_stats_nonapp.dta", columns=["id", "year", "applied", S], convert_categoricals=False)
    n = n[(n.year == 1939) & (n.applied == 0)].sort_values("id")
    nx = n[S].to_numpy(np.float32)
    nid = n.id.to_numpy(np.int64)
    w2 = replay.words(replay.SHARE_START + 4 * (nid.max() + 100))
    zz, p = [], replay.SHARE_START
    for _ in range(nid.max()):
        z1, p = replay.rnormal(w2, p)
        zz.append(z1)
    zz = np.array(zz)
    gn = (replay.SHARE_MEAN + replay.SHARE_SD * zz[nid - 1]).astype(np.float32)
    print(f"\n13. Nonapplicant firms in summary_stats_nonapp.dta (1939): {len(nx):,} firms, ids {nid.min():,}-{nid.max():,}, "
          f"{S} {np.nanmin(nx):.4f} to {np.nanmax(nx):.4f}; equal to the stream continued in id order "
          f"(draw = id - 1): {int((gn == nx).sum())}; within 3e-7: {int((np.abs(nx / gn - 1) < replay.TOL).sum())}")
    print(f"\n14. Applicant firms' stored {S}: min {fx.min():.6f}, max {fx.max():.6f}, median {np.median(fx):.6f}")
    a = pd.read_stata(f"{d}/app_main_outcomes_yearly.dta", columns=["id", "median_managers"], convert_categoricals=False)
    t = a.groupby("id").median_managers.max().dropna()
    share = pd.Series(fx, index=firms)
    for k in sorted(t.unique()):
        v = share[t.index[t == k]]
        print(f"  median_managers = {int(k)} (Figure A10, panels D-F): {len(v):,} firms, {S} {v.min():.6f} to {v.max():.6f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--package", metavar="DATASETS", help="the replication package's datasets folder")
    args = ap.parse_args()
    cols = ["id", "year", "annual_sales", "revenues", "investment", "capital", "current_assets", "total_assets"]
    if args.package:
        data = replay.read_dta(f"{args.package}/war_variables.dta", cols)
        label = "war_variables.dta, 1940-1950"
    else:
        data = replay.read_excerpt(replay.EXCERPT)
        label = f"{replay.EXCERPT} (firm ids 1-50, 1940-1950)"
    ratio_checks(data, RATIOS, "1-3. " + label)
    capital_vs_total_assets(data)
    u = replay.stream(12 if args.package else 9)
    control(data, u)
    if args.package:
        package_checks(args.package, u)
    share_checks(args.package, replay.words(replay.SHARE_START + 4 * (replay.FIRMS + 12_000)))


if __name__ == "__main__":
    main()
