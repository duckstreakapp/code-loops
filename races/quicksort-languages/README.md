# Same quicksort, 6 languages

![Four lanes racing the same quicksort](preview.gif)

One quicksort, written the same way in C, Rust, Go, Java, JavaScript and Python (Lomuto partition, last element as the pivot), sorts the same shuffled million numbers. Before anything is timed, `run.py` checks that every language makes exactly the same swaps, so the race compares languages, not algorithms.

```bash
python3 run.py   # builds, checks the swaps, times every sort: about 3 minutes
```

Needs `clang`, `rustc`, `go`, `java`/`javac`, `node` and Python 3. The machine line uses macOS's `sysctl`; on Linux, edit `versions()` in `run.py`.

## Our run

Apple M4 Pro, one thread, 1,000,000 shuffled ints (seed 376). Median of 21 timed runs after 5 warm-ups (Python's quicksort: 7 runs after 1).

| Language | Our quicksort | Its built-in sort |
|---|---:|---:|
| Rust | 44.7 ms | 10.0 ms (`sort`), 9.0 ms (`sort_unstable`) |
| C | 45.0 ms | 64.5 ms (`qsort`) |
| Go | 45.3 ms | 51.2 ms (`slices.Sort`) |
| Java | 46.4 ms | 39.9 ms (`Arrays.sort`) |
| JavaScript | 66.2 ms | 164.7 ms (`Array.sort` with a comparator) |
| Python | 1,072.4 ms | 117.4 ms (`sorted`) |

Every run, the compiler versions and the flags are in `out/bench.json`; the swap check is in `out/check.json`. Your times will differ; the order mostly won't.

## Files

| File | What it does |
|---|---|
| `quick/` | The six programs: the race's quicksort, the language's built-in sort, and a counting mode |
| `gen.py` | Writes the shuffled input to `data/` |
| `run.py` | Builds, checks the swaps match, times every sort, writes `out/` |

From the reel: *Same quicksort, 4 languages: which finishes first?* by [@duckstreak](https://www.instagram.com/duckstreak/). The reel shows Rust, Go, JavaScript and Python; C and Java are in this folder too.
