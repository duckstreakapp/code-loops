// The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and JS's built-in Array.prototype.sort.
// Usage: node quick.mjs <quick|builtin|count> <file.bin> <warmups> <runs>
import fs from "node:fs";

function swap(a, i, j) { const t = a[i]; a[i] = a[j]; a[j] = t; }

function partition(a, lo, hi) {
  const pivot = a[hi];
  let i = lo - 1;
  for (let j = lo; j < hi; j++) {
    if (a[j] <= pivot) { i++; swap(a, i, j); }
  }
  swap(a, i + 1, hi);
  return i + 1;
}

function quicksort(a, lo, hi) {
  if (lo < hi) { const p = partition(a, lo, hi); quicksort(a, lo, p - 1); quicksort(a, p + 1, hi); }
}

// The same code with counters (never timed).
let swaps = 0, compares = 0, h = 0;
function cswap(a, i, j) { swaps++; h = (h * 131 + i * 1024 + j) % 1000000007; swap(a, i, j); }
function cpartition(a, lo, hi) {
  const pivot = a[hi];
  let i = lo - 1;
  for (let j = lo; j < hi; j++) {
    compares++;
    if (a[j] <= pivot) { i++; cswap(a, i, j); }
  }
  cswap(a, i + 1, hi);
  return i + 1;
}
function cquicksort(a, lo, hi) {
  if (lo < hi) { const p = cpartition(a, lo, hi); cquicksort(a, lo, p - 1); cquicksort(a, p + 1, hi); }
}

function check(a) { for (let k = 1; k < a.length; k++) if (a[k - 1] > a[k]) throw new Error("not sorted"); }

const [mode, file, warmS, runsS] = process.argv.slice(2);
const buf = fs.readFileSync(file);
const n = buf.length / 4;
const src = new Array(n);               // a plain JS array, as code would write it
for (let k = 0; k < n; k++) src[k] = buf.readInt32LE(k * 4);
const warm = Number(warmS), runs = Number(runsS);
if (mode === "count") {
  const a = src.slice(); cquicksort(a, 0, n - 1); check(a);
  console.log(JSON.stringify({ lang: "js", mode, n, swaps, compares, hash: h }));
} else {
  const ms = [];
  for (let r = 0; r < warm + runs; r++) {
    const a = src.slice();
    const t0 = process.hrtime.bigint();
    if (mode === "quick") quicksort(a, 0, n - 1); else a.sort((x, y) => x - y);   // the default sort compares as strings
    const t1 = process.hrtime.bigint();
    check(a);
    if (r >= warm) ms.push(Number(t1 - t0) / 1e6);
  }
  console.log(JSON.stringify({ lang: "js", mode, n, ms }));
}
