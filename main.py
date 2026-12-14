"""Entry point for launching the Drift shell or FastAPI server."""

import argparse
import sys

from drift.shell import DriftShell


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for Drift."""
    parser = argparse.ArgumentParser(description="Drift Shell")
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch Drift in a standalone desktop GUI window.",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Run Drift as a FastAPI HTTP server instead of an interactive shell.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host for --serve mode.")
    parser.add_argument("--port", type=int, default=8000, help="Port for --serve mode.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Launch Drift in GUI mode, FastAPI server mode, or interactive REPL mode."""
    args = parse_args(argv)
    if args.gui:
        from drift.gui import launch_gui

        return launch_gui()

    if args.serve:
        import uvicorn

        uvicorn.run("drift.api:app", host=args.host, port=args.port, reload=False)
        return 0

    shell = DriftShell()
    return shell.run()


if __name__ == "__main__":
    sys.exit(main())
