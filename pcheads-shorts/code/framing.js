// ===== PC-Heads FRAMING GUARD v2 (Dec 16 2026) — call on EVERY camera: c=frameGuard(camAt(...),[headV,headC,...]) =====
// 1) single shots: whole monitor head + cap + chest in frame (head ~50% of frame width), head centre at ~42% from top
//    (under the top captions, above the Shorts UI); 2) wide/two-shots: nobody half-cut at the frame edge; 3) max dutch 0.06.
const FRAME={minVis:1.8, headUp:0.08, maxRoll:0.06, edge:0.62, room:[0.35,5.65,-5.65,-0.25], aspect:720/1280};
function frameGuard(c,heads){
  const d3=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]), nrm=v=>{const l=Math.hypot(...v); return v.map(x=>x/l);};
  const clampRoom=p=>{const [x0,x1,z0,z1]=FRAME.room; return [Math.max(x0,Math.min(x1,p[0])),p[1],Math.max(z0,Math.min(z1,p[2]))];};
  c.roll=Math.max(-FRAME.maxRoll,Math.min(FRAME.maxRoll,c.roll||0));
  let h=null,best=0.35; for(const p of heads){ const d=d3(c.tg,p); if(d<best){best=d;h=p;} }
  if(h){ const dir=nrm(c.pos.map((v,i)=>v-h[i])); const need=FRAME.minVis/(2*Math.tan(c.fov*Math.PI/360)); let d=d3(c.pos,h);
    if(d<need){ const p=clampRoom(h.map((v,i)=>v+dir[i]*need)); d=d3(p,h); c.pos=p;
      const vis=2*d*Math.tan(c.fov*Math.PI/360); if(vis<FRAME.minVis) c.fov=Math.min(72,2*Math.atan(FRAME.minVis/(2*d))*180/Math.PI); }
    const vis=2*d*Math.tan(c.fov*Math.PI/360); c.tg=[h[0],h[1]-FRAME.headUp*vis,h[2]]; }
  // edge check for everyone in shot: pull back along the view line until no head is half outside the frame
  for(let it=0;it<20;it++){ const f=nrm(c.tg.map((v,i)=>v-c.pos[i])), r=nrm([-f[2],0,f[0]]), tan=Math.tan(c.fov*Math.PI/360);
    let bad=false; for(const p of heads){ const v=p.map((x,i)=>x-c.pos[i]); const z=v[0]*f[0]+v[1]*f[1]+v[2]*f[2]; if(z<0.2) continue;
      const x=Math.abs((v[0]*r[0]+v[2]*r[2])/(z*tan*FRAME.aspect)); if(x>FRAME.edge&&x<1.5) bad=true; }
    if(!bad) break;
    if(it===6){ const vis=heads.filter(p=>{const v=p.map((x,i)=>x-c.pos[i]); return v[0]*f[0]+v[1]*f[1]+v[2]*f[2]>0.2;});   // re-centre the group
      if(vis.length>1){ const m=[0,1,2].map(i=>vis.reduce((s,p)=>s+p[i],0)/vis.length); c.tg=[m[0],c.tg[1],m[2]]; continue; } }
    const u=c.pos.map((v,i)=>v-f[i]*0.08), q=clampRoom(u);
    if(Math.abs(q[0]-u[0])+Math.abs(q[2]-u[2])>1e-6) c.fov=Math.min(76,c.fov+2); else c.pos=q; }   // wall behind the camera -> widen instead
  return c;
}
