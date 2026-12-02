"""Writes the shared inputs: one seeded shuffle of 1,000,000 ints and one of 50 bars (int32, little-endian)."""
import random, struct, sys
from pathlib import Path

SEED = 376
HERE = Path(__file__).resolve().parent


def write(path: Path, values: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack(f"<{len(values)}i", *values))


def shuffled(n: int, start: int) -> list:
    v = list(range(start, start + n))
    random.Random(SEED).shuffle(v)
    return v


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
    write(HERE / "data" / f"n{n}.bin", shuffled(n, 0))
    write(HERE / "data" / "bars50.bin", shuffled(50, 1))
    print(f"wrote data/n{n}.bin and data/bars50.bin (seed {SEED})")
