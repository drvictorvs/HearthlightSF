// Hearthlight | Starfield, BinkMovie 1FEAD, Luma profile ebe4a52
// PS 6.6. Bindings and numerical display transform matched to the installed shader.
// The scene is sampled before compositing the Scaleform text. No history buffer.
cbuffer HdrDllPluginConstants : register(b3) {
    int DisplayMode; float HDRPeakBrightnessNits, HDRGamePaperWhiteNits, HDRUIPaperWhiteNits;
    float HDRExtendGamut; uint AutoHDRVideos; float SDRSecondaryBrightness; uint ToneMapperType;
    float4 remain2, remain3, remain4, remain5;
    float3 remain6;
}
SamplerState Sampler0 : register(s0, space4);
Texture2D<float> TexY : register(t0, space4);
Texture2D<float> TexCb : register(t2, space4);
Texture2D<float> TexCr : register(t1, space4);

float2 chroma(float2 p) {
    return float2(TexCb.SampleLevel(Sampler0,p,0),TexCr.SampleLevel(Sampler0,p,0));
}
float3 transmit(float2 uv,float3 raw,float2 dims) {
    // Use the original video planes. The UI has not been drawn yet.
    float2 px=uv*dims;
    float2 inv=rcp(dims);
    float coverage=1-smoothstep(286.,508.,px.x);
    float skirt=smoothstep(155.,332.,px.x)*(1.-smoothstep(332.,494.,px.x));
    float2 p=uv+float2(-1.3*coverage-3.8*skirt, (px.y-540.)*.0016*coverage)*inv;
    // A fixed, antithetic disk avoids sparkles when the movie pans.
    float2 v=float2(.926,.377);
    float y=raw.x*.7;
    float2 c=raw.yz;
    float hot=0.;
    [unroll] for(int j=0;j<12;++j) {
        float2 dp=v*sqrt((j+.5)/12.)*(7.25+4.5*coverage)*inv;
        float2 a=clamp(p+dp,inv,1.-inv);
        float2 b=clamp(p-dp,inv,1.-inv);
        float2 l=float2(TexY.SampleLevel(Sampler0,a,0),TexY.SampleLevel(Sampler0,b,0));
        y+=l.x+l.y;
        float2 energy=max(l-.49,0.);
        hot+=dot(energy,energy);
        if((j%4)==1)c+=chroma(a)+chroma(b);
        v=float2(-.73736888*v.x-.67549029*v.y,.67549029*v.x-.73736888*v.y);
    }
    y*=1./24.7;
    c*=1./7.;
    // The film itself illuminates the pane. Warm only bright transmitted light.
    float halo=saturate(hot*.85);
    float highlight=exp2(-pow(abs((px.x+px.y*.29-365.)/69.),2.));
    float rim=exp2(-pow(abs((px.x-344.)/12.),2.));
    float face=.78*y+.049+halo*.042+highlight*(.013+.053*y)+rim*(.008+.022*y);
    float2 tint=lerp(float2(.502,.500),float2(.473,.526),saturate(halo+highlight*.25));
    float3 glass=float3(face,lerp(tint,c,.8));
    return lerp(raw,glass,coverage);
}

float3 display(float3 signal) {
    float y=signal.x,cb=signal.y,cr=signal.z;
    float3 rgb=float3(y-.79048782587+cr*1.5748,y+.32900947332-cb*.187324270606-cr*.46812427044,
                      y-.931438446+cb*1.8556);
    float3 col=pow(max(rgb,0),2.2);
    if(DisplayMode>0) {
        float white=HDRGamePaperWhiteNits*.0125;
        if(AutoHDRVideos!=0) {
            float lum=max(dot(col,float3(.212639004,.715168655,.072192319)),0);
            float headroom=max(min(HDRPeakBrightnessNits,750.)/white,80.)*.0125;
            float target=lum+pow(max(1-max(1-lum,0),0),2.75)*(headroom-1);
            col*=lum==0?1:target/lum;
        }
        col*=white;
    }
    return col;
}
float4 PS(float4 pos:SV_Position,float2 uv:TEXCOORD0) : SV_Target0 {
    float3 signal=float3(TexY.Sample(Sampler0,uv),TexCb.Sample(Sampler0,uv),TexCr.Sample(Sampler0,uv));
#ifndef REFERENCE
    uint w,h; TexY.GetDimensions(w,h);
    [branch] if(w==1920 && (h==1080 || h==1088) && uv.x<.265625)
        signal=transmit(uv,signal,float2(w,h));
#endif
    return float4(display(signal),1);
}
