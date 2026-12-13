# Lyric cue rehearsal

**A quick check before building anything.** If you already use Playback 9 beta on Mac, the [MultiTracks Stream Deck plugin](https://marketplace.elgato.com/product/playback-c1ba2a73-a003-4d0c-b9fc-945e1e43b865) lists MIDI Mute. During a rehearsal, change mute **in Playback** while leaving the key untouched. Check whether the key follows both changes and whether it recovers the current state after a reconnect. The listing confirms control. It does not specify that particular feedback behavior.

For mixed layouts, [Companion's Elgato plugin](https://companion.free/user-guide/v4.2/surfaces/elgato-plugin/) can put Companion actions on other keys in Elgato's software. This changes how the surface is connected. Test on a spare profile away from a live show.

## If you only need to hold lyric cues

The prototype moves the decision to a dedicated lyric path. It leaves manual slide changes alone in the proposed setup. Its indicator answers one question — **is the local route open?** Playback's own master MIDI mute and the destination can independently prevent a slide change.

![Lyric routing example showing one held and one delivered test cue](preview.png)

Download [index.html](index.html) and open it locally in a browser. The demo is self-contained and uses synthetic cues. Try Hold, Pass, then disconnect the status return and request Hold again. The simulated receiver stops getting cues. The key becomes amber when the last confirmation expires. Restore the return to resync.

| Display | Meaning |
| --- | --- |
| Red · HOLD | The local route closed. Cues received while closed are discarded. |
| Green · PASS | The local route opened. There is no guarantee the destination is receiving. |
| Amber · UNKNOWN | Status is missing or at least 2.5 seconds old. Check the route. |

## Replay the packet tests

On a Mac with macOS 12+ and Xcode command line tools, run these commands in the sample directory.

```sh
clang++ -std=c++17 -Wall -Wextra -Werror -O2 replay.cpp -framework CoreMIDI -framework CoreFoundation -o replay
./replay
```

The C++ test builds real CoreMIDI event lists in memory and parses them with `MIDIEventListForEachEvent`. It creates no devices or MIDI connections. The two logical inputs remain separate. The browser illustrates the same states independently.

| Proposed route | Example events |
| --- | --- |
| Lyrics in → slide cues | Group 0, channel 1, MIDI 1.0 notes only. Closing sends one release per held note. |
| Controller → route | Channel 16, CC20, 0 holds or 127 passes. CC22 at 127 requests the state. |
| Route → controller | Channel 16, CC21, 0 confirms hold or 127 confirms pass. Request once a second. |

Replaying the same control never toggles the result. This matters when a button gets pressed twice. The [Generic MIDI feedback code](https://github.com/bitfocus/companion-module-generic-midi/blob/265138a094cdcf141610951abc6732d51f2619a6/src/feedbacks.ts#L43-L58) checks a stored value. A live adapter would also need to expire old state explicitly.

[Recorded run](results.txt) covers 13 behavioral checks plus 16,256 note and velocity pairs. The proposed live integration still needs endpoint routing, fresh status handling, timing checks and an off-show test with the actual cue map. Keep a single lyric path to prevent double advances. This example does not read the app's own mute state or implement Pad Player controls.

Prepared with AI assistance. No live show data, hardware connection or credentials were used.
