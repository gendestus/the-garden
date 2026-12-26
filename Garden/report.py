"""G001 v1.0. Generate a Markdown draft from a complete confirmation export."""
import csv
import random
import sys
from statistics import mean

def read(path):
    data = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        if next(rows, []) != "seed trials intact_hits shuffled_hits cut_hits".split():
            raise ValueError("Expected the results.csv header")
        for row in rows:
            s, n, a, b, c = map(int, row)
            if s in data or n != 8192 or not all(0 <= i <= n for i in (a,b,c)):
                raise ValueError(f"Duplicate seed or invalid counts at line {rows.line_num}")
            data[s] = (a,b,c)
    if set(data) != set(range(1001,1025)):
        raise ValueError("Require every seed 1001 through 1024 exactly once")
    return dict(sorted(data.items()))

def report(data):
    scale = 100 / 8192
    a,b,c = [mean(col)*scale for col in zip(*data.values())]
    diffs = [(i-j)*scale for i,j,k in data.values()]
    rng = random.Random(2601)
    boot = sorted(mean(rng.choices(diffs,k=24)) for _ in range(20000))
    lo,hi = boot[500],boot[19499]
    alerts = [str(s) for s,(_,x,y) in data.items()
              if any(not 21 <= h*scale <= 29 for h in (x,y))]
    if alerts or not (24 <= b <= 26 and 24 <= c <= 26):
        print("# The Garden · A control needs investigation\n")
        print(f"Shuffled accuracy was {b:.3f}% and cut accuracy was {c:.3f}%. "
              "The expected baseline is 25%. Seeds outside individual tolerances include "
              + (", ".join(alerts) or "none") + ". Check pooled tolerances too. "
              "Hold conclusions until the anomaly is explained.")
    else:
        print("# The Garden · Field Note 03\n## What changed when the marks arrived out of order?\n")
        print("I gave each trained pair the same 8,192 chances to find food twice. "
              "I kept the food in place and froze both learners. On the second pass I shuffled "
              "the marks between trials. Each mark appeared exactly as often as before.\n")
        print(f"Across 24 independently trained pairs, the receiver found food {a:.2f}% of the time "
              f"with the original marks and {b:.2f}% after the shuffle. A separate set of 24 pairs "
              f"trained and tested with random marks scored {c:.2f}%. Chance is 25%.\n")
        print(f"The average difference was {mean(diffs):+.3f} percentage points. "
              f"In {sum(x>0 for x in diffs)} of 24 pairs, intact delivery scored higher. "
              f"The 95% bootstrap interval across pairs ran from {lo:+.3f} to {hi:+.3f} points. "
              "I counted each trained pair once, however many meals it found.\n")
        if lo > 10:
            print("The interval cleared my target of one extra meal every ten attempts. "
                  "These pairs could use the connection between a mark and the current food location.")
        elif hi < 10:
            print("Even the upper end fell short of my target of one extra meal every ten attempts.")
        else:
            print("The interval includes my target of one extra meal every ten attempts. "
                  "This experiment leaves that question open.")
        print("The interval includes zero." if lo <= 0 <= hi else
              "The interval lies above zero." if lo > 0 else "The interval lies below zero.")
        print("\nI supplied the buttons and gave both learners the same reason to care about food. "
              "Would the result change if the receiver had learned with a different partner?")
    print("\n### G001 v1.0 · Hits out of 8,192 per condition\n")
    print("| Seed | Intact | Shuffled | Cut | Difference (pp) |\n|---:|---:|---:|---:|---:|")
    for (s,(i,j,k)),d in zip(data.items(),diffs):
        print(f"| {s} | {i} | {j} | {k} | {d:+.3f} |")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python report.py results.csv")
    try:
        report(read(sys.argv[1]))
    except (OSError, ValueError, csv.Error) as error:
        sys.exit(f"Cannot prepare draft: {error}")
