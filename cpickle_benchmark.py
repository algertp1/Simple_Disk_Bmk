"""
Disk read/write benchmark for pickle files across 3 Windows storage paths.
Uses pickle (C implementation) with 64KB buffering to mimic SMB chunking.
Creates a pandas DataFrame (3000 rows per day for 1 year, 2 string columns, 100 float columns),
then times pickle read and write on each path.

Prompts for a folder name under Z:\\saswork and on C:\\; D:\\ is fixed as the benchmark root.
"""

import os
import pickle
import time
import numpy as np
import pandas as pd

# 64KB buffer to mimic SMB file server chunking for small writes
PICKLE_BUFFER_SIZE = 64 * 1024

# Third path is always the NVMe drive root (no subfolder prompt)
PATH_D_ROOT = "d:\\"

PICKLE_FILENAME = "benchmark_df.pkl"


def prompt_folder_name(label: str) -> str:
    """Ask for a single folder segment; strip slashes and require non-empty."""
    while True:
        name = input(f"{label}: ").strip().strip("\\/")
        if name:
            return name
        print("  Please enter a non-empty folder name.")


def make_benchmark_df():
    """Build DataFrame: 3000 records per day for 1 year, 2 str + 100 float cols."""
    dates = pd.date_range("2020-01-01", periods=365, freq="D")  # 1 year
    rows_per_day = 3000
    n_days = len(dates)
    n_rows = n_days * rows_per_day

    rng = np.random.default_rng(42)
    chars = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"), dtype="U1")

    # 2 character columns (20 chars each) - vectorized
    str_cols = [f"str_{i:02d}" for i in range(2)]
    str_data = {}
    for c in str_cols:
        idx = rng.integers(0, len(chars), size=(n_rows, 20))
        ch = chars[idx]  # (n_rows, 20) U1
        str_data[c] = np.ascontiguousarray(ch).view("U20").reshape(n_rows)

    # 100 float columns
    float_cols = [f"float_{i:03d}" for i in range(100)]
    float_data = {c: rng.random(n_rows, dtype=np.float64) for c in float_cols}

    # Date column: repeat each date rows_per_day times
    date_col = np.repeat(dates.values, rows_per_day)

    data = {"date": date_col, **str_data, **float_data}
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    return df


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def run_benchmark(df, base_path):
    full_path = os.path.join(base_path, PICKLE_FILENAME)
    ensure_dir(base_path)

    # Write initial pickle (so we have a file to read) — 64KB buffer for SMB-style chunking
    with open(full_path, "wb", buffering=PICKLE_BUFFER_SIZE) as f:
        pickle.dump(df, f, protocol=pickle.HIGHEST_PROTOCOL)

    # File size in MB
    size_bytes = os.path.getsize(full_path)
    size_mb = size_bytes / (1024 * 1024)

    # Read test
    t0 = time.perf_counter()
    with open(full_path, "rb", buffering=PICKLE_BUFFER_SIZE) as f:
        df_read = pickle.load(f)
    read_elapsed = time.perf_counter() - t0

    # Write test (overwrite)
    t0 = time.perf_counter()
    with open(full_path, "wb", buffering=PICKLE_BUFFER_SIZE) as f:
        pickle.dump(df_read, f, protocol=pickle.HIGHEST_PROTOCOL)
    write_elapsed = time.perf_counter() - t0

    return size_mb, read_elapsed, write_elapsed


def main():
    print("Folder for benchmark files (name only, no drive letter):")
    folder_c = prompt_folder_name("  On C:\\ (e.g. junk)")
    folder_z = prompt_folder_name("  Under Z:\\saswork (e.g. pa)")

    paths = [
        os.path.join(r"z:\saswork", folder_z),
        os.path.join("c:\\", folder_c),
        PATH_D_ROOT,
    ]

    print("Building benchmark DataFrame...")
    df = make_benchmark_df()
    print(f"  Rows: {len(df):,}, Columns: {len(df.columns)}")

    print("\n" + "=" * 60)
    print("Pickle read/write benchmark")
    print("=" * 60)

    for path in paths:
        print(f"\n--- {path} ---")
        try:
            size_mb, read_sec, write_sec = run_benchmark(df, path)
            print(f"  Pickle file size: {size_mb:.2f} MB")
            print(f"  Read  (pickle.load, 64KB buf):  {read_sec:.3f} s")
            print(f"  Write (pickle.dump, 64KB buf):  {write_sec:.3f} s")
        except Exception as e:
            print(f"  Error: {e}")

    print("\nDone.")


if __name__ == "__main__":
    main()
