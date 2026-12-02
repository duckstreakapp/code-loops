// The race's quicksort (Lomuto partition, last element as pivot, CLRS 7.1) and Java's built-in Arrays.sort(int[]).
// Usage: java Quick <quick|builtin|count> <file.bin> <warmups> <runs>
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

public class Quick {
    static void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }

    static int partition(int[] a, int lo, int hi) {
        int pivot = a[hi], i = lo - 1;
        for (int j = lo; j < hi; j++) {
            if (a[j] <= pivot) { i++; swap(a, i, j); }
        }
        swap(a, i + 1, hi);
        return i + 1;
    }

    static void quicksort(int[] a, int lo, int hi) {
        if (lo < hi) { int p = partition(a, lo, hi); quicksort(a, lo, p - 1); quicksort(a, p + 1, hi); }
    }

    // The same code with counters (never timed).
    static long swaps, compares, h;
    static void cswap(int[] a, int i, int j) { swaps++; h = (h * 131 + (long) i * 1024 + j) % 1000000007L; swap(a, i, j); }
    static int cpartition(int[] a, int lo, int hi) {
        int pivot = a[hi], i = lo - 1;
        for (int j = lo; j < hi; j++) {
            compares++;
            if (a[j] <= pivot) { i++; cswap(a, i, j); }
        }
        cswap(a, i + 1, hi);
        return i + 1;
    }
    static void cquicksort(int[] a, int lo, int hi) {
        if (lo < hi) { int p = cpartition(a, lo, hi); cquicksort(a, lo, p - 1); cquicksort(a, p + 1, hi); }
    }

    static void check(int[] a) { for (int k = 1; k < a.length; k++) if (a[k - 1] > a[k]) throw new IllegalStateException("not sorted"); }

    public static void main(String[] args) throws Exception {
        String mode = args[0];
        ByteBuffer b = ByteBuffer.wrap(Files.readAllBytes(Path.of(args[1]))).order(ByteOrder.LITTLE_ENDIAN);
        int n = b.capacity() / 4;
        int[] src = new int[n];
        b.asIntBuffer().get(src);
        int warm = Integer.parseInt(args[2]), runs = Integer.parseInt(args[3]);
        if (mode.equals("count")) {
            int[] a = src.clone(); cquicksort(a, 0, n - 1); check(a);
            System.out.printf("{\"lang\":\"java\",\"mode\":\"count\",\"n\":%d,\"swaps\":%d,\"compares\":%d,\"hash\":%d}%n", n, swaps, compares, h);
            return;
        }
        StringBuilder out = new StringBuilder();
        for (int r = 0; r < warm + runs; r++) {
            int[] a = src.clone();
            long t0 = System.nanoTime();
            if (mode.equals("quick")) quicksort(a, 0, n - 1); else Arrays.sort(a);
            long t1 = System.nanoTime();
            check(a);
            if (r >= warm) out.append(out.length() > 0 ? "," : "").append(String.format("%.3f", (t1 - t0) / 1e6));
        }
        System.out.printf("{\"lang\":\"java\",\"mode\":\"%s\",\"n\":%d,\"ms\":[%s]}%n", mode, n, out);
    }
}
