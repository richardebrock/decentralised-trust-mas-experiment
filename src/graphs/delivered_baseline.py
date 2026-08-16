import sqlite3
import os
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "delivered_baseline.png")
database_path = os.path.join("..\\..\\output", "baseline.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

sql = "select delivered_count from simrun"
cur.execute(sql)
rows = cur.fetchall()
delivered_counts = [int(row[0]) for row in rows]

n = len(delivered_counts)
delivered_mean = sum(delivered_counts) / n

total_squared = 0
for delivered_count in delivered_counts:
    deviation = delivered_mean - delivered_count
    total_squared += deviation ** 2

variance = total_squared / (n - 1)
standard_deviation = variance ** 0.5

print(f"n={n} delivered_mean={delivered_mean} standard_deviation={standard_deviation}")

# --- Build the bar graph: one summary bar for the baseline scenario ---
print(standard_deviation)

fig, ax = plt.subplots(figsize=(6, 6))
ax.bar(["Baseline\n(c=0, ms=0)"], [delivered_mean], yerr=[standard_deviation],
       capsize=6, color="#3378C5")

ax.set_ylabel("Delivered Count")
ax.set_title("Baseline Delivery Count\n(mean of 10 runs, no bad robot / broken charger)")

# Optionally overlay the individual run values so run-to-run spread is visible directly
ax.scatter([0] * n, delivered_counts, color="black", zorder=3, s=25, label="Individual runs")
ax.legend()

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved bar graph to {output_path}")