#!/usr/bin/env python3
"""
Divide-and-Conquer Benchmarks: Merge Sort vs Randomized Quick Sort
Author: Lonnell Johnson
Course: MSCS-532
"""
import random, time, tracemalloc, statistics, os
from typing import List, Tuple
import pandas as pd
import matplotlib.pyplot as plt

random.seed(42)

def merge_sort(arr: List[int]) -> List[int]:
    if len(arr) <= 1:
        return arr
    mid = len(arr)//2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    i=j=0
    merged = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i+=1
        else:
            merged.append(right[j]); j+=1
    merged.extend(left[i:]); merged.extend(right[j:])
    return merged

def quick_sort_random(arr: List[int]) -> None:
    def partition(a, low, high):
        pivot_index = random.randint(low, high)
        a[pivot_index], a[high] = a[high], a[pivot_index]
        pivot = a[high]
        i = low - 1
        for j in range(low, high):
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i+1], a[high] = a[high], a[i+1]
        return i+1

    stack = [(0, len(arr)-1)]
    while stack:
        low, high = stack.pop()
        if low < high:
            p = partition(arr, low, high)
            if p - 1 - low > high - (p + 1):
                stack.append((low, p-1))
                stack.append((p+1, high))
            else:
                stack.append((p+1, high))
                stack.append((low, p-1))

def run_once(algo_name: str, data: List[int]) -> Tuple[float, int]:
    tracemalloc.start()
    start = time.perf_counter()
    if algo_name == "MergeSort":
        _ = merge_sort(data.copy())
    elif algo_name == "QuickSort(RandomPivot)":
        a = data.copy()
        quick_sort_random(a)
    else:
        raise ValueError("Unknown algo")
    elapsed = time.perf_counter() - start
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return elapsed, peak

def make_dataset(kind: str, n: int):
    if kind == "random":
        return [random.randint(0, 10**9) for _ in range(n)]
    elif kind == "sorted":
        return list(range(n))
    elif kind == "reverse":
        return list(range(n, 0, -1))
    raise ValueError("unknown kind")

def main():
    Ns = [3000, 6000, 12000, 24000]
    kinds = ["random", "sorted", "reverse"]
    algos = ["MergeSort", "QuickSort(RandomPivot)"]
    trials = 3

    rows = []
    for n in Ns:
        for kind in kinds:
            base = make_dataset(kind, n)
            for algo in algos:
                times = []
                peaks = []
                for _ in range(trials):
                    t, m = run_once(algo, base.copy())
                    times.append(t); peaks.append(m)
                rows.append({
                    "n": n,
                    "dataset": kind,
                    "algorithm": algo,
                    "time_mean_s": statistics.mean(times),
                    "time_stdev_s": statistics.stdev(times) if len(times) > 1 else 0.0,
                    "peak_mem_kb": statistics.mean(peaks)/1024.0
                })
    df = pd.DataFrame(rows).sort_values(["algorithm","dataset","n"])
    os.makedirs("figs", exist_ok=True)
    csv_path = "dac_benchmarks.csv"
    df.to_csv(csv_path, index=False)
    print(f"Wrote {csv_path}")

    # Plots
    import matplotlib.pyplot as plt
    for algo in algos:
        for kind in kinds:
            subset = df[(df["algorithm"]==algo) & (df["dataset"]==kind)]
            plt.figure()
            plt.plot(subset["n"], subset["time_mean_s"], marker="o")
            plt.title(f"{algo} on {kind} data: Time vs n")
            plt.xlabel("n")
            plt.ylabel("Mean time (s)")
            fig_path = os.path.join("figs", f"{algo}_{kind}_time.png".replace(" ", "_").replace("(", "").replace(")", ""))
            plt.savefig(fig_path, bbox_inches="tight")
            plt.close()
            print(f"Wrote {fig_path}")

if __name__ == "__main__":
    main()
