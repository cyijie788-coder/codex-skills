#!/usr/bin/env python3
"""Copy the self-contained Remotion template into a new, empty project."""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New or empty project directory")
    args = parser.parse_args()
    skill = Path(__file__).resolve().parents[1]
    source = skill / "assets" / "remotion-template"
    destination = args.destination.expanduser().resolve()
    if destination == skill or skill in destination.parents:
        parser.error("Choose a project location outside the installed Skill.")
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        parser.error("Destination must be new or empty; existing files will not be overwritten.")
    shutil.copytree(source, destination, dirs_exist_ok=True)
    print(f"Created independent project: {destination}")
    print("In that directory, run: npm install && npm run check && npm run render")


if __name__ == "__main__":
    main()
