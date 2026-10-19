"""Generate report figures from the saved CICIDS2017 evaluation counts."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


IMAGE_DIR = Path(__file__).parent / "images"
IMAGE_DIR.mkdir(exist_ok=True)

BLUE = "#0f2b4a"
ORANGE = "#e65100"
TEAL = "#55b39b"
PALE = "#e8eef4"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 15,
        "axes.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def class_distribution():
    labels = [
        "BENIGN",
        "DoS Hulk",
        "DDoS",
        "PortScan",
        "DoS GoldenEye",
        "Bot",
        "Web Attack – XSS",
        "Infiltration",
        "All other labels",
    ]
    counts = np.array(
        [2_094_950, 172_846, 128_014, 90_694, 10_286, 1_948, 652, 36, 21_265]
    )
    colors = [BLUE] + [TEAL] * 8

    fig, ax = plt.subplots(figsize=(9.5, 5.2), constrained_layout=True)
    y = np.arange(len(labels))
    ax.barh(y, counts, color=colors, height=0.68)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlabel("Number of flows (log scale)")
    ax.set_title("CICIDS2017 class distribution after cleaning", loc="left", color=BLUE, weight="bold")
    ax.grid(axis="x", color=PALE, linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(axis="y", length=0)
    for i, count in enumerate(counts):
        ax.text(count * 1.08, i, f"{count:,}", va="center", fontsize=9, color=BLUE)
    fig.savefig(IMAGE_DIR / "class-distribution.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def alert_composition():
    methods = ["Rules", "Random Forest", "XGBoost", "Isolation Forest"]
    fp = np.array([26_300, 20_929, 20_953, 21_103])
    tp = np.array([507, 85_143, 85_145, 34_566])
    totals = fp + tp

    fig, ax = plt.subplots(figsize=(9.5, 4.5), constrained_layout=True)
    y = np.arange(len(methods))
    ax.barh(y, tp, color=BLUE, label="Attacks detected (TP)", height=0.62)
    ax.barh(y, fp, left=tp, color=ORANGE, label="Benign flows alerted (FP)", height=0.62)
    ax.set_yticks(y, methods)
    ax.invert_yaxis()
    ax.set_xlim(0, 120_000)
    ax.set_xlabel("Predicted alerts on held-out test set")
    ax.set_title("Alert volume and composition", loc="left", color=BLUE, weight="bold")
    ax.grid(axis="x", color=PALE, linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(axis="y", length=0)
    for i, (true_pos, false_pos, total) in enumerate(zip(tp, fp, totals)):
        if true_pos > 5_000:
            ax.text(true_pos / 2, i, f"{true_pos:,}", color="white", ha="center", va="center", fontsize=9, weight="bold")
        else:
            ax.annotate(f"{true_pos:,} TP", (true_pos, i), xytext=(4, -15), textcoords="offset points", fontsize=8, color=BLUE)
        ax.text(true_pos + false_pos / 2, i, f"{false_pos:,}", color="white", ha="center", va="center", fontsize=9, weight="bold")
        ax.text(total + 1_500, i, f"{total:,} total", va="center", fontsize=9, color=BLUE)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncols=2)
    fig.savefig(IMAGE_DIR / "alert-composition.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def normalized_confusion_matrices():
    names = ["Rules", "Random Forest", "XGBoost", "Isolation Forest"]
    matrices = [
        np.array([[392_691, 26_300], [84_641, 507]]),
        np.array([[398_062, 20_929], [5, 85_143]]),
        np.array([[398_038, 20_953], [3, 85_145]]),
        np.array([[397_888, 21_103], [50_582, 34_566]]),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), constrained_layout=True)
    for ax, name, matrix in zip(axes.flat, names, matrices):
        row_totals = matrix.sum(axis=1, keepdims=True)
        rates = matrix / row_totals
        ax.imshow(rates, cmap="Blues", vmin=0, vmax=1)
        ax.set_title(name, loc="left", color=BLUE, weight="bold", pad=10)
        ax.set_xticks([0, 1], ["Benign", "Attack"])
        ax.set_yticks([0, 1], ["Benign", "Attack"])
        ax.set_xlabel("Predicted class")
        ax.set_ylabel("Actual class")
        for row in range(2):
            for col in range(2):
                pct = rates[row, col] * 100
                count = matrix[row, col]
                color = "white" if pct > 55 else BLUE
                pct_text = f"{pct:.3f}%" if 0 < pct < 0.1 else f"{pct:.2f}%"
                ax.text(col, row, f"{count:,}\n{pct_text}", ha="center", va="center", color=color, fontsize=9, weight="bold")
        ax.tick_params(length=0)
    fig.suptitle("Row-normalized confusion matrices", color=BLUE, fontsize=16, weight="bold")
    fig.savefig(IMAGE_DIR / "confusion-matrices.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    class_distribution()
    alert_composition()
    normalized_confusion_matrices()
