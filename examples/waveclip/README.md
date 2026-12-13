# WaveClip · Listen between the markers

Export up to three seconds of one highlighted digital bus to a **48 kHz, 16-bit mono WAV**. This small Tcl prototype is for the [GTKWave audio request](https://github.com/gtkwave/gtkwave/issues/478). It works on the time/value pairs exposed by GTKWave. It leaves the viewer build alone and never starts an audio player.

[Listen to the four-note example](tone.wav) · [Read the Tcl script](WaveClip.tcl) · [Reproduce the tests](verify.py)

## Try it with GTKWave 3 and Tcl enabled

1. Save [WaveClip.tcl](WaveClip.tcl) as plain text. The default mode is signed two’s complement. For offset binary, change `variable mode signed` near the top to `variable mode unsigned`.
2. Open a simulation, display one unshifted 8–16 bit digital bus with **Data Format → Binary**, and highlight only that row. Leave translation filters and inversion off.
3. Set the baseline and primary markers at opposite ends of the desired clip. Either order works. Choose a short, audio-rate trace with no unknown or high-impedance values.
4. Choose **File → Read Tcl Script File** and select WaveClip.tcl. Open the new `WaveClip-<timestamp>.wav` in your home directory with your normal player. Start with the volume low. Existing files are never overwritten.

The [Ubuntu 24.04 package](https://packages.ubuntu.com/en/noble/electronics/gtkwave) lists GTKWave 3.3.116. I checked the corresponding [script menu](https://github.com/gtkwave/gtkwave/blob/c05122be0a56ad75bb5947ae4fcabaf6e1d7c999/gtkwave3-gtk3/src/menu.c#L7748), [time dimension](https://github.com/gtkwave/gtkwave/blob/c05122be0a56ad75bb5947ae4fcabaf6e1d7c999/gtkwave3-gtk3/src/tcl_commands.c#L380-L395), [markers](https://github.com/gtkwave/gtkwave/blob/c05122be0a56ad75bb5947ae4fcabaf6e1d7c999/gtkwave3-gtk3/src/tcl_commands.c#L413-L425) and [highlighted trace lookup](https://github.com/gtkwave/gtkwave/blob/c05122be0a56ad75bb5947ae4fcabaf6e1d7c999/gtkwave3-gtk3/src/tcl_support_commands.c#L447-L474) in that release. Other builds may omit Tcl support.

## Reproduce without GTKWave

Use Python 3.9+ and Tcl 8.5+ on the command line. From this directory, with a new folder name, run

```sh
python3 -B verify.py --demo example
```

The command generates a 12-bit signed DAC trace in `example/tone.vcd` and its reference `example/tone.wav`. In the viewer, try `bench.dac` from **100 ms to 1,300 ms**. Expect 57,600 frames, or 1.2 seconds. The test uses synthetic tones and no client files.

## What was checked

The test harness supplies four simulated GTKWave callbacks. It compares every sample against an independent Python calculation for 108 clips spanning nine widths, six time units and two signedness modes. It also checks 12 invalid inputs and one existing file. The example passed a separate FFmpeg decode. Actual GTKWave GUI behavior and FST input remain untested.

Samples use the latest value at each instant from the earlier marker up to, but excluding, the later one. Signed samples are sign-extended and left aligned. Offset binary is centered at half scale. No normalization or anti-alias filter is applied. This is for inspecting audio-rate buses. High-frequency switching signals need filtering first. The preview stops at 100,000 returned events. It has no mixing or in-viewer play button.

Created with OpenAI Codex as a standalone feasibility sample. Credit to the [existing GStreamer work](https://github.com/gtkwave/gtkwave/pull/479) for the original in-viewer implementation.
