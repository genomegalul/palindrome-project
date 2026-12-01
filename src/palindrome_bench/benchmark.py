"""Generate reproducible inputs and time both palindrome algorithms."""

from __future__ import annotations

import math
import random
import statistics
from time import perf_counter_ns

from .algorithms import center_expansion, manacher

ALGORITHMS = {"center_expansion": center_expansion, "manacher": manacher}


def make_input(kind: str, n: int, alphabet: str, rng: random.Random) -> str:
    """Generate a uniform random or all-identical string of length n."""
    if kind == "random":
        return "".join(rng.choices(alphabet, k=n))
    if kind == "repeated":
        return alphabet[0] * n
    raise ValueError(f"Unknown input case: {kind}")


def time_call(function, text: str) -> float:
    """Time one complete algorithm call in milliseconds."""
    start = perf_counter_ns()
    function(text)
    return (perf_counter_ns() - start) / 1_000_000


def quartiles(values: list[float]) -> tuple[float, float]:
    """Return the inclusive first and third sample quartiles."""
    if len(values) == 1:
        return values[0], values[0]
    q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
    return q1, q3


def run_benchmarks(config: dict) -> tuple[list[dict], list[dict]]:
    """Benchmark each size and input family; return raw and summary records."""
    sizes = config["sizes"]
    trials, warmups = config["trials"], config["warmups"]
    samples = config.get("random_samples", 5)
    kinds, alphabet = config["cases"], config["alphabet"]

    if not sizes or any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("sizes must contain positive integers")
    for name, value, minimum in (("trials", trials, 1), ("warmups", warmups, 0),
                                 ("random_samples", samples, 1)):
        if type(value) is not int or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if not kinds or any(kind not in ("random", "repeated") for kind in kinds):
        raise ValueError("cases must contain 'random' and/or 'repeated'")
    if not isinstance(alphabet, str) or not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("alphabet must contain distinct characters")
    if type(config["seed"]) is not int:
        raise ValueError("seed must be an integer")

    rng = random.Random(config["seed"])
    raw, summary = [], []
    for kind in dict.fromkeys(kinds):
        for n in sorted(set(sizes)):
            count = samples if kind == "random" else 1
            timings = {name: [] for name in ALGORITHMS}
            for sample in range(1, count + 1):
                text = make_input(kind, n, alphabet, rng)
                expected, actual = center_expansion(text), manacher(text)
                # Check agreement and palindrome validity outside the timer.
                if actual != expected or actual != actual[::-1] or actual not in text:
                    raise AssertionError(f"Algorithms disagree for {kind}, n={n}")
                if kind == "repeated" and actual != text:
                    raise AssertionError("Repeated string must be its own longest palindrome")
                for function in ALGORITHMS.values():
                    for _ in range(warmups):
                        function(text)
                for trial in range(1, trials + 1):
                    # Alternate order across calls and samples to reduce order bias.
                    names = tuple(ALGORITHMS)
                    if (sample + trial) % 2:
                        names = names[::-1]
                    for name in names:
                        elapsed = time_call(ALGORITHMS[name], text)
                        timings[name].append(elapsed)
                        raw.append({"case": kind, "n": n, "sample": sample,
                                    "palindrome_length": len(actual), "algorithm": name,
                                    "trial": trial, "ms": elapsed})

            center, man = timings["center_expansion"], timings["manacher"]
            center_ms, manacher_ms = statistics.median(center), statistics.median(man)
            c1, c3 = quartiles(center)
            m1, m3 = quartiles(man)
            summary.append({"case": kind, "n": n, "samples": count,
                            "trials_per_sample": trials, "center_ms": center_ms,
                            "center_q1_ms": c1, "center_q3_ms": c3,
                            "manacher_ms": manacher_ms, "manacher_q1_ms": m1,
                            "manacher_q3_ms": m3, "speedup": center_ms / manacher_ms})
            print(f"{kind:8s} n={n:6d}  center={center_ms:9.3f} ms  "
                  f"Manacher={manacher_ms:8.3f} ms  speedup={center_ms / manacher_ms:7.2f}x", flush=True)
    return raw, summary


def fit_growth(summary: list[dict]) -> list[dict]:
    """Fit log-log runtime slopes for each family and algorithm."""
    fits = []
    for kind in dict.fromkeys(row["case"] for row in summary):
        rows = [row for row in summary if row["case"] == kind]
        if len(rows) < 2:
            continue
        x = [math.log2(row["n"]) for row in rows]
        for name, key in (("center_expansion", "center_ms"), ("manacher", "manacher_ms")):
            y = [math.log2(row[key]) for row in rows]
            slope, intercept = statistics.linear_regression(x, y)
            r_squared = statistics.correlation(x, y) ** 2 if len(set(y)) > 1 else None
            fits.append({"case": kind, "algorithm": name, "exponent": slope,
                         "log2_intercept": intercept, "r_squared": r_squared})
    return fits
