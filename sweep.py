from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
JohnConnor.smart_flee = True


def evaluate(w_safe, seeds):
    JohnConnor.w_safe = w_safe
    ran = safe = caught = 0
    for seed in seeds:
        try:
            result = run_once(seed)[0]
        except RuntimeError:
            continue
        ran += 1
        safe += result == "JOHN_SAFE"
        caught += result == "JOHN_ELIMINATED"
    return ran, safe, caught


CHOSEN = None      

if __name__ == "__main__":
    print("Development set (seeds 1-70), no terrain")
    for w in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0):
        ran, safe, caught = evaluate(w, range(1, 71))
        print(f"  w_safe={w:<4} runs={ran} safe={safe} caught={caught}")

    if CHOSEN is not None:
        print("\nValidation set (seeds 101-200), never used for tuning")
        for w in (1.0, CHOSEN):
            ran, safe, caught = evaluate(w, range(101, 201))
            print(f"  w_safe={w:<4} runs={ran} safe={safe} caught={caught}")