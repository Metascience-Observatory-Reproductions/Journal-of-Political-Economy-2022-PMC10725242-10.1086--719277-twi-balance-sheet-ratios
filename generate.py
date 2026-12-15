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
