#!/usr/bin/env python3
"""Create a new Momus Studio commercial run folder."""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "runs" / "_template"
INTAKE_TEMPLATE = ROOT / "workflows" / "client_intake.yaml"


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a Synthetic Buyer Lab run folder.")
    parser.add_argument("client_slug", help="Short lowercase slug, for example northline-adu")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Run date, YYYY-MM-DD")
    args = parser.parse_args()

    if "/" in args.client_slug or ".." in args.client_slug:
        parser.error("client_slug must be a plain folder name")

    run_dir = ROOT / "runs" / args.client_slug / args.date
    if run_dir.exists():
        parser.error(f"run already exists: {run_dir}")

    shutil.copytree(TEMPLATE, run_dir)
    shutil.copy2(INTAKE_TEMPLATE, run_dir / "intake.yaml")
    (run_dir / "traces").mkdir()
    (run_dir / "report.md").write_text("# Synthetic Buyer Lab Report\n\n", encoding="utf-8")

    print(f"Created run: {run_dir}")
    print("Next steps:")
    print(f"1. Fill intake: {run_dir / 'intake.yaml'}")
    print(f"2. Add URLs and notes: {run_dir / 'assets.md'}")
    print(f"3. Save raw traces under: {run_dir / 'traces'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
