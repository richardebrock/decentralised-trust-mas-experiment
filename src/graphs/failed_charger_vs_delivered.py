import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "failed_charger_vs_delivered.png")
database_path = os.path.join("..\\..\\output", "broken_charger.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

sql = "select consensus, max_strikes, delivered_count, failed_charger_visits from simrun"
cur.execute(sql)
rows = cur.fetchall()

groups = defaultdict(lambda: {"delivered": [], "failed_charger": []})
for consensus, max_strikes, delivered_count, failed_charger_visits in rows:
    key = (consensus, max_strikes)
    groups[key]["delivered"].append(delivered_count)
    groups[key]["failed_charger"].append(failed_charger_visits)

# Sort groups by consensus then max_strikes so the x-axis reads left-to-right
group_keys = sorted(groups.keys(), key=lambda k: (float(k[0]), float(k[1])))

delivered_means = [sum(groups[k]["delivered"]) / len(groups[k]["delivered"]) for k in group_keys]
failed_charger_means = [sum(groups[k]["failed_charger"]) / len(groups[k]["failed_charger"]) for k in group_keys]

labels = [f"c={k[0]}\nms={k[1]}" for k in group_keys]

# --- Build the dual-axis grouped bar chart ---

fig, ax1 = plt.subplots(figsize=(max(10, len(group_keys) * 0.9), 7))
ax2 = ax1.twinx()

x = range(len(group_keys))
width = 0.35

bars1 = ax1.bar([i - width / 2 for i in x], delivered_means, width,
                color="#3378C5", label="Delivered Count (mean)")
bars2 = ax2.bar([i + width / 2 for i in x], failed_charger_means, width,
                color="#C62828", label="Failed Charger Visits (mean)")

ax1.set_xticks(list(x))
ax1.set_xticklabels(labels, rotation=45, ha="right")
ax1.set_xlabel("Consensus / Max Strikes group")
ax1.set_ylabel("Delivered Count (mean)", color="#3378C5")
ax2.set_ylabel("Failed Charger Visits (mean)", color="#C62828")

ax1.tick_params(axis="y", labelcolor="#3378C5")
ax2.tick_params(axis="y", labelcolor="#C62828")

ax1.set_title("Delivered Count vs Failed Charger Visits by Consensus / Max Strikes Group")

# Combine legends from both axes into one
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved graph to {output_path}")

print(f"\n{'group':>14} {'delivered_mean':>15} {'failed_charger_mean':>21}")
for k, d, f in zip(group_keys, delivered_means, failed_charger_means):
    print(f"c={k[0]},ms={k[1]:<8} {d:>15.2f} {f:>21.2f}")
