# Finding both ends of a Gantt chart

The scale can be right even when both dates are missing. In this example the first label is 21 days after the start and the last is 16 days before the end. Those ticks describe a monthly grid. The five tasks span 218 days, ending at **00:00 UTC on August 17, 2021**. August 16 is the last day with scheduled work.

![Two renders of the same five-task chart, with the exact schedule dates shown under the second one](comparison.png)

[Schedule](study.mmd) · [SVG helper](range.mjs) · [Browser checks](compare.mjs) · [Measurements](results.json)

This is an independent, AI-assisted reproduction of the date pattern in [Mermaid issue 1815](https://github.com/mermaid-js/mermaid/issues/1815), with illustrative names. It uses the official browser bundles. The helper adds one row below the chart, without moving the bars or relabelling any tick. The caller must supply the resolved start and end as calendar dates. The example does not implement a scheduling engine or change Mermaid.

## What was measured

| Chrome viewport | Mermaid 12.4.1 | Mermaid 13.0.0-beta.6 |
| --- | --- | --- |
| 1136 px | Both dates fit | Both dates fit |
| 640 px | Both dates fit | Both dates fit |
| 390 px | Both dates fit | Both dates fit |

Each run compares the relative schedule with an explicit control using `dateFormat YYYY-MM-DD`. For version 12 the test also reads all five tasks back from the parsed chart. For version 13 it compares the rendered bars with the explicit control. Both use UTC. The script checks every bar and monthly label, applies the helper twice, checks for overlapping captions, and rejects malformed or reversed dates. It does not check whether Mermaid's own axis labels collide at small sizes.

## Reproduce

Use a clean directory with the files above, Node 24, Chrome and npm. The test starts an offline browser context. The commands below download the dependencies.

```sh
npm install --no-save --ignore-scripts playwright@1.55.0
npm pack --ignore-scripts mermaid@12.4.1 mermaid@13.0.0-beta.6
tar -xOf mermaid-12.4.1.tgz package/dist/mermaid.min.js > stable.js
tar -xOf mermaid-13.0.0-beta.6.tgz package/dist/mermaid.min.js > beta.js
CARD=1 node compare.mjs stable.js beta.js
```

Expect six passing rows, the comparison image and a fresh results file. `compare.html` is the screenshot template. For an existing responsive SVG with an intrinsic viewBox of at least 340 units, import `labelRange` and pass the SVG element and two resolved ISO date strings. The end is the boundary supplied by the caller. This trial covers date-only schedules without excluded days.
