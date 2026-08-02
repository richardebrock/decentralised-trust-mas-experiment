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

groups = defaultdict(lambda: {"containment_step": [], "falsely_accused": []})
for consensus, max_strikes, containment_step, falsely_accused in rows:
    key = (consensus, max_strikes)
    groups[key]["containment_step"].append(containment_step)
    groups[key]["falsely_accused"].append(falsely_accused)

# Sort groups by consensus then max_strikes so the x-axis reads left-to-right
group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

containment_step_means = [sum(groups[k]["containment_step"]) / len(groups[k]["containment_step"]) for k in group_keys]
falsely_accused_means = [sum(groups[k]["falsely_accused"]) / len(groups[k]["falsely_accused"]) for k in group_keys]

labels = [f"c={k[0]}\nms={k[1]}" for k in group_keys]

# --- Build two side-by-side panels, each with its own independent axis ---

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(max(14, len(group_keys) * 1.2), 7))

x = range(len(group_keys))
width = 0.6

ax1.bar(list(x), containment_step_means, width, color="indianred")
ax1.set_xticks(list(x))
ax1.set_xticklabels(labels, rotation=45, ha="right")
ax1.set_xlabel("Consensus / Max Strikes group")
ax1.set_ylabel("Containment Step (mean)")
ax1.set_title("Containment Step by Group")

ax2.bar(list(x), falsely_accused_means, width, color="goldenrod")
ax2.set_xticks(list(x))
ax2.set_xticklabels(labels, rotation=45, ha="right")
ax2.set_xlabel("Consensus / Max Strikes group")
ax2.set_ylabel("Falsely Accused (mean)")
ax2.set_title("Falsely Accused by Group")

plt.tight_layout()

output_path = os.path.join("output", "containment_vs_falsely_accused.png")
plt.savefig(output_path)
print(f"Saved graph to {output_path}")

print(f"\n{'group':>14} {'containment_step_mean':>21} {'falsely_accused_mean':>21}")
for k, c, f in zip(group_keys, containment_step_means, falsely_accused_means):
    print(f"c={k[0]},ms={k[1]:<8} {c:>21.2f} {f:>21.2f}")