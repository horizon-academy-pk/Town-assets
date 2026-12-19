"""Render the current demonstration. Use legacy/anim.py for old project options."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    scripts = Path(__file__).resolve().parent / "scripts"
    args = sys.argv[1:] or ["Midnight_Call.mp4"]
    subprocess.run(["node", str(scripts / "render.cjs"), str(scripts / "cake-call.cjs"), *args], check=True)
