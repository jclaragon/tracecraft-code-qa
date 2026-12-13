# Mountain DisplayPad and Companion · Offline rehearsal

Open [index.html](index.html) locally in a browser. The file works on its own. Try keys 7 and 8 in sequence. They sit next to one another in the second row but their bits arrive in different bytes of a reconstructed key report. **Replay reconnect** shows what the proposed adapter sends if a connection drops while you hold key 8.

![Synthetic broadcast console showing the reconnect rehearsal](preview.png)

## What happens after a reconnect?

The adapter model first samples which keys are already down. It ignores those held keys until they come up. A second tap of MIC 2 then produces exactly one press and one release. Other keys remain available while MIC 2 is held. That avoids triggering a cue twice on recovery. An actual installation would still need to check how the host handles a missing release on a lost connection, especially for hold-to-talk.

This is a simulation of a standalone [Companion Satellite](https://companion.free/for-developers/Satellite-API/) surface. No USB device, network, running Companion host or live production was involved. The status labels show locally generated events. The shapes on the buttons are synthetic.

## What was checked

* `node --test test.cjs` runs six tests with Node 24 and no packages. It exercises all 4,096 simultaneous key combinations from idle and back, repeats, overlapping keys, reconnects and pixel ordering.
* The independent comparison checked 49,152 press and release messages against Companion’s [message parser](https://github.com/bitfocus/companion/blob/5690120f4a80392e4026041744804d7b54d49311/satellite-protocol/lib/codec.ts#L151-L221) and [row/column handling](https://github.com/bitfocus/companion/blob/5690120f4a80392e4026041744804d7b54d49311/companion/lib/Surface/IP/Satellite.ts#L419-L434). The registration specifies [two rows of six and 102-pixel bitmaps](https://github.com/bitfocus/companion/blob/5690120f4a80392e4026041744804d7b54d49311/companion/lib/Service/Satellite/SatelliteApi.ts#L184-L216).
* All simulated key reports matched the [DisplayPad Configurator decoder](https://github.com/justb81/mountain-displaypad-pwa/blob/33ff966bf60ff3cf9a75a152d1865c1842f0269e/src/lib/displaypad/protocol.ts#L87-L115). The 12 RGB test patterns matched the [Configurator encoder](https://github.com/justb81/mountain-displaypad-pwa/blob/33ff966bf60ff3cf9a75a152d1865c1842f0269e/src/lib/displaypad/image.ts#L13-L36) byte for byte, including padding. The test begins with already-decoded RGB data. It does not exercise USB transfer or firmware.
* A Chrome check activated all keys at 1120 px with clicks and 375 px with touch emulation. The self-contained page made no external requests.

To repeat the source comparison, place the unmodified raw files linked in [references.json](references.json) in a directory named `local` as `codec.txt`, `surface.txt`, `service.txt`, `protocol.txt` and `image.txt`. Run `node compare.cjs local` with Node 24. It checks all five Git blob IDs and runs selected pure functions from four of those files. The service source is pinned for inspection. The Node type-stripping warning is expected.

## Hardware acceptance still needed

Test on one agreed device and OS. Verify each position, release and two-key hold with harmless dummy actions. Switch pages and confirm every display updates. Disconnect the local link while a key is held and verify the host clears its old action. Reconnect without a second trigger. Verify that the next real press works. Test a cold USB start separately.

Independent AI-assisted feasibility sample. There is no device driver or installed surface in this package.
