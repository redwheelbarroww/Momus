#!/usr/bin/env python3
"""Capture page text into a Synthetic Buyer Lab run folder."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import html_to_text, normalize_url, write


def fetch_url(url: str) -> tuple[str, str]:
    import requests

    normalized = normalize_url(url)
    response = requests.get(normalized, timeout=20)
    response.raise_for_status()
    return normalized, response.text


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture a page as HTML and extracted text.")
    parser.add_argument("url_or_path")
    parser.add_argument("--out-dir", required=True, help="Run captures directory")
    parser.add_argument("--label", default="page")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    source = args.url_or_path
    if source.startswith(("http://", "https://")) or "." in source and not Path(source).exists():
        final_url, html = fetch_url(source)
    else:
        path = Path(source)
        final_url = str(path)
        html = path.read_text(encoding="utf-8")

    text = html_to_text(html)
    write(out_dir / f"{args.label}.html", html)
    write(out_dir / f"{args.label}.txt", text)
    write(
        out_dir / f"{args.label}.manifest.json",
        json.dumps(
            {
                "label": args.label,
                "source": final_url,
                "html_bytes": len(html.encode("utf-8")),
                "text_chars": len(text),
            },
            indent=2,
        )
        + "\n",
    )
    print(out_dir / f"{args.label}.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
