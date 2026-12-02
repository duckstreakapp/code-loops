// The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and Go's built-in slices.Sort.
// Usage: quick_go <quick|builtin|count> <file.bin> <warmups> <runs>
package main

import (
	"encoding/binary"
	"fmt"
	"os"
	"slices"
	"strconv"
	"strings"
	"time"
)

func partition(a []int32, lo, hi int) int {
	pivot := a[hi]
	i := lo - 1
	for j := lo; j < hi; j++ {
		if a[j] <= pivot {
			i++
			a[i], a[j] = a[j], a[i]
		}
	}
	a[i+1], a[hi] = a[hi], a[i+1]
	return i + 1
}

func quicksort(a []int32, lo, hi int) {
	if lo < hi {
		p := partition(a, lo, hi)
		quicksort(a, lo, p-1)
		quicksort(a, p+1, hi)
	}
}

// The same code with counters (never timed).
var swaps, compares, h int64

func cswap(a []int32, i, j int) {
	swaps++
	h = (h*131 + int64(i)*1024 + int64(j)) % 1000000007
	a[i], a[j] = a[j], a[i]
}

func cpartition(a []int32, lo, hi int) int {
	pivot := a[hi]
	i := lo - 1
	for j := lo; j < hi; j++ {
		compares++
		if a[j] <= pivot {
			i++
			cswap(a, i, j)
		}
	}
	cswap(a, i+1, hi)
	return i + 1
}

func cquicksort(a []int32, lo, hi int) {
	if lo < hi {
		p := cpartition(a, lo, hi)
		cquicksort(a, lo, p-1)
		cquicksort(a, p+1, hi)
	}
}

func check(a []int32) {
	for k := 1; k < len(a); k++ {
		if a[k-1] > a[k] {
			panic("not sorted")
		}
	}
}

func main() {
	mode := os.Args[1]
	raw, err := os.ReadFile(os.Args[2])
	if err != nil {
		panic(err)
	}
	n := len(raw) / 4
	src := make([]int32, n)
	for k := range src {
		src[k] = int32(binary.LittleEndian.Uint32(raw[k*4:]))
	}
	warm, _ := strconv.Atoi(os.Args[3])
	runs, _ := strconv.Atoi(os.Args[4])
	if mode == "count" {
		a := slices.Clone(src)
		cquicksort(a, 0, n-1)
		check(a)
		fmt.Printf("{\"lang\":\"go\",\"mode\":\"count\",\"n\":%d,\"swaps\":%d,\"compares\":%d,\"hash\":%d}\n", n, swaps, compares, h)
		return
	}
	ms := []string{}
	for r := 0; r < warm+runs; r++ {
		a := slices.Clone(src)
		t0 := time.Now()
		if mode == "quick" {
			quicksort(a, 0, n-1)
		} else {
			slices.Sort(a)
		}
		t := float64(time.Since(t0).Nanoseconds()) / 1e6
		check(a)
		if r >= warm {
			ms = append(ms, fmt.Sprintf("%.3f", t))
		}
	}
	fmt.Printf("{\"lang\":\"go\",\"mode\":\"%s\",\"n\":%d,\"ms\":[%s]}\n", mode, n, strings.Join(ms, ","))
}
