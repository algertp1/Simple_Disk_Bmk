# diskbmk — pickle I/O comparison across drives

This repo contains a small Windows benchmark script, `cpickle_benchmark.py`, that measures how fast **reading and writing a large pickled pandas DataFrame** is on three different storage locations.

**Environment:** This benchmark is meant to run **only on Windows** machines that have a **scratch volume `D:\`** (the script writes to the root of that drive) and **access to the network share `Z:\saswork`**. Other layouts are not supported.

## What it compares

The goal is to compare real-world pickle workload performance across:

| Path | Intended storage |
|------|-------------------|
| `Z:\saswork\<you choose>` | SMB network share (prompted at startup) |
| `C:\<you choose>` | iSCSI-attached NVMe SAN (prompted at startup) |
| `D:\` | Local NVMe (fixed: pickle file is written to the drive root) |

At run time you enter the folder name for `Z:\saswork\…` and for `C:\…`; only `D:\` is not configurable.

## Why pickle and “chunking”

The script uses Python’s **`pickle` module** (on CPython this is the **C implementation**, `cPickle` behavior-wise). It is not a special `cpickle` API—it is standard `pickle.dump` / `pickle.load`.

Reads and writes go through files opened with a **64 KB buffer** (`buffering=64*1024`). That size was chosen to **approximate SMB-style chunked I/O** so that sequential pickle traffic over the network share is not unfairly compared to unbuffered or differently buffered local paths. All three paths use the same buffer size so the comparison is as apples-to-apples as a simple script allows.

## Workload

1. Build a **pandas DataFrame**: one calendar year of synthetic data at **3000 rows per day** (about 1.1M rows), plus a date column, **2 string columns** (~20 characters each), and **100 float64 columns**.
2. For each path, write an **initial** `benchmark_df.pkl` (not timed) so a file exists, then time **`pickle.load`** (read) and a second **`pickle.dump`** (overwrite write)—both using the highest pickle protocol.

Output prints approximate pickle file size in MB and read/write times in seconds for each path.

## Quick start

**Requirements:** Python 3.12+, [uv](https://docs.astral.sh/uv/) (dependencies come from `pyproject.toml` via `uv sync`).

```bash
# 1. Install uv project manager (if you don't already have it)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Install dependencies
uv sync

# 3. Run the benchmark
uv run python cpickle_benchmark.py
```

On **Windows**, use the PowerShell install command from the [uv installation page](https://docs.astral.sh/uv/getting-started/installation/) instead of `curl`. In a **locked-down** environment, installers may be blocked—use your organization’s process (often **IT or security**) for installing uv.

Ensure each benchmark path exists or can be created and is writable; missing or inaccessible paths print an error and the run continues for the other paths.
