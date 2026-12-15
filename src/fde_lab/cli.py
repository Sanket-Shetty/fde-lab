"""Command-line entry point: fde-profile."""

import argparse
import logging
from pathlib import Path

from fde_lab import config
from fde_lab.ingest import count_by, read_orders

log = logging.getLogger("fde_lab.cli")


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile FreshCart order exports.")
    parser.add_argument("folder", nargs="?", default=f"{config.DATA_DIR}/orders")
    parser.add_argument(
        "--column", default="status", choices=["status", "city", "store_id"]
    )
    parser.add_argument("--top", type=int, default=3, help="how many values to show")
    parser.add_argument("-v", "--verbose", action="store_true", help="debug logging")
    args = parser.parse_args()

    logging.basicConfig(
        level="DEBUG" if args.verbose else config.LOG_LEVEL,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    log.debug("arguments: %s", args)
    folder = Path(args.folder)
    if not folder.is_dir():
        log.error("folder not found: %s", folder)
        raise SystemExit(1)

    rows = read_orders(folder)
    log.info("total rows: %d", len(rows))
    for value, n in count_by(rows, args.column).most_common(args.top):
        print(f"{n:>4}  {value}")
