// se compila sola la primera vez (rutas.lib); a mano: gcc -O3 -march=native -ffast-math -shared -fPIC -o clips.so clips.c -lm
// planos de fondo propios, calculados por píxel: pasillo de servidores, pasillo de código, túnel de neón, terreno, nebulosa y planeta
#include <math.h>
#include <stdint.h>
typedef struct{float x,y,z;}v3;
static inline float fr_(float x){return x-floorf(x);}
static inline float h1(int a,int b,int c){uint32_t n=(uint32_t)a*374761393u+(uint32_t)b*668265263u+(uint32_t)c*2147483647u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777216.f;}
static inline float mx(float a,float b){return a>b?a:b;}static inline float mn(float a,float b){return a<b?a:b;}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float tx(const float*T,int N,float u,float v){u=fr_(u)*N;v=fr_(v)*N;int i=(int)u,j=(int)v;float a=u-i,b=v-j;i%=N;j%=N;int i1=(i+1)%N,j1=(j+1)%N;return (T[j*N+i]*(1-a)+T[j*N+i1]*a)*(1-b)+(T[j1*N+i]*(1-a)+T[j1*N+i1]*a)*b;}
static inline void put(unsigned char*o,float R,float G,float B){o[0]=(unsigned char)(255*(1-expf(-mx(0,R)*1.25f)));o[1]=(unsigned char)(255*(1-expf(-mx(0,G)*1.25f)));o[2]=(unsigned char)(255*(1-expf(-mx(0,B)*1.25f)));}
// ---- pared de servidores: z a lo largo, y a lo alto
static void rack(float z,float y,float t,int lado,float px,const float*c,const float*c2,float al,float*o){
  float rz=z/.92f;int k=(int)floorf(rz);float u=fr_(rz);float hueco=ss(.0f,.02f+px,u)*ss(1.f,.98f-px,u);float ry=(y+1.6f)/.105f;int f=(int)floorf(ry);float v=fr_(ry);float un=ss(0,.10f+px*4,v)*ss(1,.90f-px*4,v);
  float tip=h1(k,f,lado*7+3);float base=.020f+.022f*un*hueco;float luz=0,luz2=0;int apag=h1(k,f/3,lado+11)>.86f;
  if(u>.06f&&u<.94f&&!apag&&y>-1.5f&&y<1.55f){
    float q=(u-.06f)/.88f*26;int n=(int)q;float a=fr_(q)-.5f,b=(v-.5f)*1.9f;float d=sqrtf(a*a+b*b);float pt=ss(.42f+px*9,.20f,d);
    float bl=h1(n+k*31,f,lado);float vel=1.5f+9*h1(f,k,5);float on=h1((int)floorf(t*vel+bl*17),n+f*13,k+lado)>.42f?1:.12f;
    if(tip<.50f){if(n<9)luz=pt*on*(.5f+.7f*bl);if(n==23||n==24)luz2=pt*(on>.5f);}
    else if(tip<.72f){float g=ss(.44f+px*4,.30f,fabsf(v-.5f));float w=ss(.5f,.44f,fabsf(a));luz=g*w*(n<(int)(8+14*h1((int)floorf(t*2.2f),f,k))?.55f:.04f)*(n<24);}
    else if(tip<.80f)luz=.16f*ss(.46f,.40f,fabsf(v-.5f));
    base+=.012f*((n&1)?1:0)*un;
  }
  for(int i=0;i<3;i++)o[i]+=al*(base*(i==2?1.5f:i==1?1.2f:.9f)*hueco+luz*c[i]*1.7f+luz2*c2[i]*1.9f);
}
void pasillo(int W,int H,float t,float vel,float x0,float yaw,float pit,float roll,int seed,const float*c,const float*c2,float techo,unsigned char*O){
  float cy=cosf(yaw),sy=sinf(yaw),cr=cosf(roll),sr=sinf(roll);float Z=vel*t+seed*3.7f;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float a=(i-W*.5f)/W*1.12f,b=-(j-H*.5f)/W*1.12f+pit;float a2=a*cr-b*sr,b2=a*sr+b*cr;float dx=a2*cy+sy,dz=-a2*sy+cy,dy=b2;float o[3]={0,0,0};
    float x=x0,tw=dx>0?(1.05f-x)/mx(dx,1e-4f):(-1.05f-x)/mn(dx,-1e-4f);int lado=dx>0;float tf=dy<0?-1.6f/mn(dy,-1e-4f):1.75f/mx(dy,1e-4f);
    if(tw<tf){float z=Z+dz*tw,y=dy*tw;float d=tw*sqrtf(dx*dx+dy*dy+dz*dz);float px=mn(.22f,d*.0012f/mx(.08f,fabsf(dx)));rack(z,y,t,lado,px,c,c2,expf(-d*.17f)*mn(1,1.25f),o);}
    else if(dy<0){float zf=Z+dz*tf,xf=x+dx*tf,y=dy*tw;float d=tw*sqrtf(dx*dx+dy*dy+dz*dz);float o2[3]={0,0,0};rack(Z+dz*tw,-3.2f-y,t,lado,.09f,c,c2,expf(-d*.19f),o2);float g=.34f+.10f*(fr_(xf/.52f)<.02f||fr_(zf/.52f)<.02f?-1:0);for(int k=0;k<3;k++)o[k]=o2[k]*g+.004f;}
    else {float zf=Z+dz*tf,xf=x+dx*tf;float d=tf*sqrtf(dx*dx+dy*dy+dz*dz);float l=ss(.16f,.12f,fabsf(xf))*ss(.44f,.40f,fabsf(fr_(zf/2.2f)-.5f));for(int k=0;k<3;k++)o[k]=(l*techo*(k==0?.85f:k==1?.95f:1.1f)+.012f)*expf(-d*.12f);}
    float dd=expf(-mx(0,(1.f/mx(.05f,fabsf(dx)))*.05f));float cen=expf(-(a*a*30+b*b*22));for(int k=0;k<3;k++)o[k]+=c[k]*.05f*cen;(void)dd;put(O+((long)j*W+i)*3,o[0],o[1],o[2]);
  }
}
// ---- pasillo hecho de símbolos: G = atlas n×gh×gw (0..1)
static float glifo(const float*G,int n,int gw,int gh,float cu,float cv,int k,float t,int lado,float px){
  int c=(int)floorf(cu),r=(int)floorf(cv);float per=40+30*h1(c,lado,2);float v=9+15*h1(c,lado,1);float cab=fmodf(t*v+h1(c,lado,3)*400,per);float d=cab-fmodf((float)((r%4096)+4096*8),per);if(d<0)d+=per;float b=expf(-d/9.f)+(d<1?1.4f:0)+.03f;
  int g=(int)(h1(c,r,(int)floorf(t*5+h1(r,c,9)*8))*n);int x=(int)(fr_(cu)*gw),y=(int)(fr_(cv)*gh);float q=G[(g*gh+y)*gw+x];q=q*(1-px)+.32f*px;return q*b;
}
void matriz(int W,int H,float t,float vel,float roll,float yaw,const float*G,int n,int gw,int gh,const float*c,unsigned char*O){
  float cr=cosf(roll),sr=sinf(roll),cy=cosf(yaw),sy=sinf(yaw);float Z=vel*t;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float a=(i-W*.5f)/W*1.2f,b=-(j-H*.5f)/W*1.2f;float a2=a*cr-b*sr,dy=a*sr+b*cr;float dx=a2*cy+sy,dz=-a2*sy+cy;float tw=1.f/mx(1e-4f,fabsf(dx)),tf=1.7f/mx(1e-4f,fabsf(dy));float q,d;
    if(tw<tf){float z=Z+dz*tw,y=dy*tw;d=tw;float px=cl(d*.10f-.5f);q=glifo(G,n,gw,gh,(dx>0?z:-z)/.060f,-y/.100f,0,t,dx>0,px);}
    else{float z=Z+dz*tf,x=dx*tf;d=tf;float px=cl(d*.10f-.5f);q=glifo(G,n,gw,gh,x/.060f,(dy>0?z:-z)/.100f,0,t,2+(dy>0),px);}
    q*=expf(-d*.13f)*2.2f;float w=mx(0,q-1.2f);float cen=.10f*expf(-(a*a+b*b)*26);put(O+((long)j*W+i)*3,q*c[0]+w+cen*c[0],q*c[1]+w+cen*c[1],q*c[2]+w+cen*c[2]);
  }
}
void tunel(int W,int H,float t,float vel,int lados,float giro,const float*c,const float*c2,unsigned char*O){
  float P=6.2831853f/lados;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float a=(i-W*.5f)/W+.05f*sinf(t*.7f),b=(j-H*.5f)/W+.04f*cosf(t*.9f);float r=sqrtf(a*a+b*b)+1e-4f;float z0=.34f/r;float an=atan2f(b,a)+giro*(z0+t*.6f);float m=fmodf(an+50*P,P)-P/2;float d=r*cosf(m);float z=.34f/d+vel*t;float f=expf(-.34f/d*.16f);
    float u=fr_(z*.5f);float ln=expf(-powf((u-.5f)/(.030f),2))*1.9f+expf(-powf((u-.5f)/(.14f),2))*.38f;float ar=expf(-powf((fabsf(m)-P/2)/.030f,2))*.55f;int k=(int)floorf(z*.5f);float s=h1(k,3,7);int par=k&1;float tr=.05f*(fr_(z*4)<.06f)+.03f*(fr_(m*9)<.05f);float br=.35f+.9f*(s>.25f);
    float*cc=(float*)(par?c2:c);float q=(ln*br)*f;float o[3];for(int g=0;g<3;g++)o[g]=q*cc[g]+(ar*.8f*c[g]+tr*c2[g])*f+mx(0,q-1.1f)*.7f;put(O+((long)j*W+i)*3,o[0],o[1],o[2]);
  }
}
// ---- vuelo sobre un planeta: T = relieve periódico N×N (0..1)
void terreno(int W,int H,float t,float vel,float alt,float pit,const float*T,int N,const float*c,const float*cs,float solx,unsigned char*O){
  float E=1.f/26;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float a=(i-W*.5f)/W*1.1f,b=-(j-H*.5f)/W*1.1f+pit;float n=1/sqrtf(1+a*a+b*b);float dx=a*n,dy=b*n,dz=n;float X=3+.4f*sinf(t*.3f),Z=vel*t;float s=.4f,hit=0;float h=0;int k;
    for(k=0;k<150;k++){float x=X+dx*s,z=Z+dz*s,y=alt+dy*s;h=tx(T,N,x*E,z*E);h=h*h*3.4f;float g=y-h;if(g<.002f*s){hit=1;break;}if(y>4&&dy>0)break;s+=mx(.012f*s,g*.42f);if(s>60)break;}
    float sx=(a-solx),sb=b+.10f;float sol=expf(-(sx*sx+sb*sb)*170)*3.2f+expf(-(sx*sx+sb*sb)*9)*.55f;float hz=expf(-fabsf(b+.12f)*4.2f);float o[3];float cielo[3];for(int g=0;g<3;g++)cielo[g]=hz*cs[g]*.55f+sol*(cs[g]*.7f+.3f)*(b>-.4f);
    if(b>-.05f){float st=h1(i/2,j/2,5);if(st>.9985f)for(int g=0;g<3;g++)cielo[g]+=.7f*cl(b*2);}
    if(hit&&s<60){float x=X+dx*s,z=Z+dz*s;float e=.02f+.004f*s;float hx=tx(T,N,(x+e)*E,z*E),hz2=tx(T,N,x*E,(z+e)*E),h0=tx(T,N,x*E,z*E);float nx=-(hx*hx-h0*h0)*3.4f/e,nz=-(hz2*hz2-h0*h0)*3.4f/e;float nn=1/sqrtf(nx*nx+1+nz*nz);float li=mx(0,(nx*solx*1.4f+.18f+nz*.95f)*nn);float rim=powf(cl(1+(dx*nx+dy+dz*nz)*nn),3)*.5f;float dt=tx(T,N,x*.31f,z*.31f);float f=1-expf(-s*.055f);
      for(int g=0;g<3;g++){float co=(c[g]*(.35f+.9f*dt))*(li*1.5f+.05f)+rim*cs[g]*.35f*li;o[g]=co*(1-f)+cielo[g]*f*.9f;}}
    else for(int g=0;g<3;g++)o[g]=cielo[g];
    put(O+((long)j*W+i)*3,o[0],o[1],o[2]);
  }
}
// ---- vuelo dentro de una nebulosa: capas de ruido que crecen + estrellas en 3D
void nebulosa(int W,int H,float t,float vel,float giro,const float*T,int N,const float*c1,const float*c2,const float*c3,float den,unsigned char*O){
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float a=(i-W*.5f)/W,b=(j-H*.5f)/W;float ca=cosf(giro*t),sa=sinf(giro*t);float x=a*ca-b*sa,y=a*sa+b*ca;float R=0,G=0,B=0;
    for(int k=0;k<5;k++){float q=fr_(t*vel+k*.2f);float s=powf(3.2f,1-q)*.22f;float w=sinf(q*3.14159f);w*=w;float u=x*s+k*.37f+.2f,v=y*s+k*.61f;float wx=tx(T,N,u*.7f+.3f,v*.7f)-.5f,wy=tx(T,N,u*.7f,v*.7f+.4f)-.5f;float n=tx(T,N,u+wx*.35f,v+wy*.35f);float m=tx(T,N,u*2.3f+wy*.2f,v*2.3f-wx*.2f);float d=mx(0,n-.46f)*2.6f;d=d*d*(.45f+1.1f*m)*w*den;float h=cl((m-.3f)*1.8f);float e=mx(0,n-.70f)*3*w*den;
      R+=d*(c1[0]+(c2[0]-c1[0])*h)+e*c3[0];G+=d*(c1[1]+(c2[1]-c1[1])*h)+e*c3[1];B+=d*(c1[2]+(c2[2]-c1[2])*h)+e*c3[2];}
    for(int k=0;k<7;k++){float q=fr_(t*vel*1.6f+k/7.f);float s=26*(1-q)+2.5f;float gx=x*s+k*13.1f,gy=y*s+k*7.7f;int ix=(int)floorf(gx),iy=(int)floorf(gy);float r=h1(ix,iy,k);if(r>.80f){float px=fr_(gx)-.2f-.6f*h1(ix,iy,k+20),py=fr_(gy)-.2f-.6f*h1(ix,iy,k+40);float d=(px*px+py*py)/(s*s)*W*W;float l=expf(-d*.18f/(1+q*3))*q*(1-ss(.86f,1,q))*1.8f*h1(iy,ix,k)+expf(-d*.010f)*.05f*q;R+=l;G+=l*.97f;B+=l*1.05f;}}
    put(O+((long)j*W+i)*3,R,G,B);
  }
}
// ---- planeta girando: T = textura MH×MW×3 (0..1) equirectangular
void planeta(int W,int H,float t,float cx,float cy,float rad,float vel,float incl,float lx,float ly,float lz,const float*M,int MW,int MH,const float*at,unsigned char*O){
  float ci=cosf(incl),si=sinf(incl);float ln=1/sqrtf(lx*lx+ly*ly+lz*lz);lx*=ln;ly*=ln;lz*=ln;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float x=((i-W*cx)/W)/rad,y=-((j-H*cy)/W)/rad;float r2=x*x+y*y;float o[3]={0,0,0};
    if(r2<1){float z=sqrtf(1-r2);float X=x*ci-y*si,Y=x*si+y*ci;float lo=atan2f(X,z)/6.2831853f+t*vel,la=asinf(cl((Y+1)/2)*2-1)/3.14159265f;float u=fr_(lo)*MW,v=(.5f-la)*(MH-1);int a=(int)u%MW,b=(int)v;if(b>MH-2)b=MH-2;int a1=(a+1)%MW;float fu=u-(int)u,fv=v-b;float l=mx(0,x*lx+y*ly+z*lz);float fz=powf(1-z,2.6f);
      for(int g=0;g<3;g++){float q=(M[(b*MW+a)*3+g]*(1-fu)+M[(b*MW+a1)*3+g]*fu)*(1-fv)+(M[((b+1)*MW+a)*3+g]*(1-fu)+M[((b+1)*MW+a1)*3+g]*fu)*fv;o[g]=q*(l*1.75f+.012f)+at[g]*fz*(l*1.6f+.05f);}
      float ed=cl((1-sqrtf(r2))*rad*W);for(int g=0;g<3;g++)o[g]*=ed;}
    float r=sqrtf(r2);if(r>=1){float h=expf(-(r-1)*16)*mx(0,(x*lx+y*ly)/r+.35f);for(int g=0;g<3;g++)o[g]+=at[g]*h*.75f;float s=h1(i/2,j/2,9);if(s>.9982f){float k=h1(j,i,3);for(int g=0;g<3;g++)o[g]+=.15f+.7f*k*k;}}
    put(O+((long)j*W+i)*3,o[0],o[1],o[2]);
  }
}
