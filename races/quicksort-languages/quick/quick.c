// The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and C's built-in qsort.
// Usage: quick <quick|builtin|count> <file.bin> <warmups> <runs>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static void swap(int *a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }

static int partition(int *a, int lo, int hi) {
    int pivot = a[hi], i = lo - 1;
    for (int j = lo; j < hi; j++) {
        if (a[j] <= pivot) { i++; swap(a, i, j); }
    }
    swap(a, i + 1, hi);
    return i + 1;
}

static void quicksort(int *a, int lo, int hi) {
    if (lo < hi) { int p = partition(a, lo, hi); quicksort(a, lo, p - 1); quicksort(a, p + 1, hi); }
}

// The same code with counters (never timed): swaps, compares and a checksum of every swap's (i, j).
static int64_t swaps, compares, h;
static void cswap(int *a, int i, int j) { swaps++; h = (h * 131 + (int64_t)i * 1024 + j) % 1000000007; swap(a, i, j); }
static int cpartition(int *a, int lo, int hi) {
    int pivot = a[hi], i = lo - 1;
    for (int j = lo; j < hi; j++) {
        compares++;
        if (a[j] <= pivot) { i++; cswap(a, i, j); }
    }
    cswap(a, i + 1, hi);
    return i + 1;
}
static void cquicksort(int *a, int lo, int hi) {
    if (lo < hi) { int p = cpartition(a, lo, hi); cquicksort(a, lo, p - 1); cquicksort(a, p + 1, hi); }
}

static int cmp(const void *x, const void *y) { int a = *(const int *)x, b = *(const int *)y; return (a > b) - (a < b); }

static double now_ms(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }

int main(int argc, char **argv) {
    const char *mode = argv[1];
    FILE *f = fopen(argv[2], "rb");
    fseek(f, 0, SEEK_END); long bytes = ftell(f); fseek(f, 0, SEEK_SET);
    int n = (int)(bytes / 4);
    int *src = malloc(bytes), *a = malloc(bytes);
    fread(src, 4, n, f); fclose(f);
    int warm = atoi(argv[3]), runs = atoi(argv[4]);
    if (strcmp(mode, "count") == 0) {
        memcpy(a, src, bytes); cquicksort(a, 0, n - 1);
        for (int k = 1; k < n; k++) if (a[k - 1] > a[k]) { fprintf(stderr, "not sorted\n"); return 1; }
        printf("{\"lang\":\"c\",\"mode\":\"count\",\"n\":%d,\"swaps\":%lld,\"compares\":%lld,\"hash\":%lld}\n", n, swaps, compares, h);
        return 0;
    }
    printf("{\"lang\":\"c\",\"mode\":\"%s\",\"n\":%d,\"ms\":[", mode, n);
    for (int r = 0; r < warm + runs; r++) {
        memcpy(a, src, bytes);
        double t0 = now_ms();
        if (mode[0] == 'q') quicksort(a, 0, n - 1); else qsort(a, n, sizeof(int), cmp);
        double t1 = now_ms();
        for (int k = 1; k < n; k++) if (a[k - 1] > a[k]) { fprintf(stderr, "not sorted\n"); return 1; }
        if (r >= warm) printf("%s%.3f", r > warm ? "," : "", t1 - t0);
    }
    printf("]}\n");
    return 0;
}
