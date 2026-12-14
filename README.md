# Reproducing data in "The Dynamics and Spillovers of Management Interventions: Evidence from the Training Within Industry Program" with a random number generator

**Summary**

- In the paper's replication package, four balance-sheet and income variables of `war_variables.dta`
  (`revenues`, `investment`, `current_assets`, `total_assets`; 11,575 applicant firms, 1940–1950)
  each equal another variable of the file times a Stata `runiform(a, b)` draw on round bounds:
  **500,911 of 500,916 values** (125,229 firm-years per variable) are reproduced to float precision.
- The draws are consecutive outputs of Stata's default generator in the state of a freshly launched
  Stata (seed 123456789, no `set seed` needed), one draw per firm-year of the full 1935–1955 panel
  in id-year order. The main analysis file `app_main_outcomes_yearly.dta` carries the same
  `current_assets` for 1935–1955: 175,998 of 176,003 values reproduced.
- The paper describes these items as digitized from firms' annual reports; the package says its
  datasets were made by "simply stripping identifying information". We found no do-file that builds
  these datasets or draws these numbers, and no statement that any financial variable is simulated
  or imputed.
- As built, capital exceeds total assets in all 125,229 firm-years, and inventory exceeds current
  assets in 24.5% of firm-years of the main file. The reproduced values enter the printed Table 1
  (current assets) and the "Log investment" outcome of appendix Table A6.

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
   variables `revenues`, `investment`, `current_assets` and `total_assets` of
   `datasets/war_variables.dta` (all 127,325 rows; 125,229 have data), computed from `annual_sales`,
   `revenues` and `capital` of the same rows, and `current_assets` of
   `datasets/app_main_outcomes_yearly.dta`. `war_variables_excerpt.csv` in this repository is a copy
   of those six columns for firm ids 1–50, 1940–1950 (550 rows, 11 without data), written by
   `make_excerpt.py` so that each value reads back exactly as stored.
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
   (MT19937-64), in plain Python, and first checks it against the two values the Stata manual prints
   for seed 123456789 ([R] set seed). pandas is needed only for step 6.
4. **Run the replay** on the excerpt:
   ```
   python replay.py
   ```
   ```
   generator check: first two draws 0.348871704556195 0.266885709753138 (Stata manual: 0.348871704556195 0.266885709753138) -> ok

   war_variables_excerpt.csv: 550 firm-years, firm ids 1-50, years 1940-1950
     revenues = annual_sales * runiform(2, 7), draws 972,300-1,215,374: 539 of 539 reproduced; 460 identical as stored; largest relative difference among reproduced 1.7e-07
     investment = revenues * runiform(.10, .28), draws 1,215,375-1,458,449: 539 of 539 reproduced; 462 identical as stored; largest relative difference among reproduced 2.0e-07
     current_assets = capital * runiform(.10, .20), draws 1,458,450-1,701,524: 539 of 539 reproduced; 460 identical as stored; largest relative difference among reproduced 1.3e-07
     total_assets = capital * runiform(.45, .60), draws 1,701,525-1,944,599: 539 of 539 reproduced; 456 identical as stored; largest relative difference among reproduced 1.9e-07
     wrote compare.csv
   2,156 of 2,156 values reproduced
   ```
   Success is the last line `2,156 of 2,156 values reproduced` and exit status 0. It writes
   `compare.csv`: published, generated and diff for every value.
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
               yield (x >> 11) * 2.0**-53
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
   neighbouring float, 7.8 parts in 100 million away (see *Technical notes*).
6. **The whole package.** Put the unzipped `datasets` folder at `sources/datasets` and run
   ```
   python replay.py --package sources/datasets
   ```
   It tests every row of `war_variables.dta` and `current_assets` of `app_main_outcomes_yearly.dta`,
   lists the rows it does not reproduce, overwrites `compare.csv` with all 127,325 rows, and exits
   with status 1 because of the five values of firm 6986 listed under *Not explained*. Its last lines:
   ```
   app_main_outcomes_yearly.dta: 175,998 of 176,003 current_assets values reproduced
   war_variables.dta: 500,911 of 500,916 values reproduced
   ```
7. **Stata.** `replay.do` does the same in Stata 14 or later: `do replay.do "sources/datasets"` in a
   fresh session. **It was written without access to Stata and has not been run.**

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

The package's description file (`JPE-2020-0781_descriptions.pdf`, section 1) says: "Most
intermediate datasets are created simply stripping identifying information and keeping the variables
required to generate the results." It describes `war_variables.dta` as "Datasets to study
relationship of applicants with government. Each observation is a firm-year combination." Neither
the paper, the appendix nor the package says that any financial variable is simulated, imputed or
perturbed.

**Authors' code.** A text search of all 42 do-files for `runiform`, `uniform(`, `rnormal`,
`invnormal`, `set seed` and `seed(` finds only the option `bootstrap(50) seed(26)` of the 18 `wyoung` commands in
`JPE-2020-0781_tableA10.do` (bootstrapped multiple-testing p-values).
No do-file saves a dataset other than temporary files. No do-file creates
`war_variables.dta` or `app_main_outcomes_yearly.dta`; they are only read (`use`). The do-files were
read as text and not run.

## Finding

In Stata, the package's language, these lines give the same numbers when run in a freshly launched
Stata 14 or later on the 1935–1955 panel sorted by `id year`. It is a reconstruction; the package
contains no code that makes these variables.

```stata
* fresh Stata session: the generator starts at seed 123456789; four other one-draw-per-row
* variables come first (draws 0 - 972,299, not identified)
gen revenues       = annual_sales * runiform(2, 7)
gen investment     = revenues     * runiform(.10, .28)
gen current_assets = capital      * runiform(.10, .20)
gen total_assets   = capital      * runiform(.45, .60)
```

The same draws in plain Python (a complete program; it writes the four multipliers for all 243,075
firm-years to `multipliers.csv`; each variable is its input times the multiplier):

```python
# Stata's runiform() in a freshly launched Stata 14+ session, rewritten in plain Python.
# Writes multipliers.csv: for every firm-year of the 1935-1955 panel, the four runiform(a, b) values
# that, multiplied by the input variable, give the package's revenues, investment, current_assets
# and total_assets.

# Stata's default generator, mt64: the 64-bit Mersenne Twister, seeded with 123456789 at launch
MASK = 2**64 - 1
mt = [123456789]
for i in range(1, 312):
    mt.append((6364136223846793005 * (mt[i - 1] ^ (mt[i - 1] >> 62)) + i) & MASK)


def runiform():
    """Yield Stata's runiform() values: the top 53 bits of each 64-bit output, times 2^-53."""
    while True:
        for i in range(312):                                      # refill the state
            y = (mt[i] & 0xFFFFFFFF80000000) | (mt[(i + 1) % 312] & 0x7FFFFFFF)
            mt[i] = mt[(i + 156) % 312] ^ (y >> 1) ^ (0xB5026F5AA96619E9 if y & 1 else 0)
        for x in mt:                                              # temper each word
            x ^= (x >> 29) & 0x5555555555555555
            x ^= (x << 17) & 0x71D67FFFEDA60000
            x ^= (x << 37) & 0xFFF7EEE000000000
            x ^= x >> 43
            yield (x >> 11) * 2.0**-53


draw = runiform()

# The panel: firm ids 1 to 11,575, each with the years 1935 to 1955, sorted by id then year
rows = [(firm, year) for firm in range(1, 11576) for year in range(1935, 1956)]

# Draws 0 - 972,299: four variables made first, one draw per row (not identified)
for block in range(4):
    for row in rows:
        next(draw)

# Draws 972,300 - 1,215,374: revenues = annual_sales * runiform(2, 7)
m_revenues = [2 + (7 - 2) * next(draw) for row in rows]
# Draws 1,215,375 - 1,458,449: investment = revenues * runiform(.10, .28)
m_investment = [0.10 + (0.28 - 0.10) * next(draw) for row in rows]
# Draws 1,458,450 - 1,701,524: current_assets = capital * runiform(.10, .20)
m_current_assets = [0.10 + (0.20 - 0.10) * next(draw) for row in rows]
# Draws 1,701,525 - 1,944,599: total_assets = capital * runiform(.45, .60)
m_total_assets = [0.45 + (0.60 - 0.45) * next(draw) for row in rows]

with open("multipliers.csv", "w") as f:
    f.write("id,year,m_revenues,m_investment,m_current_assets,m_total_assets\n")
    for k, (firm, year) in enumerate(rows):
        f.write(f"{firm},{year},{m_revenues[k]!r},{m_investment[k]!r},{m_current_assets[k]!r},{m_total_assets[k]!r}\n")
```

| block | draws (from 0) | recipe | firm-years, `war_variables.dta` | reproduced | identical as stored |
|---|---|---|---|---|---|
| 4 | 972,300–1,215,374 | `revenues = annual_sales * runiform(2, 7)` | 125,229 | 125,229 | 105,872 (84.5%) |
| 5 | 1,215,375–1,458,449 | `investment = revenues * runiform(.10, .28)` | 125,229 | 125,228 | 105,841 (84.5%) |
| 6 | 1,458,450–1,701,524 | `current_assets = capital * runiform(.10, .20)` | 125,229 | 125,227 | 105,840 (84.5%) |
| 7 | 1,701,525–1,944,599 | `total_assets = capital * runiform(.45, .60)` | 125,229 | 125,227 | 105,985 (84.6%) |
| 6 | as above | `current_assets`, `app_main_outcomes_yearly.dta`, 1935–1955 | 176,003 | 175,998 | 145,669 (82.8%) |

- **Draw index.** Firm id `id` (the ids are exactly 1 to 11,575) in year `y` takes draw
  `block × 243,075 + 21 × (id − 1) + (y − 1935)`: 243,075 = 11,575 firms × 21 years, so each variable
  takes one draw for every firm-year of 1935–1955, although `war_variables.dta` keeps only
  1940–1950. The main file confirms that the draws cover all 21 years.
- **Reproduced** means |published / generated − 1| < 3 × 10⁻⁷, the rounding of a single-precision
  float (Stata's default storage type). "Identical as stored" means the stored value is the nearest
  float to the generated number.
- **Inputs.** `annual_sales` and `capital` are taken as stored; `investment` uses the stored
  `revenues`, so it was made after `revenues`. `annual_sales` and `capital` themselves are not
  reproduced here.
- The bounds are round: 2 and 7, .10 and .28, .10 and .20, .45 and .60.
- The paper does not say that these values were simulated.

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
nearest 128. `compare.csv` has all 539 firm-years of the excerpt.

## Supporting observations (`python checks.py --package sources/datasets`)

These need no generator, except observation 5 and 10. All on `war_variables.dta` unless stated.

1. **Bounds.** Each ratio stays inside its recipe's bounds in every one of the 11 years:
   revenues / annual_sales 2.000056–6.999986, investment / revenues 0.100000–0.279997,
   current_assets / capital 0.100001–0.200000, total_assets / capital 0.450002–0.599999.
2. **Flat between the bounds.** Kolmogorov–Smirnov distance from a uniform on the bounds:
   0.0016, 0.0010, 0.0013, 0.0034 (1% critical value 0.0046); excess kurtosis −1.197 to −1.206
   (uniform: −1.2); SD / ((b − a)/√12) = 1.000–1.003.
3. **Redrawn every year.** Correlation of a firm's ratio with its ratio the year before: 0.006,
   −0.001, 0.003, 0.002 (113,654 pairs).
4. **Capital > total assets in 125,229 of 125,229 firm-years** (capital / total assets 1.667–2.222),
   which `total_assets = capital × runiform(.45, .60)` implies.
5. **Control.** Tested against the neighbouring blocks of draws instead of the recipe's, at most
   0.001% of rows fall within the tolerance (one or two rows by chance), against 99.998–100% for the
   recipe's block.
6. **Inventory > current assets** in 30,894 of 125,229 firm-years (24.7%) here and 43,060 of
   176,003 (24.5%; 11,203 of 11,575 firms at least once) in `app_main_outcomes_yearly.dta`, although
   the paper reads inventory as a share of current assets.
7. **Main file.** `current_assets / capital` in `app_main_outcomes_yearly.dta`, 1935–1955: inside
   0.1–0.2 in all 21 years, KS distance 0.0018 (critical 0.0039), excess kurtosis −1.198,
   year-to-year correlation 0.002.
8. **Table 1.** `summary_stats.dta` (the file `JPE-2020-0781_table1.do` reads; no firm id) gives
   for 1939 current assets mean 18.40, SD 8.02, min 5.31, max 170.72 and total assets 64.45, 25.79,
   23.03, 900.89, the figures printed in Table 1, Panel A. Its 1940–1945 current and total assets
   values all equal (as stored, in millions) reproduced values of the two files above. For 1939,
   7,606 of its 11,575 current-asset values equal a 1939 value of `app_main_outcomes_yearly.dta`,
   which has 7,600 distinct non-missing values that year.
9. **Investment.** `investment` in `app_main_outcomes_yearly.dta` equals `war_variables.dta`'s in
   all 125,229 shared firm-years, and its `ln_investment` (appendix Table A6, column 5, "Log
   investment") is log(investment) in all 176,003 firm-years.
10. **Other blocks.** For draws 0–972,299 and 1,944,600–2,916,899, no stored float variable of
    `war_variables.dta` and no ratio of two of them (90 variables, 8,010 ratios) correlates with
    the draws beyond |r| = 0.077; the four recipes give 1.000.

## Possible explanations

A reproduced column shows that the stored numbers equal a generator's output, not why. Explanations
to consider first, with what each would have to account for:

- **The public package holds stand-ins for licensed or confidential items** (the Mergent reports
  may not be redistributable). This would have to account for the description file saying only
  identifying information was removed; for the printed Table 1 statistics equalling those of the
  package's values (observation 8), which means the published current-asset figures were computed
  from values that include the reproduced ones; and for appendix Table A6's "Log investment" being
  estimated on them (observation 9).
- **Imputation in the research data** (an item missing from the annual reports filled in as a share
  of another). This would have to cover every firm-year of all four variables, be undisclosed, use
  bounds under which capital exceeds total assets everywhere, and differ from Table B1's definitions
  (investment as the change in gross fixed assets).
- **A disclosure we missed.** We searched the article, the online appendix, the package description
  and the do-files.

## Not explained

- **Draws 0–972,299 and from 1,944,600 on.** Four one-draw-per-row variables (972,300 = 4 × 243,075)
  probably came first; none of the stored variables or their ratios lines up with them
  (observation 10). Other transformations were not tested.
- **Firm 6986, 1949–1954.** `investment` 1950, `current_assets` and `total_assets` 1949 and 1950
  (`war_variables.dta`) and `current_assets` 1949, 1950, 1952, 1953 and 1954 (main file) are inside
  the bounds but not at their draws.
- **The last digits.** In `war_variables.dta` 15.4–15.5% of reproduced values (17.2% in the main
  file) are not the nearest float to the generated number, though within 3 × 10⁻⁷. The cause was not determined (for example, the input held in
  double precision when multiplied, or a later rescaling).
- **1939 in `summary_stats.dta`.** 3,969 of the 11,575 current-asset values behind Table 1 are not
  in the main file, so their origin could not be tested.
- **Not examined here:** `annual_sales`, `capital`, `repairs`, `injuries` and the other variables;
  the nonapplicant file `summary_stats_nonapp.dta`.

## Open checks

- Run `replay.do` in Stata 14 or later.
- Ask the authors how revenues, investment, current assets and total assets were obtained for each
  firm-year, and whether the package's values are those used for the paper.

## Technical notes

- **Generator.** Stata 14+ `runiform()` is MT19937-64 (`init_genrand64(seed)`) and returns the top
  53 bits of each 64-bit output times 2⁻⁵³. Stata sets the seed to 123456789 at launch, so a session
  that never types `set seed` draws exactly this stream. `runiform(a, b)` is taken as
  a + (b − a) × `runiform()`, computed in double precision; `gen` stores the result as a float.
- **Rounding.** Neighbouring single-precision floats are 6 × 10⁻⁸ to 1.2 × 10⁻⁷ apart (relative), so
  the tolerance 3 × 10⁻⁷ allows a few float steps; firm id 1, 1941, `total_assets` is one step above
  the nearest float.

## Status

- Found with `rngdetect` version 0.4.0's Stata mt64 generator in a hand analysis, 2026-12-14.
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
| `war_variables_excerpt.csv` | firm ids 1–50, 1940–1950: `id`, `year` and the six variables, as stored in the package |
| `make_excerpt.py` | writes the excerpt from the package (pandas) |
| `replay.py` | regenerates the four variables (NumPy); `--package` for every row of the package |
| `replay.do` | the same in Stata 14+; written without Stata, not run |
| `checks.py` | supporting observations 1–10 (1–5 on the excerpt without `--package`) |
| `compare.csv` | written by `replay.py`: published, generated and diff for each value (the excerpt's is committed) |
| `requirements.txt` | numpy; pandas for `--package` |
| `sources/` | the package, not committed |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python replay.py --package sources/datasets
python checks.py --package sources/datasets
```

**Funding stated.** None in the article.
