import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

DB_PATH = ".\\output\\bad_robot.sqlite"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

sql = "select consensus, max_strikes, containment_step, falsely_accused, false_report_accepted from simrun"
cur.execute(sql)
rows = cur.fetchall()

zero_consensus_rows = [r for r in rows if float(r[0]) == 0]
nonzero_consensus_rows = [r for r in rows if float(r[0]) != 0]


def pct(rows_subset, predicate):
    if not rows_subset:
        return 0
    hits = sum(1 for r in rows_subset if predicate(r))
    return 100.0 * hits / len(rows_subset)


# --- Panel 1: consensus=0 vs consensus>=1, rate of false reports / false accusations / containment success ---

metrics = ["false_report_accepted > 0", "falsely_accused > 0", "containment succeeded"]
zero_vals = [
    pct(zero_consensus_rows, lambda r: r[4] > 0),
    pct(zero_consensus_rows, lambda r: r[3] > 0),
    pct(zero_consensus_rows, lambda r: r[2] > 0),
]
nonzero_vals = [
    pct(nonzero_consensus_rows, lambda r: r[4] > 0),
    pct(nonzero_consensus_rows, lambda r: r[3] > 0),
    pct(nonzero_consensus_rows, lambda r: r[2] > 0),
]

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
ax1, ax2, ax3 = axes

x = range(len(metrics))
width = 0.35
ax1.bar([i - width / 2 for i in x], zero_vals, width, label="consensus = 0", color="indianred")
ax1.bar([i + width / 2 for i in x], nonzero_vals, width, label="consensus >= 1", color="seagreen")
ax1.set_xticks(list(x))
ax1.set_xticklabels(metrics, rotation=20, ha="right")
ax1.set_ylabel("% of runs")
ax1.set_title("Effect of consensus=0 threshold")
ax1.legend()

# --- Panel 2: within consensus=0, falsely_accused distribution by max_strikes ---

by_max_strikes = defaultdict(list)
for r in zero_consensus_rows:
    max_strikes = r[1]
    falsely_accused = r[3]
    by_max_strikes[max_strikes].append(falsely_accused)

ms_keys = sorted(by_max_strikes.keys(), key=lambda k: float(k))
box_data = [by_max_strikes[k] for k in ms_keys]
box_labels = [f"ms={k}" for k in ms_keys]

ax2.boxplot(box_data, patch_artist=True, boxprops=dict(facecolor="steelblue"))
ax2.set_xticklabels(box_labels)
ax2.set_ylabel("Falsely Accused")
ax2.set_title("Falsely Accused by Max Strikes\n(consensus=0 only)")

# --- Panel 3: falsely_accused vs containment_step, for consensus=0 runs where containment succeeded ---

contained_subset = [r for r in zero_consensus_rows if r[2] > 0]
falsely_accused_vals = [r[3] for r in contained_subset]
containment_step_vals = [r[2] for r in contained_subset]

ax3.scatter(falsely_accused_vals, containment_step_vals, color="darkorange", edgecolor="black")
ax3.set_xlabel("Falsely Accused")
ax3.set_ylabel("Containment Step (lower is better)")
ax3.set_title("Falsely Accused vs Containment Speed\n(consensus=0, successful containment only)")

plt.tight_layout()

output_path = os.path.join("output", "false_reports_analysis.png")
plt.savefig(output_path)
print(f"Saved graph to {output_path}")

print("\n--- consensus=0 vs consensus>=1 ---")
for metric, z, nz in zip(metrics, zero_vals, nonzero_vals):
    print(f"{metric}: consensus=0 -> {z:.1f}%, consensus>=1 -> {nz:.1f}%")

print("\n--- falsely_accused by max_strikes (consensus=0 only) ---")
for k in ms_keys:
    vals = by_max_strikes[k]
    mean_val = sum(vals) / len(vals)
    print(f"max_strikes={k}: mean falsely_accused={mean_val:.2f} (n={len(vals)})")