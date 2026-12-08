from math import comb
from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
JohnConnor.smart_flee = True
JohnConnor.w_safe = 1.0
JohnConnor.sprint_speed = 1.5
JohnConnor.stamina_max = 5

POLICIES = ("none", "close", "adaptive")


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = max(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def run_policy(seed, policy, wounded_hp):
    JohnConnor.sprint_policy = policy
    JohnConnor.wounded_hp = wounded_hp
    result, steps, st = run_once(seed)
    return (result == "JOHN_SAFE", st["john_damage_taken"], st["john_sprint_steps"],
            st.get("john_wounded_sprints", 0))


def sanity():
    counts = {"none": 0, "close": 0}
    for seed in range(1, 71):
        try:
            for p in counts:
                counts[p] += run_policy(seed, p, 80)[0]
        except RuntimeError:
            pass
    print("sanity, seeds 1-70:", counts, "(expected none=36 close=57)\n")


def evaluate(seeds, wounded_hp):
    rows = []
    for seed in seeds:
        try:
            rows.append({p: run_policy(seed, p, wounded_hp) for p in POLICIES})
        except RuntimeError:
            continue
    n = len(rows)
    print(f"wounded_hp={wounded_hp} maps={n}")
    for p in POLICIES:
        esc = sum(r[p][0] for r in rows)
        dmg = sum(r[p][1] for r in rows) / n
        spr = sum(r[p][2] for r in rows) / n
        wsp = sum(r[p][3] for r in rows) / n
        print(f"  {p:<9} escapes={esc:<4} avg_john_dmg={dmg:.1f} "
              f"avg_sprint_steps={spr:.1f} avg_wounded_sprints={wsp:.1f}")
    a = sum(1 for r in rows if r["adaptive"][0] and not r["close"][0])
    c = sum(1 for r in rows if r["close"][0] and not r["adaptive"][0])
    print(f"  adaptive vs close: adaptive-only={a} close-only={c} "
          f"p={sign_test(a, c):.4f}\n")
    return a - c


PHASE = "dev"        
CHOSEN = None        

if __name__ == "__main__":
    if PHASE == "dev":
        sanity()
        for hp in (80, 60, 40):
            evaluate(range(1, 201), hp)
    elif CHOSEN is not None:
        evaluate(range(1001, 1601), CHOSEN)