#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string_view>

namespace hearth {
enum class Surface { Off, Title, Cabinet, Atlas, Chart, Ship, Pause };
struct Entry { const char* name; Surface kind; bool soften; };
// The first open layer wins. Never soften the world during loading, dialogue,
// navigation, or inspection of a live model.
constexpr Entry menus[] = {
    {"LoadingMenu",Surface::Off,false},
    {"PhotoModeMenu",Surface::Off,false},{"Console",Surface::Off,false},
    {"ConsoleMenu",Surface::Off,false},{"RaceSexMenu",Surface::Off,false},
    {"ChargenMenu",Surface::Off,false},{"DialogueMenu",Surface::Off,false},
    {"MessageBoxMenu",Surface::Off,false},{"InspectMenu",Surface::Off,false},
    {"SettingsMenu",Surface::Pause,true},
    {"SkillsMenu",Surface::Atlas,true},{"MissionMenu",Surface::Atlas,true},
    {"ShipCrewMenu",Surface::Atlas,true},{"StatusMenu",Surface::Atlas,true},
    {"InventoryMenu",Surface::Cabinet,false},{"BarterMenu",Surface::Cabinet,false},
    {"ContainerMenu",Surface::Cabinet,false},{"GalaxyStarMapMenu",Surface::Chart,false},
    {"StarMapMenu",Surface::Chart,false},{"SpaceshipInfoMenu",Surface::Ship,false},
    {"SpaceshipEditorMenu",Surface::Ship,false},{"DataMenu",Surface::Cabinet,false},
    {"PauseMenu",Surface::Pause,true},
    {"MainMenu",Surface::Title,false}
};
constexpr int count=int(std::size(menus));
constexpr const char* styles[]={"off","title","cabinet","atlas","chart","ship","pause"};
inline Surface surface(int n) { return n>=0 && n<count ? menus[n].kind : Surface::Off; }
struct Options {
    bool enabled=true, blur=true, lighting=true, animation=true, trace=false;
    int strength=75, hz=30;
};
Options loadOptions();
bool pointer(float& x,float& y);
bool databaseReady();
struct Beam {
    int x{},y{},top{},bottom{},left{},right{},glow{};
    bool operator==(const Beam&) const = default;
};
struct Lamp {
    float x=.26f,y=.36f;
    Beam step(float px,float py,float dt,int percent) {
        auto move=1.f-std::exp(-std::clamp(dt,0.f,.25f)*16.f);
        x+=move*(std::clamp(px,0.f,1.f)-x);
        y+=move*(std::clamp(py,0.f,1.f)-y);
        auto k=std::clamp(percent,0,100)/100.f;
        // Project the light onto each brass rail. Distances use a square-pixel metric.
        auto falloff=[k](float d) {return int(std::lround(100.f*k/(1.f+d*d*21.f)));};
        return {int(x*1920+.5f),int(y*1080+.5f),falloff(y),falloff(1-y),
                falloff(x*1.77778f),falloff((1-x)*1.77778f),int(100*k)};
    }
};
// Acquires at most one reference. If the engine already blurred the scene,
// leave its reference alone. Never subtract after a reset or a manager change.
struct BlurLease {
    void* owner=nullptr;
    template<class Manager> void apply(Manager* m,bool want) {
        if(!m || owner!=m || !m->blurCount)owner=nullptr;
        if(!m || !m->blurEffect){owner=nullptr;return;}
        if(owner && !want) {
            m->DecrementBlurCount();
            owner=nullptr;
        } else if(!owner && want && m->blurCount==0) {
            m->IncrementBlurCount();
            if(m->blurCount==1)owner=m;
        }
    }
};
}

