from math import comb
from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
JohnConnor.w_safe = 1.0
SEEDS = range(201, 601)

only_smart = only_old = both = neither = 0
dmg = {False: [], True: []}
for seed in SEEDS:
    try:
        JohnConnor.smart_flee = False
        r_old, _, st_old = run_once(seed)
        JohnConnor.smart_flee = True
        r_new, _, st_new = run_once(seed)
    except RuntimeError:
        continue
    dmg[False].append(st_old["john_damage_taken"])
    dmg[True].append(st_new["john_damage_taken"])
    old, new = r_old == "JOHN_SAFE", r_new == "JOHN_SAFE"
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
maps = both + only_smart + only_old + neither
print(f"maps={maps} both={both} only smart={only_smart} only old={only_old} neither={neither}")
print(f"old escapes: {both + only_old}, smart escapes: {both + only_smart}")
print(f"sign test on {n} disagreeing maps: p = {p:.4f}")
print(f"avg damage to John: old={sum(dmg[False]) / maps:.1f} smart={sum(dmg[True]) / maps:.1f}")