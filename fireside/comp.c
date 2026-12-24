// Puts the room, its lights, the fire, the snow and the sparks together, one 4K frame at a time.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <omp.h>
#include "bk1.h"
#define W 3840
#define H 2160
#define N 1440
#define FN 512
#define FM 440
typedef float F;
#define TAU 6.283185307f
static void*rd(const char*p,size_t n){FILE*f=fopen(p,"rb");if(!f){fprintf(stderr,"missing %s\n",p);exit(1);}void*b=aligned_alloc(64,(n+63)/64*64);if(fread(b,1,n,f)!=n){fprintf(stderr,"short %s\n",p);exit(1);}fclose(f);return b;}
typedef union{F f;int32_t i;}U;
#pragma GCC push_options
static inline F fl2(F x){U u;u.f=x;F e=(F)((u.i>>23)-127);U v;v.i=(u.i&0x7fffff)|0x3f800000;F m=v.f;return e+((((((-.0251260016f*m+.270067311f)*m-1.24809108f)*m+3.24975407f)*m-5.30206217f)*m+6.090122f)*m-3.03466204f);}
static inline F fe2(F x){x=x<-20.f?-20.f:x;F fl=floorf(x);F t=x-fl;F p=((((.00189511398f*t+.00894626568f)*t+.0558631622f)*t+.240140853f)*t+.6931546f)*t+1.f;U u;u.f=p;u.i+=((int32_t)fl)<<23;return u.f;}
#pragma GCC pop_options
static inline F curve(F v){v=(fl2(v>1e-10f?v:1e-10f)+12.47393f)*(1.f/16.5f);v=v<0?0:v>1?1:v;F a=v*v,b=a*a;F y=15.5f*b*a-40.14f*b*v+31.96f*b-6.868f*a*v+.4298f*a+.1191f*v-.00232f;y=y<1e-6f?1e-6f:y>1?1:y;return fe2(1.24f*fl2(y));}
#define SAT 1.12f
static F *base,*Lf,*Mf,*Rf,*Co,*tr,*mA,*mB,*mS,*wt,*bn;static uint16_t*fA,*fB;
// regions
#define FX0 2704
#define FY1 1452
#define FRW 708
#define FRH 609
#define FY0 (FY1-FRH)
#define SX0 704
#define SY0 0
#define SW 840
#define SH 1552
#define PX0 2640
#define PY0 960
#define PW 820
#define PH 560
#define EX0 2680
#define EY0 1176
// steam over the mug
#define MX0 2150
#define MY0 1290
#define MW 280
#define MH 420
static F*flame[3],*snow,*spark,*bl[5][3];static int bw_[5]={480,240,120,60,30},bh_[5]={270,135,68,34,17};
static F lut[3][4097];static F fireGain=3.6f,steamG=1.f;
typedef struct{F t0,x,y,vx,vy,life,b,k,rise,g,w,wf,wp,r;}Sp;static Sp*sp;static int nsp;
typedef struct{F x,y0,Hh,A,ph,r,b,dr,warm;int n,k;}Fl;static Fl fk[2400];static int nfk;
static uint32_t rs=12345;static F rnd(void){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return(rs>>8)/16777216.f;}
static void splat(F*b,int w,int h,F cx,F cy,F s,F amp){int r=(int)(3*s+1.5f);int x0=(int)cx-r,x1=(int)cx+r+1,y0=(int)cy-r,y1=(int)cy+r+1;if(x1<0||y1<0||x0>=w||y0>=h)return;F k=-.5f/(s*s);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=w)x1=w-1;if(y1>=h)y1=h-1;F ex[128];for(int x=x0;x<=x1;x++)ex[x-x0]=expf((x-cx)*(x-cx)*k);for(int y=y0;y<=y1;y++){F ey=amp*expf((y-cy)*(y-cy)*k);for(int x=x0;x<=x1;x++)b[y*w+x]+=ey*ex[x-x0];}}
static void disc(F*b,int w,int h,F cx,F cy,F R,F amp){int r=(int)(R+3);for(int y=(int)cy-r;y<=(int)cy+r;y++)if(y>=0&&y<h)for(int x=(int)cx-r;x<=(int)cx+r;x++)if(x>=0&&x<w){F d=sqrtf((x-cx)*(x-cx)+(y-cy)*(y-cy));F a=(R+1.2f-d)/2.4f;a=a<0?0:a>1?1:a;b[y*w+x]+=amp*a*a*(3-2*a)*(.8f+.2f*d/R);}}
static void initsnow(void){nfk=0;for(int l=0;l<4;l++){int c[4]={360,190,84,12};for(int i=0;i<c[l];i++){Fl*f=&fk[nfk++];f->x=rnd()*(SW+300)-150;f->Hh=(SH+80)*(1+.45f*rnd());f->y0=rnd();
    if(l==0){f->n=1+(rnd()<.55f);f->r=1.2f+.7f*rnd();f->b=.13f+.17f*rnd();f->A=10+16*rnd();}
    if(l==1){f->n=2+(int)(rnd()*2);f->r=2.0f+1.0f*rnd();f->b=.20f+.26f*rnd();f->A=14+24*rnd();}
    if(l==2){f->n=4+(int)(rnd()*2);f->r=3.2f+1.9f*rnd();f->b=.22f+.26f*rnd();f->A=18+30*rnd();}
    if(l==3){f->n=6+(int)(rnd()*3);f->r=8.f+6*rnd();f->b=.085f+.06f*rnd();f->A=24+36*rnd();}
    f->k=1+(int)(rnd()*(l<2?4:7));f->ph=rnd();f->dr=(60+90*rnd())*(l+1)*.55f;f->warm=l;}}}
static F gust(F p){return .6f*sinf(TAU*(2*p+.13f))+.4f*sinf(TAU*(5*p+.61f))+.22f*sinf(TAU*(9*p+.3f));}
static void dosnow(F t/*0..1*/){memset(snow,0,sizeof(F)*SW*SH);for(int i=0;i<nfk;i++){Fl*f=&fk[i];int sub=f->warm<1?1:f->warm<3?3:4;for(int s=0;s<sub;s++){F p=t+(s/(F)sub)*.8f/N;p-=floorf(p);F q=f->y0+f->n*p;q-=floorf(q);F y=q*f->Hh-40;F x=f->x+f->A*sinf(TAU*(f->k*p+f->ph))+f->A*.35f*sinf(TAU*((f->k*2+3)*p+f->ph*3.1f))-f->dr*(q-.5f)+gust(p)*(8+9*f->warm);
      F tw=.82f+.18f*sinf(TAU*((f->k*5+11)*p+f->ph*7));if(f->warm<3)splat(snow,SW,SH,x,y,f->r*.62f,f->b*tw/sub*1.7f);else disc(snow,SW,SH,x,y,f->r,f->b*tw/sub);}}}
static void dospark(int i){memset(spark,0,sizeof(F)*PW*PH);for(int k=0;k<nsp;k++){Sp*s=&sp[k];for(int u=0;u<5;u++){F a=i/60.f-s->t0+u*.0028f;if(a<0)a+=24;if(a>=s->life)continue;F e=(1-expf(-s->k*a))/s->k;F x=s->x+s->vx*e+s->w*a*sinf(TAU*(s->wf*a+s->wp)),y=s->y-s->vy*e-s->rise*a+.5f*s->g*a*a;F l=a/s->life;F b=s->b*(1-l)*(1-l*.4f)*(.8f+.2f*sinf(a*61+s->wp*9))*(a<.03f?a/.03f:1);splat(spark,PW,PH,x-PX0,y-PY0,s->r,b*.2f);}}}
static F cub(F a,F b,F c,F d,F t){return b+.5f*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));}
static void up(const uint16_t*s,F*o){static F t[FM][FRW];static F d[FM+4][FN+4];
  #pragma omp parallel for num_threads(2)
  for(int j=0;j<FM;j++)for(int i=0;i<FN;i++){F v=s[j*FN+i]*(2.f/65535);d[j+1][i+1]=v*v;}
  for(int j=0;j<FM+4;j++){d[j][0]=d[j][FN+1]=d[j][FN+2]=0;}
  #pragma omp parallel for num_threads(2)
  for(int j=0;j<FM;j++)for(int x=0;x<FRW;x++){F p=(x+.5f)*FN/FRW-.5f;int i=(int)floorf(p);F f=p-i;if(i<0){i=0;f=0;}t[j][x]=cub(d[j+1][i],d[j+1][i+1],d[j+1][i+2],d[j+1][i+3<FN+3?i+3:FN+3],f);}
  #pragma omp parallel for num_threads(2)
  for(int y=0;y<FRH;y++){for(int x=0;x<FRW;x++){F p=(y+.5f-(x-FRW*.5f)*.052f)*FM/FRH-.5f;int j=(int)floorf(p);F f=p-j;if(j<0){j=0;f=0;}if(j>FM-1){o[y*FRW+x]=0;continue;}int a=j>0?j-1:0,b=j+1<FM?j+1:FM-1,c=j+2<FM?j+2:FM-1;F v=cub(t[a][x],t[j][x],t[b][x],t[c][x],f);F ed=fminf(x,FRW-1-x)/70.f;ed=ed>1?1:ed;ed=ed*ed*(3-2*ed);o[y*FRW+x]=v<0?0:v*ed;}}}
static void colour(F e,F m,F*o){F q=e*512;int i=q>4095?4095:(int)q;for(int c=0;c<3;c++)o[c]+=m*lut[c][i];}
static void bloom(void){ // the flames' own glow, from coarse to fine
  for(int c=0;c<3;c++){memset(bl[0][c],0,sizeof(F)*480*270);for(int y=0;y<FRH;y++){int Y=(y+FY0)>>3;for(int x=0;x<FRW;x++)bl[0][c][Y*480+((x+FX0)>>3)]+=flame[c][y*FRW+x]*(1/64.f);}}
  static const F g[5]={1/16.f,4/16.f,6/16.f,4/16.f,1/16.f};
  for(int c=0;c<3;c++){for(int l=1;l<5;l++){int w=bw_[l],h=bh_[l],w0=bw_[l-1],h0=bh_[l-1];F*s=bl[l-1][c],*d=bl[l][c];static F tmp[270*480];
      for(int y=0;y<h;y++)for(int x=0;x<w;x++){int a=2*x,b=2*y,a1=a+1<w0?a+1:a,b1=b+1<h0?b+1:b;if(b>=h0)b=b1=h0-1;tmp[y*w+x]=.25f*(s[b*w0+a]+s[b*w0+a1]+s[b1*w0+a]+s[b1*w0+a1]);}
      for(int y=0;y<h;y++)for(int x=0;x<w;x++){F v=0;for(int k=-2;k<=2;k++){int q=x+k;q=q<0?0:q>=w?w-1:q;v+=g[k+2]*tmp[y*w+q];}d[y*w+x]=v;}memcpy(tmp,d,sizeof(F)*w*h);
      for(int y=0;y<h;y++)for(int x=0;x<w;x++){F v=0;for(int k=-2;k<=2;k++){int q=y+k;q=q<0?0:q>=h?h-1:q;v+=g[k+2]*tmp[q*w+x];}d[y*w+x]=v;}}
    static const F wl[5]={.046f,.038f,.030f,.026f,.024f};int n=30*17;for(int k=0;k<n;k++)bl[4][c][k]*=wl[4];
    for(int l=3;l>=0;l--){int w=bw_[l],h=bh_[l],w1=bw_[l+1],h1=bh_[l+1];F*s=bl[l+1][c],*d=bl[l][c];for(int y=0;y<h;y++){F py=(y+.5f)*.5f-.5f;int j=(int)floorf(py);F fy=py-j;int j1=j+1;j=j<0?0:j;j1=j1>=h1?h1-1:j1;if(j>=h1)j=h1-1;for(int x=0;x<w;x++){F px=(x+.5f)*.5f-.5f;int i=(int)floorf(px);F fx=px-i;int i1=i+1;i=i<0?0:i;i1=i1>=w1?w1-1:i1;d[y*w+x]=d[y*w+x]*wl[l]+(1-fy)*((1-fx)*s[j*w1+i]+fx*s[j*w1+i1])+fy*((1-fx)*s[j1*w1+i]+fx*s[j1*w1+i1]);}}}}}
static F *stm,*nzT;
static inline F smp(F u,F v){u-=floorf(u/256)*256;v-=floorf(v/1024)*1024;int i=(int)u,j=(int)v;F a=u-i,b=v-j;i&=255;j&=1023;int i1=(i+1)&255,j1=(j+1)&1023;return(1-b)*((1-a)*nzT[j*256+i]+a*nzT[j*256+i1])+b*((1-a)*nzT[j1*256+i]+a*nzT[j1*256+i1]);}
// steam: thin sheets that rise, bend and thin out. every drift covers whole tiles in one loop
static void dosteam(F t){
  #pragma omp parallel for num_threads(2)
  for(int y=0;y<MH;y++){F h=(MH-1-y)/(F)(MH-1);F h2=h*h;F rise=y;F sway=(14*sinf(TAU*(3*t+.55f*h))+9*sinf(TAU*(7*t+1.1f*h+.3f)))*h+16*h2;F wd=20+34*h;F a=h<.05f?h/.05f:1;a*=powf(1-h,2.5f);
    for(int x=0;x<MW;x++){F dx=x-MW*.5f+2-sway;F w1=smp(x*.45f+40,rise*.40f+1024*3*t)*26,w2=smp(x*.5f+150,rise*.5f+1024*4*t+300)*20;F q=(dx+w1*(.35f+h))/wd;F e=1-q*q;if(e<=0){stm[y*MW+x]=0;continue;}
      F n=smp(x*.85f+w1*1.6f,rise*.42f+w2+1024*4*t+500)+.5f*smp(x*1.7f+w2*2,rise*.8f+w1+1024*7*t);F r=1-fabsf(n)*1.7f;r=r<0?0:r;r=r*r*(.55f+.45f*r);stm[y*MW+x]=a*e*e*(.16f+.95f*r);}}}
#define EW 96
#define EH 44
static F emb[EH+1][EW+1],eph[6][EH+1][EW+1];
static void render(int i,uint8_t*Y,uint8_t*Cb,uint8_t*Cr){F t=i/(F)N;const F*w=wt+4*i;F wL=w[0],wM=w[1],wR=w[2],wC=w[3];
  static F*ea,*eb;if(!ea){ea=malloc(4*FRW*FRH);eb=malloc(4*FRW*FRH);}
  up(fA+(size_t)i*FN*FM,ea);up(fB+(size_t)i*FN*FM,eb);
  #pragma omp parallel for num_threads(2)
  for(int k=0;k<FRW*FRH;k++){F o[3]={0,0,0};if(ea[k]>1e-4f&&mA[k]>0)colour(ea[k],mA[k],o);if(eb[k]>1e-4f&&mB[k]>0)colour(eb[k],mB[k]*.8f,o);for(int c=0;c<3;c++)flame[c][k]=o[c];}
  #pragma omp parallel sections num_threads(2)
  {
  #pragma omp section
  bloom();
  #pragma omp section
  {dosnow(t);dospark(i);} }
  dosteam(t);
  {static const int cy[6]={3,5,8,11,17,23};static const F am[6]={.20f,.18f,.15f,.11f,.08f,.05f};for(int y=0;y<=EH;y++)for(int x=0;x<=EW;x++){F v=1;for(int k=0;k<6;k++)v+=am[k]*sinf(TAU*(cy[k]*t+eph[k][y][x]));emb[y][x]=v*wC;}}
  #pragma omp parallel for schedule(dynamic,8) num_threads(2)
  for(int yy=0;yy<H/2;yy++){static __thread F r[2][3][W] __attribute__((aligned(64)));static __thread F cb[2][W] __attribute__((aligned(64))),cr[2][W] __attribute__((aligned(64)));
    for(int z=0;z<2;z++){int y=2*yy+z;F*o[3];for(int c=0;c<3;c++){o[c]=r[z][c];size_t q=(size_t)(y*3+c)*W;const F*b=base+q,*l=Lf+q,*m=Mf+q,*rr=Rf+q,*e=Co+q;F*d=o[c];
          #pragma omp simd
          for(int x=0;x<W;x++)d[x]=b[x]+wL*l[x]+wM*m[x]+wR*rr[x]+wC*e[x];
          // glow
          F py=(y+.5f)/8-.5f;int j=(int)floorf(py);F fy=py-j;int j1=j+1>269?269:j+1;j=j<0?0:j;const F*b0=bl[0][c]+j*480,*b1=bl[0][c]+j1*480;F line[482];for(int k=0;k<480;k++)line[k+1]=(1-fy)*b0[k]+fy*b1[k];line[0]=line[1];line[481]=line[480];
          for(int k=0;k<=480;k++){F a=line[k],s=(line[k+1]-a)/8;int x0=k*8-4;for(int u=0;u<8;u++){int x=x0+u;if(x>=0&&x<W)d[x]+=a+s*(u+.5f);}}}
      if(y>=EY0&&y<EY0+EH*8){int j=(y-EY0)>>3;F fy=((y-EY0)&7)/8.f;for(int x=EX0;x<EX0+EW*8;x++){int k=(x-EX0)>>3;F fx=((x-EX0)&7)/8.f;F v=(1-fy)*((1-fx)*emb[j][k]+fx*emb[j][k+1])+fy*((1-fx)*emb[j+1][k]+fx*emb[j+1][k+1]);for(int c=0;c<3;c++)o[c][x]+=(v-wC)*Co[(size_t)(y*3+c)*W+x];}}
      if(y>=SY0&&y<SY0+SH){const F*s=snow+(y-SY0)*SW,*a=tr+(y-SY0)*SW;for(int k=0;k<SW;k++){F v=s[k]*a[k];o[0][SX0+k]+=.50f*v;o[1][SX0+k]+=.66f*v;o[2][SX0+k]+=.92f*v;}}
      if(y>=FY0&&y<FY1)for(int c=0;c<3;c++){const F*s=flame[c]+(y-FY0)*FRW;F*d=o[c]+FX0;for(int k=0;k<FRW;k++)d[k]+=s[k];}
      if(y>=PY0&&y<PY0+PH){const F*s=spark+(y-PY0)*PW;for(int k=0;k<PW;k++)if(s[k]>1e-4f){int X=PX0+k;F m=mS[(y-PY0)*PW+k];o[0][X]+=9.f*s[k]*m;o[1][X]+=3.6f*s[k]*m;o[2][X]+=.75f*s[k]*m;}}
      if(y>=MY0&&y<MY0+MH){const F*q=stm+(y-MY0)*MW;for(int k=0;k<MW;k++){F v=q[k]*steamG;o[0][MX0+k]=o[0][MX0+k]*(1-.35f*v)+.150f*v;o[1][MX0+k]=o[1][MX0+k]*(1-.35f*v)+.098f*v;o[2][MX0+k]=o[2][MX0+k]*(1-.35f*v)+.060f*v;}}
      const F*R=o[0],*G=o[1],*B=o[2];F*cbz=cb[z],*crz=cr[z];uint8_t*yo=Y+(size_t)y*W;const F*dn=bn+(y&255)*256;static __thread F yf[W] __attribute__((aligned(64)));
      #pragma omp simd
      for(int x=0;x<W;x++){F a=R[x],b=G[x],c=B[x];a=a<0?0:a;b=b<0?0:b;c=c<0?0:c;F p=.842479f*a+.0784336f*b+.0792237f*c,q=.0423282f*a+.878469f*b+.0791661f*c,s=.0423757f*a+.0784336f*b+.879142f*c;p=curve(p);q=curve(q);s=curve(s);
        F l=.2126f*p+.7152f*q+.0722f*s;p=l+(p-l)*SAT;q=l+(q-l)*SAT;s=l+(s-l)*SAT;a=1.1968791f*p-.09802084f*q-.09902981f*s;b=-.05289677f*p+1.15190265f*q-.09896122f*s;c=-.05297177f*p-.09804351f*q+1.15107496f*s;a=a<0?0:a>1?1:a;b=b<0?0:b>1?1:b;c=c<0?0:c>1?1:c;
        F Yv=.2126f*a+.7152f*b+.0722f*c;yf[x]=Yv*251.f+2.f;cbz[x]=(c-Yv)*(251.f/1.8556f);crz[x]=(a-Yv)*(251.f/1.5748f);}
      for(int x=0;x<W;x++){F v=yf[x]+(dn[x&255]-.5f)*1.25f+.5f;yo[x]=v<2?2:v>253?253:(uint8_t)v;}}
    uint8_t*u=Cb+(size_t)yy*W/2,*v=Cr+(size_t)yy*W/2;const F*d1=bn+((yy+77)&255)*256,*d2=bn+((yy+151)&255)*256;
    for(int x=0;x<W/2;x++){F a=.25f*(cb[0][2*x]+cb[0][2*x+1]+cb[1][2*x]+cb[1][2*x+1])+128.f+(d1[(x+31)&255]-.5f)*1.1f+.5f,b=.25f*(cr[0][2*x]+cr[0][2*x+1]+cr[1][2*x]+cr[1][2*x+1])+128.f+(d2[(x+97)&255]-.5f)*1.1f+.5f;u[x]=a<2?2:a>253?253:(uint8_t)a;v[x]=b<2?2:b>253?253:(uint8_t)b;}}}
int main(int n,char**a){size_t P=(size_t)W*H*3*4;base=rd("base.f32",P);Lf=rd("fireL.f32",P);Mf=rd("fireM.f32",P);Rf=rd("fireR.f32",P);Co=rd("coal.f32",P);tr=rd("trans.f32",4L*SW*SH);mA=rd("maskA.f32",4L*FRW*FRH);mB=rd("maskB.f32",4L*FRW*FRH);mS=rd("maskS.f32",4L*PW*PH);nzT=rd("steam.f32",4L*256*1024);stm=calloc(MW*MH,4);if(getenv("STEAM"))steamG=atof(getenv("STEAM"));wt=rd("weights.f32",16L*N);bn=rd("bn.f32",4*65536);
  fA=rd("fireA.u16",2L*N*FN*FM);fB=rd("fireB.u16",2L*N*FN*FM);FILE*f=fopen("sparks.f32","rb");fseek(f,0,2);long sz=ftell(f);rewind(f);nsp=sz/sizeof(Sp);sp=malloc(sz);fread(sp,1,sz,f);fclose(f);
  if(getenv("GAIN"))fireGain=atof(getenv("GAIN"));for(int i=0;i<4097;i++){F e=i/512.f;F gg=getenv("GG")?atof(getenv("GG")):.272f;F q=e*fireGain;lut[0][i]=q;lut[1][i]=q*fminf(.46f,gg*powf(e+1e-6f,.42f));lut[2][i]=q*fminf(.09f,.010f*powf(e+1e-6f,.9f));}
  for(int c=0;c<3;c++){flame[c]=malloc(4*FRW*FRH);for(int l=0;l<5;l++)bl[l][c]=calloc(bw_[l]*bh_[l],4);}snow=malloc(4*SW*SH);spark=malloc(4*PW*PH);initsnow();
  for(int k=0;k<6;k++)for(int y=0;y<=EH;y++)for(int x=0;x<=EW;x++){F v=0;rs=777+k*31;for(int m=0;m<5;m++){F kx=(rnd()-.5f)*.55f,ky=(rnd()-.5f)*.75f;v+=.30f*sinf(kx*x+ky*y+rnd()*TAU);}eph[k][y][x]=v;}
  uint8_t*Y=aligned_alloc(64,(size_t)W*H*3/2),*U_=Y+W*H,*V=U_+W*H/4;
  if(!strcmp(a[1],"still")){for(int k=2;k<n;k++){int i=atoi(a[k]);render(i,Y,U_,V);char p[64];sprintf(p,"s%04d.yuv",i);FILE*o=fopen(p,"wb");fwrite(Y,1,(size_t)W*H*3/2,o);fclose(o);}return 0;}
  // full: comp full from to bk2-path pcm ffmpeg-command
  int i0=atoi(a[2]),i1=atoi(a[3]);float*pcm=rd("fire.pcm",8L*N*800);BK1Opt o={.q_intra0=0,.q_inter=2,.q_fire=5,.skip_mean=.55f,.skip_max=3.f,.fx0=2690,.fy0=1000,.fx1=3420,.fy1=1480};if(getenv("QF"))o.q_fire=atoi(getenv("QF"));if(getenv("QI"))o.q_inter=atoi(getenv("QI"));if(getenv("SK"))o.skip_mean=atof(getenv("SK"));
  BK1*b=bk1_open(a[4],W,H,60,i1-i0,pcm,1,o);FILE*pp=n>5&&a[5][0]?popen(a[5],"w"):0;double t0=omp_get_wtime(),tr_=0,te=0;
  for(int i=i0;i<i1;i++){double q=omp_get_wtime();render(i,Y,U_,V);tr_+=omp_get_wtime()-q;q=omp_get_wtime();bk1_frame(b,Y,U_,V);te+=omp_get_wtime()-q;if(pp)fwrite(Y,1,(size_t)W*H*3/2,pp);if(i%60==59){fprintf(stderr,"%d  %.2f s/frame (draw %.2f, game file %.2f)\n",i+1,(omp_get_wtime()-t0)/(i-i0+1),tr_/(i-i0+1),te/(i-i0+1));}}
  long s=bk1_close(b);if(pp)pclose(pp);printf("bytes %ld\n",s);return 0;}
