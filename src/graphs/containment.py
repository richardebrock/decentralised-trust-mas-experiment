import sqlite3
import os
import matplotlib.pyplot as plt

output_path = os.path.join("..\\..\\output", "containment.png")
database_path = os.path.join("..\\..\\output", "bad_robot.sqlite")

conn = sqlite3.connect(database_path)
cur = conn.cursor()

sql = "select containment_step from simrun where max_strikes > 0"
cur.execute(sql)
rows = cur.fetchall()

containment_steps = [row[0] for row in rows]

contained = [c for c in containment_steps if c > 0]        # used for the right panel (speed)
not_contained_count = len(containment_steps) - len(contained)  # used for the left panel (counts)
contained_count = len(contained)

# --- Build the two-panel figure ---

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

# Panel 1: contained vs not-contained counts
labels = ["Contained", "Not Contained"]
counts = [contained_count, not_contained_count]
colors = ["#2E7D32", "#C62828"]
ax1.bar(labels, counts, color=colors)
ax1.set_ylabel("Number of Runs")
ax1.set_title("Containment Success Rate")
for i, count in enumerate(counts):
    ax1.text(i, count, str(count), ha="center", va="bottom")

# Panel 2: box plot of containment_step for runs where containment occurred
if contained:
    ax2.boxplot(contained, vert=True, patch_artist=True,
                boxprops=dict(facecolor="#3378C5"))
    ax2.set_xticklabels(["Contained runs"])
else:
    ax2.text(0.5, 0.5, "No successful containments", ha="center", va="center")
ax2.set_ylabel("Containment Step (lower is better)")
ax2.set_title("Containment Speed (nonzero only)")

plt.tight_layout()

plt.savefig(output_path)
print(f"Saved graph to {output_path}")
print(f"Contained: {contained_count}, Not contained: {not_contained_count}")