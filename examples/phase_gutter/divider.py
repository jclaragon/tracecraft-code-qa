"""A single physical-size notch above adjacent bars. No session is moved."""
from math import isfinite
from matplotlib.artist import Artist
from matplotlib.path import Path
from matplotlib.transforms import IdentityTransform
from matplotlib.colors import to_rgba


class BarDivision(Artist):
    """Draw after final layout. Report insufficient space instead of clipping."""

    def __init__(self, left, right, *, style="solid", color="#182E37",
                 stroke=0.45, height=9.0, span=4.0, padding=1.7):
        super().__init__()
        if style not in ("solid", "dotted"):
            raise ValueError("Choose solid or dotted")
        if not all(isfinite(v) and v > 0 for v in (stroke, height, span, padding)):
            raise ValueError("Dimensions must be positive finite points")
        self.left, self.right = left, right
        self.style, self.ink = style, to_rgba(color)
        self.stroke, self.height, self.span, self.padding = stroke, height, span, padding
        self.set_zorder(4)
        self.set_in_layout(False)

    def geometry(self, renderer):
        ax = self.axes
        if ax is None or any(b.axes is not ax for b in (self.left, self.right)):
            raise ValueError("Both bars must belong to this axis")
        if ax.get_xscale() != "linear" or ax.xaxis_inverted() or ax.yaxis_inverted():
            raise ValueError("Use an increasing linear session axis and an upright Y axis")
        unit = renderer.points_to_pixels(1)
        half = self.stroke * unit / 2
        a, b = [rect.get_window_extent(renderer) for rect in (self.left, self.right)]
        x = (a.x1 + b.x0) / 2
        box = ax.bbox
        if not (box.x0 < x < box.x1):
            return None
        gap = b.x0 - a.x1
        edge = max(rect.get_linewidth() if rect.get_edgecolor()[-1] else 0
                   for rect in (self.left, self.right))
        if gap <= (self.stroke + edge) * unit:
            raise ValueError("Not enough horizontal clearance at this print width")
        # Keep the protruding portion above both bars and inside their combined span.
        radius = self.span * unit / 2
        if x - radius - half < max(a.x0, box.x0) or x + radius + half > min(b.x1, box.x1):
            raise ValueError("Notch too wide for these two bars")
        high = box.y1 - self.padding * unit
        low = high - self.height * unit
        if low - half <= max(a.y1, b.y1, box.y0) + (self.padding + edge / 2) * unit:
            raise ValueError("Raise the upper Y limit to leave room above the bars")
        return [(x, box.y0), (x, low), (x + radius, low + self.height * unit / 3),
                (x - radius, high - self.height * unit / 3), (x, high), (x, box.y1)]

    def draw(self, renderer):
        if not self.get_visible():
            return
        v = self.geometry(renderer)
        if v is None:
            return
        gc = renderer.new_gc()
        try:
            gc.set_clip_rectangle(self.axes.bbox)
            gc.set_foreground(self.ink)
            gc.set_linewidth(self.stroke)
            gc.set_joinstyle("round")
            gc.set_capstyle("butt")
            if self.style == "dotted":
                gc.set_capstyle("round")
                gc.set_dashes(0, [0.1, max(1.25, 2.7 * self.stroke)])
            renderer.draw_path(gc, Path(v), IdentityTransform())
        finally:
            gc.restore()
        self.stale = False


def divide(ax, bars, after, **options):
    """Place after one-based bar number 'after' in a sorted vertical BarContainer."""
    if type(after) is not int or not 1 <= after < len(bars):
        raise ValueError("Choose an interior boundary")
    return ax.add_artist(BarDivision(bars[after - 1], bars[after], **options))
