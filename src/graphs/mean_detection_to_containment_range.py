import sqlite3
import os
import matplotlib.pyplot as plt

output_path = os.path.join(
    "..\\..\\output",
    "mean_detection_to_containment_range.png"
)
database_path = os.path.join("..\\..\\output", "containment_history.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

# Include only successful containment runs.
#
# max_strikes = 0 is excluded because trust-based isolation is disabled.
# last_step = 0 indicates that full containment was not achieved.
sql = """
    SELECT
        consensus,
        max_strikes,
        first_step,
        last_step
    FROM containment
    WHERE max_strikes > 0
      AND last_step > 0
    ORDER BY consensus, max_strikes
"""

cur.execute(sql)
rows = cur.fetchall()
conn.close()

if not rows:
    raise RuntimeError(
        "No successful containment records were found in the database."
    )

# Store values by consensus and maximum-strikes configuration.
results_by_configuration = {}

for consensus, max_strikes, first_step, last_step in rows:
    configuration = (consensus, max_strikes)

    if configuration not in results_by_configuration:
        results_by_configuration[configuration] = {
            "first_steps": [],
            "last_steps": []
        }

    results_by_configuration[configuration]["first_steps"].append(first_step)
    results_by_configuration[configuration]["last_steps"].append(last_step)

configurations = sorted(results_by_configuration.keys())

labels = [
    f"C={consensus}\nS={max_strikes}"
    for consensus, max_strikes in configurations
]

mean_first_steps = []
mean_last_steps = []
mean_propagation_intervals = []
successful_run_counts = []

for configuration in configurations:
    first_steps = results_by_configuration[configuration]["first_steps"]
    last_steps = results_by_configuration[configuration]["last_steps"]

    mean_first = sum(first_steps) / len(first_steps)
    mean_last = sum(last_steps) / len(last_steps)

    mean_first_steps.append(mean_first)
    mean_last_steps.append(mean_last)

    # This becomes the visible height of the floating bar.
    mean_propagation_intervals.append(mean_last - mean_first)

    successful_run_counts.append(len(first_steps))

# --- Create floating bar chart ---

fig, ax = plt.subplots(figsize=(14, 7))

x_positions = list(range(len(configurations)))

bars = ax.bar(
    x_positions,
    mean_propagation_intervals,
    bottom=mean_first_steps,
    width=0.65
)

ax.set_title("Mean Detection-to-Containment Interval by Configuration")
ax.set_xlabel("Consensus and Maximum Strike Threshold")
ax.set_ylabel("Mean Simulation Step")

ax.set_xticks(x_positions)
ax.set_xticklabels(labels)

ax.yaxis.grid(
    True,
    linestyle="--",
    alpha=0.5
)
ax.set_axisbelow(True)

# Add the mean first-detection and full-containment values
# immediately below and above each floating bar.
for index, bar in enumerate(bars):
    mean_first = mean_first_steps[index]
    mean_last = mean_last_steps[index]

    centre_x = bar.get_x() + bar.get_width() / 2

    # Bottom value
    ax.text(
        centre_x,
        mean_first + 2,
        f"{mean_first:.1f}",
        ha="center",
        va="bottom",
        fontsize=8,
        color="white",
        fontweight="bold"
    )

    # Top value
    ax.text(
        centre_x,
        mean_last - 2,
        f"{mean_last:.1f}",
        ha="center",
        va="top",
        fontsize=8,
        color="white",
        fontweight="bold"
    )

fig.text(
    0.5,
    0.01,
    "The bottom of each bar represents the mean first-detection step; "
    "the top represents the mean full-containment step. "
    "Only successful containment runs are included.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.05, 1, 1])

os.makedirs("..\\..\\output", exist_ok=True)

plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(f"Saved graph to {output_path}")

# Print the values used to construct each floating bar.
for index, configuration in enumerate(configurations):
    consensus, max_strikes = configuration

    print(
        f"Consensus={consensus}, "
        f"Max strikes={max_strikes}: "
        f"successful runs={successful_run_counts[index]}, "
        f"mean first detection={mean_first_steps[index]:.1f}, "
        f"mean full containment={mean_last_steps[index]:.1f}, "
        f"mean interval={mean_propagation_intervals[index]:.1f}"
    )