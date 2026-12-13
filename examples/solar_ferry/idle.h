#pragma once
#include <stdint.h>

// Input is a snapshot of a debounced key state. Time is a wrapping ms counter.
// Call tick regularly, also while the UI is busy. A wake key stays consumed
// until release, so dismissing the scene cannot also start the transport.
struct Idle {
  bool visible = true;
  bool waking = false;
  uint32_t lastActivity = 0;
  struct Decision { bool draw, consume; };
  Decision tick(uint32_t now, bool down, bool busy, bool loading = false) {
    // Never draw over startup messages. Preserve the startup choice until
    // the first ready frame, unless an input has already dismissed it.
    if (loading) {
      if (down) visible = false;
      lastActivity = now;
      waking = false;
      return {false, false};
    }
    if (busy || down || waking) {
      if (down && visible) waking = true;
      visible = false;
      lastActivity = now;
      const bool swallow = waking;
      if (!down) waking = false;
      return {false, swallow};
    }
    if (uint32_t(now - lastActivity) >= 30000u) visible = true;
    return {visible, false};
  }
};
