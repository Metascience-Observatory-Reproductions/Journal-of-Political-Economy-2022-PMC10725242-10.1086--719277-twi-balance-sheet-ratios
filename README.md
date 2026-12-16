# Reproducing data in "The Dynamics and Spillovers of Management Interventions: Evidence from the Training Within Industry Program" with a random number generator

**Summary**

- In the paper's replication package, `revenues`, `investment`, `current_assets` and `total_assets`
  of `war_variables.dta` (11,575 applicant firms, 1940–1950) each equal another variable times a
  Stata `runiform(a, b)` draw on round bounds: **500,911 of 500,916 values** reproduced. The draws
  are consecutive outputs of a freshly launched Stata (seed 123456789), one per firm-year of the
  1935–1955 panel; the main analysis file's `current_assets` gives 175,998 of 176,003.
- The **share of top managers who left** (`share_managers_left`, one value per firm) equals
  `0.52 + 0.08 × rnormal()` from another fresh Stata session, firm ids 1 to 11,575 in order:
  **11,534 of 11,575 firms**. The other 41 are exactly the firms regenerated above 0.73 or below
  0.25. It defines the groups of the manager-turnover analysis (appendix Figure A10).
- **Added 15 December 2026.** The yearly **share of drafted employees** (`share_drafted_year`,
  1942–1945) equals `runiform(.03, .085)`, the first 46,300 draws of a fresh session: **46,300 of
  46,300 values**. Their sum per firm is Table 1's "Share drafted employees (1942–45)".
  **Inventory** equals `capital × runiform(.10, .15)` from the same stream as the four variables
  above in every firm-year of the nontrained firms but one (58,693 of 58,694) and in trained firms
  before training; from the year of training on, 61% of trained firms' values differ from it.
- The paper describes all seven as measured (annual reports; lists of top executives; replacement
  schedules). The package
  says its datasets were made by "simply stripping identifying information". No do-file builds these
  datasets or draws these numbers; we found no statement that any is simulated or imputed.
- As built, capital exceeds total assets in every firm-year. The reproduced values also enter
  Table 1 (current assets) and appendix Table A6 ("Log investment").

**Paper.** Bianchi N., Giorcelli M. "The Dynamics and Spillovers of Management Interventions:
Evidence from the Training Within Industry Program." *Journal of Political Economy* 2022; 130(6):
1630–1675. [doi:10.1086/719277](https://doi.org/10.1086/719277) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC10725242) (author manuscript).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** They are in the paper's replication package, the journal's
   supplemental material for [doi:10.1086/719277](https://doi.org/10.1086/719277) (on the article
   page, "Supplemental Material"; in the copy used here the package is `datasets.zip`,
   `do_files.zip` and `JPE-2020-0781_descriptions.pdf`). Unzip `datasets.zip`. The values are the
   variables `revenues`, `investment`, `current_assets`, `total_assets` and `share_managers_left` of
   `datasets/war_variables.dta` (all 127,325 rows; 125,229 have data), with the inputs
   `annual_sales` and `capital` of the same rows; `current_assets` of
   `datasets/app_main_outcomes_yearly.dta`; and `share_managers_left` of
   `datasets/summary_stats_nonapp.dta` (1939, `applied == 1`). `war_variables_excerpt.csv` in this
   repository is a copy of those columns of `war_variables.dta` for firm ids 1–50, 1940–1950 (550
   rows, 11 without data), written by `make_excerpt.py` so that each value reads back exactly.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Journal-of-Political-Economy-2022-PMC10725242-10.1086--719277-twi-balance-sheet-ratios.git
   cd Journal-of-Political-Economy-2022-PMC10725242-10.1086--719277-twi-balance-sheet-ratios
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses no Stata: `replay.py` contains Stata's generator, the 64-bit Mersenne Twister
   (MT19937-64), and its `rnormal()` in plain Python. It first checks them against the values the
   Stata manual prints ([R] set seed) and against values exported from Stata 19 (*Technical notes*).
   pandas is needed only for step 6.
4. **Run the replay** on the excerpt:
   ```
   python replay.py
   ```
   ```
   generator check: runiform() seed 123456789 0.348871704556195 0.266885709753138 (manual) -> ok; seed 42 0.7551555329545391 0.6390313938546975 (Stata 19) -> ok; rnormal() first 6 draws within 1e-13 of Stata 19 -> ok
   session B: the share_managers_left pass uses outputs 385,552-421,482

   war_variables_excerpt.csv: 550 firm-years, firm ids 1-50, years 1940-1950
     revenues = annual_sales * runiform(2, 7), draws 972,300-1,215,374: 539 of 539 reproduced; 460 identical as stored; largest relative difference among reproduced 1.7e-07
     investment = revenues * runiform(.10, .28), draws 1,215,375-1,458,449: 539 of 539 reproduced; 462 identical as stored; largest relative difference among reproduced 2.0e-07
     current_assets = capital * runiform(.10, .20), draws 1,458,450-1,701,524: 539 of 539 reproduced; 460 identical as stored; largest relative difference among reproduced 1.3e-07
     total_assets = capital * runiform(.45, .60), draws 1,701,525-1,944,599: 539 of 539 reproduced; 456 identical as stored; largest relative difference among reproduced 1.9e-07
     share_managers_left = 0.52 + 0.08 * rnormal(), outputs from 385,552: 49 of 50 firms reproduced; 49 identical as stored
       regenerated value inside 0.25-0.73: 49 firms, of which reproduced 49; outside: 1 firms, of which reproduced 0
       not reproduced, e.g. firm id 19: published 0.23378755152225494, generated 0.8199095621684209
     wrote compare.csv
   2,205 of 2,206 values reproduced (2,156 of 2,156 balance-sheet values, 49 of 50 firms' share_managers_left; the other 1 regenerated outside 0.25-0.73)
   ```
   Success is the last line, `2,205 of 2,206 values reproduced` with firm 19's regenerated value
   outside 0.25–0.73, and exit status 0. `replay.py` exits 1 if any balance-sheet value is not
   reproduced, if any firm inside 0.25–0.73 is not reproduced, or if any firm outside it is. It
   writes `compare.csv`: published, generated and diff for every value.
5. **Check it by hand, without this repository's code.** Paste into Python (NumPy only for the
   float conversion). It regenerates `total_assets` of firm id 1 for 1940–1943 from its `capital`:
   ```python
   import numpy as np
   M, mt = 2**64 - 1, [123456789]                      # Stata 14+ at launch: mt64, seed 123456789
   for i in range(1, 312):
       mt.append((6364136223846793005 * (mt[-1] ^ (mt[-1] >> 62)) + i) & M)
   def runiform():
       while True:
           for i in range(312):
               y = (mt[i] & 0xFFFFFFFF80000000) | (mt[(i + 1) % 312] & 0x7FFFFFFF)
               mt[i] = mt[(i + 156) % 312] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
           for x in mt:
               x ^= (x >> 29) & 0x5555555555555555; x ^= (x << 17) & 0x71D67FFFEDA60000
               x ^= (x << 37) & 0xFFF7EEE000000000; x ^= x >> 43
               yield ((x >> 11) | 1) * 2.0**-53
   g = runiform(); u = [next(g) for _ in range(1944600)]
   capital = {1940: 143540192, 1941: 144097840, 1942: 137555040, 1943: 124902344}   # firm id 1
   for year, k in capital.items():
       i = 7 * 243075 + 21 * (1 - 1) + (year - 1935)                                 # block 7: total_assets
       t = k * (0.45 + (0.60 - 0.45) * u[i])
       print(year, f"draw {i:,}  u = {u[i]:.9f}  total_assets = {t:,.1f}, as a float {int(np.float32(t)):,}")
   ```
   ```
   1940 draw 1,701,530  u = 0.501963999  total_assets = 75,400,887.7, as a float 75,400,888
   1941 draw 1,701,531  u = 0.927384589  total_assets = 84,889,145.4, as a float 84,889,144
   1942 draw 1,701,532  u = 0.864404922  total_assets = 79,735,256.0, as a float 79,735,256
   1943 draw 1,701,533  u = 0.513664793  total_assets = 65,829,745.3, as a float 65,829,744
   ```

   | firm id 1, `war_variables.dta` | `capital` | `total_assets` published | generated |
   |---|---|---|---|
   | 1940 | 143,540,192 | 75,400,888 | 75,400,887.7 |
   | 1941 | 144,097,840 | 84,889,152 | 84,889,145.4 |
   | 1942 | 137,555,040 | 79,735,256 | 79,735,256.0 |
   | 1943 | 124,902,344 | 65,829,744 | 65,829,745.3 |

   Three of the four stored values are the nearest float to the generated number; 1941 is the
   neighbouring float, 7.8 parts in 100 million away (see *Technical notes*). For
   `share_managers_left`, `python generate.py` (the program under *Finding*, standard library only)
   writes `share_managers_left.csv`; its first four rows are the values in the table under *Finding*.
6. **The whole package.** Put the unzipped `datasets` folder at `sources/datasets` and run
   ```
   python replay.py --package sources/datasets
   ```
   It tests every row of `war_variables.dta`, `current_assets` of `app_main_outcomes_yearly.dta` and
   the applicants' `share_managers_left` in `summary_stats_nonapp.dta`, lists what it does not
   reproduce, overwrites `compare.csv` with all 127,325 rows, and exits with status 1 because of the
   values of firm 6986 listed under *Not explained*. Its last lines:
   ```
   app_main_outcomes_yearly.dta: 175,998 of 176,003 current_assets values reproduced
   summary_stats_nonapp.dta: 11,534 of 11,575 applicant firms' share_managers_left reproduced
   war_variables.dta: 500,911 of 500,916 balance-sheet values and 11,534 of 11,575 firms' share_managers_left reproduced
   ```
7. **Stata.** `replay.do` does the same in Stata 14 or later: `do replay.do "sources/datasets"` in a
   fresh session. **This file was written without access to Stata and has not itself been run.** The same recipe has been run in Stata: an independent economist reproduced all five variables in Stata 15.1 from their own do-file (reported 15 December 2026), with the same counts, including 11,534 of 11,575 firms for `share_managers_left`. Part B of `replay.do` cannot
   recreate the session that made `share_managers_left`, since the first 385,552 outputs of that
   session were used for something unknown; it moves the generator to the same output with 385,552
   `runiform()` calls instead.

8. **Drafted share and inventory.** `python replay_more.py` runs on
   `drafted_inventory_excerpt.csv` (firm ids 1–50) and ends with `all checked values reproduced`;
   `python replay_more.py --package sources/datasets` tests every row. From its output:
   ```
   war_variables.dta (11,575 applicant firms, 1940-1950)
     share_drafted_year = runiform(.03, .085), draws 0-46,299: 46,300 of 46,300 reproduced; 35,050 identical as stored; years 1942-1945
     inventory = capital * runiform(.10, .15), draws 5,623,424-5,866,488: 99,207 of 125,229 reproduced; 58,833 identical as stored
       treatment_full == 0: 58,693 of 58,694 firm-years reproduced
       treatment_full == 1: 40,514 of 66,535 firm-years reproduced
   ```

## Dataset

The paper (section III.B, "Data on Firm Performance") says: "We constructed a panel data set of firm
outcomes between 1935 and 1955, using information from the annual reports collected by the Mergent
Archives", and "The balance sheets report, among other variables, the value of inventory, current
assets, investments, and capital." Section III.C adds that "inventory accounted for more than 80% of
current assets".

The online appendix, Table B1 ("List, Definition, and Sources of Variables", p. B5), defines Revenues
as "Annual operating revenues", Current assets as "Assets that can be converted to cash within one
year or less", Total assets as "Total amount of assets" and Investment as "Difference between current
and lagged value of gross fixed assets", each with the source "Firm-year, Financial Statement,
1935-1955".

**Share of managers leaving.** Table B1 has no entry for it. Section VII.B ("Loss of Human Capital",
pp. 1669–1670) says: "we use the names of the top executives who are included in the firms'
financial reports to measure the share of top managers leaving the firm between the end of the
training and 1955, the last year available in our sample. Between 4% and 73% of top executives left
their firms in the years after the program." The notes to appendix Figure A10 and Table A17 add: "To
compute this variable, we compare the list of top executives in 1955 (or last year in which a firm is
observed) to the list of top executives in period 0, the year of the TWI training." The stored values
run from 0.0385 to 0.7300 (observation 14), the range the text states.

**Drafted share and inventory.** Section III.A says the replacement schedules gave "the share of
drafted employees, of each firm between 1941 and 1945". Table 1, Panel C prints "Share drafted
employees (1942–45)" as .23 / .03 / .13 / .33 (mean, SD, minimum, maximum); section VII.B reports
"mobilization rates of their workforce between 13% and 33%". Figure A10, panels A–C, splits firms
by `median_draftees`, the tertile of `share_drafted_tot` (observation 16). Table 1, Panel A prints Inventory
as 15.37 / 6.24 / 5.21 / 181.02; `ln_inventory` is an outcome in the do-files for Tables 3–5,
appendix Tables A9–A11, A13 and A17 and Figure A4, panel D ("Inventory").

**Where it is used.** No do-file reads `share_managers_left` itself. `JPE-2020-0781_figureA10.do`
estimates Figure A10, panels D–F (sales, TFP and ROA by tertile of managers leaving; the main text
cites them as "table A10, panels D–F"), separately for each value of `median_managers` in
`app_main_outcomes_yearly.dta`, which is the tertile of `share_managers_left` (observation 14).
`JPE-2020-0781_tableA17.do` uses `above_median_managers` from `practices_managers.dta`, which has no
firm id, so its link to these values could not be checked.

The package's description file (`JPE-2020-0781_descriptions.pdf`, section 1) says: "Most
intermediate datasets are created simply stripping identifying information and keeping the variables
required to generate the results." Neither the paper, the appendix nor the package says that any of
these variables is simulated, imputed or perturbed.

**Authors' code.** A text search of all 42 do-files for `runiform`, `uniform(`, `rnormal`,
`invnormal`, `set seed` and `seed(` finds only the option `bootstrap(50) seed(26)` of the 18 `wyoung`
commands in `JPE-2020-0781_tableA10.do` (bootstrapped multiple-testing p-values). No do-file saves a
dataset other than temporary files, and none creates the files above; they are only read (`use`).
The do-files were read as text and not run.

## Finding

In Stata these lines give the same numbers (a reconstruction; the package has no such code). The lines for
the four balance-sheet variables and `share_managers_left` were confirmed in Stata 15.1 by an independent
economist; the `share_drafted_year` and `inventory` lines and the filler draws are translated from
`replay_more.py` and have not been run in Stata.

Session A (uniform draws):

```stata
clear
set seed 123456789     // the state of a newly opened Stata 14 or later; a fresh session needs no set seed
set obs 243075         // one row per firm and year: ids 1-11,575 x 1935-1955, in id-year order
generate long id  = ceil(_n / 21)
generate int year = 1935 + mod(_n - 1, 21)
* merge 1:1 id year with the package's annual_sales and capital here

generate share_drafted_year = runiform(.03, .085) if inrange(year, 1942, 1945)   // draws 0-46,299
forvalues k = 1/3 {
    generate double unused`k' = runiform()              // draws 46,300-972,299 (926,000 draws),
}                                                       // not identified
generate double unused4 = runiform() if _n <= 196775
generate revenues       = annual_sales * runiform(2, 7)       // draws 972,300-1,215,374
generate investment     = revenues     * runiform(.10, .28)   // draws 1,215,375-1,458,449
generate current_assets = capital      * runiform(.10, .20)   // draws 1,458,450-1,701,524
generate total_assets   = capital      * runiform(.45, .60)   // draws 1,701,525-1,944,599
forvalues k = 5/19 {
    generate double unused`k' = runiform()              // draws 1,944,600-5,623,418 (3,678,819 draws),
}                                                       // not identified
generate double unused20 = runiform() if _n <= 32694
generate inventory      = capital      * runiform(.10, .15)   // draws 5,623,419-5,866,493
* stored inventory differs in 61% of trained firms' years from the year of training on (not traced)
```

Session B (normal draws), another fresh session:

```stata
clear
set seed 123456789
set obs 385552
generate double skip = runiform()       // outputs 0-385,551, used by something not identified
clear
set obs 11575                           // one row per applicant firm, ids 1-11,575 in order
generate long id = _n
generate float share_managers_left = rnormal(.52, .08)   // outputs 385,552-421,482
* 41 firms with a value above .73 or below about .25 hold other values in the file (not traced)
```

The same random numbers in plain Python (`generate.py`, a complete program; it writes the four
multipliers for all 243,075 firm-years to `multipliers.csv`, each variable being its input times
the multiplier, and the regenerated `share_managers_left` of every applicant firm):

```python
# Stata's random numbers in two freshly launched Stata 14+ sessions, in plain Python. Session A writes
# multipliers.csv: per firm-year, the four runiform(a, b) values that, times the input variable, give
# revenues, investment, current_assets and total_assets. Session B writes share_managers_left.csv.
import math


def mt64_outputs():
    """Stata's default generator, mt64: the 64-bit Mersenne Twister, seeded with 123456789 at launch."""
    mask = 2**64 - 1
    mt = [123456789]
    for i in range(1, 312):
        mt.append((6364136223846793005 * (mt[i - 1] ^ (mt[i - 1] >> 62)) + i) & mask)
    while True:
        for i in range(312):                                      # refill the state
            y = (mt[i] & 0xFFFFFFFF80000000) | (mt[(i + 1) % 312] & 0x7FFFFFFF)
            mt[i] = mt[(i + 156) % 312] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
        for x in mt:                                              # temper each word
            x ^= (x >> 29) & 0x5555555555555555
            x ^= (x << 17) & 0x71D67FFFEDA60000
            x ^= (x << 37) & 0xFFF7EEE000000000
            x ^= x >> 43
            yield x

def runiform(x):
    """runiform() from one output: the top 53 bits with the lowest bit set, times 2^-53."""
    return ((x >> 11) | 1) * 2.0**-53

# ---------------- Session A: runiform(), one draw per firm-year, firms 1-11,575 x years 1935-1955
out = mt64_outputs()
rows = [(firm, year) for firm in range(1, 11576) for year in range(1935, 1956)]
for block in range(4):                    # draws 0 - 972,299: four variables made first (not identified)
    for row in rows:
        next(out)
# draws 972,300 - 1,215,374: revenues = annual_sales * runiform(2, 7)
m_revenues = [2 + (7 - 2) * runiform(next(out)) for row in rows]
# draws 1,215,375 - 1,458,449: investment = revenues * runiform(.10, .28)
m_investment = [0.10 + (0.28 - 0.10) * runiform(next(out)) for row in rows]
# draws 1,458,450 - 1,701,524: current_assets = capital * runiform(.10, .20)
m_current_assets = [0.10 + (0.20 - 0.10) * runiform(next(out)) for row in rows]
# draws 1,701,525 - 1,944,599: total_assets = capital * runiform(.45, .60)
m_total_assets = [0.45 + (0.60 - 0.45) * runiform(next(out)) for row in rows]
with open("multipliers.csv", "w") as f:
    f.write("id,year,m_revenues,m_investment,m_current_assets,m_total_assets\n")
    for k, (firm, year) in enumerate(rows):
        f.write(f"{firm},{year},{m_revenues[k]!r},{m_investment[k]!r},{m_current_assets[k]!r},{m_total_assets[k]!r}\n")

# ---------------- Session B: rnormal(), Knuth's Algorithm M with 31 cells of width 1/8 (alias table)
H, TAIL = 0.125, 3.875
half_density = [2 * math.exp(-((c + 1) * H) ** 2 / 2) / math.sqrt(2 * math.pi) for c in range(31)]
rect = [H * d for d in half_density]                                   # rectangle of cell c
wedge = [math.erfc(c * H / math.sqrt(2)) - math.erfc((c + 1) * H / math.sqrt(2)) - rect[c] for c in range(31)]
first = [("rect", 0)] + [("rect", k - 1) for k in range(1, 32)] + [("wedge", c) for c in range(31)] + [("tail", 0)]
first[15] = ("rect", 14)
second = [0] + list(range(1, 15)) + [14] + [1, 1, 1, 2, 2, 3, 3, 5, 5, 7, 8, 8, 9, 10, 11, 12, 0, 1, 2, 3, 0, 1, 4, 2,
                                            5, 3, 0, 1, 4, 6, 2, 5, 3, 7, 0, 1, 4, 6, 2, 8, 5, 3, 7, 9, 0, 1, 4, 6]
cut = [1.0] * 16 + [64 * rect[k - 1] for k in range(16, 32)] + [64 * w for w in wedge] \
      + [64 * math.erfc(TAIL / math.sqrt(2))]
given = [0.0] * 31                                                     # buckets 1-14: by mass balance
for k in range(16, 64):
    given[second[k]] += 1 - cut[k]
given[0] += 1
given[14] += 1
for k in range(1, 15):
    cut[k] = 64 * rect[k - 1] - given[k - 1]
    given[k] += 1 - cut[k]
steep = [1 / ((c + 1) * H * H) if c < 8 else 1 / math.expm1((((c + 1) * H) ** 2 - (c * H) ** 2) / 2) for c in range(31)]


def rnormal(out):
    negative = next(out) >> 63                                         # output 1: the sign
    k = int(runiform(next(out)) * 64)                                  # output 2: the bucket
    u = runiform(next(out))                                            # output 3: where in it
    kind, c = first[k]
    if u >= cut[k]:
        x = (second[k] + (u - cut[k]) / (1 - cut[k])) * H
    elif kind == "rect":
        x = (c + u / cut[k]) * H
    elif kind == "wedge":                                              # pairs of outputs until accepted
        while True:
            u1, u2 = runiform(next(out)), runiform(next(out))
            x = (c + min(u1, u2)) * H
            if abs(u1 - u2) <= steep[c] * math.expm1((((c + 1) * H) ** 2 - x * x) / 2):
                break
    else:                                                              # the tail beyond 3.875
        while True:
            u1, u2 = runiform(next(out)), runiform(next(out))
            x = math.sqrt(TAIL * TAIL - 2 * math.log(u2))
            if u1 * x < TAIL:
                break
    return -x if negative else x


out = mt64_outputs()
for k in range(385552):                   # outputs 0 - 385,551: used earlier in the session (unknown)
    next(out)
with open("share_managers_left.csv", "w") as f:
    f.write("id,share_managers_left\n")
    for firm in range(1, 11576):          # outputs 385,552 - 421,482: share_managers_left = rnormal(.52, .08)
        f.write(f"{firm},{0.52 + 0.08 * rnormal(out)!r}\n")
```

| session | 64-bit outputs (from 0) | recipe | values | reproduced | identical as stored |
|---|---|---|---|---|---|
| A | 972,300–1,215,374 | `revenues = annual_sales * runiform(2, 7)` | 125,229 firm-years | 125,229 | 105,872 (84.5%) |
| A | 1,215,375–1,458,449 | `investment = revenues * runiform(.10, .28)` | 125,229 | 125,228 | 105,841 (84.5%) |
| A | 1,458,450–1,701,524 | `current_assets = capital * runiform(.10, .20)` | 125,229 | 125,227 | 105,840 (84.5%) |
| A | 1,701,525–1,944,599 | `total_assets = capital * runiform(.45, .60)` | 125,229 | 125,227 | 105,985 (84.6%) |
| A | as above | `current_assets`, `app_main_outcomes_yearly.dta`, 1935–1955 | 176,003 | 175,998 | 145,669 (82.8%) |
| B | 385,552–421,482 | `share_managers_left = rnormal(.52, .08)`, firm ids 1–11,575 | 11,575 firms | 11,534 | 11,534 |

- **Session A draw index.** Firm id `id` (the ids are exactly 1 to 11,575) in year `y` takes draw
  `block × 243,075 + 21 × (id − 1) + (y − 1935)`, block 4 to 7; each `runiform()` takes one 64-bit
  output. 243,075 = 11,575 firms × 21 years, so each variable takes one draw for every firm-year of
  1935–1955, although `war_variables.dta` keeps only 1940–1950; the main file confirms that the draws
  cover all 21 years.
- **Session B.** `rnormal()` takes three 64-bit outputs per draw, two more per rejection, so the
  pass is located by output, not by draw number. Read as `rnormal()` draws from output 0, the pass is
  draws 124,256–135,830; how the outputs before it were used does not matter, because parses that
  start at different outputs fall into step (within 73 draws for every start from output 1 to
  2,000; observation 11). It is a different session
  from A, whose four blocks would have used outputs 972,300–1,944,599.
- **Worked example, `share_managers_left`** (from `replay.py`):

  | firm id | z = rnormal() | 0.52 + 0.08 z | stored |
  |---|---|---|---|
  | 1 | 0.8913 | 0.59130221 | 0.59130222 |
  | 2 | 0.3251 | 0.54600520 | 0.54600519 |
  | 3 | 0.8855 | 0.59083626 | 0.59083629 |
  | 4 | −0.1735 | 0.50611808 | 0.50611806 |

- **Cut-offs.** The 11,534 reproduced firms have regenerated values 0.25237786 to 0.72999703
  (z −3.345 to 2.625). The 37 replaced firms above have 0.73000100 to 0.81990956, the 4 below
  0.18660383 to 0.24529683. So the upper cut is 0.73 to within 4 × 10⁻⁶; the lower lies between
  0.24530 and 0.25238. The replaced firms' stored values are 0.0385 to 0.2441.
- **Reproduced**: |published / generated − 1| < 3 × 10⁻⁷, single-precision rounding. "Identical
  as stored": the stored float is the nearest to the generated number. Inputs (`annual_sales`,
  `capital`, and `revenues` for `investment`) are taken as stored.

Run and check it as in *How to reproduce*.

## Published vs generated values

From `compare.csv` (excerpt; generated values unrounded):

<table>
<tr><th rowspan="2">firm id</th><th rowspan="2">year</th><th colspan="2"><code>revenues</code></th><th colspan="2"><code>investment</code></th><th colspan="2"><code>current_assets</code></th><th colspan="2"><code>total_assets</code></th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1940</td><td>736,046,720</td><td>736,046,726.9</td><td>75,714,448</td><td>75,714,451.9</td><td>23,291,418</td><td>23,291,418.0</td><td>75,400,888</td><td>75,400,887.7</td></tr>
<tr><td>1</td><td>1941</td><td>1,325,250,944</td><td>1,325,251,037.7</td><td>335,242,464</td><td>335,242,451.5</td><td>17,516,322</td><td>17,516,322.3</td><td>84,889,152</td><td>84,889,145.4</td></tr>
<tr><td>1</td><td>1950</td><td>726,379,136</td><td>726,379,154.0</td><td>73,421,288</td><td>73,421,291.6</td><td>15,925,283</td><td>15,925,282.7</td><td>45,934,156</td><td>45,934,157.8</td></tr>
<tr><td>50</td><td>1940</td><td>365,151,168</td><td>365,151,126.4</td><td>53,612,540</td><td>53,612,543.1</td><td>15,508,229</td><td>15,508,227.8</td><td>62,299,016</td><td>62,299,016.9</td></tr>
<tr><td>50</td><td>1950</td><td>336,846,016</td><td>336,846,023.9</td><td>55,877,708</td><td>55,877,706.8</td><td>7,096,928</td><td>7,096,927.6</td><td>27,775,746</td><td>27,775,745.7</td></tr>
</table>

A float holds about 7 significant digits, so a stored value of 1.3 billion is exact only to the
nearest 128. `compare.csv` has all 550 rows of the excerpt, with `share_managers_left` on each row.

## Supporting observations (`python checks.py --package sources/datasets`)

All on `war_variables.dta` unless stated.

1. **Bounds.** Each ratio stays inside its recipe's bounds in every one of the 11 years:
   revenues / annual_sales 2.000056–6.999986, investment / revenues 0.100000–0.279997,
   current_assets / capital 0.100001–0.200000, total_assets / capital 0.450002–0.599999.
2. **Flat between the bounds.** Kolmogorov–Smirnov distance from a uniform on the bounds:
   0.0016, 0.0010, 0.0013, 0.0034 (1% critical value 0.0046); excess kurtosis −1.197 to −1.206
   (uniform: −1.2); SD / ((b − a)/√12) = 1.000–1.003.
3. **Redrawn every year.** Correlation of a firm's ratio with its ratio the year before: 0.006,
   −0.001, 0.003, 0.002 (113,654 pairs).
4. **Capital > total assets in 125,229 of 125,229 firm-years** (ratio 1.667–2.222).
5. **Control.** Tested against the neighbouring blocks of draws instead of the recipe's, at most
   0.001% of rows fall within the tolerance (one or two rows by chance), against 99.998–100% for the
   recipe's block.
6. **Inventory > current assets** in 30,894 of 125,229 firm-years (24.7%), and 43,060 of 176,003
   (24.5%) in the main file, although the paper reads inventory as part of current assets.
7. **Main file.** `current_assets / capital` in `app_main_outcomes_yearly.dta`, 1935–1955: inside
   0.1–0.2 in all 21 years, KS distance 0.0018 (critical 0.0039), excess kurtosis −1.198,
   year-to-year correlation 0.002.
8. **Table 1.** `summary_stats.dta` (read by `JPE-2020-0781_table1.do`) gives for 1939 current
   assets 18.40 / 8.02 / 5.31 / 170.72 and total assets 64.45 / 25.79 / 23.03 / 900.89 (mean, SD,
   min, max), as printed in Table 1, Panel A. Its 1940–1945 values all equal reproduced values (in
   millions); for 1939, 7,606 of its 11,575 current-asset values equal a 1939 value of the main
   file (7,600 distinct non-missing values).
9. **Investment.** `investment` in `app_main_outcomes_yearly.dta` equals `war_variables.dta`'s in
   all 125,229 shared firm-years, and its `ln_investment` (appendix Table A6, column 5, "Log
   investment") is log(investment) in all 176,003 firm-years.
10. **Other blocks.** For draws 0–972,299 and 1,944,600–2,916,899 of session A, taken one per row
    of the 21-year panel, no stored float variable of `war_variables.dta` and no ratio of two of
    them (90 variables, 8,010 ratios) correlates with the draws beyond |r| = 0.077; the four
    recipes give 1.000. (`share_drafted_year` uses draws 0–46,299 four per firm, which this test
    did not try.)
11. **`share_managers_left`** has one value per firm in every year with data (11,575 of 11,575
    firms); the cut-offs are those under *Finding*, and the 41 firms not reproduced are listed.
12. **Control.** The same test against the `rnormal()` draws 12,000 later: 0 of 11,575 firms.
13. **Nonapplicants.** The 13,818 nonapplicant firms of `summary_stats_nonapp.dta` (ids
    11,576–25,393, values 0.1000–0.7498) do not continue the stream: 0 equal the draw at position
    id − 1.
14. **Range and tertiles.** The applicants' stored values run from 0.038509 to 0.729997 (median
    0.518642). `median_managers` in `app_main_outcomes_yearly.dta` splits 4,867 firms into three
    groups of 1,623, 1,622 and 1,622 with `share_managers_left` 0.0385–0.4864, 0.4864–0.5521 and
    0.5522–0.7295, without overlap.

From `replay_more.py --package sources/datasets` and `summary_stats.dta`:

15. **Table 1, drafted share.** Each firm's four yearly draws sum to its `share_drafted_tot`
    (11,575 of 11,575 firms): 0.1331 to 0.3295, mean 0.2301, SD 0.0317, the .23 / .03 / .13 / .33
    of Table 1 and the 13% to 33% of the text.
16. **Draft tertiles.** `median_draftees` splits 4,867 firms into groups of 1,623, 1,622 and 1,622
    with `share_drafted_tot` 0.1355–0.2165, 0.2165–0.2445 and 0.2445–0.3268, without overlap.
17. **Inventory by training** (main file). Nontrained firms (`treatment_full == 0`): 80,190 of
    80,191 firm-years reproduced (firm 4742, 1950, is 3 × 10⁻⁷ away, at the tolerance). Trained
    firms: 30,165 of 30,280 before training (the other 115 are 23 in each of five years), 25,332 of
    65,532 from the year of training on; in the rest, stored over generated has a median of
    0.974–0.995, depending on the year. One draw later, 1 value is reproduced; 243,075 draws later, none.
18. **"More than 80% of current assets."** In `summary_stats.dta`, 1939 inventory is 15.37 / 6.24 /
    5.21 / 181.02, as in Table 1, and mean inventory over mean current assets is 0.835. Capital ×
    `runiform(.10, .15)` over capital × `runiform(.10, .20)` has expected ratio 0.125 / 0.150 =
    0.833. That file has no firm id, so its rows could not be matched to draws.

## Possible explanations

A reproduced column shows that the stored numbers equal a generator's output, not why. Explanations
to consider first, with what each would have to account for:

- **The public package holds stand-ins for licensed or confidential items** (the Mergent reports
  may not be redistributable). This would have to account for the description file saying only
  identifying information was removed; for the printed Table 1 statistics equalling those of the
  package's values (observation 8), so that the published current-asset figures were computed
  from values that include the reproduced ones; for appendix Table A6's "Log investment" being
  estimated on them (observation 9); and for the paper's stated range of managers leaving, 4% to
  73%, matching the stored values, whose upper end is the cut-off above which values were replaced.
- **Imputation in the research data** (an item missing from the annual reports filled in as a share
  of another, or a missing share filled from a normal distribution). This would have to cover every
  firm-year of all four balance-sheet variables and every applicant firm's share, be undisclosed, use
  bounds under which capital exceeds total assets everywhere, and differ from Table B1's definitions
  (investment as the change in gross fixed assets).
- **A disclosure we missed** (we searched the article, appendix, package description and do-files).

## Not explained

- **Session A, draws 46,300–972,299 and 1,944,600–5,623,418**: not matched to any variable. That
  `share_drafted_year` shares a session with the others is assumed; a second fresh session would
  look the same.
- **Trained firms' inventory.** How the 40,200 values from training on that differ from
  capital × draw, and the 115 before, were set was not traced. Whether `capital` or `annual_sales`
  was changed for trained firms was not examined.
- **Session B before output 385,552**: what the first 385,552 outputs of that session were used for.
  A search of 2,812 series from 7 package files against 193 million `rnormal()` draws of the launch
  seed, run for the project but not part of this repository, found no other variable.
- **The 41 replaced firms.** Where their values (0.0385–0.2441) come from was not traced.
- **Firm 6986, 1949–1954.** `investment` 1950, `current_assets` and `total_assets` 1949 and 1950
  (`war_variables.dta`) and `current_assets` 1949, 1950, 1952, 1953 and 1954 (main file) are inside
  the bounds but not at their draws.
- **The last digits.** In `war_variables.dta` 15.4–15.5% of reproduced balance-sheet values (17.2%
  in the main file) are not the nearest float to the generated number, though within 3 × 10⁻⁷. The
  cause was not determined (for example, the input held in double precision when multiplied, or a
  later rescaling).
- **1939 in `summary_stats.dta`.** 3,969 of the 11,575 current-asset values behind Table 1 are not
  in the main file, so their origin could not be tested.
- **Not examined here:** `annual_sales`, `capital`, `repairs`, `injuries` and the other variables;
  the nonapplicants' `share_managers_left` and the rest of `summary_stats_nonapp.dta`.

## Open checks

- Run `replay.do` in Stata 14 or later.
- Ask the authors how revenues, investment, current assets, total assets, inventory, the share of
  drafted employees and the share of managers leaving were obtained for each firm, and whether the
  package's values are those used for the paper.

## Technical notes

- **`runiform()`.** Stata 14+ uses MT19937-64 (`init_genrand64(seed)`) and returns the top 53 bits
  of each 64-bit output, with the lowest of them set, times 2⁻⁵³ (always an odd multiple of 2⁻⁵³).
  The last bit was found in a Stata/MP 19.0 export (`replay.py` checks seed 42). Stata sets the seed
  to 123456789 at launch. `runiform(a, b)` is taken as a + (b − a) × `runiform()` in double
  precision; `gen` stores a float.
- **`rnormal()`.** Stata does not document it. It was worked out from the same export: Knuth's
  Algorithm M (Marsaglia, MacLaren and Bray), 31 cells of width 1/8 and a tail beyond 3.875, chosen
  through a 64-bucket alias table; the first output gives the sign. Our version agrees with 35 million
  exported Stata draws within 5 × 10⁻¹⁴ (about 4 in 10 bit for bit, because the table constants are
  recomputed rather than copied). `replay.py` checks the first six launch-seed draws within 10⁻¹³;
  the difference is far below float rounding.
- **Rounding.** Neighbouring single-precision floats are 6 × 10⁻⁸ to 1.2 × 10⁻⁷ apart (relative), so
  the tolerance 3 × 10⁻⁷ allows a few float steps; firm id 1, 1941, `total_assets` is one step above
  the nearest float.

## Status

- Found with `rngdetect` version 0.4.0's Stata mt64 generator in a hand analysis, 2026-12-14;
  `share_drafted_year` and `inventory` by a search of column ratios against the stream, 2026-12-15.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the replication package or the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Files

| file | contents |
|---|---|
| `README.md` | this file |
| `war_variables_excerpt.csv` | firm ids 1–50, 1940–1950: `id`, `year` and seven variables, as stored in the package |
| `make_excerpt.py` | writes the excerpt from the package (pandas) |
| `replay.py` | regenerates the five variables (NumPy); `--package` for every row of the package |
| `replay_more.py` | regenerates `share_drafted_year`, `share_drafted_tot` and `inventory` (NumPy); `--package` for every row |
| `drafted_inventory_excerpt.csv` | firm ids 1–50, 1940–1950: those variables with `capital` and `treatment_full`, as stored |
| `generate.py` | the program under *Finding* (standard library only) |
| `replay.do` | the same in Stata 14+; this file is not run, the recipe was confirmed in Stata 15.1 by a third party |
| `checks.py` | supporting observations 1–14 (1–5, 11 and 12 on the excerpt without `--package`) |
| `compare.csv` | written by `replay.py`: published, generated and diff for each value (the excerpt's is committed) |
| `requirements.txt` | numpy; pandas for `--package` |
| `sources/` | the package, not committed |

## Run

```
pip install -r requirements.txt
python replay.py
python replay_more.py
python checks.py
python generate.py
python replay.py --package sources/datasets
python checks.py --package sources/datasets
python replay_more.py --package sources/datasets
```

**Funding stated.** None in the article.
