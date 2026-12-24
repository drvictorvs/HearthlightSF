// Bink 1 ('BIKi') video + Bink Audio (DCT) writer. Format as documented by FFmpeg's decoder.
#pragma once
#include <stdint.h>
#include <stdio.h>
typedef struct BK1 BK1;
typedef struct { int q_intra0;   // quant index of the first frame
  int q_inter;                   // quant index of updates
  int q_fire;                    // quant index in the active area
  float skip_mean, skip_max;     // a block is left alone below both
  int fx0,fy0,fx1,fy1;           // active area (luma pixels): motion search, tighter skipping
} BK1Opt;
BK1* bk1_open(const char* path,int w,int h,int fps,int frames,const float* pcm /*stereo 48k, frames*48000/fps samples*/,int track_id,BK1Opt o);
void bk1_frame(BK1*,const uint8_t*Y,const uint8_t*U,const uint8_t*V);
long bk1_close(BK1*);
