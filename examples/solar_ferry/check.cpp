#include "idle.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main() {
  for (uint32_t t : {uint32_t(300), uint32_t(0xfffffff0u)}) {
    Idle boot;
    auto loading=boot.tick(t,false,false,true);
    assert(!loading.draw && !loading.consume);
    assert(!boot.tick(t+40000,false,false,true).draw);
    assert(boot.tick(t+40001,false,false,false).draw);
    Idle skip;
    assert(!skip.tick(t,true,false,true).consume);
    assert(!skip.tick(t+1,false,false,false).draw);
    assert(skip.tick(t+30000,false,false,false).draw);
    Idle i;
    auto step = [&](uint32_t delta, bool key, bool busy, bool draw, bool consume) {
      auto state = i.tick(t+delta, key, busy);
      assert(state.draw == draw && state.consume == consume);
    };
    step(0, false,false,true,false);      // startup
    step(1, true,false,false,true);       // wake
    step(50000, true,false,false,true);   // held wake key
    step(50001, false,false,false,true);  // release
    step(80000, false,false,false,false);
    step(80001, false,false,true,false);  // 30 s
    step(80100, true,false,false,true);
    step(80200, false,false,false,true);
    step(80300, true,false,false,false);  // normal input delivered
    step(80400, false,false,false,false);
    step(110300, false,true,false,false); // a busy indicator takes priority
    step(143000, false,true,false,false);
    step(172999, false,false,false,false);
    step(173000, false,false,true,false);
    step(173001, false,true,false,false); // busy can interrupt
  }
  std::puts("42 state checks passed");
}
