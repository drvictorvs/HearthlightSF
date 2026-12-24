#include "Light.h"
#include <cassert>
#include <cstdio>
using namespace hearth;
struct Mock {
    int blurCount{};bool blurEffect=true;
    int added{},removed{};
    void IncrementBlurCount(){++blurCount;++added;}
    void DecrementBlurCount(){--blurCount;++removed;}
};
int main(){
    BlurLease b; Mock m;
    for(int i=0;i<2400;++i)b.apply(&m,true);
    assert(m.blurCount==1&&m.added==1);
    m.blurCount++;
    b.apply(&m,false);b.apply(&m,false);
    assert(m.blurCount==1&&m.removed==1);
    b.apply(&m,true);b.apply(&m,false);
    assert(m.blurCount==1&&m.added==1);
    m.blurCount=0;b.apply(&m,true);m.blurCount=0;b.apply(&m,false);
    assert(m.blurCount==0&&m.removed==1);
    m.blurEffect=false;b.apply(&m,true);assert(m.blurCount==0);
    b.apply<Mock>(nullptr,true);
    Lamp l;
    for(int i=0;i<120;++i)l.step(1,0,.01f,80);
    auto beam=l.step(2,-1,1,80);
    assert(beam.x==1920&&beam.y==0&&beam.top==80&&beam.right==80);
    assert(beam.left<beam.right&&beam.bottom<beam.top);
    for(auto e:menus)if(e.soften)assert(e.kind==Surface::Atlas||e.kind==Surface::Pause);
    assert(surface(-1)==Surface::Off&&surface(count)==Surface::Off);
    assert(!databaseReady()); // standalone exe outside Starfield
    assert(loadOptions().strength==75);
    std::puts("OK: menu eligibility, blur lifecycle, cursor falloff and offline fallback.");
}
