import sqlite3
import os
from collections import defaultdict
import matplotlib.pyplot as plt

output_path = os.path.join(
    "..\\..\\",
    "output",
    "throughput_false_accusations.png"
)

database_path = os.path.join(
    "..\\..\\",
    "output",
    "broken_charger.sqlite"
)

conn = sqlite3.connect(database_path)
cur = conn.cursor()

# Retrieve mean delivery count and mean false accusations
# for every consensus / max_strikes configuration.
sql = """
    SELECT
        consensus,
        max_strikes,
        AVG(delivered_count),
        AVG(falsely_accused)
    FROM simrun
    WHERE max_strikes > 0
    GROUP BY consensus, max_strikes
    ORDER BY consensus, max_strikes
"""

cur.execute(sql)
rows = cur.fetchall()
conn.close()

# Organise data by consensus value.
#
# {
#     consensus: {
#         max_strikes: {
#             "deliveries": mean,
#             "false_accusations": mean
#         }
#     }
# }
groups = defaultdict(dict)

for consensus, max_strikes, delivered_mean, falsely_accused_mean in rows:
    groups[consensus][max_strikes] = {
        "deliveries": delivered_mean,
        "false_accusations": falsely_accused_mean
    }

consensus_values = sorted(groups.keys())

# --- Build two vertically aligned plots ---

fig, (ax1, ax2) = plt.subplots(
    2,
    1,
    figsize=(9, 9),
    sharex=True
)

# Plot one line for each consensus threshold.
for consensus in consensus_values:

    max_strikes_values = sorted(groups[consensus].keys())

    delivery_values = [
        groups[consensus][ms]["deliveries"]
        for ms in max_strikes_values
    ]

    false_accusation_values = [
        groups[consensus][ms]["false_accusations"]
        for ms in max_strikes_values
    ]

    # Top graph: operational throughput
    ax1.plot(
        max_strikes_values,
        delivery_values,
        marker="o",
        linewidth=2,
        label=f"Consensus = {consensus}"
    )

    # Bottom graph: false accusations
    ax2.plot(
        max_strikes_values,
        false_accusation_values,
        marker="o",
        linewidth=2,
        label=f"Consensus = {consensus}"
    )

# ---------------------------------------------------------
# Top panel - deliveries
# ---------------------------------------------------------

ax1.set_title(
    "Effect of Maximum Strikes on Delivery Throughput\n"
    "Broken Charger Scenario"
)

ax1.set_ylabel("Mean Deliveries")

ax1.grid(
    True,
    linestyle="--",
    alpha=0.4
)

ax1.legend(
    title="Consensus Threshold"
)

# ---------------------------------------------------------
# Bottom panel - false accusations
# ---------------------------------------------------------

ax2.set_title(
    "Effect of Maximum Strikes on False Accusations"
)

ax2.set_xlabel("Maximum Strike Threshold")
ax2.set_ylabel("Mean False Accusations")

ax2.grid(
    True,
    linestyle="--",
    alpha=0.4
)

# Ensure the x-axis contains the actual strike values rather
# than arbitrary evenly generated tick values.
all_max_strikes = sorted({
    max_strikes
    for consensus in groups
    for max_strikes in groups[consensus]
})

ax2.set_xticks(all_max_strikes)

# ---------------------------------------------------------
# Add values next to each data point
# ---------------------------------------------------------

for consensus in consensus_values:

    max_strikes_values = sorted(groups[consensus].keys())

    for ms in max_strikes_values:

        deliveries = groups[consensus][ms]["deliveries"]
        false_accusations = groups[consensus][ms]["false_accusations"]

        ax1.annotate(
            f"{deliveries:.1f}",
            (ms, deliveries),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

        ax2.annotate(
            f"{false_accusations:.1f}",
            (ms, false_accusations),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            fontsize=8
        )

plt.tight_layout()

plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(f"Saved graph to {output_path}")

# Print values for checking / dissertation analysis
print()
print("Configuration means")
print("-" * 75)

for consensus in consensus_values:
    for max_strikes in sorted(groups[consensus].keys()):

        data = groups[consensus][max_strikes]

        print(
            f"Consensus={consensus}, "
            f"Max Strikes={max_strikes}, "
            f"Mean Deliveries={data['deliveries']:.1f}, "
            f"Mean False Accusations={data['false_accusations']:.2f}"
        )