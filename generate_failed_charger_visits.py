import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

# NOTE: update this path to point at the failed_charger_visits database file
DB_PATH = ".\\output\\broken_charger.sqlite"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

sql = "select consensus, max_strikes, failed_charger_visits from simrun"
cur.execute(sql)
rows = cur.fetchall()

# Group values by (consensus, max_strikes)
groups = defaultdict(list)
for consensus, max_strikes, failed_charger_visits in rows:
    groups[(consensus, max_strikes)].append(failed_charger_visits)

# Sort group keys by consensus then max_strikes so the x-axis reads left-to-right
group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

# --- Compute mean/std per group ---
group_stats = {}
for key in group_keys:
    values = groups[key]
    n = len(values)
    mean = sum(values) / n
    variance = sum((v - mean) ** 2 for v in values) / (n - 1) if n > 1 else 0
    std_dev = variance ** 0.5
    group_stats[key] = {"values": values, "mean": mean, "std_dev": std_dev}

# --- Panel 1: box plot per (consensus, max_strikes) group ---

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

box_data = [group_stats[key]["values"] for key in group_keys]
box_labels = [f"c={key[0]}\nms={key[1]}" for key in group_keys]

ax1.boxplot(box_data, patch_artist=True, boxprops=dict(facecolor="steelblue"))
ax1.set_xticklabels(box_labels, rotation=45, ha="right")
ax1.set_ylabel("Failed Charger Visits")
ax1.set_title("Failed Charger Visits by Consensus / Max Strikes")

# --- Panel 2: mean failed_charger_visits vs consensus, one line per max_strikes ---

# Reorganize data as: max_strikes -> sorted list of (consensus, mean, std_dev)
lines = defaultdict(list)
for key in group_keys:
    consensus, max_strikes = key
    stats = group_stats[key]
    lines[max_strikes].append((float(consensus), stats["mean"], stats["std_dev"]))

for max_strikes, points in sorted(lines.items(), key=lambda x: float(x[0])):
    points.sort(key=lambda p: p[0])
    x_vals = [p[0] for p in points]
    y_vals = [p[1] for p in points]
    y_err = [p[2] for p in points]
    ax2.errorbar(x_vals, y_vals, yerr=y_err, marker="o", capsize=4,
                 label=f"max_strikes={max_strikes}")

ax2.set_xlabel("Consensus")
ax2.set_ylabel("Mean Failed Charger Visits")
ax2.set_title("Failed Charger Visits Trend vs Consensus")
ax2.legend()

plt.tight_layout()

output_path = os.path.join("output", "failed_charger_visits.png")
plt.savefig(output_path)
print(f"Saved graph to {output_path}")

for key in group_keys:
    stats = group_stats[key]
    print(f"consensus={key[0]} max_strikes={key[1]} mean={stats['mean']:.2f} std_dev={stats['std_dev']:.2f}")