# Sketch line to cylinder wall

[Open the curve file](./curve.step) · [Cylinder](./cylinder.step) · [Reopen measurements](./measurements.json) · [Interactive diagram](./index.html)

![The white line sweeps toward the viewer as a teal sheet. The orange trace is the intersection with the cylinder.](./preview.jpg)

To try the diagram offline, download `index.html` and open it locally. Drag the geometry to rotate. Put the two STEP files beside it to use its download buttons.

## Which inputs do you have?

**Two sketches on planes at an angle.** Look for **Intersection Curve** in command search. Pick the first chain under **First Curves** and the second under **Second Curves**. The project's [UI test](https://github.com/mitcad/Mitcad/blob/f492c4cbd83ddee6b6b7b02658be816787ce0b2b/tools/ui-intersection-curve-test.sh) demonstrates this route.

**One sketch and one face.** MitCad's [input check](https://github.com/mitcad/Mitcad/blob/f492c4cbd83ddee6b6b7b02658be816787ce0b2b/core/model/src/features/intersection_curve.rs#L282-L304) rejects a mixed pair. Try making a temporary surface from the sketch. Use **Surface Extrude** in the intended direction, make a separate surface body, then select that surface and the target face in **Intersection Curve**. Hide the sheet after checking the result. The project's [surface extrusion test](https://github.com/mitcad/Mitcad/blob/f492c4cbd83ddee6b6b7b02658be816787ce0b2b/tools/ui-surface-extrude-as-drawn-test.sh) and [geometry selection test](https://github.com/mitcad/Mitcad/blob/f492c4cbd83ddee6b6b7b02658be816787ce0b2b/tools/ui-curve-tools-test.sh) cover those operations individually.

## Reproduce this case in millimetres

1. Create a vertical cylinder about Z, diameter 60, from Z = 0 to Z = 36.
2. On XZ, draw a line from (−24, 6) to (24, 30). Leave it open.
3. Extrude it as a surface by 36 in the negative Y direction only. Pick the curved wall as the other input. Avoid picking the end caps.
4. The orange curve should start at (−24, −18, 6), cross (0, −30, 18) and end at (24, −18, 30). Endpoint order can be reversed.

| Sheet reach | Shape intersection | Total length |
| --- | --- | ---: |
| 15 towards −Y | No contact | 0 mm |
| 25 towards −Y | Two short arcs | 21.807 mm |
| 36 towards −Y | One continuous arc | 60.673 mm |
| 36 each way | Front and back arcs | 121.345 mm |

Open CASCADE 8.0 generated the two STEP files independently. The curve reopened as one elliptical edge. I checked 101 points against the wall and sheet equations and compared the length with an independent integral. These results are for this geometry. The diagram uses the analytic equations. I reviewed the MitCad source at [f492c4cbd](https://github.com/mitcad/Mitcad/commit/f492c4cbd83ddee6b6b7b02658be816787ce0b2b) and have not run this workflow in the app. This example is a neutral geometry study, with no installation or plug-in required.
