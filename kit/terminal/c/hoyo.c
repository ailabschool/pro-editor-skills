// se compila sola la primera vez (rutas.lib); a mano: gcc -O3 -march=native -ffast-math -shared -fPIC -o hoyo.so hoyo.c -lm
// agujero negro de Schwarzschild (rs = 1): cada píxel es un rayo de luz que se integra hacia atrás hasta caer, cruzar el disco o escapar
#include <math.h>
#include <string.h>
#define RI 3.0f
#define RO 13.0f
static inline float frac(float x){return x-floorf(x);}
// M: H*W*12 floats → 3 cruces (r, phi, doppler) + destino (tipo, u, v)
void mapa(int W,int H,float dist,float incl,float fov,float ox,float oy,int y0,int y1,float*M){
  float ci=cosf(incl),si=sinf(incl);float cam[3]={0,dist*si,-dist*ci};float f[3]={0,-si,ci},u[3]={0,ci,si},r[3]={1,0,0};
  for(int j=y0;j<y1;j++)for(int i=0;i<W;i++){
    float a=((i+.5f)/W-.5f-ox)*fov, b=-((j+.5f)/H-.5f-oy)*fov*H/W; float v[3],p[3];float n=0;
    for(int k=0;k<3;k++){v[k]=f[k]+a*r[k]+b*u[k];n+=v[k]*v[k];p[k]=cam[k];} n=1/sqrtf(n);for(int k=0;k<3;k++)v[k]*=n;
    float hx=p[1]*v[2]-p[2]*v[1],hy=p[2]*v[0]-p[0]*v[2],hz=p[0]*v[1]-p[1]*v[0];float h2=1.5f*(hx*hx+hy*hy+hz*hz);
    float*o=M+((long)j*W+i)*12;memset(o,0,48);int c=0,tipo=1;
    for(int s=0;s<900;s++){
      float r2=p[0]*p[0]+p[1]*p[1]+p[2]*p[2],R=sqrtf(r2);if(R<1.01f){tipo=0;break;} if(R>dist*1.25f&&(p[0]*v[0]+p[1]*v[1]+p[2]*v[2])>0)break;
      float dt=.055f*R; if(R<4)dt=.035f*R; float py=p[1]; float dy=fabsf(p[1]); if(R<RO*1.1f&&dy<.6f&&dt>.12f+dy*.6f)dt=.12f+dy*.6f;
      // Verlet
      float q=-h2/(r2*r2*R);float ax=q*p[0],ay=q*p[1],az=q*p[2];float x0=p[0],y00=p[1],z0=p[2];
      p[0]+=v[0]*dt+.5f*ax*dt*dt;p[1]+=v[1]*dt+.5f*ay*dt*dt;p[2]+=v[2]*dt+.5f*az*dt*dt;
      r2=p[0]*p[0]+p[1]*p[1]+p[2]*p[2];R=sqrtf(r2);q=-h2/(r2*r2*R);v[0]+=.5f*(ax+q*p[0])*dt;v[1]+=.5f*(ay+q*p[1])*dt;v[2]+=.5f*(az+q*p[2])*dt;
      if(py*p[1]<0&&c<3){float t=py/(py-p[1]);float x=x0+(p[0]-x0)*t,z=z0+(p[2]-z0)*t;float q2=sqrtf(x*x+z*z);
        if(q2>RI*.96f&&q2<RO){float vn=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);float be=sqrtf(.5f/(q2-1));float co=(-z*v[0]+x*v[2])/q2*vn; // giro del disco; el rayo va hacia atrás
          o[c*3]=q2;o[c*3+1]=atan2f(z,x);o[c*3+2]=sqrtf(1-1.0f/q2)*sqrtf(1-be*be)/(1+be*co);c++;}}
    }
    o[9]=tipo;if(tipo){float n=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);o[10]=atan2f(v[0],v[2])/6.2831853f+.5f;o[11]=asinf(v[1]*n)/3.14159265f+.5f;}
  }
}
static inline float tex(const float*T,int TW,int TH,float u,float v){u=frac(u)*TW;v=v*(TH-1);if(v<0)v=0;if(v>TH-1.001f)v=TH-1.001f;int i=(int)u,j=(int)v;float a=u-i,b=v-j;int i1=(i+1)%TW;i%=TW;
  return (T[j*TW+i]*(1-a)+T[j*TW+i1]*a)*(1-b)+(T[(j+1)*TW+i]*(1-a)+T[(j+1)*TW+i1]*a)*b;}
// pinta: mp = mapa, T = ruido (TH filas de radio × TW de ángulo), E = estrellas; z,cx,cy,ro = acercamiento, centro y giro; sel = 0..1 atenúa todo menos el arco de arriba
void pinta(int W,int H,const float*M,int MW,int MH,const float*T,int TW,int TH,const float*E,int EW,int EH,float t,float zo,float cx,float cy,float ro,float sel,float expo,const float*col,unsigned char*O){
  float cr=cosf(ro)/zo,sr=sinf(ro)/zo;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    float x=(i-W*.5f),y=(j-H*.5f);float a=(x*cr-y*sr)*MW/W+cx*MW,b=(x*sr+y*cr)*MW/W+cy*MH;int mi=(int)a,mj=(int)b;unsigned char*o=O+((long)j*W+i)*3;
    if(mi<0||mj<0||mi>=MW||mj>=MH){o[0]=o[1]=o[2]=0;continue;}
    const float*m=M+((long)mj*MW+mi)*12;float R=0,G=0,B=0,tr=1;
    for(int c=0;c<3;c++){float r=m[c*3];if(r<=0)break;float ph=m[c*3+1],d=m[c*3+2];float u=(r-RI)/(RO-RI);if(u<0)u=0;
      float w=1.9f*powf(r,-1.5f)*6;float T0=5.f;float s=0;for(int k=0;k<2;k++){float q=t/T0+k*.5f;float f=frac(q);float g=1-fabsf(2*f-1);float an=ph/6.2831853f-w*(f-.5f)*T0/6.2831853f+floorf(q)*.37f+k*.13f;
        s+=g*(.60f*tex(T,TW,TH,an,u)+.40f*tex(T,TW,TH,an*3,frac(u*2.7f)*.98f));}
      float e=expf(-u*2.6f)*(u<.03f?u/.03f:1)*(u>.75f?(1-u)/.25f:1);float I=e*(.18f+2.6f*s*s*s*1.6f)*powf(d*1.12f,3.0f)*expo;float al=fminf(1,e*2.2f*(.35f+s));
      float k=1;if(sel>0){int arriba=(c==0&&sinf(ph)>-.05f&&b<MH*.503f);k=arriba?1+.35f*sel:1-.86f*sel;}
      float hot=fminf(1.f,fmaxf(0.f,(d-.75f)*.9f+I*.35f));
      R+=tr*I*k*(col[0]+(1.25f-col[0])*hot);G+=tr*I*k*(col[1]+(1.12f-col[1])*hot);B+=tr*I*k*(col[2]+(1.0f-col[2])*hot);tr*=1-al*.93f;}
    if(m[9]>.5f&&tr>.02f){float s=tex(E,EW,EH,m[10]+t*.0006f,m[11])*tr*(1-.8f*sel);R+=s*.92f;G+=s*.96f;B+=s;}
    R=1-expf(-R*1.5f);G=1-expf(-G*1.5f);B=1-expf(-B*1.5f);o[0]=(unsigned char)(255*R);o[1]=(unsigned char)(255*G);o[2]=(unsigned char)(255*B);
  }
}
