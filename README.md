# Longest Palindromic Substring

An experimental comparison of two algorithms for finding the longest
palindromic substring:

- Center Expansion: O(n²) worst-case time.
- Manacher's Algorithm: O(n) worst-case time.

Both algorithms are implemented in Python and benchmarked on random
and repeated-character strings of varying lengths.

## Requirements

- Python 3.10+
- Matplotlib

## Installation

```bash
python -m pip install -e .
```

## Running the Benchmark

```bash
python -m palindrome_bench --config config.json
```

Experiment parameters are defined in `config.json`, including input
sizes, trial counts, warm-ups, random samples, alphabet, random seed,
input types, and output directory.

Parameters can also be overridden through command-line arguments:

```bash
python -m palindrome_bench --sizes 256 512 1024 --trials 15 --output my-results
```

Available arguments:

```bash
python -m palindrome_bench --help
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Results

The benchmark generates the following files in the output directory:

| File | Description |
| --- | --- |
| `timings.csv` | Individual execution times |
| `summary.csv` | Median runtimes, quartiles, and speedups |
| `summary.json` | Configuration, environment, and results |
| `growth_fits.csv` | Empirical complexity estimates |
| `runtime.png` | Runtime comparison |
| `speedup.png` | Relative algorithm performance |
| `growth.png` | Empirical versus theoretical growth |

## Repository Structure

- `src/palindrome_bench/` - Algorithms, benchmarking, and plotting.
- `tests/` - Algorithm correctness and benchmark tests.
- `results/` - Experimental data and graphs.
- `config.json` - Experiment configuration.
- `pyproject.toml` - Project metadata and dependencies.
- `report.tex` - Report.

## References

- [Manacher's Algorithm - CP-Algorithms](https://cp-algorithms.com/string/manacher.html)
- [Manacher (1975) - Original Research Paper](https://doi.org/10.1145/321892.321896)