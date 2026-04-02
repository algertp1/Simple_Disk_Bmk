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
2. For each path, write an **initial** `benchmark_df.pkl` (not timed) so a file exists, then time **`pickle.load`** (read) and a second **`pickle.dump`** (overwrite write)—both using the highest pickle protocol.

Output prints approximate pickle file size in MB and read/write times in seconds for each path.

## Requirements

- Python 3 with **pandas** and **numpy** installed.

## Run

```bash
python cpickle_benchmark.py
```

Ensure each target directory is writable (the script creates folders as needed). If a path is missing or inaccessible, that path is reported as an error and the loop continues.

### Run with uv

[uv](https://docs.astral.sh/uv/) installs and manages Python packages and can run commands in an isolated environment for this project—no need to activate a virtualenv by hand.

1. **Install uv** (once per machine). On Windows, PowerShell:

   ```powershell
   irm https://astral.sh/uv/install.ps1 | iex
   ```

   Or with [winget](https://learn.microsoft.com/en-us/windows/package-manager/winget/): `winget install astral-sh.uv`. On macOS/Linux, see the [uv install page](https://docs.astral.sh/uv/getting-started/installation/).

   On Windows in a **locked-down** environment, the methods above may be blocked; in that case you will need to follow your organization’s process (often via **IT or security**) for installing third-party tools like uv.

2. **Open a terminal in this repo** (the folder that contains `pyproject.toml`).

3. **Install dependencies** into a local `.venv` (reads `pyproject.toml`):

   ```bash
   uv sync
   ```

4. **Run the benchmark** using that environment:

   ```bash
   uv run python cpickle_benchmark.py
   ```

`uv run` uses the project’s locked dependencies; if the environment is missing or out of date, uv updates it before running.
