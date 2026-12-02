// The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and Rust's built-in slice sort().
// Usage: quick_rs <quick|builtin|count> <file.bin> <warmups> <runs>
use std::time::Instant;

fn partition(a: &mut [i32], lo: isize, hi: isize) -> isize {
    let pivot = a[hi as usize];
    let mut i = lo - 1;
    for j in lo..hi {
        if a[j as usize] <= pivot { i += 1; a.swap(i as usize, j as usize); }
    }
    a.swap((i + 1) as usize, hi as usize);
    i + 1
}

fn quicksort(a: &mut [i32], lo: isize, hi: isize) {
    if lo < hi { let p = partition(a, lo, hi); quicksort(a, lo, p - 1); quicksort(a, p + 1, hi); }
}

// The same code with counters (never timed).
struct C { swaps: i64, compares: i64, h: i64 }
impl C {
    fn swap(&mut self, a: &mut [i32], i: isize, j: isize) {
        self.swaps += 1; self.h = (self.h * 131 + (i as i64) * 1024 + j as i64) % 1000000007; a.swap(i as usize, j as usize);
    }
    fn partition(&mut self, a: &mut [i32], lo: isize, hi: isize) -> isize {
        let pivot = a[hi as usize];
        let mut i = lo - 1;
        for j in lo..hi {
            self.compares += 1;
            if a[j as usize] <= pivot { i += 1; self.swap(a, i, j); }
        }
        self.swap(a, i + 1, hi);
        i + 1
    }
    fn quicksort(&mut self, a: &mut [i32], lo: isize, hi: isize) {
        if lo < hi { let p = self.partition(a, lo, hi); self.quicksort(a, lo, p - 1); self.quicksort(a, p + 1, hi); }
    }
}

fn check(a: &[i32]) { for k in 1..a.len() { if a[k - 1] > a[k] { panic!("not sorted"); } } }

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mode = args[1].as_str();
    let raw = std::fs::read(&args[2]).unwrap();
    let src: Vec<i32> = raw.chunks_exact(4).map(|c| i32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect();
    let n = src.len();
    let (warm, runs): (usize, usize) = (args[3].parse().unwrap(), args[4].parse().unwrap());
    if mode == "count" {
        let mut a = src.clone();
        let mut c = C { swaps: 0, compares: 0, h: 0 };
        c.quicksort(&mut a, 0, n as isize - 1);
        check(&a);
        println!("{{\"lang\":\"rust\",\"mode\":\"count\",\"n\":{},\"swaps\":{},\"compares\":{},\"hash\":{}}}", n, c.swaps, c.compares, c.h);
        return;
    }
    let mut ms = Vec::new();
    for r in 0..warm + runs {
        let mut a = src.clone();
        let t0 = Instant::now();
        if mode == "quick" { quicksort(&mut a, 0, n as isize - 1); } else if mode == "unstable" { a.sort_unstable(); } else { a.sort(); }
        let t = t0.elapsed().as_secs_f64() * 1e3;
        check(&a);
        if r >= warm { ms.push(format!("{:.3}", t)); }
    }
    println!("{{\"lang\":\"rust\",\"mode\":\"{}\",\"n\":{},\"ms\":[{}]}}", mode, n, ms.join(","));
}
