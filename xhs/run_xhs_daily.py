#!/usr/bin/env python3
import argparse
import datetime as dt
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD", default=dt.date.today().isoformat())
    parser.add_argument("--sleep", type=float, default=0.5)
    parser.add_argument("--max-notes-per-user", type=int, default=0)
    parser.add_argument("--search-num", type=int, default=50)
    args = parser.parse_args()

    fetch_cmd = [
        sys.executable,
        "-m",
        "xhs.fetch_xhs_raw",
        "--date",
        args.date,
        "--sleep",
        str(args.sleep),
        "--max-notes-per-user",
        str(args.max_notes_per_user),
        "--search-num",
        str(args.search_num),
    ]
    render_cmd = [sys.executable, "-m", "xhs.render_xhs_md", "--date", args.date]

    res = subprocess.run(fetch_cmd)
    if res.returncode != 0:
        return res.returncode

    res = subprocess.run(render_cmd)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
