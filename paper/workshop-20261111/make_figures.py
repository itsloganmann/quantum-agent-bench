"""Rebuild paper figures from the shipped, anonymous aggregate evidence."""

import json
from pathlib import Path
from textwrap import fill

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT / "evidence/paper-aggregates.json").read_text())
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
    }
)
TEAL, BLUE, ORANGE, GRAY = "#087e8b", "#496c9d", "#bf663b", "#737d88"


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=240, bbox_inches="tight")
    plt.close(fig)


def outcomes() -> None:
    fig, (ax, bx) = plt.subplots(
        1,
        2,
        figsize=(7.0, 2.65),
        gridspec_kw={"width_ratios": [1, 1.52]},
        layout="constrained",
    )
    population = D["fresh_codex"] if "fresh_codex" in D else D["development"]
    q = population["quadrants"]
    matrix = np.array(
        [
            [q.get("diagnosis_0_fix_0", 0), q.get("diagnosis_0_fix_1", 0)],
            [q.get("diagnosis_1_fix_0", 0), q.get("diagnosis_1_fix_1", 0)],
        ]
    )
    measured = int(matrix.sum())
    if measured + q.get("unscored", 0) + q.get("diagnosis_unmeasured", 0) != population["valid"]:
        raise ValueError("Diagnosis and repair counts do not cover the selected episodes")
    for (y, x), n in np.ndenumerate(matrix):
        color = TEAL if x == y == 1 else (ORANGE if y == 1 else GRAY)
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.46, y - 0.43),
                0.92,
                0.86,
                boxstyle="round,pad=0.02",
                facecolor=color,
                alpha=0.12,
                linewidth=0,
            )
        )
        ax.text(
            x,
            y + 0.06,
            str(n),
            ha="center",
            va="center",
            fontsize=17,
            color=color,
            weight="bold",
        )
        share = f"{100 * n / measured:.1f}%" if measured else "N/A"
        ax.text(x, y - 0.23, share, ha="center", fontsize=8)
    ax.set(
        xlim=(-0.53, 1.53),
        ylim=(-0.53, 1.53),
        xticks=[0, 1],
        xticklabels=["Repair fails", "Repair passes"],
        yticks=[0, 1],
        yticklabels=["Wrong", "Correct"],
        ylabel="Diagnosis",
    )
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("A  Diagnosis and repair", loc="left", fontsize=9, weight="bold")
    families = sorted(
        D["families"],
        key=lambda f: D["families"][f]["passes"] / D["families"][f]["valid"],
    )
    names = {
        "adequate nominal": "Adequate controls",
        "local qubit": "Local qubit",
        "measurement": "Readout",
        "moving gates": "Moving gates",
        "moving qubits": "Moving qubits",
        "spatial patch": "Spatial patch",
        "telegraph noise": "Telegraph",
        "combined faults": "Compound",
        "none:adequate": "Adequate controls",
        "none:bq": "Local qubit",
        "none:meas": "Readout",
        "none:tls": "Telegraph",
        "none:patch": "Spatial patch",
        "none:wander": "Moving qubits",
        "none:gwander": "Moving gates",
        "none:bg+wander": "Fixed gate + moving qubit",
        "none:bq+wander": "Fixed qubit + moving qubit",
    }
    for y, f in enumerate(families):
        s = D["families"][f]
        a, b = 100 * s["passes"] / s["valid"], 100 * s["diagnosis_correct"] / s["valid"]
        bx.plot([a, b], [y, y], color="#c8cfd5", lw=2, zorder=1)
        bx.scatter(a, y, c=TEAL, s=24, label="Joint pass" if y == 0 else None, zorder=3)
        bx.scatter(
            b,
            y,
            c=BLUE,
            marker="s",
            s=20,
            label="Diagnosis" if y == 0 else None,
            zorder=3,
        )
    bx.set(
        yticks=range(len(families)),
        yticklabels=[f"{names[f]} (n={D['families'][f]['valid']})" for f in families],
        xlim=(-3, 104),
        xticks=[0, 25, 50, 75, 100],
        xlabel="Within-family episodes (%)",
    )
    bx.invert_yaxis()
    bx.grid(axis="x", color="#e7eaed", lw=0.6)
    bx.set_axisbelow(True)
    bx.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=7)
    bx.set_title("B  Diagnosis and joint pass by family", loc="left", fontsize=9, weight="bold")
    save(fig, "diagnosis-repair")


def mece_taxonomy() -> None:
    """Plot the complete conditional codebook beside saved transcript labels."""
    tax = json.loads((ROOT / "evidence/hierarchical-taxonomy.json").read_text())
    rows = tax["codebook"]
    leaves = {row["label"] for row in rows}
    if len(rows) != 8 or len(leaves) != len(rows):
        raise ValueError("Expected eight distinct failure leaves")
    review_counts = tax["judge_labels"]
    rule_counts = tax["rule_labels"]
    reviewed_failures = sum(review_counts.get(leaf, 0) for leaf in leaves)
    if reviewed_failures != tax["review_coded_failures"]:
        raise ValueError("Review failure total differs from the codebook counts")
    if sum(rule_counts.get(leaf, 0) for leaf in leaves) != tax["frozen_rule_failures"]:
        raise ValueError("Rule failure total differs from the codebook counts")
    largest_count = max(1, *(review_counts.get(leaf, 0) for leaf in leaves))
    colors = {
        "Execution / delivery": GRAY,
        "Decoder repair": BLUE,
        "Diagnosis / report": ORANGE,
    }
    fig, ax = plt.subplots(figsize=(7.0, 3.1), layout="constrained")
    ax.set(xlim=(0, 11.2), ylim=(-0.65, 8.0))
    ax.axis("off")
    for x, title in [
        (0, "L1: failure area"),
        (2.0, "L2: failure class"),
        (4.35, "L3: failure mode"),
        (7.1, "Review share"),
        (9.15, "Review n"),
        (10.25, "Rule n"),
    ]:
        ax.text(x, 7.72, title, fontsize=8, weight="bold", va="center")
    groups = {}
    pairs = {}
    for i, row in enumerate(rows):
        y = 7 - i
        groups.setdefault(row["l1"], []).append(y)
        pairs.setdefault((row["l1"], row["l2"]), []).append(y)
    labels1 = {
        "Execution / delivery": "Execution /\ndelivery",
        "Decoder repair": "Decoder\nrepair",
        "Diagnosis / report": "Diagnosis/report",
    }
    labels2 = {
        "Budget or early stop": "Budget or\nearly stop",
        "Scoring execution": "Scoring\nexecution",
        "Regression": "Regression",
        "Insufficient update": "Insufficient\nupdate",
        "Report correctness": "Report\ncorrectness",
    }
    for name, ys in groups.items():
        mid = sum(ys) / len(ys)
        n = sum(review_counts.get(row["label"], 0) for row in rows if row["l1"] == name)
        share = f"{100 * n / reviewed_failures:.1f}%" if reviewed_failures else "N/A"
        ax.add_patch(
            FancyBboxPatch(
                (0, min(ys) - 0.34),
                1.65,
                max(ys) - min(ys) + 0.68,
                boxstyle="round,pad=0.03",
                fc=colors[name],
                ec="none",
                alpha=0.12,
            )
        )
        ax.text(
            0.825,
            mid + 0.15,
            labels1[name],
            ha="center",
            va="center",
            fontsize=8,
            weight="bold",
        )
        ax.text(
            0.825,
            mid - (0.35 if len(ys) == 1 else 0.65),
            share,
            ha="center",
            fontsize=7,
            color=colors[name],
        )
    for (l1, l2), ys in pairs.items():
        mid = sum(ys) / len(ys)
        ax.plot(
            [1.7, 1.85, 1.85, 2],
            [
                sum(groups[l1]) / len(groups[l1]),
                sum(groups[l1]) / len(groups[l1]),
                mid,
                mid,
            ],
            color="#bac4cb",
            lw=0.8,
        )
        ax.add_patch(
            FancyBboxPatch(
                (2.0, min(ys) - 0.3),
                1.72,
                max(ys) - min(ys) + 0.6,
                boxstyle="round,pad=0.03",
                fc=colors[l1],
                ec="none",
                alpha=0.07,
            )
        )
        ax.text(2.86, mid, labels2[l2], ha="center", va="center", fontsize=7.5)
    for i, row in enumerate(rows):
        y = 7 - i
        ys = pairs[(row["l1"], row["l2"])]
        ax.plot(
            [3.76, 3.95, 3.95, 4.25],
            [sum(ys) / len(ys), sum(ys) / len(ys), y, y],
            color="#bac4cb",
            lw=0.8,
        )
        ax.text(4.35, y, row["l3"], fontsize=7.8, va="center")
        n = review_counts.get(row["label"], 0)
        nr = rule_counts.get(row["label"], 0)
        ax.barh(
            y - 0.16,
            1.7 * n / largest_count,
            height=0.19,
            left=7.1,
            color=colors[row["l1"]],
            alpha=0.8,
        )
        share = f"{100 * n / reviewed_failures:.1f}%" if reviewed_failures else "N/A"
        ax.text(7.1, y + 0.13, share, va="center", fontsize=7.1)
        ax.text(9.65, y, str(n), va="center", ha="right", fontsize=7.4)
        ax.text(10.68, y, str(nr), va="center", ha="right", fontsize=7.4)
    save(fig, "mece-taxonomy")


def trajectory_example() -> None:
    ex = json.loads((ROOT / "evidence/trajectory-example.json").read_text())
    tax = json.loads((ROOT / "evidence/hierarchical-taxonomy.json").read_text())
    if ex["review_label"] != ex["rule_label"]:
        raise ValueError("The example requires agreement on its primary failure mode")
    mode = next(row for row in tax["codebook"] if row["label"] == ex["review_label"])
    if ex["diagnosis_correct"] is not True or ex["passed_relative"] is not False:
        raise ValueError("The example requires a correct diagnosis and failed repair")
    fig, ax = plt.subplots(figsize=(3.35, 3.15), layout="constrained")
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.text(
        0,
        0.98,
        "A moving fault and its decoder",
        fontsize=8.1,
        weight="bold",
        va="top",
    )
    ax.add_patch(
        FancyBboxPatch(
            (0, 0.46),
            1,
            0.44,
            boxstyle="round,pad=0.01",
            facecolor="#edf2f5",
            edgecolor="none",
        )
    )
    ax.text(0.025, 0.87, "Agent observation", fontsize=7.4, weight="bold", va="top")
    ax.text(
        0.025,
        0.8,
        fill(f"“{ex['visible_quote']}”", width=54, break_long_words=False),
        fontsize=7.3,
        va="top",
        linespacing=1.32,
    )
    ax.text(0.025, 0.655, "Matching construction", fontsize=7.4, weight="bold", va="top")
    ax.text(
        0.025,
        0.58,
        "\n".join(ex["code_fragments"]),
        fontsize=7.1,
        family="DejaVu Sans Mono",
        va="top",
        color=BLUE,
        linespacing=1.38,
    )
    ax.text(0, 0.415, "Trajectory review", fontsize=7.4, weight="bold", va="top")
    ax.text(
        0,
        0.345,
        fill(f"“{ex['review_excerpt']}”", width=54, break_long_words=False),
        fontsize=7.3,
        va="top",
        linespacing=1.35,
    )
    ax.add_patch(
        FancyBboxPatch(
            (0, 0.02),
            1,
            0.235,
            boxstyle="round,pad=0.01",
            facecolor=BLUE,
            alpha=0.11,
            edgecolor="none",
        )
    )
    ax.text(
        0.025,
        0.228,
        f"L1 {mode['l1']} · L2 {mode['l2']}",
        fontsize=7.4,
        weight="bold",
        va="top",
        color=BLUE,
    )
    ax.text(0.025, 0.158, f"L3 {mode['l3']}", fontsize=7.8, weight="bold", va="top")
    ax.text(
        0.025,
        0.086,
        f"Diagnosis passed   G = {ex['frozen_gap_closed']:.3f}   R = {ex['frozen_gap_drift']:.3f}",
        fontsize=7.3,
        va="top",
    )
    save(fig, "trajectory-example")


if __name__ == "__main__":
    outcomes()
    mece_taxonomy()
    trajectory_example()
