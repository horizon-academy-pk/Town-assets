"""Check preview media and bind a reviewed cut to the creative inputs."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for data in iter(lambda: f.read(1048576), b""):
            h.update(data)
    return h.hexdigest()

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=["preview", "final"])
    ap.add_argument("movie", type=Path)
    ap.add_argument("seconds", type=Fraction)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("receipt", type=Path)
    ap.add_argument("--approved", action="store_true", help="Only after the user approved this cut in chat")
    args = ap.parse_args()
    final = args.stage == "final"
    require(not final or args.approved, "Stop. Show the full preview and wait for user approval.")
    require(args.seconds > 0 and args.inputs.is_dir(), "Invalid duration or inputs folder")
    require(args.inputs.resolve() not in args.receipt.resolve().parents, "Keep receipt outside inputs")
    require(args.movie.resolve() != args.receipt.resolve(), "Use a separate receipt")
    paths = sorted(p for p in args.inputs.rglob("*") if p.is_file())
    require(paths, "No creative inputs")
    info = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(args.movie)]))
    streams = info["streams"]
    video = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    require(len(video)==len(audio)==1, "Expected one video and one mixed audio track")
    v = video[0]
    require(v["width"]*16==v["height"]*9 and Fraction(v["avg_frame_rate"])==30, "Expected vertical 9:16 at 30 fps")
    require(abs(int(v["nb_frames"])-30*args.seconds)<=1, "Preview length mismatch")
    require(all(abs(Fraction(s["duration"])-args.seconds)<Fraction(1,10) for s in video+audio), "Incomplete video or audio")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(args.movie),"-f","null","-"],check=True)
    state = dict(movie=digest(args.movie),duration=str(args.seconds),
                 inputs={str(p.relative_to(args.inputs)):digest(p) for p in paths})
    if final:
        require(args.receipt.is_file(), "Missing preview receipt")
        require(json.loads(args.receipt.read_text())==state, "Cut or inputs changed. Show a new full preview for approval.")
        print("Approved version matched. Check creative review and chat authorization before dispatch.")
    else:
        with args.receipt.open("x") as receipt:
            json.dump(state,receipt,indent=2)
        print("Preview checked. Show it to the user and stop before final rendering.")

if __name__=="__main__":
    main()
