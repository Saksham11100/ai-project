import csv
import os


def save_run_log(sim, seed, folder="logs"):
    """Save a per-step CSV and an events/result summary for one run."""
    os.makedirs(folder, exist_ok=True)

    steps_path = os.path.join(folder, f"run_seed{seed}_steps.csv")
    with open(steps_path, "w", newline="") as f:
        writer = csv.writer(f)
        header = ["step"]
        for a in sim.agents:
            tag = a.symbol
            header += [f"{tag}_x", f"{tag}_y", f"{tag}_state", f"{tag}_hp"]
        writer.writerow(header)
        writer.writerows(sim.history)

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

    return steps_path, summary_path