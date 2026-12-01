"""Verify benchmark records, basic statistics, and input validation."""

import contextlib
import io
import unittest
from palindrome_bench.benchmark import fit_growth, quartiles, run_benchmarks


class TestBenchmark(unittest.TestCase):
    """Check the experiment pipeline on a small configuration."""

    def test_records(self) -> None:
        """Check counts, paired samples, speedups, and growth fits."""
        config = {"sizes": [8, 16], "trials": 2, "warmups": 0, "seed": 42,
                  "alphabet": "abcd", "cases": ["random", "repeated"], "random_samples": 3}
        with contextlib.redirect_stdout(io.StringIO()):
            raw, summary = run_benchmarks(config)
        self.assertEqual(len(raw), 32)
        self.assertEqual(len(summary), 4)
        self.assertEqual(len(fit_growth(summary)), 4)
        for row in summary:
            self.assertAlmostEqual(row["speedup"], row["center_ms"] / row["manacher_ms"])
        for row in raw:
            if row["case"] == "repeated":
                self.assertEqual(row["palindrome_length"], row["n"])

    def test_quartiles(self) -> None:
        """Check inclusive quartiles and single-observation handling."""
        self.assertEqual(quartiles([1, 2, 3, 4, 5]), (2, 4))
        self.assertEqual(quartiles([7]), (7, 7))

    def test_invalid_sizes(self) -> None:
        """Reject zero-length benchmark inputs."""
        config = {"sizes": [0], "trials": 1, "warmups": 0, "seed": 42,
                  "alphabet": "abcd", "cases": ["random"]}
        with self.assertRaises(ValueError):
            run_benchmarks(config)
