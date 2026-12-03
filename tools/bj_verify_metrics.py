#!/usr/bin/env python3
"""BLACK JOHN — daily-metrics CSV integrity pass.

A daily metrics CSV is valid iff it starts with the create_time header line and
ends with a newline. Torn files (interrupted mid-write) are deleted so the
resumable downloader re-fetches them instead of skipping a corrupt file.
Run after any download resume, before restoring/archiving data.
"""
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(ROOT, "data", "fullmarket", "metrics"),
        os.path.join(ROOT, "data", "raw", "csv_metrics")]


def valid(path):
    try:
        if os.path.getsize(path) == 0:
            return False
        with open(path, "rb") as f:
            head = f.readline()
            f.seek(-1, 2)
            tail = f.read(1)
        return head.startswith(b"create_time") and tail == b"\n"
    except OSError:
        return False


def main():
    for d in DIRS:
        files = glob.glob(os.path.join(d, "*", "*.csv"))
        bad = [p for p in files if not valid(p)]
        for p in bad:
            os.remove(p)
        print(f"{os.path.relpath(d, ROOT)}: checked {len(files)}, removed {len(bad)} torn files")


if __name__ == "__main__":
    main()
