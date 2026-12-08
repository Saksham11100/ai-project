from math import comb
from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
JohnConnor.smart_flee = True
JohnConnor.w_safe = 1.0

POLICIES = ("none", "always", "close")


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = max(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def evaluate(seeds, sprint_speed, stamina_max):
    JohnConnor.sprint_speed = sprint_speed
    JohnConnor.stamina_max = stamina_max
    rows = []
    for seed in seeds:
        try:
            row = {}
            for p in POLICIES:
                JohnConnor.sprint_policy = p
                result, steps, st = run_once(seed)
                row[p] = (result == "JOHN_SAFE", st["john_damage_taken"],
                          st["john_sprint_steps"])
            rows.append(row)
        except RuntimeError:
            continue
    n = len(rows)
    print(f"speed={sprint_speed} stamina={stamina_max} maps={n}")
    for p in POLICIES:
        escapes = sum(r[p][0] for r in rows)
        dmg = sum(r[p][1] for r in rows) / n
        sprint = sum(r[p][2] for r in rows) / n
        line = (f"  {p:<7} escapes={escapes:<4} avg_john_dmg={dmg:.1f} "
                f"avg_sprint_steps={sprint:.1f}")
        if p != "none":
            wins = sum(1 for r in rows if r[p][0] and not r["none"][0])
            losses = sum(1 for r in rows if r["none"][0] and not r[p][0])
            line += f"  vs none: +{wins} -{losses} p={sign_test(wins, losses):.4f}"
        print(line)
    a_only = sum(1 for r in rows if r["always"][0] and not r["close"][0])
    c_only = sum(1 for r in rows if r["close"][0] and not r["always"][0])
    print(f"  always vs close: always-only={a_only} close-only={c_only} "
          f"p={sign_test(a_only, c_only):.4f}\n")


PHASE = "dev"          
CONFIG = None          

if __name__ == "__main__":
    if PHASE == "dev":
        for speed, stamina in ((2.0, 10), (1.5, 10), (1.5, 5), (1.5, 3), (1.75, 4)):
            evaluate(range(1, 71), speed, stamina)
    elif CONFIG is not None:
        evaluate(range(601, 1001), *CONFIG)