// Hearthlight | ScaleformComposite_1FEAC. Luma display constants at b3.
// Only the sampled interface contribution is eligible for colour treatment.
// The movie, 3D view and scene colour are kept out of the neutral detector.
cbuffer HdrDllPluginConstants : register(b3) {
    int DisplayMode; float HDRPeakBrightnessNits, HDRGamePaperWhiteNits, HDRUIPaperWhiteNits;
    float4 unused1,unused2,unused3,unused4,unused5;
    float3 unused6;
}
cbuffer ScaleformCompositeLayout : register(b0) { float UIIntensity, UIBrightness, UIContrast; }
SamplerState UISampler : register(s0,space4);
Texture2D<float4> UITexture : register(t0,space4);
RWTexture2D<float4> FinalColorTexture : register(u0,space4);

float3 signedPower(float3 v, float p) { return pow(abs(v),p)*sign(v); }

float3 warmNeutral(float3 v) {
    // Works on premultiplied samples. Leave pure black, hue-coded information
    // and the already warm paper, walnut and brass alone.
    float high=max(max(v.r,v.g),v.b), low=min(min(v.r,v.g),v.b);
    float mask=1-smoothstep(.025,.106,(high-low)/max(high,.001));
    float3 reflected=v*float3(1.104,.978,.806);
    reflected.r=min(reflected.r,max(high,1.));
    return lerp(v,reflected,mask);
}
float4 PS(float4 uv:TEXCOORD0, float4 pos:SV_Position) : SV_Target0 {
    float4 sampleUI=UITexture.Sample(UISampler,uv.xy);
    float alpha=saturate(sampleUI.a);
#ifndef REFERENCE
    sampleUI.rgb=warmNeutral(sampleUI.rgb);
#endif
    float3 light=signedPower(UIIntensity*sampleUI.rgb,2.2);
    bool hdr=DisplayMode>0;
    float paper=hdr?HDRUIPaperWhiteNits*.0125:1.;
    if(all(light==0.) && alpha==0.)discard;
    uint2 xy=uint2(pos.xy);
    float4 scene=FinalColorTexture[xy];
    float white=hdr?HDRGamePaperWhiteNits*.0125:1.;
    float3 relative=scene.rgb/white;
    float3 base=saturate(relative);
    float3 extra=(relative-base)*white;
    float3 foreground=signedPower(light,0.45454543829);
    float3 back=signedPower(base,0.45454543829);
    float through=1.-alpha;
    float3 blended=signedPower(back*through+foreground,2.2);
    float3 ratio=select(back==0.,1.,1.-back/(back+foreground));
    float3 scale=lerp(white,paper,lerp(ratio,1.,alpha));
    float3 shoulder=(extra/(abs(extra)+1.))*(hdr?1.:0.);
    float3 excess=lerp(shoulder,extra,through)*through;
    FinalColorTexture[xy]=float4(blended*scale+excess,scene.a);
    discard;
    return 0.;
}
