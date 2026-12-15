import os,pathlib,subprocess,time,urllib.request,shutil,tempfile,modal
ROOT=pathlib.Path(__file__).resolve().parent
gpu=os.environ.get("TOWN_GPU","CPU")
image=(modal.Image.debian_slim(python_version="3.11")
    .apt_install("nodejs","npm","chromium","ffmpeg","fonts-liberation")
    .run_commands("mkdir -p /opt/pcdeps && cd /opt/pcdeps && npm install three@0.170.0 puppeteer-core@23.10.4")
    .env({"TOWN_GPU":gpu})
    .add_local_dir(str(ROOT),remote_path="/work",ignore=["voice_tmp","node_modules","output","__pycache__"]))
app=modal.App("pcheads-city01")
@app.function(image=image,cpu=6,memory=8192,gpu=None if gpu=="CPU" else gpu,timeout=3600,max_containers=4)
def chunk(bounds):
    with tempfile.TemporaryDirectory() as tmp:
        base=pathlib.Path(tmp);work=base/"scene";shutil.copytree("/work",work)
        (work/"node_modules").symlink_to("/opt/pcdeps/node_modules",target_is_directory=True)
        server=subprocess.Popen(["node","server.js"],cwd=work)
        try:
            for _ in range(50):
                try:
                    urllib.request.urlopen("http://127.0.0.1:8770/scene.html",timeout=1).close();break
                except Exception: time.sleep(.2)
            else: raise RuntimeError("Scene server failed")
            a,b=bounds;p=base/("still.jpg" if a==b else "segment.mp4")
            subprocess.run(["node","render.js",str(a),str(b),str(p)],cwd=work,check=True)
            return p.read_bytes()
        finally:
            server.terminate();server.wait()
@app.local_entrypoint()
def main(preview:bool=False):
    out=ROOT/"output";out.mkdir(exist_ok=True)
    if preview:
        points=[30,510,780,1010,1370,1730]
        for i,data in enumerate(chunk.map([(p,p) for p in points],order_outputs=True)):
            (out/f"preview_{i+1}.jpg").write_bytes(data)
        return
    # Check all locations before full rendering; preview artifacts survive failures.
    points=[30,510,780,1010,1370,1730]
    for i,data in enumerate(chunk.map([(p,p) for p in points],order_outputs=True)):
        (out/f"preview_{i+1}.jpg").write_bytes(data)
    parts=[]
    for i,data in enumerate(chunk.map([(i,i+450) for i in range(0,1800,450)],order_outputs=True)):
        p=out/f"part{i}.mp4";p.write_bytes(data);parts.append(p)
    listing=out/"concat.txt";listing.write_text("".join(f"file '{p.name}'\n" for p in parts))
    final=out/"PC_Heads_Missing_Donut.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-i",str(ROOT/"audio.wav"),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-t","60","-movflags","+faststart",str(final)],check=True)
    subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,codec_name","-of","json",str(final)],check=True)
