#!/usr/bin/env python3
"""bt_watch.py - keeps the render alive: restarts bt_render.py (it resumes) until every frame exists. Run with setsid:
   setsid nohup python3 bt_watch.py story.json > watch.log 2>&1 < /dev/null &"""
import sys, os, json, subprocess, time
sp = os.path.abspath(sys.argv[1]); W = os.path.dirname(sp); js = json.load(open(sp)); fps = js.get('fps', 12)
d = json.load(open(os.path.join(W, 'durs.json'))); need = sum(max(1, round(x*fps)) for x in d)
here = os.path.dirname(os.path.abspath(__file__))
for attempt in range(8):
    have = len([f for f in os.listdir(os.path.join(W, 'fr'))]) if os.path.isdir(os.path.join(W, 'fr')) else 0
    print(time.strftime('%H:%M:%S'), 'frames', have, '/', need, flush=True)
    if have >= need: print('DONE', flush=True); break
    subprocess.run([sys.executable, '-I', os.path.join(here, 'bt_render.py'), sp] + sys.argv[2:], stdout=open(os.path.join(W, 'render.log'), 'a'), stderr=subprocess.STDOUT)
