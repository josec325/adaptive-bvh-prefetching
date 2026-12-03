# Adaptive BVH Prefetching for GPU Ray Tracing

## Project Information

- Author: Jose Caldera
- Institution: New Mexico State University
- Course: EE 562/462 - Computer Systems Architecture
- Semester: Fall 2026

## Project Overview

This project investigates a feedback-based adaptive prefetching
controller for Bounding Volume Hierarchy (BVH) inspired
memory-access patterns.

The controller dynamically adjusts its prefetch budget based
on prefetch accuracy and pending-request queue occupancy.
The objective is to evaluate whether adaptive prefetching
can reduce unnecessary memory traffic while maintaining
competitive performance against fixed prefetching policies.

A simplified Python-based memory-system simulator was
developed as a preliminary proof of concept.

## Installation and Setup

### Requirements

- Python 3 (tested using Python 3.12.3)
- Windows, Linux, macOS, or Windows Subsystem for Linux (WSL)

The simulation uses the following Python standard libraries:

- random
- csv
- collections

No additional Python packages, CUDA installation, or dedicated
GPU hardware are required to execute the simulation.

### Download the Repository

Clone the repository using Git:

```bash
git clone https://github.com/josec325/adaptive-bvh-prefetching.git
cd adaptive-bvh-prefetching
```

Alternatively, download the repository using the GitHub
Code button and select Download ZIP.

## Running the Simulation

### Final Adaptive Implementation

```bash
python3 bvh_prefetch_sim.py
```

### Initial Experiment: Eight-Step Prefetch Delay

```bash
python3 bvh_prefetch_sim_latency8.py
```

### Second Experiment: Two-Step Prefetch Delay

```bash
python3 bvh_prefetch_sim_latency2.py
```

Each script prints simulation results and generates a CSV
file named `bvh_results.csv`.

Running another script overwrites this generated file.
Rename or copy the output after each run to preserve
individual experimental results.

On Windows, use `python` instead of `python3` if necessary.

## Simulation Configuration

| Parameter | Value |
|---|---|
| Cache capacity | 16 KB |
| Cache line size | 64 bytes |
| Replacement policy | LRU |
| Cache organization | Fully associative |
| Memory accesses per workload | 20,000 |
| Cache hit latency | 4 cycles |
| Cache miss latency | 100 cycles |
| Prefetch queue capacity | 16 requests |
| Controller update interval | 256 accesses |
| Random seed | 42 |
| Prefetch budgets | 1, 2, and 4 |

Three synthetic memory-access workloads are evaluated:

- High locality: 90% sequential access probability
- Mixed locality: 60% sequential access probability
- Low locality: 20% sequential access probability

Five prefetching configurations are compared:

- Baseline without prefetching
- Fixed budget of one cache line
- Fixed budget of two cache lines
- Fixed budget of four cache lines
- Adaptive prefetching

## Experimental Iterations

| Experiment | Prefetch Delay | Initial Adaptive Budget |
|---|---|---|
| Experiment 1 | 8 steps | 1 |
| Experiment 2 | 2 steps | 1 |
| Experiment 3 (Final) | 2 steps | 2 |

## Repository Contents

| File | Description |
|---|---|
| bvh_prefetch_sim.py | Final adaptive prefetching implementation |
| bvh_prefetch_sim_latency2.py | Second experimental implementation |
| bvh_prefetch_sim_latency8.py | Initial experimental implementation |
| bvh_results_adaptive_v2.csv | Final experimental results |
| bvh_results_latency2.csv | Second experimental results |
| bvh_results_latency8.csv | Initial experimental results |
| hit_rate.png | Cache hit rate comparison |
| speedup.png | Estimated speedup comparison |
| memory_traffic.png | Estimated memory traffic comparison |
| README.md | Project documentation |

## Experimental Results

The final adaptive implementation achieved the following results:

| Workload | Cache Hit Rate | Estimated Speedup |
|---|---|---|
| High locality | 81.34% | 4.51x |
| Mixed locality | 2.77% | 1.01x |
| Low locality | 1.48% | 1.00x |

The adaptive controller demonstrated its ability to adjust
prefetch aggressiveness according to memory-access locality.

However, a fixed budget of two achieved identical performance
with lower estimated memory traffic under high-locality
conditions. Mixed- and low-locality workloads demonstrated
limited improvements under the adaptive policy.

### Cache Hit Rate

![Cache Hit Rate](hit_rate.png)

### Estimated Speedup

![Estimated Speedup](speedup.png)

### Estimated Memory Traffic

![Memory Traffic](memory_traffic.png)

## Limitations and Future Work

The current implementation is a simplified memory-system
simulation using synthetic BVH-inspired memory-access traces.
It does not perform actual ray tracing or simulate a complete
GPU architecture.

The reported speedups are model-based estimates rather than
measured GPU performance. Memory traffic is reported as an
upper-bound estimate.

Future work includes:

- Integration with Vulkan-Sim.
- Evaluation using realistic LumiBench ray-tracing workloads.
- Optimization of adaptive controller thresholds.
- Investigation of memory bandwidth contention.
- Evaluation of hardware overhead and energy consumption.

## Conclusion

This project provides a preliminary implementation and
evaluation of adaptive BVH prefetching. The experimental
results identify the benefits and limitations of feedback-based
prefetching under different memory-access locality conditions.
