# Edge check

[**Download the single HTML file**](./index.html?raw=1) and open it locally. It works offline. No images or shader code from the report are bundled.

![A signed luma difference of 41.47 on the edge and less than one unit on either control](./preview.jpg)

## Reproduce the measurement

Use the full 1292 × 1009 JPEG from [the public report](https://github.com/realBritakee/photon-reimagined/issues/2). Click **Reported edge**. The line runs from (650, 493) to (777, 511) in the right panel. Each column compares the median luma 3–8 pixels above and below. A positive number means it gets darker below. The other two lines follow the same slope, 16 pixels away.

| Line | FFmpeg | Browser |
| --- | ---: | ---: |
| 16 pixels above | +0.39 | +0.57 |
| Visible edge | +41.47 | +41.37 |
| 16 pixels below | −0.45 | −0.50 |

All 128 columns darken across that line. Moving it up or down by one or two pixels gives a gap of 41.30–41.83 with FFmpeg. JPEG decoding varies slightly. The left panel covers different scenery, so the two controls in the right panel are a better comparison.

## One change to isolate

The [distant path](https://github.com/realBritakee/photon-reimagined/blob/82c7465f136d2f58d9f4b63565e51f88efe88997/shaders/include/misc/distant_water.glsl#L41-L56) scales tint by 1.45 before calculating biome absorption. The [near path](https://github.com/realBritakee/photon-reimagined/blob/82c7465f136d2f58d9f4b63565e51f88efe88997/shaders/world0/physics_ocean.fsh#L305-L315) uses the tint directly. The [shared absorption function](https://github.com/realBritakee/photon-reimagined/blob/82c7465f136d2f58d9f4b63565e51f88efe88997/shaders/include/fog/simple_fog.glsl#L178-L199) lets you isolate this difference with **Water → Biome-Colored Water**.

Keep ocean physics and the original nonzero scattering value on. Take three frames with biome coloring on, then three with only that option off. Hold camera, time, weather and render distance fixed. Click two endpoints across a short, shallow part of the boundary. Load the next frame at the same dimensions to reuse those coordinates. Save one CSV per frame.

If the edge shrinks while both controls stay small, compare the tint inputs next. If it persists, check the near and distant layer distances and direct-light attenuation. A display-space measurement alone cannot identify the cause. The reported game setup has not been run here.
