from math import comb
from experiments import run_once
from agents import Agent, JohnConnor

JohnConnor.smart_flee = True
JohnConnor.w_safe = 1.0
JohnConnor.sprint_policy = "close"
JohnConnor.sprint_speed = 1.5
JohnConnor.stamina_max = 5

CONDITIONS = {
    "T0 no terrain":       (False, False),
    "T1 terrain, ignored": (True, False),
    "T2 terrain, avoided": (True, True),
}


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = max(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def run_condition(seed, terrain, aware):
    Agent.terrain_aware = aware
    result, steps, st = run_once(seed, terrain=terrain)
    return {"safe": result == "JOHN_SAFE", "dmg": st["john_damage_taken"],
            "haz_john": st["hazard_damage_john"], "haz_all": st["hazard_damage_total"],
            "mud_john": st["mud_stuns_john"]}


def sanity():
    n = 0
    for seed in range(1, 71):
        try:
            n += run_condition(seed, False, False)["safe"]
        except RuntimeError:
            pass
    print(f"sanity, T0 on seeds 1-70: escapes={n} (expected 57)\n")


def compare(rows, a, b):
    a_only = sum(1 for r in rows if r[a]["safe"] and not r[b]["safe"])
    b_only = sum(1 for r in rows if r[b]["safe"] and not r[a]["safe"])
    print(f"  {a.split()[0]} vs {b.split()[0]}: {a.split()[0]}-only={a_only} "
          f"{b.split()[0]}-only={b_only} p={sign_test(a_only, b_only):.4f}")


def evaluate(seeds):
    rows = []
    for seed in seeds:
        try:
            rows.append({name: run_condition(seed, *cfg) for name, cfg in CONDITIONS.items()})
        except RuntimeError:
            continue
    n = len(rows)
    print(f"maps={n}")
    for name in CONDITIONS:
        esc = sum(r[name]["safe"] for r in rows)
        avg = lambda k: sum(r[name][k] for r in rows) / n
        print(f"  {name:<20} escapes={esc:<4} john_dmg={avg('dmg'):.1f} "
              f"hazard_john={avg('haz_john'):.1f} hazard_all={avg('haz_all'):.1f} "
              f"mud_stuns_john={avg('mud_john'):.1f}")
    compare(rows, "T1 terrain, ignored", "T0 no terrain")
    compare(rows, "T2 terrain, avoided", "T1 terrain, ignored")


PHASE = "final"     

if __name__ == "__main__":
    if PHASE == "dev":
        sanity()
        evaluate(range(1, 201))
    else:
        evaluate(range(1601, 2201))