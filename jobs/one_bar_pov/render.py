import modal,subprocess,pathlib,tempfile,shutil,json
root=pathlib.Path(__file__).resolve().parent
app=modal.App("pov-one-bar-dance")
image=(modal.Image.from_registry("node:22-bookworm-slim",add_python="3.11")
       .apt_install("chromium","ffmpeg","fonts-liberation")
       .run_commands("mkdir -p /opt/deps && cd /opt/deps && npm install --no-audit --no-fund esbuild@0.28.2 three@0.186.1 react@19.3.1 playwright@1.58.2")
       .add_local_dir(str(root),remote_path="/pov",ignore=["*.mp3","*.wav","__pycache__"]))
@app.function(image=image,cpu=4,memory=6144,timeout=1200,max_containers=6)
def segment(bounds):
    start,stop=bounds
    with tempfile.TemporaryDirectory() as td:
        work=pathlib.Path(td)/"scene"
        shutil.copytree('/pov',work)
        (work/"node_modules").symlink_to("/opt/deps/node_modules",target_is_directory=True)
        subprocess.run(["node","render.cjs","1080",str(start),str(stop),"out.mp4"],cwd=work,check=True)
        return (work/"out.mp4").read_bytes()
@app.local_entrypoint()
def main():
    bounds=[(n,min(n+99,592)) for n in range(0,592,99)]
    parts=[]
    for i,data in enumerate(segment.map(bounds,order_outputs=True)):
        p=root/f"part{i}.mp4"
        p.write_bytes(data)
        print("Received",bounds[i],len(data),"bytes")
        parts.append(p)
    (root/"parts.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    out=root/"One_Bar_Dance.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","parts.txt","-i","mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","224k","-movflags","+faststart",str(out)],cwd=root,check=True)
    data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=width,height,codec_name,nb_frames,duration","-of","json",str(out)]))
    print(data)
    video,audio=data["streams"]
    assert (video["width"],video["height"],int(video["nb_frames"]))==(1080,1920,592)
    assert abs(float(video["duration"])-float(audio["duration"]))<.05
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(out),"-f","null","-"],check=True)
