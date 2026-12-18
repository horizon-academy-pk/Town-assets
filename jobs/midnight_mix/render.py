import modal,subprocess as sp,os
from pathlib import Path
app=modal.App("bloxy-midnight-mix")
image=(modal.Image.debian_slim(python_version="3.11")
 .apt_install("nodejs","npm","chromium","ffmpeg","fonts-dejavu-core")
 .pip_install("numpy","scipy")
 .run_commands("mkdir -p /scene && cd /scene && npm install --no-audit --no-fund three@0.180.0 playwright-core@1.51.1 && ln -s node_modules/three three"))
@app.function(image=image,cpu=8,memory=8192,timeout=1100)
def render(files):
 os.chdir('/scene')
 for name,src in files.items():Path(name).write_bytes(src)
 Path("fr").mkdir(exist_ok=True)
 sp.run(["python","song.py"],check=True)
 sp.run(["node","run.cjs"],check=True)
 sp.run("ffmpeg -loglevel error -framerate 24 -i fr/%04d.jpg -i mix.wav -vcodec libx264 -pix_fmt yuv420p -preset fast -crf 16 -acodec aac -b:a 192k -movflags +faststart Midnight_Mix.mp4".split(),check=True)
 return Path('Midnight_Mix.mp4').read_bytes()
if __name__=='__main__':
 with modal.enable_output(),app.run():
  Path("Midnight_Mix.mp4").write_bytes(render.remote({p:Path(p).read_bytes() for p in ['index.html','run.cjs','song.py']}))
