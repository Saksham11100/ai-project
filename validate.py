from math import comb
from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
JohnConnor.w_safe = 1.0

only_smart = only_old = both = neither = 0
for seed in range(101, 201):
    try:
        JohnConnor.smart_flee = False
        old = run_once(seed)[0] == "JOHN_SAFE"
        JohnConnor.smart_flee = True
        new = run_once(seed)[0] == "JOHN_SAFE"
    except RuntimeError:
        continue
    if old and new:
        both += 1
    elif new:
        only_smart += 1
    elif old:
        only_old += 1
    else:
        neither += 1

n = only_smart + only_old
k = max(only_smart, only_old)
p = min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n) if n else 1.0
print(f"both safe={both} only smart safe={only_smart} only old safe={only_old} neither={neither}")
print(f"old flee escapes: {both + only_old}, smart flee escapes: {both + only_smart}")
print(f"sign test on the {n} disagreeing maps: p = {p:.4f}")