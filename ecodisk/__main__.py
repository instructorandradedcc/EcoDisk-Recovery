import argparse
import json
from pathlib import Path
from .core import inventory, duplicates, backup

def main():
    p = argparse.ArgumentParser(description="EcoDisk Recovery: no automatic deletion")
    s = p.add_subparsers(dest="command", required=True)
    for name in ("scan", "duplicates", "backup"):
        a = s.add_parser(name)
        a.add_argument("source", type=Path)
        if name == "backup":
            a.add_argument("destination", type=Path)
        a.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    output = a.output.resolve()
    source = a.source.resolve(strict=True)
    if output == source or source in output.parents:
        p.error("Report must be outside source")
    if a.command == "backup":
        dest = a.destination.resolve()
        if output == dest or dest in output.parents:
            p.error("Report must be outside destination")
    # Exclusive creation prevents overwriting existing reports.
    with output.open("x", encoding="utf-8") as f:
        if a.command == "scan":
            result = inventory(a.source)
        elif a.command == "duplicates":
            result = duplicates(a.source)
        else:
            result = backup(a.source, a.destination)
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Report:", output)
    return 1 if result["errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
