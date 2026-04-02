# diskbmk — pickle I/O comparison across drives

This repo contains a small Windows benchmark script, `cpickle_benchmark.py`, that measures how fast **reading and writing a large pickled pandas DataFrame** is on three different storage locations.

## What it compares

The goal is to compare real-world pickle workload performance across:

| Path | Intended storage |
|------|-------------------|
| `Z:\saswork\pa` | SMB network share |
| `C:\junk` | iSCSI-attached NVMe SAN |
| `D:\junk` | Local NVMe |

Edit the `PATHS` list in the script if your mount letters or folders differ.

## Why pickle and “chunking”

The script uses Python’s **`pickle` module** (on CPython this is the **C implementation**, `cPickle` behavior-wise). It is not a special `cpickle` API—it is standard `pickle.dump` / `pickle.load`.

Reads and writes go through files opened with a **64 KB buffer** (`buffering=64*1024`). That size was chosen to **approximate SMB-style chunked I/O** so that sequential pickle traffic over the network share is not unfairly compared to unbuffered or differently buffered local paths. All three paths use the same buffer size so the comparison is as apples-to-apples as a simple script allows.

## Workload

1. Build a **pandas DataFrame**: one calendar year of synthetic data at **3000 rows per day** (about 1.1M rows), plus a date column, **2 string columns** (~20 characters each), and **100 float64 columns**.
2. For each path, **write** that DataFrame to `benchmark_df.pkl` with the highest pickle protocol, then time **`pickle.load`** (read) and **`pickle.dump`** (write overwrite).

Output prints approximate pickle file size in MB and read/write times in seconds for each path.

## Requirements

- Python 3 with **pandas** and **numpy** installed.

## Run

```bash
python cpickle_benchmark.py
```

Ensure each target directory is writable (the script creates folders as needed). If a path is missing or inaccessible, that path is reported as an error and the loop continues.
