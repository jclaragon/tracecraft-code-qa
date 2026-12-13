"""Geometry and output tests. Run python -m unittest -v with the Agg backend."""
import io
import unittest
from itertools import product
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from pypdf import PdfReader
from divider import divide


class TestDivision(unittest.TestCase):
    def example(self, width=468, dpi=144, log=False, **opts):
        fig = plt.figure(figsize=(width/72, 2), dpi=dpi)
        self.addCleanup(plt.close,fig)
        ax = fig.add_axes([0,0,1,1])
        if log:
            ax.set_yscale("log")
        bars = ax.bar(range(1,73), [8]*72, width=.8, color="#456B91", linewidth=0)
        ax.set(xlim=(.5,72.5),ylim=(1 if log else 0,20))
        ax.set_axis_off()
        item = divide(ax, bars, 24, **opts)
        return fig,ax,bars,item

    def test_real_layouts(self):
        for width,dpi,log,style in product([234,468],[96,144,300],[False,True],["solid","dotted"]):
            with self.subTest(width=width,dpi=dpi,log=log,style=style):
                fig,ax,bars,artist = self.example(width,dpi,log,style=style)
                before = (ax.get_xlim(),ax.get_ylim(),ax.dataLim.bounds)
                fig.canvas.draw()
                r = fig.canvas.get_renderer()
                pts = artist.geometry(r)
                a,b = (p.get_window_extent(r) for p in bars[23:25])
                self.assertAlmostEqual((pts[2][0]-pts[3][0])*72/dpi,4)
                self.assertAlmostEqual(pts[1][0]*72/dpi,width/3)
                self.assertLess(a.x1,pts[0][0]-artist.stroke*dpi/144)
                self.assertGreater(b.x0,pts[0][0]+artist.stroke*dpi/144)
                self.assertGreater(pts[1][1]-artist.stroke*dpi/144,max(a.y1,b.y1))
                self.assertEqual(before,(ax.get_xlim(),ax.get_ylim(),ax.dataLim.bounds))
                plt.close(fig)

    def test_resize_at_render_time(self):
        fig,ax,bars,item=self.example()
        for width in [468,234,432]:
            fig.set_size_inches(width/72,2)
            fig.canvas.draw()
            p=item.geometry(fig.canvas.get_renderer())
            self.assertAlmostEqual(p[0][0],width*2/3)
            self.assertAlmostEqual(p[2][0]-p[3][0],8)

    def test_too_narrow(self):
        fig,*_=self.example(234,stroke=.7)
        with self.assertRaisesRegex(ValueError,"horizontal"):
            fig.canvas.draw()

    def test_bar_edge_width(self):
        fig,ax,bars,item=self.example()
        bars[23].set_edgecolor("black")
        bars[23].set_linewidth(1)
        with self.assertRaisesRegex(ValueError,"horizontal"):
            fig.canvas.draw()

    def test_need_headroom(self):
        fig,ax,bars,item=self.example()
        bars[24].set_height(19)
        with self.assertRaisesRegex(ValueError,"upper Y"):
            fig.canvas.draw()

    def test_wide_notch(self):
        fig,*_=self.example(span=25)
        with self.assertRaisesRegex(ValueError,"too wide"):
            fig.canvas.draw()

    def test_bad_boundary(self):
        fig,ax,bars,_=self.example()
        for bad in (0,72,24.5,True):
            with self.assertRaises(ValueError):
                divide(ax,bars,bad)

    def test_bad_arguments(self):
        fig,ax,bars,_=self.example()
        for bad in ({"span":0},{"height":-1},{"stroke":float("nan")},{"style":"random"}):
            with self.assertRaises(ValueError):
                divide(ax,bars,24,**bad)

    def test_zoom_outside(self):
        fig,ax,_,item=self.example()
        ax.set_xlim(40,70)
        fig.canvas.draw()
        self.assertIsNone(item.geometry(fig.canvas.get_renderer()))

    def test_actual_pdf_paths(self):
        pdf=PdfReader(Path(__file__).with_name("phase-proof.pdf"))
        page=pdf.pages[0]
        ops=page.get_contents().operations
        self.assertEqual(len(pdf.pages),1)
        self.assertEqual([float(v) for v in page.mediabox],[0,0,552,452])
        for x in (198,354):
            matches=[i for i,(args,op) in enumerate(ops) if op==b'm' and args==[x,228]]
            self.assertEqual(len(matches),1)
            i=matches[0]
            values=ops[i:i+7]
            self.assertEqual([op for _,op in values], [b'm']+[b'l']*5+[b'S'])
            self.assertEqual([tuple(map(float,a)) for a,_ in values[:6]],
                             [(x,228),(x,318.3),(x+2,321.3),(x-2,324.3),(x,327.3),(x,329)])
            self.assertAlmostEqual(float(next(a for a,b in reversed(ops[:i]) if b==b'w')[0]),.70)
            if x==354:
                self.assertEqual(ops[i-1][1],b'd')
                self.assertEqual(list(map(float,ops[i-1][0][0])),[.10,1.89])
            else:
                self.assertNotIn(b'd',[op for _,op in ops[i-7:i]])

    def test_column_pdf(self):
        page=PdfReader(Path(__file__).with_name("column.pdf")).pages[0]
        ops=page.get_contents().operations
        for x in (108,186):
            i=next(j for j,(a,b) in enumerate(ops) if b==b'm' and a==[x,42])
            self.assertEqual([tuple(map(float,a)) for a,_ in ops[i:i+6]],
                             [(x,42),(x,129.3),(x+2,132.3),(x-2,135.3),(x,138.3),(x,140)])
            self.assertAlmostEqual(float(next(a for a,b in reversed(ops[:i]) if b==b'w')[0]),.45)

    def test_file_exports(self):
        fig,ax,bars,item=self.example()
        for fmt in ["png","pdf","svg"]:
            buf=io.BytesIO()
            fig.savefig(buf,format=fmt,dpi=300)
            self.assertGreater(len(buf.getvalue()),900)

if __name__ == "__main__":
    unittest.main()
