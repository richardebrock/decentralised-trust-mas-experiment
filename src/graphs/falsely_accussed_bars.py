import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "falsely_accused_bars.png")
database_path = os.path.join("..\\..\\output", "broken_charger.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

sql = "select consensus, max_strikes, falsely_accused from simrun where max_strikes > 0"
cur.execute(sql)
rows = cur.fetchall()

groups = defaultdict(lambda: {"falsely_accused": []})
for consensus, max_strikes, falsely_accused in rows:
    key = (consensus, max_strikes)
    groups[key]["falsely_accused"].append(falsely_accused)

# Sort groups by consensus then max_strikes so the x-axis reads left-to-right
group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

# Falsely accused mean: over ALL runs in the group, regardless of containment outcome
falsely_accused_means = [sum(groups[k]["falsely_accused"]) / len(groups[k]["falsely_accused"]) for k in group_keys]

labels = [f"c={k[0]}\nms={k[1]}" for k in group_keys]

# --- Build two side-by-side panels, each with its own independent axis ---

fig, (ax1) = plt.subplots(1, 1, figsize=(max(14, len(group_keys) * 1.2), 7))

x = range(len(group_keys))
width = 0.6

# Plot falsely accused bars; None values (0 successes) are plotted as 0 height but annotated
plot_vals = [v if v is not None else 0 for v in falsely_accused_means]
bars1 = ax1.bar(list(x), plot_vals, width, color="#C445B5")
for i, (v, n) in enumerate(zip(falsely_accused_means, [len(groups[k]["falsely_accused"]) for k in group_keys])):
    if v is None:
        ax1.text(i, 2, "no\nsuccesses", ha="center", va="bottom", fontsize=8, color="black")
    elif n == 1:
        ax1.text(i, v, "n=1", ha="center", va="bottom", fontsize=8, color="black")
ax1.set_xticks(list(x))
ax1.set_xticklabels(labels, rotation=45, ha="right")
ax1.set_xlabel("Consensus / Max Strikes group")
ax1.set_ylabel("Falsely Accused (mean, all runs)")
ax1.set_title("Falsely Accused by Group")

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved graph to {output_path}")

