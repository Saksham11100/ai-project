import csv
import os


def save_run_log(sim, seed, folder="logs"):
    """Save per-step, decision, perception CSVs and a summary for one run."""
    os.makedirs(folder, exist_ok=True)

    steps_path = os.path.join(folder, f"run_seed{seed}_steps.csv")
    with open(steps_path, "w", newline="") as f:
        writer = csv.writer(f)
        header = ["step"]
        for a in sim.agents:
            tag = a.symbol
            header += [f"{tag}_x", f"{tag}_y", f"{tag}_state", f"{tag}_hp"]
        header += ["J_stamina", "J_sprinting"]
        writer.writerow(header)
        writer.writerows(sim.history)

    decisions_path = os.path.join(folder, f"run_seed{seed}_decisions.csv")
    with open(decisions_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["step", "agent", "from_state", "to_state",
                         "john_t1000_distance", "john_hp", "john_stamina"])
        writer.writerows(sim.decisions)

    perceptions_path = os.path.join(folder, f"run_seed{seed}_perceptions.csv")
    with open(perceptions_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["step", "john_sees_t1000", "t1000_sees_john",
                         "t800_sees_t1000", "john_t1000_distance", "t800_john_distance"])
        writer.writerows(sim.perceptions)

    summary_path = os.path.join(folder, f"run_seed{seed}_summary.txt")
    with open(summary_path, "w") as f:
        f.write(f"Seed: {seed}\n")
        f.write(f"Result: {sim.result} after {sim.step_count} steps\n")
        for a in sim.agents:
            f.write(f"{a.name}: hp={a.health}, steps_taken={a.steps_taken}\n")

        f.write("\nStats:\n")
        for key, value in sim.stats.items():
            f.write(f"  {key}: {value}\n")

        f.write("\nEvents:\n")
        for event in sim.events:
            f.write(f"  {event}\n")

    return steps_path, decisions_path, perceptions_path, summary_path