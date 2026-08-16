import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "containment_vs_falsely_accused.png")
database_path = os.path.join("..\\..\\output", "bad_robot.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

sql = "select consensus, max_strikes, containment_step, falsely_accused from simrun where max_strikes > 0"
cur.execute(sql)
rows = cur.fetchall()

groups = defaultdict(lambda: {"containment_step": [], "falsely_accused": []})
for consensus, max_strikes, containment_step, falsely_accused in rows:
    key = (consensus, max_strikes)
    groups[key]["containment_step"].append(containment_step)
    groups[key]["falsely_accused"].append(falsely_accused)

# Sort groups by consensus then max_strikes so the x-axis reads left-to-right
group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

# Containment step mean: only over successful runs (containment_step > 0) within each group.
# A group with zero successes has no meaningful speed value, so it is reported as None.
containment_step_means = []
containment_step_ns = []
for k in group_keys:
    successful = [c for c in groups[k]["containment_step"] if c > 0]
    containment_step_ns.append(len(successful))
    containment_step_means.append(sum(successful) / len(successful) if successful else None)

# Falsely accused mean: over ALL runs in the group, regardless of containment outcome
falsely_accused_means = [sum(groups[k]["falsely_accused"]) / len(groups[k]["falsely_accused"]) for k in group_keys]

labels = [f"c={k[0]}\nms={k[1]}" for k in group_keys]

# --- Build two side-by-side panels, each with its own independent axis ---

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(max(14, len(group_keys) * 1.2), 7))

x = range(len(group_keys))
width = 0.6

# Plot containment step bars; None values (0 successes) are plotted as 0 height but annotated
plot_vals = [v if v is not None else 0 for v in containment_step_means]
bars1 = ax1.bar(list(x), plot_vals, width, color="#2E7D32")
for i, (v, n) in enumerate(zip(containment_step_means, containment_step_ns)):
    if v is None:
        ax1.text(i, 2, "no\nsuccesses", ha="center", va="bottom", fontsize=8, color="black")
    elif n == 1:
        ax1.text(i, v, "n=1", ha="center", va="bottom", fontsize=8, color="black")
ax1.set_xticks(list(x))
ax1.set_xticklabels(labels, rotation=45, ha="right")
ax1.set_xlabel("Consensus / Max Strikes group")
ax1.set_ylabel("Containment Step (mean, successful runs only)")
ax1.set_title("Containment Step by Group")

ax2.bar(list(x), falsely_accused_means, width, color="#F2A93B")
ax2.set_xticks(list(x))
ax2.set_xticklabels(labels, rotation=45, ha="right")
ax2.set_xlabel("Consensus / Max Strikes group")
ax2.set_ylabel("Falsely Accused (mean, all runs)")
ax2.set_title("Falsely Accused by Group")

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved graph to {output_path}")

print(f"\n{'group':>14} {'n_success':>10} {'containment_step_mean':>21} {'falsely_accused_mean':>21}")
for k, n, c, f in zip(group_keys, containment_step_ns, containment_step_means, falsely_accused_means):
    c_str = f"{c:.2f}" if c is not None else "N/A"
    print(f"c={k[0]},ms={k[1]:<8} {n:>10} {c_str:>21} {f:>21.2f}")
    
    
