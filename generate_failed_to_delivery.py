import sqlite3
import os
import matplotlib.pyplot as plt

DB_PATH = ".\\output\\broken-charger.sqlite"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

sql = "select failed_charger_visits, delivered_count from simrun"
cur.execute(sql)
rows = cur.fetchall()

x = [r[0] for r in rows]  # failed_charger_visits
y = [r[1] for r in rows]  # delivered_count
n = len(x)

# --- Compute Pearson correlation coefficient ---
mean_x = sum(x) / n
mean_y = sum(y) / n

cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
std_x = sum((xi - mean_x) ** 2 for xi in x) ** 0.5
std_y = sum((yi - mean_y) ** 2 for yi in y) ** 0.5

correlation = cov / (std_x * std_y)

# --- Compute simple linear regression line (least squares) ---
slope = cov / sum((xi - mean_x) ** 2 for xi in x)
intercept = mean_y - slope * mean_x

x_line = [min(x), max(x)]
y_line = [slope * xv + intercept for xv in x_line]

# --- Build the scatter plot ---

fig, ax = plt.subplots(figsize=(9, 7))
ax.scatter(x, y, alpha=0.6, color="steelblue", edgecolor="black", linewidth=0.3, label="Simulation runs")
ax.plot(x_line, y_line, color="firebrick", linewidth=2, label=f"Trend line (r = {correlation:.2f})")

ax.set_xlabel("Failed Charger Visits")
ax.set_ylabel("Delivered Count")
ax.set_title("Delivered Count vs Failed Charger Visits")
ax.legend()

plt.tight_layout()

output_path = os.path.join("output", "delivered_vs_failed_charger.png")
plt.savefig(output_path)
print(f"Saved graph to {output_path}")
print(f"n={n}")
print(f"Pearson correlation coefficient (r) = {correlation:.4f}")
print(f"Regression line: delivered_count = {slope:.3f} * failed_charger_visits + {intercept:.2f}")