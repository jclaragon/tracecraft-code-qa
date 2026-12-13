# Phase dividers at print size

[Single-column PDF](column.pdf) · [Full-size PDF and enlarged details](phase-proof.pdf)

![Two phase boundaries between 72 synthetic bars. The enlarged details compare a full-height zigzag with a single raised notch.](phase-proof.png)

## Why the gap matters

This independent example addresses the bar chart in [aba-quickplot #1](https://github.com/Batotype/aba-quickplot/issues/1). [PR #2](https://github.com/Batotype/aba-quickplot/pull/2) already proposes a repeating zigzag. This study explores another shape for narrow gutters. All counts are synthetic.

With unit spacing, [0.80-wide bars](https://github.com/Batotype/aba-quickplot/blob/4c38749ff6aba059dd206fbd98797902d359fc61/barphase.py#L60) leave 0.20 units free. A line alternating between [offsets of ±0.18](https://github.com/KUANPEIEN/aba-quickplot/blob/40abef00f7dc0e5dfdddc093d1ae1a57182627d5/phase_breaks.py#L26) spans 0.36. On either side the tip extends 0.08 units into the horizontal range of a bar. A visible collision depends on bar height, position along the stroke and dash pattern. The left inset shows a continuous centerline to make the geometry clear.

Here the stem stays in the gap. One 4-point-wide bend sits above both adjacent bars. Its location is computed at draw time so resizing updates the fit. The example never changes session positions, bar widths or the Y limits.

| Plot width | Clear gap | Stroke | Clearance per side |
|---|---:|---:|---:|
| 6.50 inches | 1.30 pt | 0.70 pt | 0.30 pt |
| 3.25 inches | 0.65 pt | 0.45 pt | 0.10 pt |

Measurements are in the PDF before any scaling by a publisher. At low screen resolutions the narrow white margins can disappear. For the supplied widths, bars have no visible edge stroke.

## Reproduce

Use Python 3.9 with Matplotlib 3.9.4, NumPy 2.0.2 and pypdf 5.9.0 for the tested environment. Only the tests need pypdf.

```sh
MPLBACKEND=Agg python proof.py
python -m unittest -v
```

The twelve tests include 24 combinations of print width, display resolution, scale and stroke style. Two tests inspect the actual path and stroke operators in the exported PDFs. PNG, SVG and PDF exports are also exercised.

## Try on a chart

```python
from divider import divide
# bars is a Matplotlib BarContainer in session order
divide(ax, bars, 24, style="solid", stroke=.45)
divide(ax, bars, 48, style="dotted", stroke=.45)
```

Use adjacent upright bars on a linear session axis with room above the taller bar. The Y axis can be linear or logarithmic. The artist raises a clear exception at draw time if the stem or notch cannot fit. Test the intended output width and allow additional headroom as needed.

The geometry checks cover the neighboring bar rectangles. Inspect labels, annotations and any other overlaid artists separately. This is a visual proposal. The author and journal decide which mark suits their style.

Prepared with OpenAI Codex. No upstream script or private observations were run or included.
