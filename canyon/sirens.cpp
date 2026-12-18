#include<bits/stdc++.h>
using namespace std;
using F=float;
const F pi=M_PI;
struct V{
 F x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(F a)const{return {x*a,y*a,z*a};}
 F dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-18));}
};
V X{1},Y{0,1},Z{0,0,1},white{255,244,205},ink{16,23,36},gold{255,174,42},red{225,40,25};
F sat(F a){return clamp(a,0.f,1.f);}
F s(F a){a=sat(a);return a*a*(3-2*a);}
V mix(V a,V b,F u){return a+(b-a)*u;}
V rgb(int c){return {F(c>>16),F(c>>8&255),F(c&255)};}
struct M{
 V o,x=X,y=Y,z=Z;
 V d(V v){return x*v.x+y*v.y+z*v.z;}
 V p(V v){return o+d(v);}
 M move(V a){return {p(a),x,y,z};}
 M roll(F a){return {o,x*cosf(a)+y*sinf(a),y*cosf(a)-x*sinf(a),z};}
 M yaw(F a){return {o,x*cosf(a)-z*sinf(a),y,z*cosf(a)+x*sinf(a)};}
 M pitch(F a){return {o,x,y*cosf(a)+z*sinf(a),z*cosf(a)-y*sinf(a)};}
};
M look(V p,V t){V z=(t-p).unit(),x=(abs(z.y)>.98?Z:Y).cross(z).unit();return {p,x,z.cross(x),z};}
struct Tri{V a,b,c,col,n;};
vector<Tri> mesh;
M m,cam;
F zoom=.98,T; int W,H;
void tri(V a,V b,V c,V col){mesh.push_back({m.p(a),m.p(b),m.p(c),col,m.d((b-a).cross(c-a).unit())});}
void quad(V a,V b,V c,V d,V col){tri(a,b,c,col);tri(a,c,d,col);}
void box(V p,V w,V col){
 V a=X*w.x*.5,b=Y*w.y*.5,c=Z*w.z*.5;
 for(int i=0;i<3;i++){for(int h:{-1,1}){V q=p+c*h;quad(q-a-b,q+a-b,q+a+b,q-a+b,col);}swap(a,b);swap(b,c);}
}
void tube(V p,V q,F r,F t,V col,int n=9){
 M old=m;M l=look(p,q);m={old.o,old.d(l.x),old.d(l.y),old.d(l.z)};
 m.o=old.p(p);V u=Z*sqrtf((q-p).dot(q-p)),a=X;
 for(int i=1;i<=n;i++){F f=2*pi*i/n;V b{cosf(f),sinf(f)};quad(a*r,b*r,u+b*t,u+a*t,col);tri({},a*r,b*r,col);tri(u,u+b*t,u+a*t,col);a=b;}m=old;
}
void ball(V p,V r,V col,int n=12){
 auto v=[&](F a,F b){return p+V{r.x*cosf(a)*cosf(b),r.y*sinf(b),r.z*sinf(a)*cosf(b)};};
 int k=n/2;
 for(int j=0;j<k;j++){F b=pi*(F(j)/k-.5),d=b+pi/k;V a=v(0,b),e=v(0,d);
 for(int i=1;i<=n;i++){F f=i*2*pi/n;V h=v(f,b),g=v(f,d);quad(a,h,g,e,col);a=h;e=g;}}
}
const int L=1536;
F shadow[L*L],sc;V origin,light=V{-.58,1,.45}.unit(),lx=Y.cross(light).unit(),ly=light.cross(lx);
vector<F> depth;vector<V> frame;
V sun(V p){p=p-origin;return {L*.5f+sc*p.dot(lx),L*.5f+sc*p.dot(ly),p.dot(light)};}
F shade(V p){
 V q=sun(p);int x=q.x,y=q.y;if(x<1||y<1||x>=L-2||y>=L-2)return 1;
 int j=x+y*L;F z=q.z+.047f;return 1-.115f*((shadow[j]>z)+(shadow[j+1]>z)+(shadow[j+L]>z)+(shadow[j+L+1]>z));
}
V project(V p){p=p-cam.o;F d=1/p.dot(cam.z);return {W*(.5f+zoom*p.dot(cam.x)*d),H*.5f-W*zoom*p.dot(cam.y)*d,d};}
unsigned hash2(int x,int y){unsigned a=unsigned(x)*1597334677u+unsigned(y)*3812015801u;a=(a^(a>>16))*2246822519u;return a^(a>>13);}
F noise(F x,F y){int a=floorf(x),b=floorf(y);F h=s(x-a),k=s(y-b);auto r=[](int a,int b){return (hash2(a,b)&255)/255.f;};return (r(a,b)*(1-h)+r(a+1,b)*h)*(1-k)+(r(a,b+1)*(1-h)+r(a+1,b+1)*h)*k;}
V haze{255,217,165};
V ray(int x,int y){return cam.z+cam.x*((x-W*.5f)/(W*zoom))-cam.y*((y-H*.5f)/(W*zoom));}
template<bool sh>void draw(const Tri&t){
 auto proj=[](V p){return sh?sun(p):project(p);};
 V a=proj(t.a),b=proj(t.b),c=proj(t.c);
 if(!sh&&min({a.z,b.z,c.z})<=0){
 V arr[]={t.a,t.b,t.c,t.a},out[5];int n=0;
 for(int i=0;i<3;i++){F u=(arr[i]-cam.o).dot(cam.z)-.05f,v=(arr[i+1]-cam.o).dot(cam.z)-.05f;
 if(u>=0)out[n++]=arr[i];if((u>=0)!=(v>=0))out[n++]=mix(arr[i],arr[i+1],u/(u-v));}
 for(int i=2;i<n;i++)draw<false>({out[0],out[i-1],out[i],t.col,t.n});return;}
 int w=sh?L:W,h=sh?L:H;
 int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(w-1,int(max({a.x,b.x,c.x}))),y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(h-1,int(max({a.y,b.y,c.y})));
 if(x1<x0||y1<y0)return;
 b=b-a;c=c-a;F det=b.x*c.y-c.x*b.y;if(abs(det)<.00001)return;
 F du=c.y/det,dv=-b.y/det;
 V n=t.n;if(n.dot(cam.o-t.a)<0)n=n*-1;
 F diff=max(0.f,n.dot(light)),rim=powf(1-abs(n.dot(cam.z)),4);
 V color=t.col*(.64f+.47f*diff+.08f*n.y)+V{8,6,9}+V{19,14,10}*rim;
 if(t.col.x>300)color=t.col;
 F *buf=sh?shadow:depth.data();
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 F u=(x-a.x)*du-(y-a.y)*c.x/det,v=(x-a.x)*dv+(y-a.y)*b.x/det;
 if(u<-.00001||v<-.00001||u+v>1.00001)continue;
 int j=y*w+x;F z=a.z+b.z*u+c.z*v;if(z<=buf[j])continue;buf[j]=z;
 if(!sh){F d=1/z;V p=cam.o+ray(x,y)*d;F k=t.col.x>300?1:shade(p);
 frame[j]=mix(color*k+V{4,9,20}*(1-k),haze,sat((d-5)*.0085f));}
 }}
void raster(){
 fill(shadow,shadow+L*L,-1000);for(auto&t:mesh)draw<true>(t);
 fill(depth.begin(),depth.end(),0);for(auto&t:mesh)draw<false>(t);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int j=y*W+x;V r=ray(x,y);F d=-cam.o.y/r.y;
 if(d>0&&d<160){
 if(depth[j]>1/d)continue;V p=cam.o+r*d;F a=p.x,b=p.z;
 F g=.72+.25*noise(a*.37,b*.39)+.16*noise(a*2,b*2)+.10*noise(a*14,b*14);
 V col=mix(V{245,127,53},V{144,90,64},1-s((abs(a)-1.45)*2))*g;
 frame[j]=mix(col*shade(p),haze,sat((d-8)*.0085));}
 else if(!depth[j]){r=r.unit();F h=sat(r.y);V col=mix(haze,V{64,161,202},s(h*1.65));
 F cloud=noise(r.x*5,r.y*23+r.z*8)*.65+noise(r.x*14,r.y*48)*.35;
 frame[j]=mix(col,white,s((cloud-.52)*4)*.57)+V{55,42,20}*powf(max(0.f,r.dot(light)),9);}
 }}
mt19937 gen;F rnd(){return (gen()%10000)/10000.f;}
void desert(F center){
 m={};
 for(int i=int(center)-91;i<center+92;i++){
 gen.seed(7227+i);for(int h:{-1,1}){
 F x=h*.82f;box({x,.25f,F(i)},{.14,.19,1.001},rgb(0x795547));box({x,.362f,F(i)},{.19,.052,1.001},rgb(0xb6bfc2));
 if(abs(i-center)<30)box({x,.148f,F(i)},{.42,.07,.32},ink);
 if(i%8==0){
 V p{h*(5.5f+rnd()*6),0,F(i)};F k=.65+rnd();V green=rgb(0x708542);
 tube(p,p+Y*(2*k),.21,.15,green);for(int j:{-1,1}){V q=p+Y*((1+j*.18)*k),a=q+X*(j*.45)+Y*.22;tube(q,a,.12,.12,green);tube(a,a+Y*(.6*k),.12,.08,green);}
 }
 if(i%3==0){V p{h*(2+rnd()*13),0,F(i)};ball(p,{.25,.18,.35},rgb(0xa35b41),6);for(int j=0;j<6;j++)tube(p,p+V{rnd()-.5f,rnd()*.6f,rnd()-.5f},.048,0,gold,3);}
 }
 box({0,.078f,F(i)},{2.76,.15,.39},rgb(0x5c3627));
 if(i%14==0){V p{-4,0,F(i)};tube(p,p+Y*5,.12,.083,rgb(0x633d31));box(p+Y*4.7,{2,.14,.14},ink);
 for(int h:{-1,1}){V q=p+Y*4.95+X*(h*.8);tube(q-Y*.3,q,.09,.08,ink);for(int j=0;j<8;j++){auto a=[&](int l){return q+Z*(l*1.75)-Y*(.58*sinf(l*pi/8));};tube(a(j),a(j+1),.018,.018,ink,4);}}}
 }
 for(int i=-45;i<=45;i++)for(int h:{-1,1}){
 gen.seed(113*i+h+5524);V p{h*(18+35*rnd()),0,i*4.f};F k=3+14*rnd(),w=k*(.33+.49*rnd());V col=rgb(0xbc4d2b)*(.79+.3*rnd());
 tube(p,p+Y*(k*.46),w,w*.53,col,8);for(int j=0;j<5;j++)tube(p+Y*(k*(.46+j*.1)),p+Y*(k*(.56+j*.1)),w*(.53-j*.036),w*(.49-j*.036),col*(j==3?1.38:1.03),8);
 }
}
void loco(M root,F travel){
 m=root;
 auto B=[](F y,F z,F w,F h,F l,V c){box({0,y,z},{w,h,l},c);};
 B(1,-6,2.76,.51,12,ink);B(2.39,-7.2,2.63,2.55,9.45,rgb(0x354450));
 B(3.72,-7.22,2.74,.18,9.5,ink);B(2.12,-1.46,2.75,2.04,2.96,red);B(3.2,-2.09,2.68,1.3,2.24,red);B(3.91,-2.12,2.85,.16,2.52,rgb(0xb81b20));
 B(1.1,.1,2.94,.32,.34,red);B(1.42,.07,2.8,.12,.18,gold);
 B(2.96,-.38,2.8,.12,.96,rgb(0xbb2220));B(2,.062,2.02,.59,.12,ink);
 for(int j=-2;j<=2;j++)B(2+j*.105,.14,1.9,.035,.045,rgb(0x85949a));
 for(int h:{-1,1}){
 auto side=[&](F x,F y,F z,F w,F a,F b,V c){box({x*h,y,z},{w,a,b},c);};
 side(.66,3.41,-.946,1.07,.69,.1,ink);side(.66,3.48,-.88,.96,.44,.05,rgb(0x31505d));
 side(1.35,3.36,-1.83,.07,.62,1.3,ink);side(1.4,3.42,-1.83,.03,.46,1.17,rgb(0x314855));
 side(1.33,2.19,-7.5,.05,.73,8.85,red);side(1.34,1.71,-7.5,.05,.12,8.86,gold);
 side(1.333,3.19,-7.68,.05,.7,8.1,ink);
 for(int j=0;j<5;j++)side(1.37,2.94+.12*j,-7.67,.04,.034,8,rgb(0x697277));
 for(int j=0;j<4;j++){m=root.move({1.38f*h,2.18f,-4.5f-.48f*j}).pitch(.46);box({},{.05,.68,.22},white);}m=root;
 for(int j=0;j<3;j++)side(1.38,2.17+j*.17,-9,.05,.067,4.6,white);
 for(F z:{-1.35f,-2.29f,-3.23f,-8.8f,-9.74f,-10.68f}){
 V p{h*.78f,.85f,z};tube(p,p+X*(h*.42),.466,.466,ink,16);p=p+X*(h*.43);tube(p,p+X*(h*.05),.31,.31,rgb(0x66727b),14);
 m=root.move(p+X*(h*.06)).pitch(travel*2.14f);box({},{.05,.51,.09},ink);m=root;}
 V p{1.15f*h,2.56,.06};tube(p,p+Z*.12,.21,.21,ink,16);tube(p+Z*.12,p+Z*.16,.158,.158,{360,272,144},16);
 for(int j=0;j<4;j++){m=root.move({h*(.35f+.32f*j),.69,.18}).roll(-.43);box({},{.17,.48,.13},gold);}m=root;
 }
 B(.62,.1,2.95,.59,.12,ink);
 for(int j=0;j<3;j++){V p{0,3.84f,-5.f-j*2.4f};tube(p,p+Y*.12,.91,.91,ink,20);for(int i=0;i<6;i++){m=root.move(p+Y*.13).yaw(i*pi/6);box({},{1.7,.04,.08},rgb(0x59616a));}m=root;}
}
void dog(){
 m=M{{.83,.4,0}}.yaw(-.64);V fur=rgb(0x58372b),tan=rgb(0xd18a51);
 ball({-.45,.23,-.23},{.55,.222,.24},fur,18);
 for(int h:{-1,1}){ball({h*.23f,.079,.18},{.105,.082,.27},tan);ball({h*.23f,.076,.345},{.106,.076,.121},white);}
 tube({0,.23,-.26},{0,.24,-.16},.229,.225,rgb(0x00a3aa));
 m=m.move({0,.28f+.012f*sinf(T*5),.04}).roll(.17);ball({},{.31,.265,.248},fur,22);
 for(int h:{-1,1}){M q=m;m=m.move({h*.28f,.01,.01}).roll(.35*h);ball({0,-.072,0},{.121,.26,.094},rgb(0x2b1b1a));m=q;ball({h*.135f,.059,.213},{.066,.032,.03},tan);ball({h*.136f,-.004,.222},{.064,.012,.022},ink);}
 ball({0,-.094,.219},{.165,.119,.137},tan);ball({0,-.055,.346},{.079,.052,.054},ink);
}
void mouth(V p,V dir,F k,V c,int type){
 M save=m,l=look({},dir);m={m.p(p),m.d(l.x),m.d(l.y),m.d(l.z)};m.x=m.x*k;m.y=m.y*k;m.z=m.z*k;
 tube({},Z*.53,.21,.32,c,14);tube(Z*.53,Z*.94,.32,.67,c,18);tube(Z*.94,Z*1.03,.705,.705,c*1.38,18);tube(Z*1.03,Z*1.05,.627,.615,rgb(0x210f20),18);
 ball(Z*1.05,{.32,.31,.062},type==1?rgb(0x17c8de):rgb(0xe64319));
 ball(Z*1.112,{.106,.211,.031},ink);
 for(int i=0;i<16;i++){F f=i*pi/8;V a{cosf(f),sinf(f)};tube(a*.55+Z*1.06,a*(.347+.08*sinf(i*31+T*9))+Z*1.22,.088,.006,white,5);}
 m=save;
}
void beast(M base,int type,F phase,F reach,F gain){
 m=base;V c=rgb(type==0?0xc16a28:type==1?0x142958:0x562337),accent=type==0?gold:type==1?rgb(0x12bacd):rgb(0xf06b35);
 F r=type==0?.119:.165;
 V hip{0,3.54f-gain*1.63f,0},chest=hip+V{.17f*sinf(phase),2.05f-.55f*gain,.24f+gain*.65f};
 tube(hip,chest,.23,.48,c);ball(hip,{.48,.34,.33},c);ball(chest,{.87,.51,.48},c);
 for(int i=0;i<6;i++){V p=mix(hip,chest,.35+i*.1);ball(p,{.4f+.057f*i,.101,.45},i==4?accent:c*1.28,10);}
 for(int h:{-1,1}){
 F a=phase+h*1.57;V foot{h*(.77f+gain*.62f),.14f+.45f*max(0.f,sinf(a))*(1-gain),cosf(a)*(.58f-.38f*gain)};
 V knee=mix(foot,hip,.51)+V{h*(.45f+1.41f*gain),.09,.67f+.22f*cosf(a)};
 V shoulder=chest+X*(h*.76);V elbow=shoulder+V{h*(1.08f+.53f*cosf(a)), -1.65f+reach*1.84f,-.49f*cosf(a)+reach*.91f};
 V palm=elbow+V{h*(.35f+.62f*sinf(a)),-1.97f+reach*(3.38f+.43f*cosf(a)),.64f+reach*.51f};
 auto bone=[&](V a,V b,F k){tube(a,b,k*1.25,k*.59,c);ball(a,{k*1.37f,k*1.37f,k*1.37f},c);tube(mix(a,b,.18),mix(a,b,.25),k*1.17,k*1.1,accent);};
 bone(hip+X*(h*.29),knee,r*1.29);bone(knee,foot,r);ball(foot+Z*.15,{.205,.154,.43},c);
 bone(shoulder,elbow,r);bone(elbow,palm,r*.86);ball(palm,{.27,.32,.21},c);
 for(int j=-2;j<=2;j++){V q=palm+V{j*.19f,-.45f+.055f*abs(j),.14};tube(palm+X*(j*.078),q,.086,.046,c,6);tube(q,q+V{-.071f*h,-.19,.18},.057,.006,white,6);}
 }
 V neck=chest+Y*1.13;tube(chest,neck,.23,.17,c);
 m=base.move(neck).roll(.18*sinf(phase)).yaw(.29*cosf(phase*.71));
 ball({},{.74,.82,.61},c);
 int count=type==0?3:type==1?4:9;
 for(int j=0;j<count;j++){F f=j*2*pi/count+.24f*T*(type==2);V a{cosf(f),sinf(f),0};mouth(a*(type==2?.94:.68),a+Z*(.37+.27*(j%2)),type==2?.87:.94,c,type);}
 mouth(Z*.16,Z,type==0?.79:1.28,c,type);
}
void setup(int f){
 T=f/30.f;gen.seed(22);mesh.clear();
 F t=T;int type=f<288?0:f<591?1:2;
 F z=type==0?min(13.f,(t-7.78f)*11-11):type==1?-2-12*max(0.f,15.28f-t)-6*powf(sat(16.28f-t),2):min(0.f,(t-24.6f)*17)-7;
 M train{{0,0,z}},mon{{0,.38f,type==0?-11.f:type==1?z-4.8f:-7.f}};
 F reach=.08,gain=0,phase=5*t;
 if(type==0){
 F q=s((t-2.28)*.8);mon.o.y+=13*(1-q);mon.o.x=3*(1-q);mon=mon.yaw(3.05+.37*sin(t*4));reach=.42+.33*sin(5*t);
 if(t>7.78){F d=t-7.78;mon.o.z=z+1.4;mon.o.x=5*d;mon.o.y+=max(0.f,6*d-5*d*d);mon=mon.pitch(4*d).roll(1.8*d);}
 }else if(type==1){
 F u=s((t-10.68)/2.08);mon.o.z+=max(0.f,12.76f-t)*12+1.8f*(1-u);mon.o.y+=3.61*u+6*sin(pi*u);mon=mon.yaw((1-u)*pi+1.16*sin((t-12.71)*2.7));gain=s((t-12.34)*3)*(.72+.26*cos(7*t));reach=.43+.44*sin(t*5);
 }else{
 mon.o.y+=max(0.f,(22.24f-t)*12);mon=mon.yaw(pi*(1-s((t-24.6)*.96))+.25*sin(4*t));reach=.48+.4*sin(6*t);
 F u=s((t-24.56)*.89);train.o=V{u*5,u*1.45f,z+u*2.85f};train=train.yaw(u*1.41).roll(u*1.59).pitch(-.54*sin(pi*u));
 if(t>25.6)train.o.y-=.19*s((t-25.6)*3);
 }
 auto shot=[&](V eye,V aim,F lens=1,F roll=0){cam=look(eye,aim).roll(roll);zoom=lens;origin=aim;sc=L/36.f;};
 auto orbit=[&](V p,F angle,F dist,F h,F tilt=0){shot(p+V{dist*sinf(angle),h,dist*cosf(angle)},p,1,tilt);};
 V dogpos{.83,.62,0},p=mon.o+Y*3.9f,front=train.o;
 if(f<57){F a=s(t/.65);shot(mix({.51,1.12,1.28},{-.26,.85,3.3},a)+Z*(t*.4),mix(dogpos,{0,1.57,-11},a),1.13);sc=125;}
 else if(f<89){F a=s((t-1.9)*1.07);shot({5,3,-4},mix({0,11,-11},p,a),.87,-.13);}
 else if(f<148){F a=(t-2.9667)/1.967;orbit(p,1.3+2.37*a,9+6*a,4+3*sin(pi*a),.13*sin(5*a));}
 else if(f<247){F a=(t-4.93)/3.3;V q=mix(mon.o,front,.29+.2*a)+Y*3.26;orbit(q,0.22+1.75*a,13+19*(1-a)*(1-a),1.6+3*a,-.08*sin(a*6));}
 else if(f<288){F a=s((t-8.23)*.9);shot({4+5*a,7+5*a,z+12},front-Z*4+Y*1.4,1);}
 else if(f<325){F a=s((t-9.6)*.91);orbit(p,.36+1.63*a,19-12*a,6-5*a,.14);}
 else if(f<374){F a=(t-10.83)/1.63;orbit(mix(p,front+Y*3,.38*a),2.55+2.05*a,8+9*a,-1+5*a,-.18*sin(pi*a));}
 else if(f<467){F a=(t-12.46)/3.1;orbit(front+V{0,5.76,-5},-1.68+3.6*a,13-2*sin(pi*a),2+2*sin(6*a),.125*sin(7*a));}
 else if(f<495){F a=s((t-15.56)*1.3);orbit(front+V{0,5,-5},1.94+.75*a,26-14*a,4-1*a,-.12);}
 else if(f<591){F a=s((t-16.5)*1.08),b=s((t-17.52)*.54);shot(mix(front+V{10,6,3},mix({3,1,7},{.31,.74,1.65},b),a),mix(front+V{0,5,-3},mix({.4,3.54,-2},dogpos,b),a),.91);}
 else if(f<634){F a=s((t-19.7)*2);shot(mix({.51,1.12,1.28},{-.28,.83,3.6},a),mix(dogpos,{0,1.51,-10},a),1.14);sc=116;}
 else if(f<677){F a=s((t-21.13)*.81);orbit(p,1.75+.96*a,10+2*a,-3+4*a,-.12);}
 else if(f<714){F a=s((t-22.56)*.88);shot(front+V{4.4f,2.4f,12-19*a},front+V{0,2,-2}+Z*(a*9),.83,.07);}
 else if(f<746){F a=(t-23.8)/1.07;orbit(p,3.6-1.63*a,7+7*a,1.4,.09);}
 else if(f<788){F a=(t-24.86)/1.4;orbit({0,3,-6},1.84-1.68*a,18+4*sin(a*pi),9+3*sin(a*pi),.14*sin(6*a));}
 else {F a=s((t-26.26)*.86);orbit(p+Y*.56,-.69+.76*a,14-6*a,2.8-1.75*a,-.08);}
 F kick=expf(-6*abs(t-(type==0?7.8f:type==1?16.1f:24.64f)));cam.o.y+=kick*.18*sinf(81*t);
 desert(cam.o.z);loco(train,z);if(f<247||f>=288)dog();if((type==1||(type==2&&f>=634)||(type==0&&f>=57))&&!(type==0&&f>246))beast(mon,type,phase,reach,gain);
}
void hud(int f){
 F u=W/720.f;
 auto line=[&](F x,F y,F a,F b,F r,V c){F dx=a-x,dy=b-y;for(int j=max(0,int((min(y,b)-r)*u));j<=min(H-1,int((max(y,b)+r)*u));j++)for(int i=max(0,int((min(x,a)-r)*u));i<=min(W-1,int((max(x,a)+r)*u));i++){F p=i/u-x,q=j/u-y,h=sat((p*dx+q*dy)/(dx*dx+dy*dy+.001));if(hypotf(p-dx*h,q-dy*h)<=r)frame[j*W+i]=c;}};
 for(int i=0;i<3;i++){F x=109+i*251;V c=rgb(i==0?0xa3521b:i==1?0x132957:0x501b28);
 line(x,107,x,107,68,ink);line(x,107,x,107,64,white);line(x,107,x,107,59,rgb(0xffcf87));
 line(x,90,x,126,10,c);
 for(int h:{-1,1}){line(x,125,x+h*21,149,5,c);line(x,105,x+h*31,132,5,c);}
 for(int j=0;j<3+2*i;j++){F a=2*pi*j/(3+2*i);F p=x+21*cos(a),q=85+18*sin(a);line(x,84,p,q,10,c);line(p,q,p,q,9,ink);line(p,q,p,q,4,gold);}
 if(f>=(i==0?253:i==1?529:792)){for(int h:{0,1}){V col=h?(i?V{56,246,94}:red):ink;F r=h?12:17;if(!i){line(x-43,64,x+43,151,r,col);line(x+43,64,x-43,151,r,col);}else{line(x-49,108,x-15,146,r,col);line(x-15,146,x+53,62,r,col);}}}
 }}
int main(int argc,char**argv){
 W=atoi(argv[3]);H=W*16/9;depth.resize(W*H);frame.resize(W*H);vector<unsigned char> out(3*W*H);
 for(int f=atoi(argv[1]);f<atoi(argv[2]);f+=argc>4?atoi(argv[4]):1){
 setup(f);raster();hud(f);
 for(int j=0;j<W*H;j++){F x=F(j%W)/W-.5,y=F(j/W)/H-.5;V c=frame[j]*(1.075-.29*(x*x+y*y))-V{6,6,5};int k=j*3;for(F v:{c.x,c.y,c.z})out[k++]=clamp(v,0.f,255.f);}
 fwrite(out.data(),1,out.size(),stdout);
 }}
