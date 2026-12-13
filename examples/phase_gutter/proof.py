"""Generate a print proof with synthetic counts. Run from this directory."""
import matplotlib as mpl
import matplotlib.patheffects
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from divider import divide

INK, SUB, TEAL, BLUE, ALERT = "#112B34", "#425E65", "#00776D", "#456B91", "#A83822"
W, H = 552, 452
mpl.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                     "axes.linewidth": 0.55, "text.color": INK, "axes.edgecolor": INK})


def sample():
    counts = [8 + ((i*7+i//4)%8) if i<24 else 3+((i*5)%6) if i<48 else
              6 + ((i*3+i//6)%9) for i in range(72)]
    counts[23:25] = [14,10]
    colors = [BLUE]*24+[TEAL]*24+[BLUE]*24
    return counts, colors


def single():
    fig = plt.figure(figsize=(286/72,188/72))
    fig.text(30/286, 168/188, "Single-column proof", fontsize=11.5, weight="bold")
    fig.text(30/286, 153/188, "72 observations  /  synthetic counts", fontsize=7.5, color=SUB)
    ax=fig.add_axes([30/286,42/188,234/286,98/188])
    counts, colors=sample()
    bars=ax.bar(range(1,73),counts,width=.8,color=colors,linewidth=0)
    ax.set(xlim=(.5,72.5),ylim=(0,20),xticks=[1,12,24,36,48,60,72],yticks=[0,5,10,15,20])
    for side in ("top","right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(labelsize=6.8,colors=SUB,length=2,width=.4)
    divide(ax,bars,24,style="solid",stroke=.45)
    divide(ax,bars,48,style="dotted",stroke=.45)
    fig.text(30/286,12/188,"3.25-inch plot    /    0.65 pt gap    /    0.45 pt stroke",fontsize=7.2,color=SUB)
    return fig


def page():
    fig = plt.figure(figsize=(W/72, H/72), dpi=144)

    def label(x,y,s,pt=9,ink=INK,bold=False,**kw):
        fig.text(x/W, 1-y/H, s, fontsize=pt, va="top", color=ink,
                 weight="bold" if bold else "normal", **kw)

    def panel(x,y,w,h):
        return fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])

    def rule(y):
        fig.add_artist(Line2D([42/W,510/W],[1-y/H]*2,transform=fig.transFigure,
                               linewidth=.6,color="#A0B3B5"))

    label(42,22,"FIGURE STUDY    /    01",8,TEAL,True)
    label(510,22,"MATPLOTLIB     •     SYNTHETIC DATA",7.5,SUB,True,ha="right")
    label(41,39,"A zigzag that clears the bars",21,INK,True)
    label(42,70,"Keep the divider straight between observations. Put the bend in the open space above.",9.5,SUB)
    rule(93)
    ax = panel(42,123,468,101)
    counts, colors = sample()
    bars = ax.bar(range(1,73),counts,width=.8,color=colors,linewidth=0)
    ax.set(xlim=(.5,72.5),ylim=(0,20),xticks=[1,12,24,36,48,60,72],yticks=[0,5,10,15,20])
    for side in ("top","right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(labelsize=7.6,colors=SUB,length=2.2,width=.5)
    for x,caption,color in [(120,"A    /    01–24",BLUE),(276,"B    /    25–48",TEAL),(432,"A    /    49–72",BLUE)]:
        label(x,104,caption,8,color,True,ha="center")
    first = divide(ax,bars,24,style="solid",stroke=.7)
    divide(ax,bars,48,style="dotted",stroke=.7)
    label(42,247,"72 observations     /     6.5-inch plotting area     /     solid and dotted dividers",8,SUB)
    rule(265)
    label(42,279,"01    Full-height zigzag",10.5,INK,True)
    label(289,279,"02    Raised notch",10.5,INK,True)
    fig.canvas.draw()
    coords=ax.transData.inverted().transform(first.geometry(fig.canvas.get_renderer()))
    for x,raised in ((42,False),(289,True)):
        zoom=panel(x,302,221,72)
        zoom.set_facecolor("#F1F5F4")
        zoom.bar([24,25],[14,10],width=.8,linewidth=0,color=[BLUE,TEAL])
        zoom.set(xlim=(23.57,25.43),ylim=(7.5,20),xticks=[],yticks=[])
        for s in zoom.spines.values():
            s.set_visible(False)
        if raised:
            zoom.plot(*coords.T,color=INK,lw=1.6)
        else:
            # Envelope of an alternating +/-0.18-session centerline.
            xs=[24.5+(.18 if k%2 else -.18) for k in range(19)]
            zoom.plot(xs,[k*20/18 for k in range(19)],color=ALERT,lw=1.55,
                      path_effects=[mpl.patheffects.withStroke(linewidth=3.1,foreground="white")])
        for xx,n in [(24,'24'),(25,'25')]:
            zoom.text(xx,8.65,n,ha="center",va="center",color="white",fontsize=8,weight="bold")
    label(42,385,"0.36 span  /  0.20 gap",9,ALERT,True)
    label(289,385,"0.70 pt stroke  /  1.30 pt gap",9,TEAL,True)
    label(42,400,"Each tip reaches 0.08 units into a bar’s x-range.",8.1,SUB)
    label(289,400,"The 4 pt bend starts above both neighboring bars.",8.1,SUB)
    label(42,426,"Details at observations 24–25. Insets enlarge the paths schematically. Measurements refer to the main chart.",7.2,SUB)
    return fig


if __name__ == "__main__":
    chart=page()
    chart.savefig("phase-proof.png",dpi=180,metadata={"Software":"Matplotlib"})
    chart.savefig("phase-proof.pdf",metadata={"Title":"A zigzag that clears the bars","CreationDate":None})
    plt.close(chart)
    narrow=single()
    narrow.savefig('column.pdf',metadata={'Title':'Single-column proof','CreationDate':None})
    plt.close(narrow)
