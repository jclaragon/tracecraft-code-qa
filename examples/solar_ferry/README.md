# Solar Ferry

![A cream and gold sailboat bobs beneath a striped sunset. Its reflection ripples over the lake as the light steps across 16 marks.](solar-ferry.gif)

A four-second animation for a music tracker. The lights play a 16-step pattern with a quarter second between steps. This is a silent, free-running preview. It doesn't read song data or lock to the transport.

I drew the boat, mountains and reflection with C++ geometry on a desktop. The 800 × 480 GIF is for viewing in a browser. It includes 100 distinct frames at 25 fps. Rendering one full period later gave identical source pixels to the first frame. The source for the artwork is separate from the timing sample here.

### From power-on to the first key

[Tracker CE's startup view](https://github.com/polyend/tracker-ce/blob/95333a0870c2722c15795f7596425e8e882ec3e1/core/libs/NewDisplay/startScreen.cpp) shows progress and text. This design leaves startup messages visible, then shows the scene once the instrument is ready. The first key dismisses it. The handler consumes that key through release so a press intended to wake the screen doesn't operate the song.

The idle screen returns at 30 seconds. A busy flag can keep a progress message or a recording view visible. The caller decides which activities set the flag.

### Reproduce the timing checks

```sh
c++ -std=c++14 -Wall -Wextra -Werror check.cpp -o check
./check
```

The two runs exercise 21 decisions each, once on a normal clock and once across 32-bit millisecond rollover. They cover initial loading, skip, press and release, a long hold, normal input, a busy view and the 29,999 and 30,000 ms boundary.

This is an independent AI-assisted desktop prototype. It contains no firmware, game code, manufacturer artwork or device measurements. Display command limits, frame pacing, key routing and audio continuity still need hardware checks.
