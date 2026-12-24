// 2D fire: buoyant gas with a burning fuel coordinate, several layers. Writes one brightness field per frame.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define N 512
#define M 440
#define S ((N+2)*(M+2))
#define I(i,j) ((i)+(j)*(N+2))
typedef float F;
static F *u,*v,*u1,*v1,*y,*yb,*p,*dv,*w,*tmp,*tmp2,*h,*h1,*z,*z1;
static uint32_t rs=1;static F rnd(void){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs>>8)/16777216.f;}
static uint8_t P[512];static void seedn(int s){rs=s*2654435761u+1;for(int i=0;i<256;i++)P[i]=i;for(int i=255;i>0;i--){int j=rnd()*(i+1);uint8_t t=P[i];P[i]=P[j];P[j]=t;}for(int i=0;i<256;i++)P[256+i]=P[i];}
static F gr(int h,F x,F y,F z){h&=15;F a=h<8?x:y,b=h<4?y:(h==12||h==14?x:z);return((h&1)?-a:a)+((h&2)?-b:b);}
static F fd(F t){return t*t*t*(t*(t*6-15)+10);}static F lp(F t,F a,F b){return a+t*(b-a);}
static F ns(F x,F y,F z){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);x-=X;y-=Y;z-=Z;X&=255;Y&=255;Z&=255;F a=fd(x),b=fd(y),c=fd(z);int A=P[X]+Y,AA=P[A&255]+Z,AB=P[(A+1)&255]+Z,B_=P[(X+1)&255]+Y,BA=P[B_&255]+Z,BB=P[(B_+1)&255]+Z;
 return lp(c,lp(b,lp(a,gr(P[AA],x,y,z),gr(P[BA],x-1,y,z)),lp(a,gr(P[AB],x,y-1,z),gr(P[BB],x-1,y-1,z))),lp(b,lp(a,gr(P[AA+1],x,y,z-1),gr(P[BA+1],x-1,y,z-1)),lp(a,gr(P[AB+1],x,y-1,z-1),gr(P[BB+1],x-1,y-1,z-1))));}
static inline F smp(const F*a,F x,F yy){if(x<.5f)x=.5f;if(x>N+.5f)x=N+.5f;if(yy<.5f)yy=.5f;if(yy>M+.5f)yy=M+.5f;int i=(int)x,j=(int)yy;F s=x-i,t=yy-j;const F*q=a+I(i,j);return (1-t)*((1-s)*q[0]+s*q[1])+t*((1-s)*q[N+2]+s*q[N+3]);}
static void adv(F*d,const F*s,const F*uu,const F*vv,F dt,int mac){
  for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);F mx=i-.5f*dt*uu[k],my=j-.5f*dt*vv[k];F a=smp(uu,mx,my),b=smp(vv,mx,my);tmp[k]=smp(s,i-dt*a,j-dt*b);}
  if(!mac){memcpy(d,tmp,S*4);return;}
  for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);F bk=smp(tmp,i+dt*uu[k],j+dt*vv[k]);F c=tmp[k]+.5f*(s[k]-bk);
    F x=i-dt*uu[k],yy=j-dt*vv[k];if(x<.5f)x=.5f;if(x>N+.5f)x=N+.5f;if(yy<.5f)yy=.5f;if(yy>M+.5f)yy=M+.5f;int q=I((int)x,(int)yy);F lo=fminf(fminf(s[q],s[q+1]),fminf(s[q+N+2],s[q+N+3])),hi=fmaxf(fmaxf(s[q],s[q+1]),fmaxf(s[q+N+2],s[q+N+3]));tmp2[k]=c<lo?lo:c>hi?hi:c;}
  memcpy(d,tmp2,S*4);}
static void bnd(void){for(int j=0;j<=M+1;j++){u[I(0,j)]=u[I(1,j)];u[I(N+1,j)]=u[I(N,j)];v[I(0,j)]=v[I(1,j)];v[I(N+1,j)]=v[I(N,j)];y[I(0,j)]=y[I(N+1,j)]=0;h[I(0,j)]=h[I(N+1,j)]=0;}
  for(int i=0;i<=N+1;i++){v[I(i,0)]=fmaxf(0,v[I(i,1)])*.3f;u[I(i,0)]=u[I(i,1)];v[I(i,M+1)]=v[I(i,M)];u[I(i,M+1)]=u[I(i,M)];y[I(i,0)]=0;y[I(i,M+1)]=y[I(i,M)];h[I(i,0)]=0;h[I(i,M+1)]=h[I(i,M)];}}
static void proj(const F*src,int it){for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);dv[k]=.5f*(u[k+1]-u[k-1]+v[k+N+2]-v[k-N-2])-src[k];}
  F om=1.86f;for(int n=0;n<it;n++)for(int c=0;c<2;c++)for(int j=1;j<=M;j++){F*q=p+I(0,j);const F*d=dv+I(0,j);
    #pragma GCC ivdep
    for(int i=1+((j+c)&1);i<=N;i+=2)q[i]+=om*(.25f*(q[i-1]+q[i+1]+q[i-N-2]+q[i+N+2]-d[i])-q[i]);}
  for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);u[k]-=.5f*(p[k+1]-p[k-1]);v[k]-=.5f*(p[k+N+2]-p[k-N-2]);}
  for(int i=0;i<=N+1;i++){p[I(i,0)]=p[I(i,1)];p[I(i,M+1)]=0;}for(int j=0;j<=M+1;j++)p[I(0,j)]=p[I(N+1,j)]=0;}
int main(int c,char**a){const F TS=.78f,DU=5.5f;int seed=atoi(a[1]),frames=atoi(a[2]),pre=atoi(a[3]);FILE*cf=fopen(a[4],"r");FILE*of=fopen(a[5],"wb");
  // config: buoyancy, burn rate, confinement, drag, gain, then sources: x0 x1 y amp thick
  F B,K,E,D,G,WN;int ns_;fscanf(cf,"%f %f %f %f %f %f %d",&B,&K,&E,&D,&G,&WN,&ns_);F sx0[16],sx1[16],sy0[16],sy1[16],sa[16],st[16],sf[16];for(int i=0;i<ns_;i++)fscanf(cf,"%f %f %f %f %f %f %f",sx0+i,sx1+i,sy0+i,sy1+i,sa+i,st+i,sf+i);
  seedn(seed);F**al[]={&u,&v,&u1,&v1,&y,&yb,&p,&dv,&w,&tmp,&tmp2,&h,&h1,&z,&z1};for(int i=0;i<15;i++)*al[i]=calloc(S,4);F*src=calloc(S,4);float*acc=calloc(N*M,4);uint16_t*o=malloc(N*M*2);
  const int sub=4;F dt=TS/60/sub;F time=0;
  for(int f=-pre;f<frames;f++){memset(acc,0,N*M*4);
    for(int s=0;s<sub;s++){time+=dt;memset(src,0,S*4);
      for(int q=0;q<ns_;q++){int i0=sx0[q],i1=sx1[q];for(int i=i0;i<=i1;i++){F t=(i-sx0[q])/(sx1[q]-sx0[q]);F cy=sy0[q]+(sy1[q]-sy0[q])*t;F env=1-powf(fabsf(2*t-1),3);
          F am=.68f+1.4f*ns(i*sf[q],q*7.3f+seed,time*.9f)+.9f*ns(i*sf[q]*2.7f,q*3.1f+9,time*2.3f)+.35f*ns(q*5.f,1.5f,time*.5f);am=am<0?0:am>1.3f?1.3f:am;am*=env*sa[q];if(am<.02f)continue;
          for(int j=(int)(cy-3*st[q]);j<=cy+3*st[q];j++)if(j>1&&j<M){F e=(j-cy)/st[q];F g=am*expf(-e*e);int k=I(i,j);F yy=g>1?1:g;if(yy>y[k])y[k]+=(yy-y[k])*fminf(1,60*dt);F zz=.5f+1.1f*ns(i*.11f,q*9.f+j*.03f,time*5.f)+.7f*ns(i*.27f+3,q*5.f+j*.05f,time*8.f);z[k]+=(zz-z[k])*fminf(1,90*dt)*yy;v[k]+=g*260*dt;src[k]+=g*WN;}}}
      // forces
      for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);w[k]=.5f*(v[k+1]-v[k-1]-u[k+N+2]+u[k-N-2]);}
      for(int j=2;j<M;j++)for(int i=2;i<N;i++){int k=I(i,j);F gx=.5f*(fabsf(w[k+1])-fabsf(w[k-1])),gy=.5f*(fabsf(w[k+N+2])-fabsf(w[k-N-2]));F l=1/(sqrtf(gx*gx+gy*gy)+1e-3f);F hot=fminf(1,h[k]*1.6f);
        u[k]+=dt*(E*gy*l*w[k]);v[k]+=dt*(-E*gx*l*w[k]+B*hot);F dr=1/(1+dt*D);v[k]*=dr;if(v[k]<0)v[k]*=1/(1+dt*5);u[k]*=1/(1+dt*DU);}
      { // small turbulence, stronger in the hot gas
        static F tx[(N/8+2)*(M/8+2)],ty[(N/8+2)*(M/8+2)];int W=N/8+2;for(int j=0;j<M/8+2;j++)for(int i=0;i<W;i++){F X=i*8/34.f,Y=j*8/34.f-time*7.f;tx[i+j*W]=ns(X,Y,time*2.2f)+.7f*ns(X*2.3f+5,Y*2.3f,time*3.5f);ty[i+j*W]=ns(X+31,Y+17,time*2.2f);}
        for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);F x=i/8.f,yy=j/8.f;int a_=x,b=yy;F s1=x-a_,t=yy-b;const F*q=tx+a_+b*W;F n1=(1-t)*((1-s1)*q[0]+s1*q[1])+t*((1-s1)*q[W]+s1*q[W+1]);q=ty+a_+b*W;F n2=(1-t)*((1-s1)*q[0]+s1*q[1])+t*((1-s1)*q[W]+s1*q[W+1]);F hh=.25f+fminf(1,h[k]*2);u[k]+=dt*2600*n1*hh;v[k]+=dt*1500*n2*hh;} }
      bnd();proj(src,s==0?26:18);bnd();
      memcpy(u1,u,S*4);memcpy(v1,v,S*4);adv(u,u1,u1,v1,dt,1);adv(v,v1,u1,v1,dt,1);memcpy(yb,y,S*4);adv(y,yb,u1,v1,dt,1);memcpy(h1,h,S*4);adv(h,h1,u1,v1,dt,0);memcpy(z1,z,S*4);adv(z,z1,u1,v1,dt,1);
      for(int j=1;j<=M;j++)for(int i=1;i<=N;i++){int k=I(i,j);F q=y[k];F up=(F)j/M;y[k]=fmaxf(0,q-dt*K*(.62f+.8f*(1-q)+.5f*up));F tg=q>.02f?fminf(1,q*2.2f):0;h[k]+=(tg-h[k])*(tg>h[k]?1:fminf(1,dt*4.5f));}
      bnd();
      if(f>=0){const F ss[3]={0,.333f,.667f};for(int j=1;j<=M;j++){float*A=acc+(M-j)*N;for(int i=1;i<=N;i++){int k=I(i,j);if(y[k]<.005f&&y[k-1]<.005f&&y[k+1]<.005f&&smp(y,i-dt*u[k],j-dt*v[k])<.005f)continue;
        for(int r=0;r<3;r++){F X=i-ss[r]*dt*u[k],Y=j-ss[r]*dt*v[k];F q=smp(y,X,Y);
          F e=(q-.08f)*2.3f;e=e<0?0:e>1?1:e;F b=e*e*(3-2*e);F fr=(q-.80f)*5.5f;fr=fr<0?0:fr>1?1:fr;b*=(1-.93f*fr*fr)*(1.25f-.55f*q);F zz=smp(z,X,Y);zz=zz<0?0:zz>1?1:zz;b*=.22f+1.15f*zz*zz*(3-2*zz);A[i-1]+=b*.3333f;}}}}
    }
    if(f>=0){for(int k=0;k<N*M;k++){float e=acc[k]/sub*G;e=sqrtf(e)*65535/2;o[k]=e>65535?65535:e;}fwrite(o,2,N*M,of);}
  }
  return 0;}
