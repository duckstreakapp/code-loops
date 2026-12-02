"""Builds the six programs, checks that every language makes the same swaps, times the sorts, writes out/.

Run from this folder: python3 run.py   (about 3 minutes on an M4 Pro; nothing is installed)
Writes out/trace50.json (the 50-bar swap log every lane replays), out/check.json (swap counts per language)
and out/bench.json (machine, versions, flags, every run, the medians and the ratios).
"""
import json, platform, statistics, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q, B, OUT = HERE / "quick", HERE / "build", HERE / "out"
N = 1_000_000
sys.path.insert(0, str(Q))
import gen    # noqa: E402
import quick  # noqa: E402

# Lane order on screen, top to bottom; the flags and the built-in each lane calls.
LANES = {
    "c":      {"name": "C",          "flags": "clang -O2",                 "builtin": "qsort (libc)"},
    "rust":   {"name": "Rust",       "flags": "rustc -C opt-level=3 (as cargo --release)", "builtin": "slice::sort"},
    "go":     {"name": "Go",         "flags": "go build (default)",        "builtin": "slices.Sort"},
    "java":   {"name": "Java",       "flags": "javac; java (default JIT)", "builtin": "Arrays.sort(int[])"},
    "js":     {"name": "JavaScript", "flags": "node (default JIT)",        "builtin": "Array.prototype.sort((x, y) => x - y)"},
    "python": {"name": "Python",     "flags": "python3.12 (CPython)",      "builtin": "sorted()"},
}
# (warm-ups, timed runs): the JIT languages get the same warm-ups as the compiled ones.
RUNS = {"quick": (5, 21), "builtin": (5, 21), "unstable": (5, 21)}
PY_QUICK = (1, 7)


def sh(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def build():
    B.mkdir(exist_ok=True)
    sh(["clang", "-O2", "-o", str(B / "quick_c"), str(Q / "quick.c")])
    sh(["rustc", "-C", "opt-level=3", "-o", str(B / "quick_rs"), str(Q / "quick.rs")])
    sh(["go", "build", "-o", str(B / "quick_go"), str(Q / "quick.go")])
    sh(["javac", "-d", str(B), str(Q / "Quick.java")])


def cmd(lang, mode, path, warm, runs):
    a = [mode, str(path), str(warm), str(runs)]
    return {"c": [str(B / "quick_c")], "rust": [str(B / "quick_rs")], "go": [str(B / "quick_go")],
            "java": ["java", "-cp", str(B), "Quick"], "js": ["node", str(Q / "quick.mjs")],
            "python": [sys.executable, str(Q / "quick.py")]}[lang] + a


def run(lang, mode, path, warm=0, runs=0):
    return json.loads(sh(cmd(lang, mode, path, warm, runs)))


def trace50(path):
    """Every compare and swap of the race's quicksort on the 50 bars, in order: what every lane replays."""
    bars = quick.load(path)
    a, events, c2 = bars[:], [], quick.Counted()

    def part2(arr, lo, hi):
        events.append(["p", lo, hi]); pivot = arr[hi]; i = lo - 1
        for j in range(lo, hi):
            c2.compares += 1; events.append(["c", j, hi])
            if arr[j] <= pivot:
                i += 1; events.append(["s", i, j]); c2.swap(arr, i, j)
        events.append(["s", i + 1, hi]); c2.swap(arr, i + 1, hi)
        return i + 1
    c2.partition = part2
    c2.quicksort(a, 0, len(a) - 1)
    assert a == sorted(bars)
    return {"seed": gen.SEED, "bars": bars, "swaps": c2.swaps, "compares": c2.compares, "hash": c2.h,
            "events": events, "note": "s = swap(i, j); c = compare a[j] with the pivot a[hi]; p = a partition of lo..hi starts"}


def versions():
    return {"machine": f"{sh(['sysctl', '-n', 'machdep.cpu.brand_string'])}, "
                       f"{int(sh(['sysctl', '-n', 'hw.memsize'])) // 2**30} GB, macOS {platform.mac_ver()[0]}, one thread",
            "c": sh(["clang", "--version"]).splitlines()[0],
            "rust": sh(["rustc", "--version"]), "go": sh(["go", "version"]),
            "java": subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0],
            "js": "node " + sh(["node", "--version"]), "python": "Python " + platform.python_version()}


def main():
    build()
    data, bars = HERE / "data" / f"n{N}.bin", HERE / "data" / "bars50.bin"
    gen.write(data, gen.shuffled(N, 0)); gen.write(bars, gen.shuffled(50, 1))
    OUT.mkdir(exist_ok=True)
    t = trace50(bars)
    (OUT / "trace50.json").write_text(json.dumps(t))
    check = {"rule": "the same quicksort on the same input must make the same swaps in every language",
             "bars50": {}, f"n{N}": {}}
    for lang in LANES:
        for key, path in (("bars50", bars), (f"n{N}", data)):
            r = run(lang, "count", path)
            check[key][lang] = {k: r[k] for k in ("swaps", "compares", "hash")}
    for key in ("bars50", f"n{N}"):
        vals = {json.dumps(v, sort_keys=True) for v in check[key].values()}
        check[key]["all_match"] = len(vals) == 1
    check["bars50"]["matches_trace"] = check["bars50"]["python"] == {"swaps": t["swaps"], "compares": t["compares"], "hash": t["hash"]}
    (OUT / "check.json").write_text(json.dumps(check, indent=1))
    print(json.dumps(check, indent=1))
    bench = {"n": N, "seed": gen.SEED, "data": "a shuffle of 0..999,999 (random.Random(376).shuffle), int32",
             "method": "each run copies the input (not timed), times only the sort with the language's monotonic clock, "
                       "then checks the output is sorted (not timed); the median of the timed runs after the warm-ups",
             "versions": versions(), "lanes": {}}
    for lang, lane in LANES.items():
        res = {}
        for mode in ("quick", "builtin") + (("unstable",) if lang == "rust" else ()):
            warm, runs = PY_QUICK if (lang == "python" and mode == "quick") else RUNS[mode]
            ms = run(lang, mode, data, warm, runs)["ms"]
            res[mode] = {"warmups": warm, "runs": runs, "ms": ms, "median_ms": round(statistics.median(ms), 2),
                         "min_ms": round(min(ms), 2), "max_ms": round(max(ms), 2)}
            print(lang, mode, res[mode]["median_ms"], file=sys.stderr)
        bench["lanes"][lang] = {**lane, **res}
    fast = min(v["quick"]["median_ms"] for v in bench["lanes"].values())
    py = bench["lanes"]["python"]["quick"]["median_ms"]
    for v in bench["lanes"].values():
        v["quick"]["x_fastest"] = round(v["quick"]["median_ms"] / fast, 2)
        v["quick"]["sorts_in_one_python_sort"] = round(py / v["quick"]["median_ms"], 1)
        v["builtin"]["x_own_quick"] = round(v["quick"]["median_ms"] / v["builtin"]["median_ms"], 2)
    (OUT / "bench.json").write_text(json.dumps(bench, indent=1))
    print(json.dumps({k: (v["quick"]["median_ms"], v["builtin"]["median_ms"]) for k, v in bench["lanes"].items()}))


if __name__ == "__main__":
    main()
