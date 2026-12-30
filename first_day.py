"""Run from the kit root. Complete the two functions before opening the key."""
import csv
from pathlib import Path

def amount(row):
    # TODO: convert strings to integers, then multiply units by unit price.
    raise NotImplementedError("Write amount(row) first")

def total(rows):
    # Day 1 uses the first three clean records only.
    raise NotImplementedError("Sum the line amounts")

if __name__ == "__main__":
    with Path("data/first_shift.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(rows[0])
    assert amount(rows[0]) == 750
    assert total(rows[:3]) == 2000
    print("Day 1 passed. Three lines total CAD 20.00.")
