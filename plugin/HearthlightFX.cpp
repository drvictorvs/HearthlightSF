#include <RE/Starfield.h>
#include <SFSE/SFSE.h>
#include <RE/U/UIBlurManager.h>
#include "OSFUI.h"
#include "Light.h"
#include <chrono>
#include <cstdio>
#include <memory>

SFSE_PLUGIN_VERSION = []() noexcept {
    SFSE::PluginVersionData v{};
    v.PluginVersion({1,0,0,0});
    v.PluginName("HearthlightFX");
    v.AuthorName("Hearthlight");
    v.UsesSigScanning(false);
    v.UsesAddressLibrary(true);
    v.HasNoStructUse(false);
    v.IsLayoutDependent(true);
    v.CompatibleVersions({SFSE::RUNTIME_SF_1_16_244});
    v.MinimumRequiredXSEVersion({0,0,0,0});
    return v;
}();

namespace hearth {
using Clock=std::chrono::steady_clock;
constexpr char scope[]="hearthlight.fx";
constexpr char view[]="hearthlight.fx/ambient";
struct Effect {
    Options opt;
    OSFUI::API::IUI* osf{};
    std::array<RE::BSFixedString,count> names{};
    Clock::time_point poll{},sent{},entered{},retry{},refresh{};
    BlurLease blur;
    Lamp light;
    Beam previous{};
    int active=-1;
    bool published=false;
    bool lastVisible=false;
    bool initialized=false;
    explicit Effect(Options o):opt(o){}
    void publish(bool visible) {
        if(!osf)return;
        char payload[160];
        std::snprintf(payload,sizeof(payload),
            R"({"surface":"%s","motion":%s,"light":%s,"strength":%d})",
            visible?styles[int(surface(active))]:"off",opt.animation?"true":"false",
            opt.lighting?"true":"false",opt.strength);
        published=osf->SetState(scope,"scene",payload);
        lastVisible=visible;
        if(!published)retry=Clock::now()+std::chrono::milliseconds(500);
        if(visible)previous={};
    }
    void update(){
        const auto now=Clock::now();
        if(now>=poll) {
            poll=now+std::chrono::milliseconds(65);
            auto* ui=RE::UI::GetSingleton();
            int next=-1;
            if(ui){
                if(!initialized){
                    for(int i=0;i<count;++i)names[i]=RE::BSFixedString(menus[i].name);
                    initialized=true;
                }
                for(int i=0;i<count;++i)if(ui->IsMenuOpen(names[i])) {next=i;break;}
            }
            if(next!=active){
                active=next;entered=now;published=false;previous={};
                if(opt.trace)REX::INFO("Surface: {}",active<0?"game":menus[active].name);
            }
            if(opt.blur && (blur.owner || (active>=0 && menus[active].soften))){
                const bool want=ui && active>=0 && menus[active].soften && now-entered>std::chrono::milliseconds(120);
                blur.apply(RE::UIBlurManager::GetSingleton(),want);
            }
            if(!osf && now>=retry && opt.strength && (opt.lighting||opt.animation)){
                retry=now+std::chrono::seconds(4);
                osf=OSFUI::API::RequestInterface();
                if(osf){REX::INFO("OSF UI 2.x connected");retry={};}
            }
        }
        if(!osf)return;
        if(surface(active)==Surface::Off){
            if(lastVisible || (!published && now>=retry))publish(false);
            return;
        }
        const float dt=std::chrono::duration<float>(now-sent).count();
        if(dt<1.f/opt.hz)return;
        sent=now;
        float x=0,y=0;
        const bool visible=pointer(x,y);
        if(visible!=lastVisible || (!published && now>=retry))publish(visible);
        if(!visible || !published || !opt.lighting || !osf->IsReady())return;
        auto beam=light.step(x,y,dt,opt.strength);
        if(beam==previous && now<refresh)return;
        char json[128];
        std::snprintf(json,sizeof(json),"[%d,%d,%d,%d,%d,%d,%d]",beam.x,beam.y,
            beam.top,beam.bottom,beam.left,beam.right,beam.glow);
        if(osf->EmitEvent(view,"beam",json)){
            previous=beam;refresh=now+std::chrono::seconds(1);
        }
    }
};
Options options;
void receive(SFSE::MessagingInterface::Message* msg){
    if(!msg || msg->type!=SFSE::MessagingInterface::kPostDataLoad)return;
    static bool installed=false;
    if(installed)return;
    auto tasks=SFSE::GetTaskInterface();
    if(!tasks||tasks->Version()<1){REX::ERROR("No SFSE task service. Effects disabled.");return;}
    installed=true;
    // Process-lifetime task and strings. Never tear engine objects down in DllMain.
    static auto* effect=new Effect(options);
    tasks->AddPermanentTask([]{effect->update();});
    REX::INFO("Menu lighting active. Backdrop blur {}, motion {}, strength {}",
        options.blur,options.animation,options.strength);
}
}
SFSE_PLUGIN_LOAD(const SFSE::LoadInterface* sfse) {
    if(!sfse || sfse->RuntimeVersion()!=SFSE::RUNTIME_SF_1_16_244)return false;
    SFSE::Init(sfse,{.hook=false});
    hearth::options=hearth::loadOptions();
    if(!hearth::options.enabled){REX::INFO("Disabled by INI");return true;}
    if(!hearth::databaseReady()){REX::ERROR("Expected Address Library v5 for 1.16.244. Disabled.");return true;}
    auto messages=SFSE::GetMessagingInterface();
    if(!messages || !messages->RegisterListener(hearth::receive)){
        REX::ERROR("SFSE messaging unavailable. Disabled.");
    }
    return true;
}

