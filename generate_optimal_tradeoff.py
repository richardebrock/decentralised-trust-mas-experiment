import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

DB_PATH = ".\\output\\bad_robot.sqlite"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

sql = "select consensus, max_strikes, containment_step, falsely_accused from simrun where max_strikes > 0"
cur.execute(sql)
rows = cur.fetchall()

groups = defaultdict(list)
for consensus, max_strikes, containment_step, falsely_accused in rows:
    groups[(consensus, max_strikes)].append((containment_step, falsely_accused))

group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

results = []
for key in group_keys:
    values = groups[key]
    n = len(values)

    falsely_accused_vals = [v[1] for v in values]
    mean_falsely_accused = sum(falsely_accused_vals) / n

    successful = [v[0] for v in values if v[0] > 0]
    success_rate = 100.0 * len(successful) / n
    mean_containment_step = (sum(successful) / len(successful)) if successful else None

    results.append({
        "consensus": key[0],
        "max_strikes": key[1],
        "mean_falsely_accused": mean_falsely_accused,
        "success_rate": success_rate,
        "mean_containment_step": mean_containment_step,
        "n": n,
    })

# Only plot groups that had at least one successful containment
plottable = [r for r in results if r["mean_containment_step"] is not None]

fig, ax = plt.subplots(figsize=(10, 8))

xs = [r["mean_falsely_accused"] for r in plottable]
ys = [r["mean_containment_step"] for r in plottable]
sizes = [30 + 4 * r["success_rate"] for r in plottable]
colors = [r["success_rate"] for r in plottable]

scatter = ax.scatter(xs, ys, s=sizes, c=colors, cmap="RdYlGn", edgecolor="black", vmin=0, vmax=100)

for r in plottable:
    label = f"c={r['consensus']},ms={r['max_strikes']}"
    ax.annotate(label, (r["mean_falsely_accused"], r["mean_containment_step"]),
                textcoords="offset points", xytext=(6, 4), fontsize=8)

cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label("Containment Success Rate (%)")

ax.set_xlabel("Mean Falsely Accused (lower is better)")
ax.set_ylabel("Mean Containment Step, successful runs only (lower is better)")
ax.set_title("Consensus / Max Strikes Trade-off: Speed vs False Accusations\n(bottom-left + large/dark = optimal)")
ax.invert_yaxis()  # so "better" (lower) is visually higher on the chart, matching "up and to the left is best"

plt.tight_layout()

output_path = os.path.join("output", "optimal_tradeoff.png")
plt.savefig(output_path)
print(f"Saved graph to {output_path}")

# Print a simple ranked summary: filter to zero (or near-zero) falsely_accused, then sort by speed
print("\n--- Groups with mean_falsely_accused == 0, ranked by containment speed ---")
zero_fa = [r for r in plottable if r["mean_falsely_accused"] == 0]
zero_fa.sort(key=lambda r: r["mean_containment_step"])
for r in zero_fa:
    print(f"consensus={r['consensus']} max_strikes={r['max_strikes']} "
          f"mean_containment_step={r['mean_containment_step']:.1f} "
          f"success_rate={r['success_rate']:.1f}% n={r['n']}")

print("\n--- All groups, full detail ---")
for r in results:
    step_str = f"{r['mean_containment_step']:.1f}" if r["mean_containment_step"] is not None else "N/A"
    print(f"consensus={r['consensus']} max_strikes={r['max_strikes']} "
          f"mean_falsely_accused={r['mean_falsely_accused']:.2f} "
          f"success_rate={r['success_rate']:.1f}% "
          f"mean_containment_step={step_str}")