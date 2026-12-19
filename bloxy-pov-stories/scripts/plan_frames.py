"""Emit deterministic, half-open frame ranges for a GitHub Actions matrix."""
import argparse
import json
from fractions import Fraction

def plan(seconds, fps=30, jobs=20):
    total = round(Fraction(str(seconds)) * fps)
    if total < 1 or fps < 1 or jobs < 1:
        raise ValueError("Supply a positive duration, frame rate and job count")
    jobs = min(total, jobs)
    return {"include": [{"part": i, "start": total*i//jobs,
                         "stop": total*(i+1)//jobs} for i in range(jobs)]}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seconds", nargs="?", default="120")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--jobs", type=int, default=20)
    args = p.parse_args()
    print(json.dumps(plan(args.seconds, args.fps, args.jobs), separators=(",", ":")))
