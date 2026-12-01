"""Run palindrome benchmarks from a JSON configuration and CLI overrides."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import sys
from pathlib import Path

import matplotlib

from .benchmark import fit_growth, run_benchmarks
from .plots import plot_results


def save_csv(path: Path, rows: list[dict]) -> None:
    """Write benchmark records to a CSV file with a header."""
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def cpu_model() -> str:
    """Return a CPU description when the operating system exposes one."""
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def main(argv: list[str] | None = None) -> None:
    """Read parameters, run benchmarks, and save all output files."""
    parser = argparse.ArgumentParser(description="Benchmark center expansion vs. Manacher")
    parser.add_argument("--config", type=Path, default=Path("config.json"), help="JSON configuration file")
    parser.add_argument("--output", type=Path, help="Override the output directory")
    parser.add_argument("--sizes", type=int, nargs="+", help="Override tested input lengths")
    parser.add_argument("--trials", type=int, help="Override number of timed runs per input")
    parser.add_argument("--random-samples", type=int, help="Number of random strings per size")
    parser.add_argument("--warmups", type=int, help="Untimed calls per sample and algorithm")
    parser.add_argument("--seed", type=int, help="Override the random seed")
    parser.add_argument("--cases", nargs="+", choices=["random", "repeated"], help="Override input families")
    parser.add_argument("--alphabet", type=str, help="Override the random-string alphabet")
    args = parser.parse_args(argv)

    with args.config.open(encoding="utf-8") as handle:
        config = json.load(handle)
    config.setdefault("warmups", 1)
    config.setdefault("random_samples", 5)
    for option in ("sizes", "trials", "warmups", "random_samples", "seed", "cases", "alphabet"):
        value = getattr(args, option)
        if value is not None:
            config[option] = value
    output = args.output or Path(config.get("output_dir", "results"))
    config["output_dir"] = str(output)
    output.mkdir(parents=True, exist_ok=True)

    raw, summary = run_benchmarks(config)
    save_csv(output / "timings.csv", raw)
    save_csv(output / "summary.csv", summary)
    fits = fit_growth(summary)
    if fits:
        save_csv(output / "growth_fits.csv", fits)
    elif (output / "growth_fits.csv").exists():
        (output / "growth_fits.csv").unlink()
    metadata = {
        "config": config,
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "implementation": platform.python_implementation(),
            "cpu": cpu_model(),
            "matplotlib": matplotlib.__version__,
        },
        "results": summary,
        "growth_fits": fits,
    }
    (output / "summary.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    plot_results(summary, output)
    print(f"\nSaved CSV, JSON, and three PNG plots to {output.resolve()}")


if __name__ == "__main__":
    main()
