// Every shader in the game. COMMON holds the per-frame block, sky, fog, shadows and lighting that all of them share.
const GL_HEAD = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler3D; precision highp sampler2DArray; precision highp sampler2DArrayShadow;
`;
const FRAME = `
layout(std140) uniform Frame {
  mat4 VP; mat4 SM[3];
  vec4 E;      // eye, time
  vec4 CR, CU, CF;   // camera axes; w: tan x, tan y, 1 when night vision is wanted
  vec4 SUN;    // towards the sun, daylight 0..1
  vec4 SUNC;   // sunlight, dusk 0..1
  vec4 AMB;    // light from the sky, space 0..1
  vec4 TOP;    // zenith colour, exposure
  vec4 HAZE;   // horizon colour, fog density
  vec4 PL;     // radius, sea level, planet, altitude
  vec4 CLD;    // cloud cover, bottom, top, shadow strength
  vec4 CLC;    // cloud colour, scale
  vec4 ATM;    // glow of the atmosphere seen from space, strength
  vec4 HERO;   // feet of the astronaut, pulse ring
  vec4 SP;     // direction to the sun disc, angular radius
  vec4 RES;    // render size, 1/size
  vec4 SR;     // shadow cascade radii, shadows on
  vec4 FOC;    // centre of the shadow cascades, wind
  vec4 LP[4];  // lamps: position, reach
  vec4 LC[4];  // lamp colours
};
#define T E.w
#define PI 3.14159265
float sq(float x){return x*x;}
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
`;
const SKY = `
uniform sampler3D uNoise;
vec2 shell(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return vec2(-1.);h=sqrt(h);return vec2(-b-h,-b+h);}
float cloudCover(vec3 d){           // how cloudy the sky is in one direction from the planet's centre
  vec3 q=d*CLC.w+vec3(T*.0028,T*.0011,0.);
  float a=texture(uNoise,q*.42).r,b=texture(uNoise,q*1.55+.3).r;
  return smoothstep(1.-CLD.x,1.32-CLD.x,a*.68+b*.36);
}
float cloudShadow(vec3 p){
  if(CLD.w<=0.)return 1.;
  float r=length(p),s=max(dot(p/r,SUN.xyz),.22);
  return 1.-CLD.w*cloudCover(normalize(p+SUN.xyz*(PL.x+CLD.y-r)/s));
}
vec3 skyBase(vec3 d){              // the sky without the sun disc, clouds or stars
  vec3 up=normalize(E.xyz);
  float e=dot(d,up),s=max(dot(d,SUN.xyz),0.);
  vec3 c=mix(HAZE.rgb,TOP.rgb,1.-exp(-max(e,0.)*3.1));
  c=mix(c,HAZE.rgb*.82,sat(-e*3.));
  float g=pow(s,6.)*.32+pow(s,48.)*.55;
  c+=SUNC.rgb*mix(vec3(1.),HAZE.rgb/max(max(HAZE.r,HAZE.g),max(HAZE.b,.05)),.35)*g*.24*(1.-AMB.w);
  return c;
}
vec3 fogged(vec3 c,vec3 p){
  vec3 v=p-E.xyz;float d=length(v);vec3 r=v/d;
  float k=1.-exp(-pow(d*HAZE.w,1.45));
  vec3 up=normalize(p);
  c=mix(c,skyBase(normalize(r+up*max(0.,.04-dot(r,up)))),k);
  if(ATM.w>0.){                    // looking down through the whole atmosphere from outside
    float f=1./(max(dot(-r,up),0.)+.17);
    c=mix(c,ATM.rgb*sat(dot(up,SUN.xyz)*1.6+.28),sat(ATM.w*.06*f));
  }
  return c;
}
`;
const LIGHT = `
uniform sampler2DArrayShadow uShadow;
#ifndef TAPS
#define TAPS 6
#endif
float shadowAt(vec3 p,vec3 n,vec2 px){
  if(SR.w<=0.)return 1.;
  float d=distance(p,FOC.xyz);
  int c=d<SR.x*.86?0:d<SR.y*.9?1:2;
  if(c==2&&d>SR.z*.96)return 1.;
  float R=c==0?SR.x:c==1?SR.y:SR.z;
  float tx=2.*R/float(textureSize(uShadow,0).x);
  vec3 q=(SM[c]*vec4(p+n*tx*(1.2+2.2*(1.-sat(dot(n,SUN.xyz)))),1.)).xyz;
  float a=ign(px)*6.2831853,s=0.,w=(c==0?.035:c==1?.06:.11)/R;
  for(int i=0;i<TAPS;i++){
    float r=sqrt((float(i)+.5)/float(TAPS))*w,t=float(i)*2.39996+a;
    s+=texture(uShadow,vec4(q.xy+vec2(cos(t),sin(t))*r,float(c),q.z));
  }
  s/=float(TAPS);
  return mix(s,1.,c==2?smoothstep(.75,.96,d/SR.z):0.);
}
vec3 lamps(vec3 p,vec3 n){
  vec3 o=vec3(0.);
  for(int i=0;i<4;i++){if(LP[i].w<=0.)break;vec3 l=LP[i].xyz-p;float d=length(l);float f=sat(1.-d/LP[i].w);o+=LC[i].rgb*f*f*(.35+.65*sat(dot(n,l/d)));}
  return o;
}
float ggx(float nh,float r){float a=r*r;a*=a;float d=nh*nh*(a-1.)+1.;return a/(PI*d*d);}
vec3 shade(vec3 alb,vec3 n,vec3 v,vec3 up,float rough,float metal,float ao,float sh,float wrap,vec3 p){
  vec3 L=SUN.xyz,H=normalize(L+v);
  float nl=dot(n,L),nv=max(dot(n,v),.02),nh=max(dot(n,H),0.),vh=max(dot(v,H),0.);
  vec3 f0=mix(vec3(.04),alb,metal);
  float d=sat((nl+wrap)/(1.+wrap));
  float k=rough*rough*.5+.03;
  float vis=.25/((nv*(1.-k)+k)*(max(nl,0.)*(1.-k)+k));
  vec3 F=f0+(1.-f0)*pow(1.-vh,5.);
  vec3 dif=alb*(1.-metal);
  vec3 o=dif*SUNC.rgb*d*sh+F*SUNC.rgb*min(ggx(nh,rough)*vis,40.)*max(nl,0.)*sh;
  float h=dot(n,up)*.5+.5;
  vec3 amb=AMB.rgb*mix(.42,1.1,h)+HAZE.rgb*(1.-AMB.w)*.16;
  o+=dif*amb*ao;
  vec3 r=reflect(-v,n);
  vec3 env=mix(skyBase(r),AMB.rgb,rough*.85);
  env=mix(AMB.rgb*.35+HAZE.rgb*.12*(1.-AMB.w),env,smoothstep(-.25,.15,dot(r,up)));
  vec3 Fe=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.);
  o+=env*Fe*ao*(1.-rough*rough*.6);
  return o+dif*lamps(p,n);
}
`;

// ------------------------------------------------------------------ ground
const TERRAIN_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; layout(location=2) in vec2 aU;
out vec3 vP,vN; out vec2 vU; out float vA;
void main(){vP=aP;vN=aN.xyz;vA=aN.w*.5+.5;vU=aU;gl_Position=VP*vec4(aP,1.);}`;
const TERRAIN_F = `
in vec3 vP,vN; in vec2 vU; in float vA; out vec4 O;
uniform sampler2DArray uLand,uMask,uGround,uGroundN; uniform int uFace; uniform vec3 uFu,uFv; uniform vec4 uTex; uniform vec4 uMean;
vec4 gc(vec2 u,float l,vec2 a,vec2 b){return textureGrad(uGround,vec3(u,l),a,b);}
vec4 gn(vec2 u,float l,vec2 a,vec2 b){return textureGrad(uGroundN,vec3(u,l),a,b);}
void main(){
  vec3 up=normalize(vP),V=E.xyz-vP;float dist=length(V);V/=dist;
  float h=length(vP)-PL.x;int pl=int(PL.z+.5);
  vec3 lu=vec3(vU,float(uFace));
  vec3 alb=texture(uLand,lu).rgb;vec3 mk=texture(uMask,lu).rgb;
  vec3 N=normalize(vN);
  vec3 Tn=normalize(uFu-up*dot(uFu,up)),Bn=normalize(uFv-up*dot(uFv,up));
  float W=PL.x*1.5708;vec2 q=vU*18.;vec2 dx=dFdx(q),dy=dFdy(q);
  float big=texture(uNoise,vP*.021).b*.6+texture(uNoise,vP*.09).b*.4;
  float sl=1.-dot(N,up);
  // ground, then shore, then cliff, each blended by its own relief so stones poke through grass
#ifdef DEEP
  if(dist<24.){                    // the relief of the ground shifts with the eye, so stones and clods stand up
    vec2 vt=vec2(dot(V,Tn),dot(V,Bn))/max(dot(V,up),.3)*.034*(1.-dist/24.);float ly=mk.g>.5?uTex.y:uTex.x;
    vec2 o=vec2(0.);for(int i=0;i<4;i++)o=mix(o,vt*(gn(q+o,ly,dx,dy).z-.62),.7);q+=o;}
#endif
  vec4 c0=gc(q,uTex.x,dx,dy),n0=gn(q,uTex.x,dx,dy);
  vec2 q2=q*.31+.37;c0.rgb=mix(c0.rgb,gc(q2,uTex.x,dx*.31,dy*.31).rgb,.38);
  vec3 det=c0.rgb/uMean.x;vec2 bump=n0.xy*2.-1.;float rel=n0.z;
  if(mk.g>.01){
    vec4 c1=gc(q,uTex.y,dx,dy),n1=gn(q,uTex.y,dx,dy);
    float w=smoothstep(.35,.65,mk.g+(n1.z-rel)*.35);det=mix(det,c1.rgb/uMean.y,w);bump=mix(bump,n1.xy*2.-1.,w);rel=mix(rel,n1.z,w);
  }
  float cl=mk.r;
  vec3 nb=N+(Tn*bump.x+Bn*bump.y)*-.75;
  if(cl>.02){
    float a=abs(dot(N,Tn)),b=abs(dot(N,Bn));float wa=pow(a/(a+b+1e-4),3.),wb=pow(b/(a+b+1e-4),3.);wa/=wa+wb;
    vec2 k=vec2(W,1.)*.26;
    vec2 qa=vec2(vU.y*k.x,-h*.26),qb=vec2(vU.x*k.x,-h*.26);
    vec2 ax=dFdx(qa),ay=dFdy(qa),bx=dFdx(qb),by=dFdy(qb);
    vec4 ca=gc(qa,uTex.z,ax,ay),cb=gc(qb,uTex.z,bx,by),na=gn(qa,uTex.z,ax,ay),nn=gn(qb,uTex.z,bx,by);
    vec3 cc=mix(cb.rgb,ca.rgb,wa);float cr=mix(nn.z,na.z,wa);
    vec2 ba=na.xy*2.-1.,bb=nn.xy*2.-1.;
    vec3 nc=N-(Bn*ba.x-up*ba.y)*wa-(Tn*bb.x-up*bb.y)*(1.-wa);
    float w=smoothstep(.3,.7,cl+(cr-rel)*.45);
    det=mix(det,cc/uMean.z,w);nb=mix(nb,nc,w);rel=mix(rel,cr,w);
  }
  float far=smoothstep(26.,90.,dist);
  vec3 n=normalize(mix(nb,N,far*.6));
  alb*=mix(det,vec3(1.),far*.35)*mix(.82,1.2,big);
  float rough=.92,wet=0.;
  float sea=PL.y;
  if(sea>-50.&&pl!=2&&pl!=4){wet=1.-smoothstep(sea+.02,sea+.42,h+(big-.5)*.3);alb*=1.-.45*wet;rough=mix(rough,.28,wet*step(sea,h)*.8);n=normalize(mix(n,N,wet*.6));}
  float ao=vA*mix(.62,1.,sat(rel*1.5));
  float sh=shadowAt(vP,N,gl_FragCoord.xy);
  float cs=cloudShadow(vP);
  if(pl==2){rough=mix(.72,.5,cl);}
  vec3 c=shade(alb,n,V,up,rough,0.,ao,sh*cs,pl==2?.25:.06,vP);
  if(pl==2&&dist<30.){vec3 g=floor(vP*34.);float r=hash(g.xy+g.z*7.3);vec3 H=normalize(SUN.xyz+V);float s=pow(sat(1.-abs(fract(r*7.+dot(H,n)*9.)-.5)*2.),40.)*step(.93,r);c+=SUNC.rgb*s*1.6*sh*(1.-dist/30.);}
  if(pl==1){c+=alb*SUNC.rgb*pow(sat(1.-dot(n,V)),4.)*.35*sh;}
  if(pl==3){float pu=.65+.35*sin(T*1.4+big*18.);c+=vec3(.03,.95,.7)*mk.b*mk.b*pu*1.5*mix(1.3,.75,SUN.w);}
  if(pl==4){float g=pow(sat(1.-(h-sea)/1.1),2.);float cr=smoothstep(.42,.12,rel);c+=vec3(3.2,.62,.07)*(g*(.35+1.7*cr)+mk.b*.35*cr)*(.75+.25*sin(T*1.7+big*20.));}
  if(h<sea&&sea>-50.&&pl!=2&&pl!=4){   // light rippling over the sea bed
    float dep=sea-h;vec2 u=vU*W*.32;float a=texture(uGround,vec3(u+T*.018,3.)).r,b=texture(uGround,vec3(u*1.3-T*.022,3.)).r;
    c+=alb*SUNC.rgb*sh*pow(min(a,b),5.)*3.2*exp(-dep*.5)*sat(dep*4.);
  }
  O=vec4(fogged(c,vP),dist);
}`;

// ------------------------------------------------------------------ models: instance data lives in a float texture, 4 texels each
const MODEL_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aS; layout(location=2) in vec2 aU; layout(location=3) in vec3 aN; layout(location=4) in vec4 aC; layout(location=5) in vec4 aG;
uniform sampler2D uInst; uniform int uBase;
#ifdef SHADOW
uniform mat4 uSM;
#endif
out vec3 vP,vN,vC,vG,vUp; out vec2 vU; flat out float vS; flat out float vR;
void main(){
  int i=(uBase+gl_InstanceID)*4;ivec2 b=ivec2(i&1023,i>>10);
  vec4 a0=texelFetch(uInst,b,0),a1=texelFetch(uInst,b+ivec2(1,0),0),a2=texelFetch(uInst,b+ivec2(2,0),0),a3=texelFetch(uInst,b+ivec2(3,0),0);
  mat3 m=mat3(a0.xyz,a1.xyz,a2.xyz);vec3 o=a3.xyz;
  vec3 p=m*aP+o;vUp=PL.z<-.5?vec3(0.,1.,0.):normalize(o);
  if(a0.w>0.){                    // plants sway: more the higher up, leaves flutter as well
    float h=max(dot(p-o,vUp),0.);vec3 w=normalize(cross(vUp,vec3(.3,.8,.52)));
    float g=sin(T*1.1+dot(o,vec3(.7,.9,.6)))*.6+sin(T*2.3+dot(o,vec3(1.3,.5,.9)))*.3;
    p+=w*g*h*h*.011*a0.w;
    if(aS.y>.5)p+=(sin(T*vec3(3.1,3.7,2.9)+p.yzx*5.))*.022*a0.w;
  }
  vP=p;vN=normalize(m*aN);vC=pow(aC.rgb,vec3(2.2));vG=pow(aG.rgb,vec3(2.2))*aC.a;vU=aU;vS=aS.x;vR=a1.w-a2.w;
#ifdef SHADOW
  gl_Position=uSM*vec4(p,1.);
#else
  gl_Position=VP*vec4(p,1.);
#endif
}`;
const MODEL_F = `
in vec3 vP,vN,vC,vG,vUp; in vec2 vU; flat in float vS,vR; out vec4 O;
uniform sampler2DArray uSwatch,uSwatchN,uLeaves;
//                    plain metal bark leaf fur  scale stone glyph crys spots stripe cact glass suit ice  lava
const float RO[16]=float[16](.62,.30,.94,.80,.93,.48,.90,.70,.10,.62,.62,.70,.05,.58,.14,.85);
const float ME[16]=float[16](.0,.35,.0,.0,.0,.05,.0,.1,.05,.0,.0,.0,.55,.0,.0,.0);
const float BU[16]=float[16](.15,.5,.9,.7,.7,.8,.8,.7,.25,.3,.5,.6,.0,.35,.3,.8);
void main(){
  vec3 V=E.xyz-vP;float dist=length(V);V/=dist;vec3 N=normalize(vN);
  if(vR<0.&&dist<14.){            // scenery dissolves where it would hide the astronaut
    vec3 a=HERO.xyz+normalize(HERO.xyz)*.8-E.xyz;float l=dot(a,a),t=dot(vP-E.xyz,a)/l;
    if(l<400.&&t<.93){float r=length(vP-E.xyz-a*max(t,0.))/mix(.75,1.15,sat(t));if(smoothstep(.75,1.25,r)<ign(gl_FragCoord.xy)*.98+.01)discard;}
  }
#ifdef LEAF
  vec4 t=texture(uLeaves,vec3(vU,vS));
  vec2 lx=dFdx(vU*512.),ly=dFdy(vU*512.);float lod=.5*log2(max(dot(lx,lx),dot(ly,ly)));
  float a=t.a*(1.+max(lod,0.)*.28);
  a=(a-.5)/max(fwidth(a),1e-3)+.5;if(a<.35)discard;
  vec3 alb=t.rgb*vC;
  if(dot(N,V)<0.)N=normalize(N+V*(-dot(N,V)+.05)*.9);
  float sh=shadowAt(vP,normalize(mix(N,SUN.xyz,.5)),gl_FragCoord.xy)*cloudShadow(vP);
  vec3 c=shade(alb,N,V,vUp,.72,0.,.92,sh,.45,vP);
  c+=alb*t.rgb*SUNC.rgb*pow(sat(dot(-V,SUN.xyz)*.5+.5),3.)*.55*sh;   // light shining through
  c+=alb*vG*2.;
  if(vS>2.5&&vS<3.5)c+=alb*smoothstep(.35,.9,t.g)*vec3(.4,1.6,1.4)*1.3;
  O=vec4(fogged(c,vP),dist);
#else
  int s=int(vS+.5);
  vec3 t=texture(uSwatch,vec3(vU,vS)).rgb;vec4 b=texture(uSwatchN,vec3(vU,vS));
  vec3 dp1=dFdx(vP),dp2=dFdy(vP);vec2 d1=dFdx(vU),d2=dFdy(vU);     // tangent frame from derivatives
  vec3 p2=cross(dp2,N),p1=cross(N,dp1);vec3 Tn=p2*d1.x+p1*d2.x,Bn=p2*d1.y+p1*d2.y;
  float iv=inversesqrt(max(max(dot(Tn,Tn),dot(Bn,Bn)),1e-20));
  vec2 bp=(b.xy*2.-1.)*BU[s];
  vec3 n=normalize(N-(Tn*bp.x+Bn*bp.y)*iv);
  if(dot(N,V)<0.)n=normalize(n-V*dot(n,V)*1.05);
  vec3 alb=t*vC;float ro=RO[s],me=ME[s];
  ro=clamp(ro+(.5-b.z)*.12,.05,1.);
  if(vR>0.){ro*=.72;}
  float sh=shadowAt(vP,N,gl_FragCoord.xy)*cloudShadow(vP);
  vec3 c=shade(alb,n,V,vUp,ro,me,mix(.75,1.,b.z),sh,s==4||s==3?.25:.05,vP);
  float rim=pow(1.-sat(dot(n,V)),3.);
  c+=(AMB.rgb+SUNC.rgb*.16*sat(dot(N,SUN.xyz)+.5))*alb*rim*(s==4?1.1:.45);
  if(s==8||s==14){                // crystal: light gathers inside
    float d=pow(sat(dot(-V,SUN.xyz)*.5+.5),2.);c+=alb*SUNC.rgb*(.22+.5*d)*sh+alb*rim*1.2*(AMB.rgb+.15);
    c+=pow(sat(dot(reflect(-V,n),SUN.xyz)),200.)*SUNC.rgb*6.*sh;
  }
  if(s==12){c=mix(c,skyBase(reflect(-V,N))*1.05+pow(sat(dot(reflect(-V,N),SUN.xyz)),350.)*SUNC.rgb*22.*sh,.42+.5*rim);}
  if(s==15){float e=smoothstep(.25,.75,t.r-t.b);c+=vec3(3.4,.8,.12)*e*(.7+.3*sin(T*2.+vP.x+vP.y));}
  c+=alb*vG*(vR>0.?3.2:3.8)+vG*vG*.8;
  O=vec4(fogged(c,vP),dist);
#endif
}`;
const DEPTH_F = `
in vec3 vP; in vec2 vU; flat in float vS;
#ifdef LEAF
uniform sampler2DArray uLeaves;
#endif
void main(){
#ifdef LEAF
  if(texture(uLeaves,vec3(vU,vS)).a<.45)discard;
#endif
}`;
const DEPTH_TV = `layout(location=0) in vec3 aP;uniform mat4 uSM;void main(){gl_Position=uSM*vec4(aP,1.);}`;

// ------------------------------------------------------------------ grass, one instance per blade
const GRASS_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aM;
uniform sampler2DArray uLand,uMask; uniform vec4 uKind; uniform vec4 uFade;  // height, width, density, flowers / radius, widen
out vec3 vP,vN,vC; out float vH; flat out vec3 vE;
void main(){
  int k=gl_VertexID;float t=float(k>>1)/3.,sd=k==6?0.:float(k&1)*2.-1.;
  float yaw=aM.x*6.2831853,rnd=aM.z,face=floor(aM.w*255.+.5);
  vec3 up=normalize(aP);
  vec3 mk=textureLod(uMask,vec3(aU,face),0.).rgb;
  vec3 land=textureLod(uLand,vec3(aU,face),1.).rgb;
  float d=distance(aP,E.xyz),clump=textureLod(uNoise,aP*.06,0.).b*.55+textureLod(uNoise,aP*.21,0.).a*.45;
  float grow=(1.-smoothstep(.2,.5,mk.r))*(1.-smoothstep(.25,.6,mk.g))*(1.-smoothstep(uFade.x*.72,uFade.x,distance(aP,FOC.xyz)));
  grow*=smoothstep(uKind.z,uKind.z+.16,clump);
  float h=uKind.x*(.55+.75*aM.y)*(.6+.9*clump)*grow;
  if(h<.03){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec3 a=normalize(cross(up,vec3(.31,.77,.55))),b=cross(up,a);
  vec3 side=a*cos(yaw)+b*sin(yaw),fw=cross(up,side);
  bool fl=rnd>1.-uKind.w;
  vec3 vd=normalize(E.xyz-aP);side=normalize(mix(side,normalize(cross(up,vd)),.45));
  float g=sin(T*1.7+dot(aP,vec3(.8,.6,.7))*1.1)*.5+sin(T*3.1+dot(aP,vec3(1.7,2.1,1.1))*1.7+rnd*3.)*.28+.35;
  vec3 wind=normalize(cross(up,vec3(.3,.8,.52)))*g*.32;
  vec3 push=aP-HERO.xyz;push-=up*dot(push,up);float pd=length(push);
  push=push/max(pd,.05)*pow(sat(1.-pd/.75),1.5)*1.1;
  vec3 lean=fw*(.25+.45*rnd)+wind+push;
  float w=uKind.y*(.7+.6*aM.y)*(1.-t*t*.85)*(1.+d*uFade.y);
  if(fl){h*=1.15;w=k>=4?(k==6?0.:uKind.y*3.1):uKind.y*.45;if(k==6)t=1.05;if(k==4||k==5)t=.86;}
  vec3 c=lean*t*t*h;float drop=dot(lean,lean)*t*t*h*.32;
  vec3 p=aP+up*(t*h-min(drop,h*.7)-.02)+c+side*sd*w;
  vP=p;vH=t;vN=normalize(up*1.1+fw*(.35-t*.3)+side*sd*.5-lean*t*.5);
  int pl=int(PL.z+.5);vE=vec3(0.);
  vec3 root=land*.55,tip=land*vec3(1.45,1.5,1.05)+.02;
  if(pl==1){tip=land*vec3(1.35,1.25,.9)+vec3(.05,.03,0.);root=land*.7;}
  if(pl==2){tip=mix(land,vec3(.55,.8,1.),.5);root=land*.75;}
  if(pl==3){tip=land*1.2+vec3(.02,.05,.08);if(rnd>.55)vE=vec3(.05,.9,.75)*smoothstep(.3,1.,t)*(.5+.5*sin(T*1.3+rnd*40.));}
  vC=mix(root,tip,t)*(.82+.36*rnd);
  if(fl&&k>=4){float r=fract(rnd*977.);vC=pl==0?(r<.4?vec3(.9,.85,.8):r<.7?vec3(.95,.55,.05):vec3(.75,.2,.55)):pl==5?(r<.5?vec3(.95,.3,.25):vec3(.95,.8,.4)):pl==3?vec3(.2,.9,.8):vec3(.95,.6,.3);if(pl==3)vE=vec3(.2,1.6,1.3);}
  gl_Position=VP*vec4(p,1.);
}`;
const GRASS_F = `
in vec3 vP,vN,vC; in float vH; flat in vec3 vE; out vec4 O;
void main(){
  vec3 V=E.xyz-vP;float dist=length(V);V/=dist;vec3 up=normalize(vP),N=normalize(vN);
  float sh=shadowAt(vP+up*.05,up,gl_FragCoord.xy)*cloudShadow(vP),ao=mix(.38,1.,vH);
  float nl=sat(dot(N,SUN.xyz)*.6+.4);
  vec3 c=vC*(SUNC.rgb*nl*sh*mix(.6,1.,vH)+(AMB.rgb+HAZE.rgb*.16*(1.-AMB.w))*ao);
  c+=vC*vec3(1.,1.05,.45)*SUNC.rgb*pow(sat(dot(-V,SUN.xyz)),4.)*vH*.9*sh;
  c+=SUNC.rgb*pow(sat(dot(N,normalize(SUN.xyz+V))),24.)*.10*vH*sh;
  c+=vC*lamps(vP,up)+vE*1.4;
  O=vec4(fogged(c,vP),dist);
}`;

// ------------------------------------------------------------------ sky, stars, sun
const FULL_V = `out vec2 vT;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vT=p*.5+.5;gl_Position=vec4(p,1.,1.);}`;
const RAY = `vec3 ray(vec2 t){vec2 q=t*2.-1.;return normalize(CF.xyz+CR.xyz*q.x*CR.w+CU.xyz*q.y*CU.w);}`;
const SKY_F = `
in vec2 vT; out vec4 O;
uniform int uGate;
vec3 stars(vec3 d,float k,float dens){
  vec3 a=abs(d);vec2 u=a.x>a.y&&a.x>a.z?d.yz/a.x+vec2(d.x>0.?3.:7.):a.y>a.z?d.xz/a.y+vec2(d.y>0.?11.:17.):d.xy/a.z+vec2(d.z>0.?23.:31.);
  u*=k;vec2 c=floor(u),f=fract(u)-.5;float r=hash(c),b=hash(c+77.7);
  if(r>dens)return vec3(0.);
  vec2 o=(vec2(hash(c+1.3),hash(c+9.1))-.5)*.7;float m=pow(b,7.);float s=length(f-o)/(.045+.05*m);
  float tw=.8+.2*sin(T*(1.5+3.*b)+r*300.);
  vec3 col=mix(vec3(1.,.72,.48),vec3(.62,.78,1.),hash(c+4.4));
  return mix(col,vec3(1.),.4)*(exp(-s*s*1.6)*(.18+4.5*m)+m*.05/(.03+dot(f-o,f-o)*60.)*.4)*tw;
}
void main(){
  vec3 d=ray(vT),up=normalize(E.xyz);float R=PL.x;
  vec3 c=skyBase(d);
  float sp=AMB.w;
  if(PL.z>1.5&&PL.z<2.5&&sp<.5&&SUN.w<.75){   // curtains of light over the frozen world at night
    vec3 ax=normalize(cross(up,vec3(.3,.9,.2))),ay=cross(up,ax);float e=dot(d,up);
    if(e>.04){vec3 a=vec3(0.);for(int i=0;i<14;i++){float k=float(i)/14.;vec2 p=vec2(dot(d,ax),dot(d,ay))/(e+.12)*(.55+.5*k);
      float w=texture(uNoise,vec3(p*.11+vec2(T*.004,0.),T*.006)).b,l=1.-smoothstep(0.,.055,abs(w-.5+.03*sin(p.x*3.+T*.3)));l*=.45+.9*texture(uNoise,vec3(p.x*.9,p.y*.12,T*.03)).r;
      a+=l*mix(vec3(.08,1.,.5),vec3(.5,.16,1.),k)*exp(-k*1.7);}
      c+=a*.16*smoothstep(.04,.3,e)*smoothstep(.75,.2,SUN.w);}
  }
  float night=max(sp,(1.-SUN.w)*.9*smoothstep(-.02,.25,dot(d,up)));
  if(night>.01){                   // stars and gas clouds
    vec3 n=d*1.1+vec3(.3,.1,.7);
    float a=texture(uNoise,n*.33).b,b=texture(uNoise,n*.8+a*.35).r,e=texture(uNoise,n*2.1+b*.2).r;
    float band=exp(-sq(dot(d,normalize(vec3(.35,.82,-.45)))+(a-.5)*.5)*7.);
    float neb=smoothstep(.36,.95,b*.7+e*.42)*(.25+1.1*band);
    vec3 nc=mix(vec3(.10,.05,.34),vec3(.42,.08,.30),smoothstep(.35,.65,a));nc=mix(nc,vec3(.04,.28,.42),smoothstep(.55,.8,texture(uNoise,n*.5+.5).g));
    float dust=smoothstep(.35,.75,texture(uNoise,n*1.3+.21).g);
    vec3 s=nc*neb*.62*(1.-.6*dust)+vec3(.004,.005,.014);
    s+=stars(d,34.,.3)+stars(d,75.,.34)*.55*(.4+band);
    s+=vec3(.5,.5,.7)*band*.045*(1.-dust*.7);
    c+=s*night*mix(.75,1.,sp);
  }
  // sun
  float co=dot(d,SP.xyz),an=acos(clamp(co,-1.,1.)),r=an/SP.w;
  float vis=sp>.5?1.:smoothstep(-.06,.02,dot(d,up)+.02);
  if(r<1.){vec3 q=d*24.;float g=texture(uNoise,q*.12+T*.004).r*.6+texture(uNoise,q*.4-T*.006).g*.4;float lb=sqrt(1.-r*r);
    c=mix(c,mix(vec3(9.,2.6,.5),vec3(15.,10.5,5.),sat(lb*.75+g*.5)),vis*smoothstep(1.,.97,r));}
  else{float rays=texture(uNoise,vec3(atan(dot(d,CR.xyz)-dot(SP.xyz,CR.xyz),dot(d,CU.xyz)-dot(SP.xyz,CU.xyz))*.32,T*.004,.5)).b;
    c+=vec3(2.6,1.25,.42)*(exp(-(r-1.)*3.2)*1.5+.16/(r*r)*(.5+rays))*vis*mix(.55,1.,sp);}
  // the lit rim of the atmosphere seen from outside
  if(ATM.w>0.){float tc=-dot(E.xyz,d);if(tc>0.){vec3 cp=E.xyz+d*tc;float b=length(cp),h=max(b-R,0.)/(R*.13);
    float day=sat(dot(cp/b,SUN.xyz)*1.5+.42);c+=(ATM.rgb*exp(-h*1.6)*1.5+mix(ATM.rgb,vec3(1.),.5)*exp(-h*7.)*.7)*day*ATM.w;}}
  O=vec4(c,9000.);
}`;
const GLOBE_V = `uniform vec4 uG;out vec3 vQ;
void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vec3 f=normalize(uG.xyz-E.xyz),r=normalize(cross(f,CU.xyz)),u=cross(r,f);
vQ=uG.xyz+(r*q.x+u*q.y)*uG.w*1.5;gl_Position=VP*vec4(vQ,1.);}`;
const GLOBE_F = `in vec3 vQ;out vec4 O;uniform vec4 uG,uGC;uniform vec3 uGS;uniform sampler2D uTx;
void main(){
  vec3 d=normalize(vQ-E.xyz),o=E.xyz-uG.xyz;float b=dot(o,d),h2=dot(o,o)-b*b,R=uG.w;
  vec3 cp=(o+d*-b);float bl=length(cp);
  float day=sat(dot(cp/bl,uGS)*1.4+.4);
  float e=max(bl/R-1.,0.)/.13;vec3 halo=(uGC.rgb*exp(-e*1.5)*1.2+exp(-e*7.)*.5*mix(uGC.rgb,vec3(1.),.5))*day;
  float edge=sat((R-bl)/max(fwidth(bl),1e-5)+.5);
  float fade=smoothstep(1.48,1.2,bl/R);
  vec3 c=vec3(0.);
  if(edge>0.){
    vec3 p=o+d*(-b-sqrt(max(R*R-h2,0.)));vec3 n=p/R;
    float lo=atan(n.z,n.x)/6.2831853,la=acos(clamp(n.y,-1.,1.))/PI;
    vec2 u=vec2(fract(lo),la*.5);vec2 g=vec2(fwidth(fract(lo+.5)),fwidth(la)*.5);g.x=min(g.x,fwidth(fract(lo)));
    vec3 a=textureGrad(uTx,u,vec2(g.x,0.),vec2(0.,g.y)).rgb;vec3 m=textureGrad(uTx,u+vec2(0.,.5),vec2(g.x,0.),vec2(0.,g.y)).rgb;
    a=pow(a,vec3(2.2));
    float hx=texture(uTx,u+vec2(.0025,.5)).g-texture(uTx,u+vec2(-.0025,.5)).g,hy=texture(uTx,u+vec2(0.,.5025)).g-texture(uTx,u+vec2(0.,.4975)).g;
    vec3 te=normalize(cross(vec3(0.,1.,0.),n)),tb=cross(n,te);vec3 nb=normalize(n+(te*hx+tb*hy)*1.2*(1.-m.r));
    float l=sat(dot(nb,uGS)*1.1),t=smoothstep(-.12,.25,dot(n,uGS));
    c=a*(vec3(3.1,2.9,2.6)*l*t+.02);
    vec3 H=normalize(uGS-d);c+=m.r*pow(sat(dot(n,H)),90.)*vec3(2.4,2.,1.5)*t;
    c+=m.b*a*mix(3.,.6,t);
    vec3 q=n*uGC.w*1.6+vec3(T*.003,0.,T*.002);float cl=smoothstep(.55,.85,texture(uNoise,q*.4).r*.65+texture(uNoise,q*1.4).r*.38);
    c=mix(c,vec3(2.3,2.3,2.4)*(l*.8+.02)*mix(vec3(1.),uGC.rgb,.35),cl*.75);
    float f=pow(1.-sat(-dot(n,d)),2.6);c=mix(c,uGC.rgb*1.3*t,f*.75);
  }
  O=vec4(mix(halo*fade,c,edge),edge);
}`;

// ------------------------------------------------------------------ water, ice, swamp and lava
const WATER_V = `
layout(location=0) in vec3 aP; layout(location=2) in vec2 aU;
out vec3 vP; out vec2 vU; out float vD;
void main(){
  float r=length(aP);vec3 up=aP/r;vD=PL.x+PL.y-r;
  int pl=int(PL.z+.5);float w=0.;
  if(pl!=2){vec3 q=up*PL.x;float a=pl==5?.075:pl==4?.05:.04;a*=1.-smoothstep(25.,70.,PL.w);
    w=(sin(dot(q,vec3(.9,.5,1.1))+T*1.3)+sin(dot(q,vec3(-1.3,.8,.6))*1.4+T*1.7)*.6+sin(dot(q,vec3(.4,-1.2,1.7))*2.1+T*2.1)*.35)*a*smoothstep(0.,.6,vD);}
  vP=up*(PL.x+PL.y+w);vU=aU;gl_Position=VP*vec4(vP,1.);
}`;
// A tile of ripples, drawn once in high precision: slope in xy, height in z. Every wave fits the tile, so it repeats without a seam.
const WAVES_F = `in vec2 vT;out vec4 O;
void main(){
  vec3 s=vec3(0.);
  for(int i=0;i<44;i++){
    float f=float(i),a=f*2.39996+sin(f*7.3)*.8,m=2.+12.*pow(f/43.,1.4);
    vec2 k=floor(vec2(cos(a),sin(a))*m+.5);float l=max(length(k),1.),A=pow(l,-1.15),p=dot(k,vT)*6.2831853+f*f*1.7,e=exp(1.1*(sin(p)-1.));
    s+=vec3(k/l*cos(p)*e*A*l*.42,(e-.45)*A);
  }
  O=vec4(s*.42,1.);
}`;
const WATER_F = `
in vec3 vP; in vec2 vU; in float vD; out vec4 O;
uniform sampler2DArray uGround,uGroundN; uniform sampler2D uScene,uCopy,uWave; uniform vec3 uFu,uFv; uniform vec4 uTex,uMean; uniform vec4 uWa,uWb;
vec2 wv(vec2 u){return texture(uNoise,vec3(u,T*.031)).ba*2.-1.;}
void main(){
  vec3 up=normalize(vP),V=E.xyz-vP;float dist=length(V);V/=dist;int pl=int(PL.z+.5);
  if(vD<0.||texture(uCopy,gl_FragCoord.xy*RES.zw).a<dist-.05-dist*.007)discard;   // under the ground, or behind something
  float W=PL.x*1.5708;vec2 q=vU*W;vec2 sc=gl_FragCoord.xy*RES.zw;
  vec3 Tn=normalize(uFu-up*dot(uFu,up)),Bn=normalize(uFv-up*dot(uFv,up));
  float fade=exp(-dist*.018);
  float sh=shadowAt(vP,up,vec2(3.))*cloudShadow(vP);   // the same sample pattern everywhere: no grain on the smooth surface
  vec3 c;
  if(pl==4){                       // molten rock: dark crust drifting on bright melt
    vec2 u=q*.17;vec2 w=wv(q*.03)*.22;vec2 f1=u+w+vec2(T*.012,T*.007),f2=u*1.7-w*1.3+vec2(-T*.009,T*.013);
    vec3 a=texture(uGround,vec3(f1,14.)).rgb,b=texture(uGround,vec3(f2,14.)).rgb;
    float g=max(a.g,b.g*.85),n=texture(uNoise,vec3(q*.05,T*.02)).r;g=smoothstep(.02,.75,g*.8+n*.45-.12);
    float ed=smoothstep(.9,0.,vD);g=max(g,ed*.8);
    vec3 crust=vec3(.055,.03,.028)*(SUNC.rgb*.5+AMB.rgb+.4);
    c=mix(crust+vec3(.9,.09,.01)*.35,mix(vec3(3.8,.62,.05),vec3(9.,4.6,.9),smoothstep(.55,1.,g)),smoothstep(.12,.55,g));
    O=vec4(fogged(c,vP),dist);return;
  }
  vec2 b=vec2(0.);
  if(pl==2){vec4 n=texture(uGroundN,vec3(q*.11,8.));b=(n.xy*2.-1.)*.35+wv(q*.4)*.05;}
  else{float k=pl==3?.6:1.;vec2 q2=vec2(q.x*.8-q.y*.6,q.x*.6+q.y*.8);
    vec2 b1=texture(uWave,q*.062+vec2(T*.011,T*.008)).xy,b2=texture(uWave,q2*.147+vec2(-T*.024,T*.015)).xy,b3=texture(uWave,q*.39+vec2(T*.05,-T*.043)).xy;
    b=(b1+vec2(b2.x*.8+b2.y*.6,b2.y*.8-b2.x*.6)*.75+b3*.4*fade)*.15*k;}
  vec3 N=normalize(up+(Tn*b.x+Bn*b.y)*mix(.45,1.,fade));
  float nv=max(dot(N,V),.03),F=.02+.98*pow(1.-nv,5.);F*=mix(1.,.72,AMB.w);
  // what lies below, bent by the waves
  float cs=max(dot(up,V),.12);
  vec2 off=vec2(dot(N-up,CR.xyz),dot(N-up,CU.xyz))*vec2(CU.w/CR.w,1.)*.42/max(dist*.16,1.)*sat(vD*1.5)*vec2(1.,mix(.35,1.,cs));
  vec2 px=1./vec2(textureSize(uCopy,0));vec4 b0=texture(uCopy,sc),bg=texture(uCopy,sc+off);
  // edge of something standing in front: how much of this pixel it covers
  float a1=texture(uCopy,sc+vec2(px.x,0.)).a,a2=texture(uCopy,sc-vec2(px.x,0.)).a,a3=texture(uCopy,sc+vec2(0.,px.y)).a,a4=texture(uCopy,sc-vec2(0.,px.y)).a;
  float nr=min(b0.a,min(min(a1,a2),min(a3,a4))),fr=max(b0.a,max(max(a1,a2),max(a3,a4)));
  float rim=.12+dist*.006,edge=nr<dist-rim?sat((min(fr,dist+vD/cs)-b0.a)/max(min(fr,dist+vD/cs)-nr,.05)):0.;
  // depth of the water: the sea floor is known exactly; the picture's own rounded distances only count for things standing in the water
  float tf=vD/cs,tol=.3+dist*.035;if(bg.a<dist+.02||tf-bg.a+dist>tol&&tf-b0.a+dist<tol)bg=b0;   // the bent ray caught the rim of something: look straight down
  float to=bg.a-dist;
  float ob=bg.a>8000.||nr<dist-rim?0.:smoothstep(tol,tol*2.,tf-to);
  float th=max(mix(tf,to,ob),0.);
  float hi=smoothstep(18.,75.,dist);th*=mix(1.,4.,hi);          // from high up the sea reads as one deep colour
  vec3 ab=exp(-th*uWa.rgb);
  vec3 deep=uWb.rgb*(SUNC.rgb*.30*sat(dot(up,SUN.xyz)+.15)*mix(.55,1.,sh)+AMB.rgb*.9);
  vec3 lo=pl==2?mix(uWb.rgb*(SUNC.rgb*.32*sat(dot(up,SUN.xyz)+.15)*mix(.4,1.,sh)+AMB.rgb),bg.rgb,ab*.75):bg.rgb*ab+deep*(1.-ab);
  // reflection: sky first, then whatever the screen already shows
  vec3 r=reflect(-V,N);float re=dot(r,up);if(re<.02)r=normalize(r+up*(.03-re));
  vec3 rf=skyBase(r);
  {vec2 s=shell(vP,r,PL.x+CLD.y+1.);if(s.y>0.&&CLD.x>0.&&PL.w<60.){vec3 cp=normalize(vP+r*s.y);float cc=cloudCover(cp);rf=mix(rf,CLC.rgb*(SUNC.rgb*.42+AMB.rgb*.9),cc*.8*smoothstep(.02,.2,dot(r,up)));}}
#ifdef SSR
  if(dist<42.){float t=.5,st=.32;vec3 rr=normalize(mix(r,reflect(-V,up),.45));   // calmer than the surface, so shapes stay whole
    for(int i=0;i<22;i++){vec3 p=vP+rr*t;vec4 cl=VP*vec4(p,1.);vec2 u=cl.xy/cl.w*.5+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.||cl.w<0.)break;
      float sd=textureLod(uScene,u,0.).a,pd=distance(p,E.xyz);
      if(sd<pd&&pd-sd<st*2.2+.4){
        float lo_=t-st,hi_=t;for(int j=0;j<5;j++){float m=(lo_+hi_)*.5;p=vP+rr*m;cl=VP*vec4(p,1.);vec2 w=cl.xy/cl.w*.5+.5;if(textureLod(uScene,w,0.).a<distance(p,E.xyz)){hi_=m;u=w;}else lo_=m;}
        vec2 e=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(1.),vec2(.88),u);rf=mix(rf,textureLod(uScene,u,0.).rgb,e.x*e.y*smoothstep(22.,15.,float(i))*smoothstep(42.,18.,dist));break;}
      st*=1.18;t+=st;}}
#endif
  c=mix(lo,rf,F);
  float ro=pl==2?.16:mix(.09,.2,1.-fade);vec3 H=normalize(SUN.xyz+V);
  c+=SUNC.rgb*min(ggx(max(dot(N,H),0.),ro),90.)*.055*sh*sat(dot(up,SUN.xyz)*8.+.4);
  if(pl==2){                       // cracked ice, snow drifting over it
    vec3 ic=texture(uGround,vec3(q*.11,8.)).rgb,sn=texture(uGround,vec3(q*.05,8.)).rgb;float k=smoothstep(.62,.95,ic.r*.6+sn.r*.4);
    float dr=smoothstep(.5,.72,texture(uNoise,vec3(q*.03,.4)).r+smoothstep(.5,0.,vD)*.4);
    c+=(SUNC.rgb*.3*sh+AMB.rgb*.7)*k*.35;c=mix(c,vec3(.82,.88,.95)*(SUNC.rgb*.33*sh*sat(dot(up,SUN.xyz)+.2)+AMB.rgb),dr*.65);
  }else{                           // foam where it meets the land, sparkling crests further out
    float fo=texture(uGround,vec3(q*.21+b*.4+T*.01,3.)).r,f2=texture(uNoise,vec3(q*.11,T*.05)).g;
    float e=smoothstep(.62,.0,vD+sin(T*.9+f2*7.)*.09),sf=max(e,smoothstep(.34,0.,th)*.9*ob);
    float w=smoothstep(1.-sf*.95,1.25-sf*.8,fo*.7+f2*.5);w+=smoothstep(.1,.0,abs(vD-.42-.18*sin(T*.7+f2*5.)))*.35*fo;
    float cr=pl==5?smoothstep(.62,.8,f2*.6+fo*.5)*.16*fade:0.;
    vec3 fc=(pl==3?vec3(.45,.9,.85):vec3(.93,.97,1.))*(SUNC.rgb*.33*sh*sat(dot(up,SUN.xyz)+.25)+AMB.rgb*1.05);
    c=mix(c,fc,sat(w*.85+cr)*(1.-hi*.75));
    if(pl==3){float g=smoothstep(.55,.9,texture(uGround,vec3(q*.08+b*.3,11.)).g);c+=vec3(.05,.65,.5)*g*(.25+.75*(1.-SUN.w))*.5;}
  }
  c+=lamps(vP,N)*.12;c=fogged(c,vP);
  c=mix(b0.rgb,c,smoothstep(0.,.05+dist*.0025,vD));       // the water line melts into the beach
  O=vec4(mix(c,b0.rgb,edge),dist);
}`;

// ------------------------------------------------------------------ volumetric clouds, half resolution, premultiplied
const CLOUD_F = `
in vec2 vT; out vec4 O; uniform sampler2D uScene;
float dens(vec3 p){
  float r=length(p),h=(r-PL.x-CLD.y)/(CLD.z-CLD.y);if(h<0.||h>1.)return 0.;
  vec3 q=p/r*CLC.w+vec3(T*.0028,T*.0011,0.);float k=1.+h*.05;
  float a=texture(uNoise,q*.42).r*.68+texture(uNoise,q*1.55*k+.3).r*.36;
  float n=smoothstep(1.-CLD.x,1.32-CLD.x,a);
  n*=smoothstep(0.,.18,h)*smoothstep(1.,.35+.4*n,h);
  float e=texture(uNoise,p*.085+vec3(0.,T*.006,0.)).g;
#ifdef WISPS
  if(n>.01)e-=(texture(uNoise,p*.27+vec3(T*.004,0.,T*.007)).g-.45)*.5*(1.-n*.6);
#endif
  return sat(n*1.25-(1.-e)*.5*(1.-n*.55));
}
void main(){
  vec3 d=ray(vT);float lim=texture(uScene,vT).a;
  vec2 a=shell(E.xyz,d,PL.x+CLD.z),b=shell(E.xyz,d,PL.x+CLD.y),g=shell(E.xyz,d,PL.x+PL.y);
  O=vec4(0.);if(a.y<=0.||CLD.x<=0.)return;
  float r=length(E.xyz)-PL.x,t0,t1;
  if(r<CLD.y){if(dot(d,normalize(E.xyz))<-.05)return;t0=b.y;t1=a.y;}
  else if(r<CLD.z){t0=0.;t1=b.x>0.?b.x:a.y;}
  else{t0=a.x;t1=b.x>0.?b.x:a.y;}
  t0=max(t0,0.);t1=min(min(t1,t0+46.),lim);if(t1<=t0)return;
  float st=(t1-t0)/float(STEPS),t=t0+st*fract(ign(gl_FragCoord.xy)+T*7.13*0.),tr=1.;vec3 c=vec3(0.);
  float mu=dot(d,SUN.xyz),ph=mix(.75,1.,mu*.5+.5)+pow(sat(mu),10.)*1.5;
  for(int i=0;i<STEPS;i++){
    vec3 p=E.xyz+d*t;float n=dens(p);
    if(n>.01){
      vec3 up=normalize(p);float l=dens(p+SUN.xyz*.7)+dens(p+SUN.xyz*1.9)*1.4,h=(length(p)-PL.x-CLD.y)/(CLD.z-CLD.y);
      float day=smoothstep(-.2,.25,dot(up,SUN.xyz));
      vec3 lt=SUNC.rgb*(exp(-l*2.1)*.9+.1)*(1.-.55*exp(-n*5.))*ph*day*.62+AMB.rgb*mix(.55,1.25,h)*.9;
      if(PL.z>3.5&&PL.z<4.5)lt+=vec3(1.1,.16,.02)*(1.-h)*(1.-h)*.5;
      float x=exp(-n*st*1.25);
      vec3 s=mix(CLC.rgb*lt,skyBase(d),r<CLD.y?1.-exp(-pow(t*HAZE.w*.62,1.6)):0.);
      c+=s*(1.-x)*tr;tr*=x;if(tr<.03)break;
    }
    t+=st;
  }
  float f=r<CLD.y?smoothstep(.0,.1,dot(d,normalize(E.xyz))):1.;
  O=vec4(c,1.-tr)*f;
}`;

// ------------------------------------------------------------------ sprites, weather
const SPRITE_V = `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aU; layout(location=2) in vec4 aC; layout(location=3) in float aA;
out vec2 vU; out vec4 vC; out float vA,vD;
void main(){vU=aU;vC=aC;vA=aA;vD=distance(aP,E.xyz);gl_Position=VP*vec4(aP,1.);}`;
const SPRITE_F = `
in vec2 vU; in vec4 vC; in float vA,vD; out vec4 O; uniform sampler2D uFx,uScene;
void main(){float m=texture(uFx,vU).r;float z=texture(uScene,gl_FragCoord.xy*RES.zw).a;m*=vC.a;
  m*=vA<1.5?sat((z-vD)/.35+.15):sat((z-vD)/(.2+vD*.02)+1.5);                  // 0 glow, 1 solid, 2 solid lying on the ground, 3 glow on the ground
  O=vec4(vC.rgb*m,vA>.5&&vA<2.5?m:0.);}`;
const WEATHER_V = `
uniform vec4 uW,uWC; out vec2 vU; out vec4 vC; out float vD;     // kind, size, spread, speed
float h1(float n){return fract(sin(n)*43758.5453);}
void main(){
  float i=float(gl_InstanceID);vec3 s=vec3(h1(i*1.13+.7),h1(i*2.31+3.1),h1(i*3.77+9.2));float S=uW.z;
  vec3 up=normalize(FOC.xyz),w=normalize(cross(up,vec3(.3,.8,.52)));
  vec3 mv=up*uW.w*(.6+.8*s.x)*T+w*T*(uW.x==1.?4.5:.45);
  vec3 p=s*S+mv+vec3(sin(T*.7+i),sin(T*.9+i*1.7),sin(T*.8+i*2.3))*.35;
  p=mod(p-E.xyz-CF.xyz*S*.42,S)-S*.5+E.xyz+CF.xyz*S*.42;
  float g=length(p);float d=distance(p,E.xyz);
  vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;float z=uW.y*(.5+s.y);
  vec3 a=CR.xyz,b=CU.xyz;if(uW.x==1.){a=normalize(w-CF.xyz*dot(w,CF.xyz))*5.;}
  gl_Position=VP*vec4(p+(a*q.x+b*q.y)*z,1.);vU=q;vD=d;
  float f=smoothstep(S*.5,S*.36,distance(p,E.xyz+CF.xyz*S*.42))*smoothstep(.5,1.6,d);
  float tw=uW.x==2.?.35+.65*sin(T*(1.+s.z*2.)+i)*sin(T*.7+i*3.):1.;
  vC=uWC*vec4(vec3(1.),f*max(tw,0.));if(uW.x==2.&&s.z>.6)vC.rgb=vC.brg;
}`;
const WEATHER_F = `in vec2 vU;in vec4 vC;in float vD;out vec4 O;uniform sampler2D uScene;uniform vec4 uW;
void main(){float r=length(vU);if(r>1.)discard;float z=texture(uScene,gl_FragCoord.xy*RES.zw).a;
  float m=(uW.x==2.||uW.x==3.?pow(1.-r,2.)*1.4+smoothstep(.3,.1,r):smoothstep(1.,.3,r))*vC.a*sat((z-vD)*3.);
  vec3 l=uW.x==2.||uW.x==3.?vec3(1.):SUNC.rgb*.33+AMB.rgb;O=vec4(vC.rgb*l*m,uW.x==2.||uW.x==3.?0.:m);}`;

// ------------------------------------------------------------------ after the scene
const COPY_F = `in vec2 vT;out vec4 O;uniform sampler2D uA;uniform vec4 uS;
void main(){                        // half size copy; keeps the nearest distance so edges stay crisp
  vec2 h=uS.zw*.5;vec4 a=texture(uA,vT+h*vec2(-1.,-1.)),b=texture(uA,vT+h*vec2(1.,-1.)),c=texture(uA,vT+h*vec2(-1.,1.)),d=texture(uA,vT+h);
  O=vec4((a.rgb+b.rgb+c.rgb+d.rgb)*.25,min(min(a.a,b.a),min(c.a,d.a)));O.rgb=min(O.rgb,vec3(60.));}`;
const AO_F = `in vec2 vT;out vec4 O;uniform sampler2D uA;uniform vec4 uS;
vec3 pos(vec2 t){return ray(t)*textureLod(uA,t,0.).a;}
void main(){
  float d=textureLod(uA,vT,0.).a;if(d>120.){O=vec4(1.);return;}
  vec3 p=pos(vT),r=pos(vT+vec2(uS.z,0.))-p,l=p-pos(vT-vec2(uS.z,0.)),u=pos(vT+vec2(0.,uS.w))-p,b=p-pos(vT-vec2(0.,uS.w));
  vec3 n=normalize(cross(abs(dot(r,r))<dot(l,l)?r:l,dot(u,u)<dot(b,b)?u:b));
  float R=.75,k=min(R/(d*CU.w),.22),a=ign(gl_FragCoord.xy)*6.2831853,o=0.;
  for(int i=0;i<10;i++){float q=(float(i)+.5)/10.,t=float(i)*2.39996+a;vec2 v=vT+vec2(cos(t)*CU.w/CR.w,sin(t))*k*q;
    vec3 s=pos(v)-p;float L=dot(s,s);o+=max(dot(s,n)-.03-d*.0015,0.)/(L+.02)*sat(1.-L/(R*R*2.5));}
  O=vec4(vec3(sat(1.-o*.17)),1.);
}`;
const BLUR_F = `in vec2 vT;out vec4 O;uniform sampler2D uA,uB;uniform vec4 uS;
void main(){float d=texture(uB,vT).a,s=0.,w=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 t=vT+(vec2(x,y)+.5)*uS.zw;float e=texture(uB,t).a,k=1./(1.+abs(e-d)*4./max(d*.1,.2));s+=texture(uA,t).r*k;w+=k;}O=vec4(vec3(s/w),1.);}`;
const RAYS_F = `in vec2 vT;out vec4 O;uniform sampler2D uA,uB;uniform vec4 uP;   // sun on screen, strength, first pass
void main(){vec2 v=(uP.xy-vT)*(uP.w>.5?.055:.0092);float a=0.,j=ign(gl_FragCoord.xy);
  for(int i=0;i<12;i++){vec2 t=vT+v*(float(i)+j);if(uP.w>.5){vec4 s=texture(uA,t);float cl=texture(uB,t).a;float r=length((t-uP.xy)*vec2(CR.w/CU.w,1.));a+=step(400.,s.a)*(1.-cl*.85)*exp(-r*2.6);}else a+=texture(uA,t).r;}
  O=vec4(vec3(a/12.),1.);}`;
const DOWN_F = `in vec2 vT;out vec4 O;uniform sampler2D uA;uniform vec4 uS;
void main(){vec2 h=uS.zw;vec3 c=texture(uA,vT).rgb*4.;c+=texture(uA,vT+h*vec2(-1.,-1.)).rgb+texture(uA,vT+h*vec2(1.,-1.)).rgb+texture(uA,vT+h*vec2(-1.,1.)).rgb+texture(uA,vT+h).rgb;O=vec4(min(c/8.,vec3(40.)),1.);}`;
const UP_F = `in vec2 vT;out vec4 O;uniform sampler2D uA;uniform vec4 uS;uniform float uK;
void main(){vec2 h=uS.zw;vec3 c=texture(uA,vT+vec2(-2.*h.x,0.)).rgb+texture(uA,vT+vec2(2.*h.x,0.)).rgb+texture(uA,vT+vec2(0.,2.*h.y)).rgb+texture(uA,vT-vec2(0.,2.*h.y)).rgb;
 c+=2.*(texture(uA,vT+h*vec2(-1.,1.)).rgb+texture(uA,vT+h).rgb+texture(uA,vT+h*vec2(1.,-1.)).rgb+texture(uA,vT-h).rgb);O=vec4(c/12.*uK,1.);}`;
const FINAL_F = `in vec2 vT;out vec4 O;uniform sampler2D uA,uBloom,uAO,uRays;uniform vec4 uF,uFl;   // bloom, ao, rays, sharpen / flash colour
vec3 tone(vec3 x){                 // filmic curve with a straight middle, per channel, keeps saturated colours lively
  const float P=1.,a=1.02,m=.24,l=.42,c=1.28,b=0.;float l0=(P-m)*l/a,S0=m+l0,S1=m+a*l0,C2=a*P/(P-S1),CP=-C2/P;
  vec3 w0=1.-smoothstep(0.,m,x),w2=step(m+l0,x),w1=1.-w0-w2;return m*pow(x/m,vec3(c))*w0+(m+a*(x-m))*w1+(P-(P-S1)*exp(CP*(x-S0)))*w2;}
void main(){
  vec3 c=texture(uA,vT).rgb;
  if(uF.w>0.){vec2 h=RES.zw;vec3 n=texture(uA,vT+vec2(h.x,0.)).rgb,s=texture(uA,vT-vec2(h.x,0.)).rgb,e=texture(uA,vT+vec2(0.,h.y)).rgb,w=texture(uA,vT-vec2(0.,h.y)).rgb;
    vec3 lo=min(c,min(min(n,s),min(e,w))),hi=max(c,max(max(n,s),max(e,w)));c=clamp(c+(c*4.-n-s-e-w)*uF.w,lo,hi);}
  if(uF.y>0.)c*=mix(1.,texture(uAO,vT).r,uF.y);
  if(uF.z>0.)c+=texture(uRays,vT).r*SUNC.rgb*vec3(1.,.93,.8)*uF.z;
  c=mix(c,texture(uBloom,vT).rgb,uF.x);
  c*=TOP.w;
  vec2 v=vT-.5;c*=1.-dot(v,v)*.52;
  c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.1);
  c=tone(max(c,0.));
  c=mix(c,uFl.rgb,uFl.a);
  c=pow(c,vec3(1./2.2));
  c+=(hash(gl_FragCoord.xy+fract(T)*61.)-.5)/160.;
  O=vec4(c,1.);
}`;
const NORMAL_F = `in vec2 vT;out vec4 O;uniform sampler2DArray uA;uniform float uL,uK;
float h(vec2 o){vec3 c=texture(uA,vec3(vT+o/512.,uL)).rgb;return sqrt(dot(c,vec3(.3,.55,.15)));}
void main(){float x=(h(vec2(1.5,0.))-h(vec2(-1.5,0.)))+.5*(h(vec2(4.,0.))-h(vec2(-4.,0.))),y=(h(vec2(0.,1.5))-h(vec2(0.,-1.5)))+.5*(h(vec2(0.,4.))-h(vec2(0.,-4.)));
  O=vec4(clamp(vec2(x,y)*uK*.5+.5,0.,1.),h(vec2(0.)),1.);}`;
const MAP_F = `in vec2 vT;out vec4 O;uniform sampler2DArray uLand,uMask;uniform vec3 uX,uY,uZ;uniform vec4 uCol;
void main(){vec2 q=(vT*2.-1.)*1.12;float r2=dot(q,q);float e=sqrt(r2);
  vec3 rim=uCol.rgb*exp(-max(e-1.,0.)*26.);if(r2>1.){O=vec4(rim*.8,exp(-(e-1.)*26.)*.8);return;}
  float z=sqrt(1.-r2);vec3 d=uX*q.x+uY*q.y+uZ*z,a=abs(d);float f;vec2 u;
  if(a.x>=a.y&&a.x>=a.z){f=d.x>0.?0.:1.;u=vec2(d.x>0.?-d.z:d.z,d.y)/a.x;}else if(a.y>=a.z){f=d.y>0.?2.:3.;u=vec2(d.x,d.y>0.?-d.z:d.z)/a.y;}else{f=d.z>0.?4.:5.;u=vec2(d.z>0.?d.x:-d.x,d.y)/a.z;}
  u=u*(1.2732-.2732*u*u)*.5+.5;
  vec4 l=textureLod(uLand,vec3(u,f),1.);float h=l.a;vec3 c=l.rgb;
  float sh=.8+.9*(textureLod(uLand,vec3(u+vec2(.004,0.),f),1.).a-textureLod(uLand,vec3(u-vec2(.004,0.),f),1.).a)*8.;c*=clamp(sh,.4,1.5);
  if(h<uCol.a)c=uZ.x*0.+pow(uCol.rgb,vec3(1.))*mix(.25,.62,h/max(uCol.a,.01));
  c*=.45+.75*z;c+=uCol.rgb*pow(1.-z,3.)*.5;O=vec4(pow(c*1.5,vec3(1./2.2)),1.);O.rgb*=smoothstep(1.,.985,e);}`;
