#!/usr/bin/env python3
"""Local development runner.

Usage:
    python run.py start        Start the API with live reload (builds only if the image is missing).
    python run.py fresh_start  Stop containers, rebuild the image, and start the API again.
                               Database and Redis data are kept.
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMPOSE = [
    "docker",
    "compose",
    "-f",
    "docker-compose.yml",
    "-f",
    "docker-compose.local.yml",
]
SERVICE = "api"


def _run(*args: str) -> None:
    command = [*COMPOSE, *args]
    print(f"> {' '.join(command)}", flush=True)
    result = subprocess.run(command, cwd=ROOT, check=False)
    if result.returncode != 0:
        sys.exit(result.returncode)


def start() -> None:
    _run("up", "-d", SERVICE)


def fresh_start() -> None:
    _run("down", "--remove-orphans")
    _run("up", "-d", "--build", "--force-recreate", SERVICE)


COMMANDS = {"start": start, "fresh_start": fresh_start}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local development stack.")
    parser.add_argument("command", choices=COMMANDS)
    COMMANDS[parser.parse_args().command]()


if __name__ == "__main__":
    main()
