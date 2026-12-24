"use strict";
(() => {
  const api=window.osfui;
  if(!api?.state?.on || !api.on)return;
  const byId=id=>document.getElementById(id);
  const root=byId("stage"), lamp=byId("lamp");
  const rails=["top","base","west","east"].map(byId);
  const modes=new Set(["title","cabinet","atlas","chart","ship","pause"]);
  function resize(){ root.style.transform="scale("+innerWidth/1920+","+innerHeight/1080+")"; }
  addEventListener("resize", resize);
  resize();
  const dust=byId("dust");
  for(let i=0;i<17;i++) {
    const p=document.createElement("i");
    const n=1+(i*7%13)/10;
    const x=i%2===0?50+i*23%210:1850-i*37%215;
    p.style.cssText="left:"+x+"px;top:"+(104+(i*347)%888)+"px;width:"+n+"px;height:"+n+
      "px;--life:"+(9+i%8)+"s;--offset:-"+(i*3.738%12)+"s;--dx:"+(i*23%65-32)+"px";
    dust.appendChild(p);
  }
  api.state.on("hearthlight.fx/scene",scene=>{
    if(!scene || !modes.has(scene.surface) || !Number.isFinite(scene.strength) || scene.strength<=0){
      root.hidden=true;return;
    }
    root.dataset.scene=scene.surface;
    root.classList.toggle("still",!scene.motion);
    root.classList.toggle("unlit",!scene.light);
    root.style.opacity=String(Math.min(1,scene.strength/100));
    root.hidden=false;
  });
  api.on("beam",v=>{
    if(root.hidden || !Array.isArray(v) || v.length!==7 || !v.every(Number.isFinite))return;
    const [x,y]=v;
    lamp.style.transform="translate("+x+"px,"+y+"px)";
    lamp.style.opacity="1";
    for(let i=0;i<4;++i){
      rails[i].style.transform=i<2?"translateX("+x+"px)":"translateY("+y+"px)";
      rails[i].style.opacity=String(Math.max(0,Math.min(1,v[i+2]/Math.max(1,v[6]))));
    }
  });
})();
