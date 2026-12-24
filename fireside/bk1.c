#include "bk1.h"
#include "tables.h"
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{uint8_t*b;size_t n,cap;uint64_t acc;int k;}BW;
static void bw_res(BW*w,size_t m){if(w->n+m+16>w->cap){w->cap=(w->n+m+16)*2;w->b=realloc(w->b,w->cap);}}
static inline void put(BW*w,uint32_t v,int n){ if(!n)return; w->acc|=(uint64_t)(n==32?v:(v&((1u<<n)-1)))<<w->k; w->k+=n;
  while(w->k>=8){ if(w->n+16>w->cap)bw_res(w,4096); w->b[w->n++]=w->acc; w->acc>>=8; w->k-=8; } }
static void bw_reset(BW*w){w->n=0;w->acc=0;w->k=0;if(!w->b)bw_res(w,4096);}
static size_t bw_bits(BW*w){return w->n*8+w->k;}
static void bw_align32(BW*w){ size_t b=bw_bits(w)&31; if(b){int p=32-b; put(w,0,p);} }
static void bw_append(BW*d,BW*s){ // append s's bits
  bw_res(d,s->n+16); size_t i=0; for(;i+4<=s->n;i+=4){uint32_t v;memcpy(&v,s->b+i,4);put(d,v,32);} for(;i<s->n;i++)put(d,s->b[i],8); if(s->k)put(d,(uint32_t)s->acc,s->k);}
enum{SKIP_B=0,SCALED_B,MOTION_B,RUN_B,RESIDUE_B,INTRA_B,FILL_B,INTER_B,PATTERN_B,RAW_B};
typedef struct{int n;uint8_t*type;int8_t*mx,*my;int nm;int*dcI;int nI;int*dcP;int nP;BW ac;}Row;
typedef struct{int w,h,bw,bh,stride;uint8_t*ref,*rec;Row*row;}Plane;
struct BK1{FILE*f;int w,h,fps,frames,fi;BK1Opt o;Plane p[3];BW out,pl[3];uint32_t*idx;uint32_t largest;int id;
  const float*pcm;long ns,ablk,adone;BW au;float prevq;uint32_t maxdec;};
static float CF[8][8],KI[64],KU; // forward dct matrix, scale per coefficient
static float QI[16][64],QP[16][64]; // level = F*Q
static int inited;
// ---- exact inverse transform (integer, as in the decoder)
#define MUL(X,Y) ((int)((unsigned)(X)*(Y))>>11)
#define A1 2896
#define A2 2217
#define A3 3784
#define A4 -5352
static inline void idct1(const int*s,int st,int*d,int dst_,int row){
  int a0=s[0]+s[4*st],a1=s[0]-s[4*st],a2=s[2*st]+s[6*st],a3=MUL(A1,s[2*st]-s[6*st]);
  int a4=s[5*st]+s[3*st],a5=s[5*st]-s[3*st],a6=s[1*st]+s[7*st],a7=s[1*st]-s[7*st];
  int b0=a4+a6,b1=MUL(A3,a5+a7),b2=MUL(A4,a5)-b0+b1,b3=MUL(A1,a6-a4)-b2,b4=MUL(A2,a7)+b3-b1;
  int o[8]={a0+a2+b0,a1+a3-a2+b2,a1-a3+a2+b3,a0-a2-b4,a0-a2+b4,a1-a3+a2-b3,a1+a3-a2-b2,a0+a2-b0};
  for(int i=0;i<8;i++)d[i*dst_]=row?(o[i]+0x7F)>>8:o[i]; }
static void idct8(const int*b,int*out){int t[64];for(int i=0;i<8;i++)idct1(b+i,8,t+i,8,0);for(int i=0;i<8;i++)idct1(t+8*i,1,out+8*i,1,1);}
static void fidct(const double*b,double*out){ // float twin, to get each coefficient's size
  double t[64]; for(int pass=0;pass<2;pass++){const double*in=pass?t:b;double*o=pass?out:t;for(int i=0;i<8;i++){double s[8];for(int j=0;j<8;j++)s[j]=pass?in[8*i+j]:in[8*j+i];
   double r2=A1/2048.,a0=s[0]+s[4],a1=s[0]-s[4],a2=s[2]+s[6],a3=r2*(s[2]-s[6]),a4=s[5]+s[3],a5=s[5]-s[3],a6=s[1]+s[7],a7=s[1]-s[7];
   double b0=a4+a6,b1=A3/2048.*(a5+a7),b2=A4/2048.*a5-b0+b1,b3=r2*(a6-a4)-b2,b4=A2/2048.*a7+b3-b1;
   double q[8]={a0+a2+b0,a1+a3-a2+b2,a1-a3+a2+b3,a0-a2-b4,a0-a2+b4,a1-a3+a2-b3,a1+a3-a2-b2,a0+a2-b0};
   for(int j=0;j<8;j++) if(pass)o[8*i+j]=q[j]/256; else o[8*j+i]=q[j]; }}}
static void init(void){ if(inited)return; inited=1;
  for(int u=0;u<8;u++)for(int x=0;x<8;x++)CF[u][x]=(u?sqrt(.25):sqrt(.125))*cos((2*x+1)*u*M_PI/16);
  for(int k=0;k<64;k++){double b[64]={0},o[64];b[k]=1;fidct(b,o);double n=0,s=0;for(int i=0;i<64;i++)n+=o[i]*o[i];n=sqrt(n);
    int v=k>>3,u=k&7;for(int y=0;y<8;y++)for(int x=0;x<8;x++)s+=o[8*y+x]*CF[v][y]*CF[u][x]; if(fabs(fabs(s)-n)>1e-3*n)fprintf(stderr,"basis %d %g %g\n",k,s,n); KI[k]=s;}
  for(int q=0;q<16;q++)for(int i=0;i<64;i++){int k=bink_scan[i];QI[q][i]=2048.f/(bink_intra_quant[q][i]*KI[k]);QP[q][i]=2048.f/(bink_inter_quant[q][i]*KI[k]);}
}
static inline void fdct8(const float*in,float*out){float t[64];
  for(int u=0;u<8;u++)for(int x=0;x<8;x++){float s=0;for(int y=0;y<8;y++)s+=CF[u][y]*in[8*y+x];t[8*u+x]=s;}
  for(int u=0;u<8;u++)for(int v=0;v<8;v++){float s=0;for(int x=0;x<8;x++)s+=CF[v][x]*t[8*u+x];out[8*u+v]=s;}}
static void put_coefs(BW*w,const int*lev/*scan order*/,int q){
  int m=0;for(int i=1;i<64;i++){int a=abs(lev[i]);if(a>m)m=a;} int bits=0;while((1<<bits)<=m)bits++; // bits = msb+1
  put(w,bits,4); int cl[192],ml[192],ls=64,le=64;
#define ADD(c,m_) (cl[le]=c,ml[le++]=m_)
  ADD(4,0);ADD(24,0);ADD(44,0);ADD(1,3);ADD(2,3);ADD(3,3);
  uint8_t done[64]={0};
  #define SIG(c) (!done[c]&&abs(lev[c])>=(1<<b))
  #define EMIT(c) {int a=abs(lev[c]);if(b)put(w,a&((1<<b)-1),b);put(w,lev[c]<0,1);done[c]=1;}
  for(int b=bits-1;b>=0;b--){int p=ls;while(p<le){int c=cl[p],mo=ml[p];if(!(c|mo)){p++;continue;}
     int sig=0; if(mo==3)sig=SIG(c); else if(mo==0){for(int i=0;i<20&&c+i<64;i++)sig|=SIG(c+i);} else if(mo==1){for(int i=0;i<16&&c+i<64;i++)sig|=SIG(c+i);} else {for(int i=0;i<4;i++)sig|=SIG(c+i);}
     put(w,sig,1); if(!sig){p++;continue;}
     if(mo==0||mo==2){ if(mo==0){cl[p]=c+4;ml[p]=1;}else{cl[p]=0;ml[p++]=0;}
        for(int i=0;i<4;i++,c++){ if(!SIG(c)){put(w,1,1);cl[--ls]=c;ml[ls]=3;} else {put(w,0,1);EMIT(c);} } }
     else if(mo==1){ml[p]=2;for(int i=0;i<3;i++){c+=4;ADD(c,2);} }
     else {EMIT(c);cl[p]=0;ml[p++]=0;} } }
  put(w,q,4); }
static int clampi(int v,int a,int b){return v<a?a:v>b?b:v;}
static int try_block(Plane*P,Row*R,const float*in,int bx,int by,int intra,int mx,int my,int q,const uint8_t*r,int*lev,int*o,int*nzp){
  int s=P->stride,blk[64]={0};float F[64];fdct8(in,F);float dz=intra?.42f:.36f;const float*Q=intra?QI[q]:QP[q];const int32_t*IQ=intra?bink_intra_quant[q]:bink_inter_quant[q];
  int nz=0;for(int i=0;i<64;i++){float v=F[bink_scan[i]]*Q[i];float a=fabsf(v);int l=(int)(a+(i?dz:.5f));if(l>1023&&i)l=1023;if(!i&&!intra&&l>1023)l=1023;lev[i]=v<0?-l:l;nz|=l;}
  if(intra)lev[0]=clampi(lev[0],0,2047);*nzp=nz;
  for(int i=0;i<64;i++)if(lev[i])blk[bink_scan[i]]=(int)((unsigned)lev[i]*IQ[i])>>11;
  idct8(blk,o);for(int y=0;y<8;y++)for(int x=0;x<8;x++){o[8*y+x]+=intra?0:r[y*s+x];if(o[8*y+x]<0||o[8*y+x]>255)return 0;}return 1;}
static void code_block(Plane*P,Row*R,const uint8_t*src,int bx,int by,int intra,int mx,int my,int q){
  int s=P->stride;const uint8_t*S=src+by*8*P->w+bx*8;const uint8_t*r=P->ref+(by*8+my)*s+bx*8+mx;uint8_t*d=P->rec+by*8*s+bx*8;
  float in[64];int lev[64],o[64],nz,ok=0;int lim=0;
  // the decoder does not clip, so nothing may leave 0..255
  while(!ok){for(int y=0;y<8;y++)for(int x=0;x<8;x++)in[8*y+x]=clampi(S[y*P->w+x],lim,255-lim)-(intra?0:r[y*s+x]);
    ok=try_block(P,R,in,bx,by,intra,mx,my,q,r,lev,o,&nz);if(!ok){if(q>0)q--;else{lim+=2;if(lim>40){intra=1;}if(lim>100)break;}}}
  if(!intra&&!nz){R->type[bx]=(mx||my)?MOTION_B:SKIP_B;if(mx||my){R->mx[R->nm]=mx;R->my[R->nm++]=my;}for(int y=0;y<8;y++)memcpy(d+y*s,r+y*s,8);return;}
  R->type[bx]=intra?INTRA_B:INTER_B;if(intra)R->dcI[R->nI++]=lev[0];else{R->dcP[R->nP++]=lev[0];R->mx[R->nm]=mx;R->my[R->nm++]=my;}
  put_coefs(&R->ac,lev,q);for(int i=0;i<64;i++)d[(i>>3)*s+(i&7)]=o[i];}
static inline int sad8(const uint8_t*a,int as,const uint8_t*b,int bs){int s=0;for(int y=0;y<8;y++)for(int x=0;x<8;x++)s+=abs(a[y*as+x]-b[y*bs+x]);return s;}
static void enc_row(BK1*c,int pi,const uint8_t*src,int by){
  Plane*P=&c->p[pi];Row*R=&P->row[by];R->n=P->bw;R->nm=R->nI=R->nP=0;bw_reset(&R->ac);int sh=pi?1:0,s=P->stride,pmx=0,pmy=0;
  for(int bx=0;bx<P->bw;bx++){const uint8_t*S=src+by*8*P->w+bx*8;
    if(c->fi==0){code_block(P,R,src,bx,by,1,0,0,c->o.q_intra0);continue;}
    const uint8_t*r=P->ref+by*8*s+bx*8; int sum=0,mx=0,sad=0,sse=0; for(int y=0;y<8;y++)for(int x=0;x<8;x++){int e=S[y*P->w+x]-r[y*s+x];sum+=e;int a=abs(e);sad+=a;sse+=e*e;if(a>mx)mx=a;}
    int lx=(bx*8+4)<<sh,ly=(by*8+4)<<sh; int hot=lx>=c->o.fx0&&lx<c->o.fx1&&ly>=c->o.fy0&&ly<c->o.fy1;
    float tm=c->o.skip_mean,tx=c->o.skip_max;
    uint8_t*d=P->rec+by*8*s+bx*8;
    if(abs(sum)<tm*64&&mx<=tx&&sad<(tm+.6f)*64){R->type[bx]=SKIP_B;for(int y=0;y<8;y++)memcpy(d+y*s,r+y*s,8);continue;}
    int bmx=0,bmy=0; if(hot&&sad>256){ int best=sad-32; // small search
      int cand[2][2]={{pmx,pmy},{0,pi?-2:-4}}; 
      #define TRY(X,Y) {int X_=(X),Y_=(Y);if(abs(X_)<=15&&abs(Y_)<=15&&bx*8+X_>=0&&by*8+Y_>=0&&bx*8+8+X_<=P->w&&by*8+8+Y_<=P->h){int e=sad8(S,P->w,r+Y_*s+X_,s)+8;if(e<best){best=e;bmx=X_;bmy=Y_;}}}
      for(int k=0;k<2;k++)TRY(cand[k][0],cand[k][1]);
      for(int st=4;st;st>>=1)for(int it=0;it<3;it++){int ox=bmx,oy=bmy;TRY(ox+st,oy);TRY(ox-st,oy);TRY(ox,oy+st);TRY(ox,oy-st);if(ox==bmx&&oy==bmy)break;} }
    pmx=bmx;pmy=bmy;
    // intra if the block has less in it than the change
    int intra=0; if(hot&&sad>400){int m=0;for(int y=0;y<8;y++)for(int x=0;x<8;x++)m+=S[y*P->w+x];m=(m+32)>>6;int v=0;for(int y=0;y<8;y++)for(int x=0;x<8;x++)v+=abs(S[y*P->w+x]-m);
       int e=sad8(S,P->w,r+bmy*s+bmx,s); if(v+60<e)intra=1;}
    code_block(P,R,src,bx,by,intra,bmx,bmy,hot?c->o.q_fire:c->o.q_inter); } }
// ---- trees and bundles
static void best_tree(const int*hist,int*tree,int*pos/*sym->index*/,int*order){int o[16];for(int i=0;i<16;i++)o[i]=i;
  for(int i=0;i<16;i++)for(int j=i+1;j<16;j++)if(hist[o[j]]>hist[o[i]]||(hist[o[j]]==hist[o[i]]&&o[j]<o[i])){int t=o[i];o[i]=o[j];o[j]=t;}
  // explicit list holds 8 symbols, the rest follow in natural order
  int used[16]={0};for(int i=0;i<8;i++)used[o[i]]=1;int k=8;for(int i=0;i<16;i++)if(!used[i])o[k++]=i;
  long best=1L<<60;*tree=0;for(int t=0;t<16;t++){long c=t?4+1+3+32:4;for(int i=0;i<16;i++)c+=(long)hist[t?o[i]:i]*bink_tree_lens[t][i];if(c<best){best=c;*tree=t;}}
  for(int i=0;i<16;i++){int s=*tree?o[i]:i;order[i]=s;pos[s]=i;} }
static void put_tree(BW*w,int t,const int*order){put(w,t,4);if(!t)return;put(w,1,1);put(w,7,3);for(int i=0;i<8;i++)put(w,order[i],4);}
static void put_sym(BW*w,int t,const int*pos,int s){int i=pos[s];put(w,bink_tree_bits[t][i],bink_tree_lens[t][i]);}
static int ilog(unsigned v){int n=0;while(v>>=1)n++;return n;}
static int tokens(const uint8_t*ty,int n,uint8_t*out){ // block types with run codes 12..15 = 4,8,12,32
  int k=0,i=0;while(i<n){int v=ty[i];out[k++]=v;i++;int r=0;while(i+r<n&&ty[i+r]==v)r++;i+=r;while(r>=32){out[k++]=15;r-=32;}while(r>=12){out[k++]=14;r-=12;}if(r>=8){out[k++]=13;r-=8;}if(r>=4){out[k++]=12;r-=4;}while(r--)out[k++]=v;}return k;}
static void put_dcs(BW*w,const int*v,int n,int sign){ int a=abs(v[0]);put(w,a,11-sign);if(sign&&a)put(w,v[0]<0,1);
  for(int i=1;i<n;i+=8){int m=0,l=n-i<8?n-i:8;for(int j=0;j<l;j++){int d=abs(v[i+j]-v[i+j-1]);if(d>m)m=d;}int b=0;while((1<<b)<=m)b++;put(w,b,4);if(b)for(int j=0;j<l;j++){int d=v[i+j]-v[i+j-1];put(w,abs(d),b);if(d)put(w,d<0,1);}}}
static void enc_plane(BK1*c,int pi,const uint8_t*src,BW*w){Plane*P=&c->p[pi];
  #pragma omp parallel for schedule(dynamic,4) num_threads(2)
  for(int by=0;by<P->bh;by++)enc_row(c,pi,src,by);
  int ht[16]={0},hx[16]={0},hy[16]={0};uint8_t*tk=malloc(P->bw*2);
  for(int by=0;by<P->bh;by++){Row*R=&P->row[by];int same=1;for(int i=1;i<P->bw;i++)if(R->type[i]!=R->type[0]){same=0;break;}if(!same){int k=tokens(R->type,P->bw,tk);for(int i=0;i<k;i++)ht[tk[i]]++;}
    int sx=1,sy=1;for(int i=1;i<R->nm;i++){sx&=R->mx[i]==R->mx[0];sy&=R->my[i]==R->my[0];}for(int i=0;i<R->nm;i++){if(!sx)hx[abs(R->mx[i])]++;if(!sy)hy[abs(R->my[i])]++;}}
  int tt,tx,ty,pt[16],px[16],py[16],ot[16],ox[16],oy[16];best_tree(ht,&tt,pt,ot);best_tree(hx,&tx,px,ox);best_tree(hy,&ty,py,oy);
  bw_reset(w);
  put_tree(w,tt,ot);put(w,0,4);/*sub types*/for(int i=0;i<17;i++)put(w,0,4);/*colours*/put(w,0,4);/*pattern*/put_tree(w,tx,ox);put_tree(w,ty,oy);put(w,0,4);/*run*/
  int W=c->w>>(pi?1:0);W=(W+7)&~7;int lt=ilog((W>>3)+511)+1,ls=ilog((W>>4)+511)+1,lc=ilog(P->bw*64+511)+1,lp=ilog((P->bw<<3)+511)+1,lr=ilog(P->bw*48+511)+1;
  // which row each refill of the sparse bundles carries
  int ahead_m=0,end_m=0,ahead_i=0,end_i=0,ahead_p=0,end_p=0; // rows below ahead_* are already sent
  for(int by=0;by<P->bh;by++){Row*R=&P->row[by];
    put(w,P->bw,lt);int same=1;for(int i=1;i<P->bw;i++)if(R->type[i]!=R->type[0]){same=0;break;}
    if(same){put(w,1,1);put(w,R->type[0],4);}else{put(w,0,1);int k=tokens(R->type,P->bw,tk);for(int i=0;i<k;i++)put_sym(w,tt,pt,tk[i]);}
    if(by==0){put(w,0,ls);put(w,0,lc);put(w,0,lp);}
    #define NEXT(ahead,cnt) int nr=ahead>by?ahead:by;while(nr<P->bh&&!P->row[nr].cnt)nr++;
    if(!end_m&&by>=ahead_m){NEXT(ahead_m,nm)
      if(nr==P->bh){put(w,0,lt);put(w,0,lt);end_m=1;}
      else{Row*N=&P->row[nr];ahead_m=nr+1;
        for(int a=0;a<2;a++){const int8_t*v=a?N->my:N->mx;int t=a?ty:tx;const int*ps=a?py:px;put(w,N->nm,lt);int sm=1;for(int i=1;i<N->nm;i++)sm&=v[i]==v[0];
          if(sm){put(w,1,1);put(w,abs(v[0]),4);if(v[0])put(w,v[0]<0,1);}else{put(w,0,1);for(int i=0;i<N->nm;i++){put_sym(w,t,ps,abs(v[i]));if(v[i])put(w,v[i]<0,1);}}}}}
    if(!end_i&&by>=ahead_i){NEXT(ahead_i,nI) if(nr==P->bh){put(w,0,lt);end_i=1;}else{ahead_i=nr+1;put(w,P->row[nr].nI,lt);put_dcs(w,P->row[nr].dcI,P->row[nr].nI,0);}}
    if(!end_p&&by>=ahead_p){NEXT(ahead_p,nP) if(nr==P->bh){put(w,0,lt);end_p=1;}else{ahead_p=nr+1;put(w,P->row[nr].nP,lt);put_dcs(w,P->row[nr].dcP,P->row[nr].nP,1);}}
    if(by==0)put(w,0,lr);
    bw_append(w,&R->ac); }
  bw_align32(w);free(tk); uint8_t*t=P->ref;P->ref=P->rec;P->rec=t; }
// ---- audio
#define FL 2048
#define OV 128
#define HOP (FL-OV)
static float DC4[1];static float aroot,aqt[96];static int ab[26],anb;
static const int crit[25]={100,200,300,400,510,630,770,920,1080,1270,1480,1720,2000,2320,2700,3150,3700,4400,5300,6400,7700,9500,12000,15500,24500};
static void ainit(void){aroot=FL/(sqrt(FL)*32768.0);for(int i=0;i<96;i++)aqt[i]=expf(i*0.15289164787221953823f)*aroot;for(anb=1;anb<25;anb++)if(24000<=crit[anb-1])break;ab[0]=2;for(int i=1;i<anb;i++)ab[i]=(crit[i-1]*FL/24000)&~1;ab[anb]=FL;}
static void put_float(BW*w,float f){int e;float a=fabsf(f);if(a<1e-6f){put(w,0,5);put(w,0,23);put(w,0,1);return;}float m=frexpf(a,&e);/*a=m*2^e, m in .5..1*/if(e<0){m=ldexpf(m,e);e=0;}if(e>31)e=31;uint32_t v=(uint32_t)(m*8388608.f);if(v>8388607)v=8388607;put(w,e,5);put(w,v,23);put(w,f<0,1);}
static const uint8_t rl[16]={2,3,4,5,6,8,9,10,11,12,13,14,15,16,32,64};
static void dct2(const float*x,float*X){ // O(n^2) with a table is fine for a short clip
  static float*tab;if(!tab){tab=malloc(sizeof(float)*4*FL);for(int i=0;i<4*FL;i++)tab[i]=cosf(M_PI*i/(2.0*FL));}
  #pragma omp parallel for num_threads(2)
  for(int k=0;k<FL;k++){double s=0;unsigned ph=k,st=2*k;for(int n=0;n<FL;n++){s+=x[n]*tab[ph&(4*FL-1)];ph+=st;}X[k]=s*2.0/FL;}}
static void ablock(BK1*c,BW*w,long b){ // one block of 2048 with 128 of overlap; wraps round the end so the loop joins
  put(w,0,2);
  for(int ch=0;ch<2;ch++){static float x[FL],X[FL];for(int i=0;i<FL;i++){long t=(b*HOP+i)%c->ns;x[i]=c->pcm[2*t+ch]*32768.f/32768.f;}
    dct2(x,X); // x[n]=X0/2+sum Xk cos
    // decoder: c0/=.5, then DCT-III with scale 1/N ... calibrated in calib()
    extern float acal0,acal;float C[FL];C[0]=X[0]*acal0;for(int i=1;i<FL;i++)C[i]=X[i]*acal;
    put_float(w,C[0]/aroot);put_float(w,C[1]/aroot);
    int qi[25];for(int b_=0;b_<anb;b_++){int a=b_?ab[b_]:2,e=ab[b_+1];if(b_==0)a=2;double en=0;for(int i=a;i<e;i++)en+=C[i]*C[i];en=sqrt(en/(e-a>0?e-a:1));
      float target=en*(.045f+.006f*b_);float fl=aroot*1.2f;if(target<fl)target=fl;int q=0;while(q<95&&aqt[q+1]<target)q++;qi[b_]=q;put(w,q,8);}
    static int L[FL];int k=0;float q=aqt[qi[0]];for(int i=2;i<FL;i++){while(ab[k]<=i&&k<anb){q=aqt[qi[k]];k++;}int l=(int)(fabsf(C[i])/q+.5f);if(l>32767)l=32767;L[i]=C[i]<0?-l:l;}
    // widths per group of 8, joined in runs
    int i=2;while(i<FL){int m=0;for(int j=i;j<i+8&&j<FL;j++)m|=abs(L[j]);int wd=0;while((1<<wd)<=m)wd++;int g=1;while(i+8*g<FL&&g<64){int m2=0;for(int j=i+8*g;j<i+8*g+8&&j<FL;j++)m2|=abs(L[j]);int w2=0;while((1<<w2)<=m2)w2++;if(w2!=wd)break;g++;}
      int use=1,code=-1;for(int r=0;r<16;r++)if(rl[r]<=g&&rl[r]>use){use=rl[r];code=r;} if(code>=0){put(w,1,1);put(w,code,4);}else put(w,0,1);
      int j=i+8*use;if(j>FL)j=FL;put(w,wd,4);if(wd)for(int z=i;z<j;z++){put(w,abs(L[z]),wd);if(L[z])put(w,L[z]<0,1);}i=j;} } }
float acal0=512,acal=1024;
static void apacket(BK1*c,BW*w,long upto){ // blocks up to a sample position
  bw_reset(w);put(w,0,32);long n0=c->adone;while(c->ablk*HOP<upto&&c->ablk*HOP<c->ns){ablock(c,w,c->ablk++);bw_align32(w);} (void)n0;
  long samp=(c->ablk*HOP>c->ns?c->ns:c->ablk*HOP)-c->adone;c->adone+=samp;uint32_t by=samp*4;memcpy(w->b,&by,4);if(by>c->maxdec)c->maxdec=by;if(!samp)w->n=0; }
// ---- file
static void w32(FILE*f,uint32_t v){fwrite(&v,4,1,f);}
BK1* bk1_open(const char*path,int w,int h,int fps,int frames,const float*pcm,int id,BK1Opt o){init();ainit();BK1*c=calloc(1,sizeof*c);c->f=fopen(path,"wb+");c->w=w;c->h=h;c->fps=fps;c->frames=frames;c->o=o;c->pcm=pcm;c->id=id;c->ns=(long)frames*48000/fps;c->idx=calloc(frames+1,4);

  extern void bk1_acal(void);bk1_acal();
  for(int i=0;i<3;i++){Plane*P=&c->p[i];int s=i?1:0;P->w=w>>s;P->h=h>>s;P->bw=(P->w+7)>>3;P->bh=(P->h+7)>>3;P->stride=P->w;P->ref=calloc(P->stride,P->bh*8);P->rec=calloc(P->stride,P->bh*8);P->row=calloc(P->bh,sizeof(Row));
    for(int r=0;r<P->bh;r++){Row*R=&P->row[r];R->type=malloc(P->bw);R->mx=malloc(P->bw);R->my=malloc(P->bw);R->dcI=malloc(4*P->bw);R->dcP=malloc(4*P->bw);}}
  int nt=pcm?1:0;uint32_t hd[11]={0};fwrite(hd,4,11,c->f);if(nt){w32(c->f,FL*2*2*8);uint16_t a[2]={48000,0x7000};fwrite(a,2,2,c->f);w32(c->f,id);}
  for(int i=0;i<=frames;i++)w32(c->f,0);return c;}
const uint8_t* bk1_recon(BK1*c,int p){return c->p[p].ref;}
void bk1_frame(BK1*c,const uint8_t*Y,const uint8_t*U,const uint8_t*V){long pos=ftell(c->f);c->idx[c->fi]=pos|(c->fi==0);
  if(c->pcm){long lead=48000*3/4;long upto=(long)c->fi*48000/c->fps+lead;if(upto>c->ns||c->fi==c->frames-1)upto=c->ns;apacket(c,&c->au,upto);w32(c->f,c->au.n);fwrite(c->au.b,1,c->au.n,c->f);}
  enc_plane(c,0,Y,&c->pl[0]);enc_plane(c,2,V,&c->pl[2]);enc_plane(c,1,U,&c->pl[1]);
  w32(c->f,4+c->pl[0].n);fwrite(c->pl[0].b,1,c->pl[0].n,c->f);fwrite(c->pl[2].b,1,c->pl[2].n,c->f);fwrite(c->pl[1].b,1,c->pl[1].n,c->f);
  uint32_t sz=ftell(c->f)-pos;if(sz>c->largest)c->largest=sz;c->fi++;}
long bk1_close(BK1*c){long end=ftell(c->f);c->idx[c->frames]=end;int nt=c->pcm?1:0;uint32_t hd[11]={0x694B4942u,(uint32_t)(end-8),c->frames,c->largest,c->frames,c->w,c->h,c->fps,1,0,nt};
  fseek(c->f,0,SEEK_SET);fwrite(hd,4,11,c->f);if(nt){w32(c->f,c->maxdec);/* the library sizes its buffer by this: the largest decoded packet */fseek(c->f,8,SEEK_CUR);}fwrite(c->idx,4,c->frames+1,c->f);fclose(c->f);return end;}
void bk1_acal(void){}
