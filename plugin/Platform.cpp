#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <Windows.h>
#include "Light.h"
#include <filesystem>
#include <fstream>
#include <string>
namespace hearth {
namespace {
std::filesystem::path plugins() {
    wchar_t exe[32768]{};
    auto n=GetModuleFileNameW(nullptr,exe,32768);
    if(!n||n>=32768)return {};
    return std::filesystem::path(exe).parent_path()/L"Data"/L"SFSE"/L"Plugins";
}
}
Options loadOptions(){
    Options o;
    // Read once, including in MO2's virtual file system.
    std::ifstream f(plugins()/L"HearthlightFX.ini");
    std::string line;
    while(std::getline(f,line)){
        char key[64]{};int n;
        if(sscanf_s(line.c_str()," %63[^ =] = %d",key,64u,&n)!=2)continue;
        std::string_view s(key);
        if(s=="Enabled")o.enabled=n!=0;
        if(s=="BackdropBlur")o.blur=n!=0;
        if(s=="Lighting")o.lighting=n!=0;
        if(s=="Motion")o.animation=n!=0;
        if(s=="TraceMenus")o.trace=n!=0;
        if(s=="Strength")o.strength=std::clamp(n,0,100);
        if(s=="UpdatesPerSecond")o.hz=std::clamp(n,10,60);
    }
    return o;
}
bool databaseReady(){
    // Check the user's specific v5 Address Library before resolving a game object.
    std::ifstream f(plugins()/L"versionlib-1-16-244-0.bin",std::ios::binary);
    std::uint32_t h[24]{};
    if(!f.read(reinterpret_cast<char*>(h),sizeof(h)) || h[0]!=5 || h[1]!=1 || h[2]!=16 ||
       h[3]!=244 || h[4]!=0 || h[21]!=8 || h[22]!=0) return false;
    for(auto id:{937580u,130475u,949563u,114426u,940149u,139340u,1186742u}) {
        std::uint32_t rva=0;
        if(id>=h[23]||!f.seekg(96+id*4)||!f.read(reinterpret_cast<char*>(&rva),4)||
           !rva||rva==0xffffffffu)return false;
    }
    return true;
}
bool pointer(float& x,float& y){
    HWND window=GetForegroundWindow();DWORD pid{};
    if(!window || !GetWindowThreadProcessId(window,&pid) || pid!=GetCurrentProcessId())return false;
    RECT rect{}; POINT p{};
    if(!GetClientRect(window,&rect)||rect.right<320||rect.bottom<200||
       !GetCursorPos(&p)||!ScreenToClient(window,&p))return false;
    x=std::clamp(float(p.x)/rect.right,0.f,1.f);
    y=std::clamp(float(p.y)/rect.bottom,0.f,1.f);
    return true;
}
}

