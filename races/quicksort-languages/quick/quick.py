"""The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and Python's built-in sorted().

Usage: python3 quick.py <quick|builtin|count> <file.bin> <warmups> <runs>
"""
import json, struct, sys, time


def swap(a, i, j):
    a[i], a[j] = a[j], a[i]


def partition(a, lo, hi):
    pivot = a[hi]
    i = lo - 1
    for j in range(lo, hi):
        if a[j] <= pivot:
            i += 1
            swap(a, i, j)
    swap(a, i + 1, hi)
    return i + 1


def quicksort(a, lo, hi):
    if lo < hi:
        p = partition(a, lo, hi)
        quicksort(a, lo, p - 1)
        quicksort(a, p + 1, hi)


class Counted:
    """The same code with counters (never timed); `log` keeps every swap when asked."""

    def __init__(self, log=False):
        self.swaps = self.compares = self.h = 0
        self.log = [] if log else None

    def swap(self, a, i, j):
        self.swaps += 1
        self.h = (self.h * 131 + i * 1024 + j) % 1000000007
        if self.log is not None:
            self.log.append([i, j])
        swap(a, i, j)

    def partition(self, a, lo, hi):
        pivot = a[hi]
        i = lo - 1
        for j in range(lo, hi):
            self.compares += 1
            if a[j] <= pivot:
                i += 1
                self.swap(a, i, j)
        self.swap(a, i + 1, hi)
        return i + 1

    def quicksort(self, a, lo, hi):
        if lo < hi:
            p = self.partition(a, lo, hi)
            self.quicksort(a, lo, p - 1)
            self.quicksort(a, p + 1, hi)


def load(path):
    raw = open(path, "rb").read()
    return list(struct.unpack(f"<{len(raw) // 4}i", raw))


def check(a):
    if any(a[k - 1] > a[k] for k in range(1, len(a))):
        raise SystemExit("not sorted")


def main(argv):
    mode, path, warm, runs = argv[0], argv[1], int(argv[2]), int(argv[3])
    src = load(path)
    n = len(src)
    if mode == "count":
        c = Counted()
        a = src[:]
        c.quicksort(a, 0, n - 1)
        check(a)
        print(json.dumps({"lang": "python", "mode": mode, "n": n, "swaps": c.swaps, "compares": c.compares, "hash": c.h}))
        return
    ms = []
    for r in range(warm + runs):
        a = src[:]
        t0 = time.perf_counter_ns()
        if mode == "quick":
            quicksort(a, 0, n - 1)
        else:
            a = sorted(a)
        t1 = time.perf_counter_ns()
        check(a)
        if r >= warm:
            ms.append((t1 - t0) / 1e6)
    print(json.dumps({"lang": "python", "mode": mode, "n": n, "ms": ms}))


if __name__ == "__main__":
    main(sys.argv[1:])
