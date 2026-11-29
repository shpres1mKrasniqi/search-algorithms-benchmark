"""Generate benchmark plots from results/benchmark.csv."""

import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt

RESULTS_CSV = Path("results/benchmark.csv")
RESULTS_DIR = Path("results")
DATASETS = ("synthetic", "kg")
COLORS = {"linear": "tab:orange", "binary": "tab:blue"}


def load_rows(path=RESULTS_CSV):
    """Read benchmark rows and convert numeric fields to numbers."""
    with Path(path).open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        row["n"] = int(row["n"])
        row["time_ms"] = float(row["time_ms"])
        row["comparisons"] = int(row["comparisons"])
    return rows


def dataset_rows(rows, dataset):
    return [row for row in rows if row["dataset"] == dataset]


def algorithm_rows(rows, algorithm):
    return [row for row in rows if row["algorithm"] == algorithm]


def sorted_by_n(rows):
    return sorted(rows, key=lambda row: row["n"])


def plot_time_results(rows, output_dir=RESULTS_DIR):
    """Create regular and log-log time plots in one PNG figure."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    fig, (regular_ax, log_ax) = plt.subplots(1, 2, figsize=(12, 5))

    for dataset in DATASETS:
        data = dataset_rows(rows, dataset)
        if not data:
            continue
        for algorithm in ("linear", "binary"):
            selected = sorted_by_n(algorithm_rows(data, algorithm))
            if not selected:
                continue
            sizes = [row["n"] for row in selected]
            times = [row["time_ms"] for row in selected]
            label = f"{algorithm} ({dataset})"
            regular_ax.plot(sizes, times, marker="o", label=label,
                            color=COLORS[algorithm])
            log_ax.plot(sizes, times, marker="o", label=label,
                        color=COLORS[algorithm])

    regular_ax.set_title("Search time versus input size")
    regular_ax.set_xlabel("Number of elements (n)")
    regular_ax.set_ylabel("Median time (ms)")
    regular_ax.grid(True, linestyle="--", alpha=0.4)
    regular_ax.legend(fontsize="small")

    log_ax.set_title("Search time (log-log scale)")
    log_ax.set_xlabel("Number of elements (n)")
    log_ax.set_ylabel("Median time (ms)")
    log_ax.set_xscale("log")
    log_ax.set_yscale("log")
    log_ax.grid(True, which="both", linestyle="--", alpha=0.4)
    log_ax.legend(fontsize="small")

    fig.tight_layout()
    path = Path(output_dir) / "time_vs_n.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def plot_comparison_results(rows, output_dir=RESULTS_DIR):
    """Create measured and theoretical comparison-count curves."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))

    for dataset in DATASETS:
        data = dataset_rows(rows, dataset)
        if not data:
            continue
        for algorithm in ("linear", "binary"):
            selected = sorted_by_n(algorithm_rows(data, algorithm))
            if not selected:
                continue
            sizes = [row["n"] for row in selected]
            comparisons = [row["comparisons"] for row in selected]
            ax.plot(sizes, comparisons, marker="o",
                    label=f"{algorithm} ({dataset})",
                    color=COLORS[algorithm])

    synthetic_sizes = sorted({
        row["n"] for row in dataset_rows(rows, "synthetic")
    })
    if synthetic_sizes:
        ax.plot(synthetic_sizes, synthetic_sizes, linestyle="--",
                label="reference: n", color="gray")
        ax.plot(
            synthetic_sizes,
            [math.floor(math.log2(n)) + 1 for n in synthetic_sizes],
            linestyle=":",
            label="reference: log2(n)",
            color="black",
        )

    ax.set_title("Comparison count versus input size")
    ax.set_xlabel("Number of elements (n)")
    ax.set_ylabel("Comparisons")
    ax.set_yscale("log")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend(fontsize="small")

    fig.tight_layout()
    path = Path(output_dir) / "comparisons_vs_n.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def main():
    rows = load_rows()
    if not rows:
        raise RuntimeError("No benchmark rows found in results/benchmark.csv")

    time_path = plot_time_results(rows)
    comparison_path = plot_comparison_results(rows)
    print(f"Saved {time_path}")
    print(f"Saved {comparison_path}")
    return time_path, comparison_path


if __name__ == "__main__":
    main()
