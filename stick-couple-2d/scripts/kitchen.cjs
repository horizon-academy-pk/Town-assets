const {ink,white,clamp,mix,ease}=require('./stage.cjs')
const {sin,cos,PI,abs}=Math
function room(S,t,day=false){
 let {box,oval,glow,line,path,grad,group}=S
 box(-300,-400,1320,1900,0,grad(0,0,0,950,day?'#ffdeba':'#324163',day?'#ffdaaa':'#706687'))
 // Tiled backsplash with staggered seams
 for(let j=0;j<12;j++)for(let i=-2;i<10;i++)box(i*110-j%2*55,300+j*48,107,45,4,'#f5cab316',2,'#31284228')
 box(48,79,624,617,20,'#26243e',7)
 box(65,95,590,574,12,grad(0,95,0,665,...(day?['#46b5d8','#f1ebc0']:['#111d4c','#3a5195','#db7f93'])),4)
 if(!day){
  glow(494,249,180,'#95dbff99')
  for(let i=1;i<=46;i++)oval(86+(i*47)%540,123+(i*93)%360,1+i%3,1+i%3,'#b7e4ff')
  path('M525 186 A70 70 0 1 0 565 291 A73 73 0 0 1 525 186Z','#fff4cb')
 }else oval(490,248,61,61,'#fffbd8')
 for(let i=0;i<11;i++){
  let h=78+(i*87)%177,x=66+53*i
  box(x,665-h,56,h,1,'#29385e')
  for(let j=0;j<10;j++)if((i+j)%3&&j*17<h-24)box(x+10+j%2*23,676-h+j*17,11,13,1,j%3?'#ffcc80':'#8899d9')
 }
 for(let x of [173,544])box(x,92,16,580,0,'#27263e')
 box(59,365,603,17,2,'#27263e')
 box(22,660,676,40,7,'#a4807e',5)
 for(let x of [-196,627]){
  box(x,-50,288,545,9,'#21172a44')
  box(x,-74,283,543,9,'#34354a',5)
  box(x+12,-44,260,500,6,grad(0,-40,0,460,'#26536a','#42828a'),4)
  box(x+33,-33,220,455,4,null,4,'#18364b')
  box(x+(x<0?234:33),316,12,78,5,'#ffc279',3)
  box(x,469,280,9,3,'#ffcb78');glow(x+145,492,198,'#ffbc6666')
 }
 box(-200,740,1140,290,0,'#335467',5)
 for(let i=-1;i<6;i++){
  box(i*157,749,150,245,4,'#406e79',4)
  box(43+i*157,766,68,11,6,'#f5af78',3)
 }
 box(-200,709,1150,44,6,'#a36155',5);box(-200,711,1150,11,0,'#ffcd8d')
 for(let i=0;i<3;i++){
  let x=594+i*59,y=630-i%2*48
  box(x,y,50,75+i%2*48,9,['#ffb362','#f8e2bd','#eda689'][i],4);box(x-3,y-9,56,16,5,'#884643',4);oval(x+25,y+32,12,12,'#5b3444')
 }
 group(79,617,1,0,()=>{
  for(let i=-3;i<=3;i++)group(0,5,1,i*.41+.05*sin(i+t),()=>path('M0 0 Q-55 -69 0 -122 Q43 -77 0 0Z',i%2?'#508d71':'#79b66b',4))
  path('M-61 0 H61 L43 89 H-42Z','#ce705b',5);box(-66,-4,132,21,5,'#ffb263',4)
 })
 box(-250,837,1300,690,0,grad(0,837,0,1392,'#60404d','#ce8564'),4)
 for(let i=-4;i<=4;i++)line(`M${360+i*97} 839 L${360+i*279} 1440`,3,'#583645')
 for(let y of [876,936,1028,1160,1330])line('M-210 '+y+'h1170',3,'#583645')
 for(let x of [92,628]){
  line('M'+x+' -390 V117',7);glow(x,171,164,'#ffc46eaa');oval(x,175,32,34,'#fff2be',4)
  group(x,115,1,0,()=>{path('M-80 63 Q-59 0 -14 -4 L-12 -19 H12 L14 -4 Q61 0 80 63Z','#be5634',5);line('M-55 48 Q-48 27 -23 18',7,'#ffb569');box(-81,57,162,12,6,'#ffb961',4)})
 }
}
function counter(S){
 let {box,oval,path,line,grad}=S
 box(-600,866,2000,845,0,grad(0,866,0,1063,'#f8bb83','#d78258'),6)
 for(let i=1;i<55;i++){
  let x=(i*181)%1060-160,y=880+i*93%162
  line(`M${x} ${y} q${20+i%4*13} -4 ${40+i%5*17} 0`,2,'#8f462e49')
 }
 box(-660,1054,2050,57,0,'#a45540',6);box(-600,1059,2000,10,0,'#ffbf79')
 box(-660,1112,2000,500,0,'#355663',5)
 for(let x of [-494,10,514]){box(x,1131,480,290,12,'#447682',5);box(x+181,1160,118,20,9,'#faba75',5)}
}
function cherry(S,x,y,k=1,a=0){
 let {group,line,oval}=S
 group(x,y,k,a,()=>{line('M0 -12 Q1 -43 29 -48',5,'#3b4226');oval(0,0,23,22,'#e92743',4);oval(-7,-8,6,5,white)})
}
function cake(S,x,y,k=1,a=0,flavor='berry'){
 let {group,line,path,oval,box}=S
 group(x,y,k,a,()=>{
  let base=flavor==='chocolate'?'#68342e':'#ffbb63'
  path('M-89 -32 L36 -65 L90 -33 V40 L-89 48Z',base,5)
  path('M-88 1 L90 -6 V12 L-88 20Z','#c64e4a',3)
  path('M-89 -31 L36 -66 L91 -34 V-14 Q80 -4 64 -13 Q58 21 43 -11 Q16 -17 4 -6 Q-9 22 -22 -9 Q-37 -15 -52 -4 Q-77 9 -89 -5Z','#fff5dc',4)
  line('M-86 -30 L91 -34',3,'#d48778')
  for(let i=-1;i<2;i++)oval(19+i*28,-48,19,16,white,3)
  cherry(S,23,-72)
 })
}
module.exports={room,counter,cake,cherry}
