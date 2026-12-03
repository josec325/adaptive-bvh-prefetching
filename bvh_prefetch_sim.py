import random
import csv
from collections import OrderedDict

# Simulation parameters
CACHE_LINES = 256
LINE_SIZE = 64
NUM_ACCESSES = 20000
HIT_LATENCY = 4
MISS_LATENCY = 100
UPDATE_INTERVAL = 256
QUEUE_CAPACITY = 16
PREFETCH_LATENCY = 2


# Generate synthetic BVH-inspired memory traces
def generate_trace(locality, seed=42):
    rng = random.Random(seed)
    trace = []
    address = 0

    for _ in range(NUM_ACCESSES):
        if rng.random() < locality:
            address += 1
        else:
            address = rng.randint(0, 16383)

        trace.append(address)

    return trace


# Cache and prefetch simulation
def simulate(trace, mode, fixed_budget=0):
    cache = OrderedDict()
    pending = {}

    hits = 0
    misses = 0
    issued = 0
    useful = 0
    cycles = 0

    budget = 2 if mode == "Adaptive" else fixed_budget

    window_issued = 0
    window_useful = 0
    occupancy_sum = 0

    budget_counts = {1: 0, 2: 0, 4: 0}

    def insert_cache(address, prefetched):
        if address in cache:
            cache.move_to_end(address)
            return

        if len(cache) >= CACHE_LINES:
            cache.popitem(last=False)

        cache[address] = prefetched

    for step, address in enumerate(trace):

        # Complete pending prefetch requests
        for line, ready in list(pending.items()):
            if ready <= step:
                insert_cache(line, True)
                del pending[line]

        # Demand memory access
        if address in cache:
            hits += 1
            cycles += HIT_LATENCY

            if cache[address]:
                useful += 1
                window_useful += 1
                cache[address] = False

            cache.move_to_end(address)

        else:
            misses += 1
            cycles += MISS_LATENCY

            if address in pending:
                del pending[address]

            insert_cache(address, False)

        # Measure prefetch queue occupancy
        occupancy_sum += len(pending) / QUEUE_CAPACITY

        # Adaptive prefetch controller
        if mode == "Adaptive":
            if step > 0 and (step + 1) % UPDATE_INTERVAL == 0:

                accuracy = (
                    window_useful / window_issued
                    if window_issued else 0
                )

                occupancy = occupancy_sum / UPDATE_INTERVAL

                if occupancy > 0.75 or accuracy < 0.25:
                    budget = 1

                elif accuracy > 0.60 and occupancy < 0.50:
                    budget = min(4, budget * 2)

                else:
                    budget = 2

                window_issued = 0
                window_useful = 0
                occupancy_sum = 0

            budget_counts[budget] += 1

        # Issue next-line prefetch requests
        for offset in range(1, budget + 1):
            target = address + offset

            if target in cache or target in pending:
                continue

            if len(pending) >= QUEUE_CAPACITY:
                break

            pending[target] = step + PREFETCH_LATENCY
            issued += 1
            window_issued += 1

    hit_rate = 100 * hits / len(trace)

    accuracy = 100 * useful / issued if issued else 0

    # Upper-bound traffic estimate:
    # demand misses plus issued prefetch requests
    traffic = (misses + issued) * LINE_SIZE

    return {
        "Configuration": mode,
        "Accesses": len(trace),
        "Cache_Hits": hits,
        "Cache_Misses": misses,
        "Hit_Rate_Percent": round(hit_rate, 2),
        "Prefetches_Issued": issued,
        "Useful_Prefetches": useful,
        "Prefetch_Accuracy_Percent": round(accuracy, 2),
        "Traffic_Bytes": traffic,
        "Estimated_Cycles": cycles,
        "Budget_1_Count": budget_counts[1],
        "Budget_2_Count": budget_counts[2],
        "Budget_4_Count": budget_counts[4]
    }


# Experimental workloads
workloads = {
    "High_Locality": 0.90,
    "Mixed_Locality": 0.60,
    "Low_Locality": 0.20
}

configurations = [
    ("Baseline", 0),
    ("Fixed_1", 1),
    ("Fixed_2", 2),
    ("Fixed_4", 4),
    ("Adaptive", 1)
]

results = []

print("\nBVH PREFETCHING EXPERIMENT")
print("=" * 85)

for workload, locality in workloads.items():

    trace = generate_trace(locality)

    print(f"\nWorkload: {workload}")

    print(
        f"{'Configuration':<15}"
        f"{'Hit Rate':>12}"
        f"{'Accuracy':>12}"
        f"{'Traffic KB':>15}"
        f"{'Cycles':>15}"
    )

    for mode, budget in configurations:

        result = simulate(trace, mode, budget)
        result["Workload"] = workload

        results.append(result)

        print(
            f"{mode:<15}"
            f"{result['Hit_Rate_Percent']:>11.2f}%"
            f"{result['Prefetch_Accuracy_Percent']:>11.2f}%"
            f"{result['Traffic_Bytes']/1024:>15.2f}"
            f"{result['Estimated_Cycles']:>15,}"
        )


# Save results to CSV
with open("bvh_results.csv", "w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nExperiment completed successfully.")
print("Results saved to bvh_results.csv")
