"""Save runtime, speedup, and growth plots from benchmark summaries."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_results(summary: list[dict], output: Path) -> None:
    """Save runtime, speedup, and adjacent-size growth PNG graphs."""
    cases = list(dict.fromkeys(row["case"] for row in summary))
    labels = {"center_ms": "Center expansion", "manacher_ms": "Manacher"}

    fig, axes = plt.subplots(1, len(cases), figsize=(5.5 * len(cases), 4.2), squeeze=False)
    for ax, kind in zip(axes[0], cases):
        subset = sorted((row for row in summary if row["case"] == kind), key=lambda row: row["n"])
        for key, label in labels.items():
            prefix = key.removesuffix("_ms")
            ax.plot([row["n"] for row in subset], [row[key] for row in subset], "o-", label=label)
            # Shading shows the middle half of individual timed calls.
            ax.fill_between([row["n"] for row in subset],
                            [row[f"{prefix}_q1_ms"] for row in subset],
                            [row[f"{prefix}_q3_ms"] for row in subset], alpha=0.17)
        ax.set_title(f"{kind.capitalize()} strings")
        ax.set_xlabel("Input length n (log scale)")
        ax.set_ylabel("Median runtime (ms, log scale)")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.grid(True, alpha=0.25)
        ax.legend()
    fig.tight_layout()
    fig.savefig(output / "runtime.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for kind in cases:
        subset = sorted((row for row in summary if row["case"] == kind), key=lambda row: row["n"])
        ax.plot([row["n"] for row in subset], [row["speedup"] for row in subset], "o-", label=kind)
    ax.axhline(1, color="gray", linestyle="--", linewidth=1)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("Input length n (log scale)")
    ax.set_ylabel("Center expansion / Manacher runtime (log scale)")
    ax.set_title("Speedup of Manacher's algorithm")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "speedup.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for kind in cases:
        subset = sorted((row for row in summary if row["case"] == kind), key=lambda row: row["n"])
        for key, label in labels.items():
            # Compare each size with the preceding, smaller input size.
            ratios = [subset[i][key] / subset[i - 1][key] for i in range(1, len(subset))]
            ax.plot([row["n"] for row in subset[1:]], ratios, "o-", label=f"{kind}: {label}")
    first = sorted((row for row in summary if row["case"] == cases[0]), key=lambda row: row["n"])
    x = [row["n"] for row in first[1:]]
    factors = [first[i]["n"] / first[i - 1]["n"] for i in range(1, len(first))]
    ax.plot(x, factors, color="gray", linestyle="--", linewidth=1, label="Linear model")
    ax.plot(x, [factor**2 for factor in factors], color="black", linestyle=":", linewidth=1, label="Quadratic model")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("Input length n")
    ax.set_ylabel("Runtime relative to previous input size")
    ax.set_title("Empirical vs. predicted growth")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output / "growth.png", dpi=180)
    plt.close(fig)
