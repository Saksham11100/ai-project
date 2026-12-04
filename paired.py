from experiments import run_once
from agents import Agent, JohnConnor

Agent.terrain_aware = False
counts = {"both safe": 0, "only smart safe": 0, "only old safe": 0, "neither": 0}
for seed in range(21, 71):
    try:
        JohnConnor.smart_flee = False
        old = run_once(seed)[0] == "JOHN_SAFE"
        JohnConnor.smart_flee = True
        new = run_once(seed)[0] == "JOHN_SAFE"
    except RuntimeError:
        continue
    key = ("both safe" if old and new else "only smart safe" if new
           else "only old safe" if old else "neither")
    counts[key] += 1
    if key == "only old safe":
        print("old flee wins on seed", seed)