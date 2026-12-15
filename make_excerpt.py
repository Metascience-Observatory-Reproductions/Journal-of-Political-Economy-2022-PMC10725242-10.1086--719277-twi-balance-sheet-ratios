"""Write war_variables_excerpt.csv: firm ids 1-50, years 1940-1950, from the package's war_variables.dta
(share_managers_left has one value per firm, repeated on the firm's rows, as in the package).

    python make_excerpt.py DATASETS      # DATASETS = the replication package's datasets folder

Each value is written as repr() of the stored single-precision number converted to double, so it
reads back exactly. Needs pandas.
"""
import sys

import numpy as np
import pandas as pd

COLS = ["id", "year", "annual_sales", "revenues", "investment", "capital", "current_assets", "total_assets",
        "share_managers_left"]
df = pd.read_stata(f"{sys.argv[1]}/war_variables.dta", columns=COLS, convert_categoricals=False)
df = df[df.id <= 50].sort_values(["id", "year"])
with open("war_variables_excerpt.csv", "w") as f:
    f.write(",".join(COLS) + "\n")
    for r in df.itertuples(index=False):
        vals = [str(int(r.id)), str(int(r.year))]
        for c in COLS[2:]:
            v = getattr(r, c)
            vals.append("" if np.isnan(v) else repr(float(np.float32(v))))
        f.write(",".join(vals) + "\n")
back = pd.read_csv("war_variables_excerpt.csv")
for c in COLS[2:]:
    assert np.array_equal(back[c].to_numpy(np.float32), df[c].to_numpy(np.float32), equal_nan=True), c
print(f"wrote war_variables_excerpt.csv: {len(df)} rows, ids 1-{df.id.max()}, years {df.year.min()}-{df.year.max()}; reads back exactly")
