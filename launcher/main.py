"""Minimal launcher command-line entry point.

Concrete deployment composition registers approved service instances with
`ServiceManager` before invoking `start_platform`; this module intentionally
does not dynamically import services from command-line input.
"""

from __future__ import annotations

import argparse
import logging

from guardian_platform.launcher.banner import render_banner
from guardian_platform.launcher.service_manager import ServiceManager
from guardian_platform.launcher.shutdown import stop_platform
from guardian_platform.launcher.startup import start_platform


def build_parser() -> argparse.ArgumentParser:
    """Create a small non-destructive CLI parser without arbitrary module loading."""
    parser = argparse.ArgumentParser(description="Guardian Platform service lifecycle launcher")
    parser.add_argument("command", choices=("status", "start", "stop"), nargs="?", default="status")
    return parser


def main() -> int:
    """Handle lifecycle CLI requests for the manager composed by deployment code."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    print(render_banner())
    manager = ServiceManager()
    if args.command == "start":
        start_platform(manager)
    elif args.command == "stop":
        stop_platform(manager)
    for status in manager.statuses():
        print(f"{status.name}: {status.state.value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
