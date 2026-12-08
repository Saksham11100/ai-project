from math import comb
from experiments import run_once
from agents import Agent, JohnConnor, T1000

Agent.terrain_aware = False
JohnConnor.smart_flee = True
JohnConnor.w_safe = 1.0
JohnConnor.sprint_policy = "close"
JohnConnor.sprint_speed = 1.5
JohnConnor.stamina_max = 5


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = max(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def run_policy(seed, policy):
    T1000.search_policy = policy
    result, steps, st = run_once(seed)
    return {"result": result, "steps": steps, "dmg": st["john_damage_taken"],
            "reacq": st.get("t1000_reacquisitions", 0),
            "pred": st.get("t1000_predict_actions", 0)}


def sanity():
    n = 0
    for seed in range(1, 71):
        try:
            n += run_policy(seed, "wander")["result"] == "JOHN_SAFE"
        except RuntimeError:
            pass
    print(f"sanity, wander on seeds 1-70: escapes={n} (expected 57)\n")


def evaluate(seeds):
    rows = []
    for seed in seeds:
        try:
            rows.append({p: run_policy(seed, p) for p in ("wander", "predict")})
        except RuntimeError:
            continue
    n = len(rows)
    print(f"maps={n}")
    for p in ("wander", "predict"):
        res = [r[p]["result"] for r in rows]
        avg = lambda k: sum(r[p][k] for r in rows) / n
        print(f"  {p:<8} escapes={res.count('JOHN_SAFE'):<4} "
              f"caught={res.count('JOHN_ELIMINATED'):<4} "
              f"t1000_dead={res.count('T1000_ELIMINATED'):<3} "
              f"other={sum(x in ('STALEMATE', 'TIME_LIMIT') for x in res):<3} "
              f"john_dmg={avg('dmg'):.1f} steps={avg('steps'):.1f} "
              f"reacquisitions={avg('reacq'):.1f} predict_actions={avg('pred'):.1f}")
    w = sum(1 for r in rows
            if r["wander"]["result"] == "JOHN_SAFE" and r["predict"]["result"] != "JOHN_SAFE")
    p_only = sum(1 for r in rows
                 if r["predict"]["result"] == "JOHN_SAFE" and r["wander"]["result"] != "JOHN_SAFE")
    print(f"  John escapes only under wander={w}, only under predict={p_only} "
          f"p={sign_test(w, p_only):.4f}")


PHASE = "final"      

if __name__ == "__main__":
    if PHASE == "dev":
        sanity()
        evaluate(range(1, 201))
    else:
        evaluate(range(2201, 2801))
