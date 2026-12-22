#version 300 es
// OPEN ROAD: a ray-marched desert road with boxy 4x4s. One shader, many cameras.
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 uRes, uOff; uniform vec3 uRo, uTa, uUp; uniform float uFov, uCurve, uHalf, uDune, uHaze, uSeed; uniform vec3 uSun; uniform vec2 uJit;
uniform int uN; uniform vec4 uCar[12]; uniform vec3 uCol[12]; uniform sampler2D uPaint; uniform vec4 uPaintBox; uniform int uLanes;
out vec4 o;
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float roadX(float z){return uCurve*(sin(z*.018+.6)*16.+sin(z*.0071)*22.-sin(.6)*16.);}
float dune(vec2 p){ // long crests with a soft windward side and a sharp lee
  p+=uSeed*37.; vec2 q=p*.021; q.x+=.9*fbm(q*.9+3.1); q.y+=.5*fbm(q*1.3+7.7);
  float a=fract(q.x*1.05+q.y*.32), r=a<.72?smoothstep(0.,.72,a):1.-smoothstep(.72,1.,a);
  float b=fract(q.x*2.1-q.y*.7+.4), r2=b<.7?smoothstep(0.,.7,b):1.-smoothstep(.7,1.,b);
  return (r*7.5*(.45+.9*fbm(q*.55+1.))+r2*1.7);}
float terr(vec2 p){float d=abs(p.x-roadX(p.y))-uHalf; float k=smoothstep(1.2,30.,d);
  return uDune*dune(p)*k + .22*smoothstep(-.1,2.2,d) - .12*smoothstep(.6,-.4,d) + .10*fbm(p*.5)*smoothstep(0.,2.,d);}
float rb(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float cyx(vec3 p,float r,float h){vec2 d=abs(vec2(length(p.yz),p.x))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
// material: 1 paint 2 glass 3 tyre 4 black trim 5 steel 6 headlamp 7 rack box 8 tail 9 roof white
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
int gj;
vec2 car(vec3 p){
  vec3 s=vec3(abs(p.x),p.yz);
  float low=rb(p-vec3(0,.92,0),vec3(.90,.33,2.18),.09);
  float bon=rb(p-vec3(0,1.18,1.45),vec3(.80,.13,.74),.08); low=min(low,bon);
  for(int i=0;i<2;i++){float z=i==0?1.36:-1.34; low=max(low,-cyx(s-vec3(.92,.47,z),.55,.42));}
  vec2 r=vec2(low,1.);
  for(int i=0;i<2;i++){float z=i==0?1.36:-1.34; float fl=max(max(cyx(s-vec3(.90,.47,z),.63,.13),-cyx(s-vec3(.9,.47,z),.545,.5)),.42-p.y); r=U(r,vec2(fl-.012,4.));}
  float tw=1.+.16*(p.y-1.25); vec3 c=vec3(p.x*tw,p.y-1.60,p.z+.46-.16*(p.y-1.6)*sign(p.z+.4));
  float cab=rb(c,vec3(.83,.40,1.52),.10); r=U(r,vec2(cab,2.));
  float roof=rb(p-vec3(0,2.0,-.48),vec3(.77,.045,1.44),.04); r=U(r,vec2(roof,9.));
  float pil=1e3; pil=min(pil,rb(s-vec3(.775,1.62,.93-.36*(p.y-1.6)),vec3(.05,.40,.05),.02)); pil=min(pil,rb(s-vec3(.785,1.62,-.10),vec3(.045,.40,.05),.02)); pil=min(pil,rb(s-vec3(.785,1.62,-1.05),vec3(.045,.40,.06),.02)); pil=min(pil,rb(s-vec3(.77,1.62,-1.90),vec3(.06,.40,.08),.02)); r=U(r,vec2(pil,1.));
  for(int i=0;i<2;i++){vec3 w=s-vec3(.86,.44,i==0?1.36:-1.34); float t=cyx(w,.40,.13)-.035; t+=.012*step(.5,fract((atan(w.y,w.z)*4.77+uCar[gj].w)))*step(.36,length(w.yz)); r=U(r,vec2(t,3.));
    float hub=cyx(w-vec3(.10,0,0),.235,.075)-.01; hub=max(hub,-cyx(w-vec3(.19,0,0),.17,.04)); r=U(r,vec2(hub,5.));}
  r=U(r,vec2(rb(p-vec3(0,.66,2.30),vec3(.92,.13,.12),.04),4.)); r=U(r,vec2(rb(p-vec3(0,.66,-2.27),vec3(.92,.12,.09),.04),4.));
  float bar=min(length(vec2(s.x-.42,p.z-2.44))-.035,length(vec2(p.y-1.12,p.z-2.44))-.035); bar=max(bar,max(abs(p.y-.86)-.30,s.x-.46)); r=U(r,vec2(bar,4.));
  r=U(r,vec2(rb(p-vec3(0,1.0,2.17),vec3(.50,.13,.03),.02),4.));
  r=U(r,vec2(max(length(s.xy-vec2(.68,1.02))-.135,abs(p.z-2.19)-.04),6.)); r=U(r,vec2(rb(s-vec3(.80,1.05,-2.17),vec3(.07,.15,.03),.02),8.));
  vec3 sp=p-vec3(.12,1.22,-2.33); float st=cyx(sp.zyx,.37,.10)-.03; r=U(r,vec2(st,3.)); r=U(r,vec2(cyx(sp.zyx-vec3(-.1,0,0),.2,.05),5.));
  // roof rack: rails, crate, bags, spare fuel, light bar
  float rk=min(rb(s-vec3(.70,2.15,-.5),vec3(.025,.025,1.25),.02),rb(vec3(p.x,p.y-2.15,abs(p.z+.5)-1.25),vec3(.72,.025,.025),.02)); rk=min(rk,rb(vec3(p.x,p.y-2.10,mod(p.z+.5,.42)-.21),vec3(.70,.015,.02),.01)+max(0.,abs(p.z+.5)-1.2)); r=U(r,vec2(rk,4.));
  r=U(r,vec2(rb(p-vec3(-.26,2.27,-.95),vec3(.36,.15,.52),.04),7.)); r=U(r,vec2(rb(p-vec3(.38,2.25,-.62),vec3(.17,.13,.40),.10),5.)); r=U(r,vec2(rb(p-vec3(.05,2.21,.18),vec3(.55,.09,.26),.08),4.));
  r=U(r,vec2(rb(p-vec3(0,2.14,.86),vec3(.52,.055,.045),.02),6.));
  r=U(r,vec2(rb(s-vec3(1.02,1.34,.78),vec3(.10,.10,.05),.03),4.));
  return r;}
vec3 loc(vec3 p,vec4 c){vec3 q=p-vec3(c.x,-.10,c.y);float s=sin(c.z),k=cos(c.z);return vec3(k*q.x-s*q.z,q.y,s*q.x+k*q.z);}
int gi;
vec2 map(vec3 p){vec2 r=vec2((p.y-terr(p.xz))*.62,0.);
  for(int i=0;i<uN;i++){vec3 q=loc(p,uCar[i]);float b=length(q-vec3(0,1.1,0))-3.1; if(b>.6){if(b<r.x)r=vec2(b,1.);}else{gj=i;vec2 c=car(q);c.x*=.92;if(c.x<r.x){r=c;gi=i;}}} return r;}
vec3 nrm(vec3 p,float e){vec2 k=vec2(1,-1)*e;return normalize(k.xyy*map(p+k.xyy).x+k.yyx*map(p+k.yyx).x+k.yxy*map(p+k.yxy).x+k.xxx*map(p+k.xxx).x);}
float shd(vec3 p,vec3 l){float r=1.,t=.06;for(int i=0;i<64;i++){float h=map(p+l*t).x;r=min(r,9.*h/t);t+=clamp(h,.05,3.);if(r<.01||t>90.)break;}r=clamp(r,0.,1.);return r*r*(3.-2.*r);}
float ao(vec3 p,vec3 n){float s=0.,k=1.;for(int i=0;i<5;i++){float h=.03+.16*float(i);s+=(h-map(p+n*h).x)*k;k*=.72;}return clamp(1.-1.25*s,0.,1.);}
vec3 sky(vec3 d){float y=max(d.y,0.);vec3 c=mix(vec3(1.,.80,.56),vec3(.30,.60,.74),smoothstep(0.,.20,y));c=mix(c,vec3(.05,.27,.47),smoothstep(.14,.75,y));
  float s=max(dot(d,uSun),0.);c+=vec3(1.,.62,.28)*(.35*pow(s,7.)+.8*pow(s,120.))+vec3(1.,.9,.7)*6.*smoothstep(.9994,.9998,s);
  float az=atan(d.x,d.z);float m=.030+.075*fbm(vec2(az*5.+9.,1.))+.030*fbm(vec2(az*19.,4.)); float m2=.012+.055*fbm(vec2(az*7.+31.,6.))+.018*fbm(vec2(az*31.,2.));
  c=mix(c,vec3(.80,.60,.50),smoothstep(.0025,-.0025,d.y-m)*.75); c=mix(c,vec3(.66,.42,.34),smoothstep(.0025,-.0025,d.y-m2)*.85); return c;}
vec3 render(vec2 fc){
  vec2 uv=(2.*fc-uRes)/uRes.y; vec3 w=normalize(uTa-uRo),u=normalize(cross(uUp,w)),v=cross(w,u); u=-u; u=-u;
  vec3 rd=normalize(uv.x*u+uv.y*v+w/tan(uFov*.5)); float t=.5,m=-1.; int id=0;
  if(uRo.y>14.&&rd.y<0.) t=max(.5,(uRo.y-13.)/-rd.y);
  for(int i=0;i<260;i++){vec3 p=uRo+rd*t;vec2 h=map(p);if(h.x<.0006*t){m=h.y;id=gi;break;}t+=h.x;if(t>620.)break;}
  vec3 sk=sky(rd); if(m<-.5)return sk;
  vec3 p=uRo+rd*t; vec3 n=nrm(p,.0009*t+.0008); vec3 al=vec3(.5); float rough=1.,spec=.0,fres=0.; vec3 em=vec3(0);
  if(m<.5){ float d=p.x-roadX(p.z),ad=abs(d); float sand=smoothstep(uHalf-.35,uHalf+.25,ad+.75*(fbm(p.xz*.55)-.45)+.25*(ns(p.xz*3.)-.5));
    float fade=exp(-t*.012); float rip=sin(p.x*7.+p.z*2.4+3.*fbm(p.xz*.6)*2.)*.5+.5; float far=smoothstep(3.,14.,ad-uHalf);
    vec3 sc=mix(vec3(.70,.27,.125),vec3(.84,.40,.21),fbm(p.xz*.05+4.)); sc*=.90+.14*ns(p.xz*9.)*fade+.10*rip*fade; n=normalize(n+vec3(.20*(rip-.5),0.,.07*(rip-.5))*fade*sand);
    vec3 rc=vec3(.150,.140,.136)*(.80+.34*fbm(p.xz*1.7)+.22*h21(floor(p.xz*26.))*fade); rc*=.86+.16*smoothstep(.0,.5,abs(fract(ad/1.75)-.5)); rc=mix(rc,vec3(.42,.27,.16),.55*smoothstep(uHalf-1.3,uHalf-.1,ad)*fbm(p.xz*.8+2.));
    float ln=0.; ln=max(ln,smoothstep(.09,.05,abs(ad-(uHalf-.45))));
    if(uLanes==1){ln=max(ln,smoothstep(.10,.06,ad)*step(.42,fract(p.z/9.)));}
    if(uLanes==2){ln=max(ln,smoothstep(.10,.06,abs(ad-.0))*step(.5,fract(p.z/6.)));}
    float wear=smoothstep(.20,.62,fbm(p.xz*2.6+11.)+.25); rc=mix(rc,vec3(.86,.83,.76),ln*wear);
    vec2 q=vec2((d-uPaintBox.x)/uPaintBox.z+.5,(p.z-uPaintBox.y)/uPaintBox.w+.5); if(uPaintBox.z>0.&&all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))){vec4 tx=textureLod(uPaint,vec2(q.x,q.y),0.);rc=mix(rc,tx.rgb*.88,tx.a*mix(.80,1.,wear));}
    al=mix(rc,sc,sand); spec=.03*(1.-sand); }
  else { vec3 q=loc(p,uCar[id]); vec3 c=uCol[id];
    if(m<1.5){al=c; float st=step(abs(q.y-.86),.065)*step(abs(q.z),2.12); al=mix(al,vec3(.93,.90,.82),st); if(q.y>1.2&&q.z>.75&&abs(abs(q.x)-.30)<.10)al=vec3(.93,.90,.82); fres=.9;spec=.7; float gap=min(abs(q.z-.86),min(abs(q.z+.10),abs(q.z+1.05))); if(abs(q.x)>.86&&q.y>.62)al*=mix(.35,1.,smoothstep(.006,.016,gap)); al=mix(al,vec3(.72,.47,.27),.42*smoothstep(.95,.45,q.y)); 
      if(abs(q.x)>.88&&length(vec2(q.z-.36,q.y-.90))<.29){al=vec3(.95,.93,.87);} }
    else if(m<2.5){al=vec3(.020,.028,.034);fres=1.5;spec=1.;}
    else if(m<3.5){al=vec3(.030,.028,.027)+.05*step(length(q.yz-vec2(.44,q.z>0.?1.36:-1.34)),.30);al=mix(al,vec3(.5,.33,.2),.18);}
    else if(m<4.5){al=vec3(.045,.046,.048);spec=.25;fres=.15;if(q.z>2.2&&abs(q.x)<.27&&abs(q.y-.66)<.075)al=vec3(.90,.80,.35);}
    else if(m<5.5){al=vec3(.62,.60,.55);spec=.5;fres=.3;}
    else if(m<6.5){al=vec3(.95,.92,.80);em=vec3(1.,.86,.55)*.55;spec=.6;}
    else if(m<7.5){al=vec3(.30,.36,.22);} else if(m<8.5){al=vec3(.65,.05,.03);em=vec3(.5,.04,.01);} else {al=vec3(.90,.87,.80);fres=.4;spec=.3;} }
  float df=max(dot(n,uSun),0.),sh=df>0.?shd(p+n*(.012+.0006*t),uSun):0.,oc=ao(p,n);
  vec3 lit=vec3(1.0,.64,.34)*3.5*df*sh; vec3 amb=mix(vec3(.60,.36,.22)*.48,vec3(.30,.50,.74)*.72,.5+.5*n.y)*oc; amb+=vec3(.9,.45,.2)*.22*max(0.,-n.y*.5+.5)*oc;
  vec3 col=al*(lit+amb); vec3 r=reflect(rd,n); float f=.04+.96*pow(1.-max(dot(-rd,n),0.),5.);
  if(fres>0.){vec3 rs=r.y>0.?sky(r):vec3(.30,.16,.085); col+=rs*(f*fres+.035*fres)*oc;} vec3 hv=normalize(uSun-rd); col+=spec*vec3(1.,.78,.5)*pow(max(dot(n,hv),0.),70.)*sh*3.2; col+=em;
  float hz=1.-exp(-pow(t*uHaze,1.35)); vec3 hc=mix(vec3(.90,.72,.55),vec3(1.,.70,.42),pow(max(dot(rd,uSun),0.),4.)); return mix(col,hc,hz);}
void main(){vec3 c=render(gl_FragCoord.xy+uOff+uJit);c*=.70;float L=dot(c,vec3(.3,.59,.11));c=max(mix(vec3(L),c,1.16),0.);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));o=vec4(c,1.);}
