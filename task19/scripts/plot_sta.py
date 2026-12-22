import re
import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

corners = [
    "tt_025C_1v80",
    "ff_100C_1v65",
    "ff_100C_1v95",
    "ff_n40C_1v56",
    "ff_n40C_1v65",
    "ff_n40C_1v76",
    "ss_100C_1v40",
    "ss_100C_1v60",
    "ss_n40C_1v28",
    "ss_n40C_1v35",
    "ss_n40C_1v40",
    "ss_n40C_1v44",
    "ss_n40C_1v76"
]

base = Path("task19/reports")
out = Path("task19/graphs")
out.mkdir(parents=True, exist_ok=True)

def extract(file):
    text = file.read_text()

    slack = re.findall(
        r"(-?\d+\.\d+)\s+slack\s+\(", text
    )

    wns = re.search(
        r"^wns\s+max\s+(-?\d+\.\d+)", text, re.M
    )

    tns = re.search(
        r"^tns\s+max\s+(-?\d+\.\d+)", text, re.M
    )

    return [
        float(slack[0]),
        float(slack[1]),
        float(wns.group(1)),
        float(tns.group(1))
    ]

reference = [
    extract(base / "reference" / (c + ".txt"))
    for c in corners
]

assigned = [
    extract(base / "assigned" / (c + ".txt"))
    for c in corners
]

metrics = [
    ("Worst Setup Slack", "setup_slack"),
    ("Worst Hold Slack", "hold_slack"),
    ("Worst Negative Slack", "wns"),
    ("Total Negative Slack", "tns")
]

for i, (title, name) in enumerate(metrics):
    plt.figure(figsize=(14, 7))

    plt.plot(
        corners,
        [r[i] for r in reference],
        marker="o",
        color="blue",
        label="Reference: 10 ns"
    )

    plt.plot(
        corners,
        [a[i] for a in assigned],
        marker="s",
        color="red",
        linestyle="--",
        label="Assigned: 13.25 ns"
    )

    plt.axhline(0, color="black", linewidth=0.8)

    plt.axvline(
        corners.index("ff_n40C_1v65"),
        color="gray",
        linestyle=":",
        label="Focus corner"
    )

    plt.title(title + " vs PVT Corner")
    plt.xlabel("PVT Corner")
    plt.ylabel(title + " (ns)")
    plt.xticks(rotation=60, ha="right")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(out / (name + ".png"), dpi=200)
    plt.close()

    print("Generated:", name + ".png")

with open(out / "sta_comparison.csv", "w") as f:
    writer = csv.writer(f)

    writer.writerow([
        "Corner",
        "Reference Setup",
        "Assigned Setup",
        "Reference Hold",
        "Assigned Hold",
        "Reference WNS",
        "Assigned WNS",
        "Reference TNS",
        "Assigned TNS"
    ])

    for c, r, a in zip(corners, reference, assigned):
        writer.writerow([
            c, r[0], a[0], r[1], a[1],
            r[2], a[2], r[3], a[3]
        ])

print("Successfully processed", len(corners), "corners")
