import sqlite3
import sys
import os
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "delivered_broken_charger.png")
database_path = os.path.join("..\\..\\output", "broken_charger.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

index = 0
prev_consensus = -1
prev_max_strikes = -1

groups = []

total_delivered = 0
sql = "select consensus,max_strikes,sum(delivered_count) from simrun group by consensus,max_strikes"
cur.execute(sql)
rows = cur.fetchall()
for row in rows:
    consensus = row[0]
    max_strikes = row[1]
    delivered_count = int(row[2])
    delivered_mean = delivered_count / 10
    total_delivered += delivered_count
    #print(f"consensus={consensus} max_strikes={max_strikes} delivered_count={delivered_count} delivered_mean={delivered_mean}")
    groups.append({"consensus":consensus, "max_strikes": max_strikes, "delivered_count": delivered_count, "delivered_mean": delivered_mean})
    index += 1

for group in groups:
    #print("-" * 30)
    consensus = group["consensus"]
    max_strikes = group["max_strikes"]
    delivered_count = group["delivered_count"]
    delivered_mean = group["delivered_mean"]
    sql = f"select delivered_count from simrun where consensus={consensus} and max_strikes={max_strikes}"
    cur.execute(sql)
    rows = cur.fetchall()
    total_squared = 0
    for row in rows:
        delivered_count = row[0]
        deviation = delivered_mean - delivered_count
        sqr_deviation = deviation ** 2
        total_squared += sqr_deviation
    variance = total_squared / 9.0
    standard_deviation = variance ** 0.5
    group["standard_deviation"] = standard_deviation
    print(f"{delivered_mean},{standard_deviation}")

# --- Build the bar graph ---

# Label each bar with its consensus/max_strikes combo so the groups are identifiable
labels = [f"c={g['consensus']}\nms={g['max_strikes']}" for g in groups]
means = [g["delivered_mean"] for g in groups]
std_devs = [g["standard_deviation"] for g in groups]

fig, ax = plt.subplots(figsize=(max(6, len(groups) * 0.8), 6))
bar_positions = range(len(groups))
ax.bar(bar_positions, means, yerr=std_devs, capsize=4, color="#3378C5")

ax.set_xticks(list(bar_positions))
ax.set_xticklabels(labels, rotation=45, ha="right")
ax.set_xlabel("Consensus / Max Strikes group")
ax.set_ylabel("Delivered Mean")
ax.set_title("Delivered Mean by Consensus / Max Strikes")

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved bar graph to {output_path}")