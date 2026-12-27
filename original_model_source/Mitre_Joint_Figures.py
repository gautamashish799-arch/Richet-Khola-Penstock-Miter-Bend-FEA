"""Draws Figures 1-6 of the paper from the result files written by Mitre_Joint_Contact_Model.py.

Run     python Mitre_Joint_Figures.py
Written and run by Claude Opus 5.6 (Anthropic) on 25 December 2026 for A. Gautam and S. Acharya.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Polygon, Wedge
from matplotlib.colors import LinearSegmentedColormap
from Mitre_Joint_Contact_Model import ES, bare, gaps, published, rise, shell, straight

BLUE, ORANGE, GREEN, INK, GREY, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#555555", "#e4e4e4"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 8.5, "axes.edgecolor": "#9a9a9a", "axes.linewidth": .7, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": GREY, "ytick.color": GREY, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": .7, "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 8, "mathtext.fontset": "dejavusans", "lines.solid_capstyle": "round"})
W, DPI = 6.5, 400
tag = lambda ax, s, x=-.02, y=1.03: ax.text(x, y, s, transform=ax.transAxes, fontsize=9.5, fontweight="bold", ha="right", va="bottom")
done = lambda fig, n: (fig.savefig("Figure_%d.png" % n, dpi=DPI, facecolor="white"), plt.close(fig))


def figure1():
    """Drawing of the joint (not to scale)."""
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 2.75), gridspec_kw=dict(width_ratios=[1.72, 1], wspace=.02, left=.005, right=.995, top=.92, bottom=.01))
    al, a, b, c, Lb, L = np.radians(10), .42, .50, 1.25, 1.5, 2.1
    pt = lambda s, y, side: np.array([side*(s*np.cos(al) - y*np.sin(al)), s*np.sin(al) + y*np.cos(al)])
    leg = lambda y0, y1, end, side: Polygon([pt(y0*np.tan(al), y0, side), pt(end, y0, side), pt(end, y1, side), pt(y1*np.tan(al), y1, side)], closed=True)
    for side in (1, -1):
        for y0, y1, end, col, z in ((-c, c, Lb, "#e3e3e3", 1), (-a, a, L, "#eaf3fc", 2), (a, b, L, "#3c4a5a", 3), (-b, -a, L, "#3c4a5a", 3)):
            p = leg(y0, y1, end, side)
            p.set(facecolor=col, edgecolor="none", zorder=z)
            ax.add_patch(p)
        ax.annotate("", pt(L + .42, 0, side), pt(L + .04, 0, side), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=2), zorder=5)
        for s in (.48, .86, 1.58):
            for y in (1, -1):
                ax.annotate("", pt(s, y*(a - .01), side), pt(s, y*(a - .22), side), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1), zorder=5)
    ax.plot([0, 0], [-c/np.cos(al) - .12, c/np.cos(al) + .12], ls=(0, (5, 3)), color=INK, lw=1, zorder=6)
    ax.plot(*np.array([pt(0, 0, -1), pt(1.9, 0, -1)]).T, color=GREY, lw=.8, ls=(0, (8, 2, 2, 2)), zorder=4)
    ax.plot(*np.array([pt(0, 0, 1), pt(1.9, 0, 1)]).T, color=GREY, lw=.8, ls=(0, (8, 2, 2, 2)), zorder=4)
    ext = pt(1.35, 0, -1)
    ax.plot([0, -ext[0]], [0, -ext[1]], color=GREY, lw=.8, ls=":", zorder=6)
    ax.add_patch(Arc((0, 0), 2.3, 2.3, theta1=-10, theta2=10, color=INK, lw=1, zorder=6))
    ax.text(1.215, -.02, "θ", ha="left", va="center", fontsize=10, zorder=7, bbox=dict(facecolor="#eaf3fc", edgecolor="none", pad=.6))
    ax.text(-.6, .03, "p", color=BLUE, fontsize=10, ha="center", va="center", style="italic", zorder=7)
    ax.text(.0, c/np.cos(al) + .2, "Plane of the joint (symmetry)", ha="center", va="bottom", fontsize=8)
    ax.text(-.06, .95, "Inside of the bend\n(φ = 0)", ha="right", va="center", fontsize=8)
    ax.text(-.06, -.93, "Outside of the bend\n(φ = 180°)", ha="right", va="center", fontsize=8)
    ax.text(*(pt(.98, -.93, 1)), "Concrete block", ha="center", va="center", fontsize=8, rotation=10)
    ax.text(*(pt(L + .25, -.16, 1)), "End thrust\npπa²", ha="center", va="top", fontsize=8, color=INK)
    ax.text(*(pt(1.78, b + .06, 1)), "Steel pipe", ha="center", va="bottom", fontsize=8, rotation=10)
    ax.set(xlim=(-2.62, 2.78), ylim=(-1.42, 1.62), aspect="equal")
    ax.axis("off")
    fig.text(.012, .955, "(a) Section in the plane of the bend", fontsize=8.5, fontweight="bold", va="center")
    # cross-section
    bx.add_patch(Circle((0, 0), 1.42, facecolor="#e3e3e3", edgecolor="none"))
    bx.add_patch(Circle((0, 0), .80, facecolor="white", edgecolor="#8a8a8a", lw=.6))
    bx.add_patch(Circle((0, 0), .70, facecolor="#3c4a5a", edgecolor="none"))
    bx.add_patch(Circle((0, 0), .60, facecolor="#eaf3fc", edgecolor="none"))
    for ang, r0, r1, lab, off in ((205, 0, .60, "a", (.02, .10)), (-28, 0, .70, "b", (-.06, .09)), (-72, 0, 1.42, "c", (.10, -.12))):
        v = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        bx.annotate("", v*r1, v*r0, arrowprops=dict(arrowstyle="-|>", color=GREY, lw=.9, shrinkA=0, shrinkB=0))
        bx.text(*(v*r1*(.55 if lab != "c" else .72) + np.array(off)), lab, fontsize=9.5, style="italic", ha="center", va="center")
    bx.plot([0, 0], [0, 1.0], color=GREY, lw=.8, ls=":")
    bx.add_patch(Arc((0, 0), .56, .56, theta1=42, theta2=90, color=INK, lw=.9))
    bx.plot([0, .52*np.cos(np.radians(42))], [0, .52*np.sin(np.radians(42))], color=GREY, lw=.8, ls=":")
    bx.text(.15, .37, "φ", fontsize=9.5, ha="center", va="center")
    v = np.array([np.cos(np.radians(140)), np.sin(np.radians(140))])
    bx.annotate("Gap g₀", v*.75, np.array([-1.50, 1.27]), fontsize=8.5, ha="left", va="bottom", arrowprops=dict(arrowstyle="-", color=INK, lw=.8, shrinkA=0, shrinkB=0))
    bx.text(0, 1.12, "Inside of the bend", ha="center", va="center", fontsize=8)
    bx.text(-.62, -.98, "Concrete", ha="center", va="center", fontsize=8)
    bx.set(xlim=(-1.55, 1.55), ylim=(-1.47, 1.57), aspect="equal")
    bx.axis("off")
    fig.text(.655, .955, "(b) Cross-section", fontsize=8.5, fontweight="bold", va="center")
    done(fig, 1)


def figure2(R, Q):
    """Bare joint: stress along the pipe, and stress factor against angle."""
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 2.95), gridspec_kw=dict(wspace=.27, left=.075, right=.985, top=.92, bottom=.155))
    S = shell()
    x = np.linspace(0, 420, 400)
    f = np.exp(-S["beta"]*x)*(np.cos(S["beta"]*x) + np.sin(S["beta"]*x))
    up, lo = bare(S)
    for ph, col, y in (("0", BLUE, up), ("180", ORANGE, lo)):
        X, H = R["bare"]["lines"][ph]
        ax.plot(X, H, color=col, lw=2, zorder=3)
        ax.plot(x, S["ref"] + (y - S["ref"])*f, color=INK, lw=1.1, ls=(0, (4, 2.2)), zorder=4)
    ax.plot([0, 0], [127.2, 91.916], ls="none", marker="D", ms=5.5, mfc="white", mec=INK, mew=1.1, clip_on=False, zorder=6)
    ax.axhline(S["ref"], color="#9a9a9a", lw=.9, zorder=1)
    ax.text(415, S["ref"] - 1.3, "Straight pipe, 109.6 MPa", ha="right", va="top", fontsize=8, color=GREY)
    ax.text(62, 121.3, "Inside of the bend", fontsize=8, ha="left")
    ax.text(62, 95.9, "Outside of the bend", fontsize=8, ha="left")
    ax.set(xlim=(0, 420), ylim=(86, 133), xlabel="Distance from the joint (mm)", ylabel="Hoop stress at mid-wall (MPa)")
    h = [plt.Line2D([], [], color=GREY, lw=2), plt.Line2D([], [], color=INK, lw=1.1, ls=(0, (4, 2.2))), plt.Line2D([], [], ls="none", marker="D", ms=5.5, mfc="white", mec=INK, mew=1.1)]
    ax.legend(h, ["Solid model", "Equation (2)", "ANSYS shell, extremes"], loc="upper right", bbox_to_anchor=(1.01, 1.03), handlelength=2.2, labelspacing=.3)
    tag(ax, "(a)")
    th = np.linspace(0, 20, 100)
    for t, col in ((6, BLUE), (12, ORANGE), (18, GREEN)):
        bx.plot(th, [bare(shell(theta=q, t=t))[0]/shell(t=t)["ref"] for q in th], color=col, lw=1.8, zorder=3)
        q = [2, 4.5, 7.5, 10, 15, 20]
        bx.plot(q, [Q["bare"]["%g|%g" % (t, v)]["max"]/Q["bare"]["%g|%g" % (t, v)]["ref"] for v in q], ls="none", marker="o", ms=5, mfc="white", mec=col, mew=1.3, zorder=4, clip_on=False)
    for y, name in ((2.08, "6 mm wall"), (1.765, "12 mm"), (1.59, "18 mm")):
        bx.text(20.6, y, name, fontsize=8, ha="left", va="center")
    bx.set(xlim=(0, 26), ylim=(1, 2.15), xlabel="Deflection angle θ (degrees)", ylabel="Peak hoop stress ÷ straight pipe", xticks=[0, 5, 10, 15, 20])
    bx.legend([plt.Line2D([], [], color=GREY, lw=1.8), plt.Line2D([], [], ls="none", marker="o", ms=5, mfc="white", mec=GREY, mew=1.3)], ["Equation (2)", "Solid model"], loc="upper left", handlelength=2)
    tag(bx, "(b)")
    done(fig, 2)


def figure5(R):
    """Peak hoop stress against the initial gap."""
    fig, ax = plt.subplots(figsize=(W, 3.75), gridspec_kw=dict(left=.085, right=.965, top=.975, bottom=.125))
    g = np.round(np.arange(0, .3001, .01), 2)
    gc, gj = gaps(shell())
    ax.axvspan(gc, gj, color="#f1f1f1", zorder=0, lw=0)
    for Ec, col in ((30, BLUE), (10, ORANGE), (2.5, GREEN)):
        S = shell(Ec=Ec*1e3)
        ax.plot(g, [R["gap"]["%g|%g" % (Ec, v)]["max"] for v in g], color=col, lw=2.2, zorder=3)
        x = np.array([0, .9*gc])
        ax.plot(x, [straight(S, v) + rise(S) for v in x], color=INK, lw=1.1, ls=(0, (4, 2.2)), zorder=4)
    top = R["bare"]["max"]
    ax.plot([0, .3], [top, top], color=INK, lw=1, ls=":", zorder=2)
    ax.text(.003, top + 1.3, "Bare pipe, %.1f MPa" % top, fontsize=8, va="bottom")
    ax.text(.062, 60.6, "Concrete 30 GPa", fontsize=8, rotation=21.5, ha="center", va="center")
    ax.text(.062, 77.6, "10 GPa", fontsize=8, rotation=16, ha="center", va="center")
    ax.text(.062, 104.8, "2.5 GPa", fontsize=8, rotation=7, ha="center", va="center")
    ax.plot([gc, gc], [0, 141], color=GREY, lw=.9)
    ax.plot([gj, gj], [0, 141], color=GREY, lw=.9)
    ax.text(gc - .002, 38, "Critical gap $g_c$\n%.3f mm" % gc, ha="right", va="center", fontsize=8)
    ax.text((gc + gj)/2, 62, "only the\ninside of\nthe joint\nbears on\nconcrete", ha="center", va="center", fontsize=8, color=GREY)
    ax.text(gj + .0015, 38, "$g_j$\n%.3f\nmm" % gj, ha="left", va="center", fontsize=8)
    ax.annotate("", (.3, 9), (.1518, 9), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.1, shrinkA=0, shrinkB=0), zorder=5)
    ax.plot([.1518]*2, [6.2, 11.8], color=GREY, lw=1.1)
    ax.text(.1535, 11.2, "Gaps used in design: from 0.3‰ of the radius", fontsize=8, ha="left", va="bottom", color=GREY, bbox=dict(facecolor="white", edgecolor="none", pad=.8), zorder=5)
    ax.set(xlim=(0, .3), ylim=(0, 141), xlabel="Initial gap $g_0$ (mm)", ylabel="Peak hoop stress in the steel, mid-wall (MPa)", yticks=range(0, 141, 20))
    ax.legend([plt.Line2D([], [], color=GREY, lw=2.2), plt.Line2D([], [], color=INK, lw=1.1, ls=(0, (4, 2.2)))], ["Contact model", "Equation (9)"], loc="lower left", bbox_to_anchor=(.0, .0), handlelength=2.4)
    done(fig, 5)


def figure3(R):
    """Hoop stress along the pipe for the bare joint and three gaps."""
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True, gridspec_kw=dict(wspace=.07, left=.075, right=.90, top=.91, bottom=.15))
    ramp = {"0": "#0b4a94", "0.1": "#257de0", "0.2": "#86b8f0"}
    for ax, ph, name in ((axs[0], "0", "(a) Inside of the bend"), (axs[1], "180", "(b) Outside of the bend")):
        X, H = R["bare"]["lines"][ph]
        ax.plot(X, H, color=INK, lw=1.7, ls=(0, (5, 2)))
        for g, col in ramp.items():
            X, H = R["gap"]["30|" + g]["lines"][ph]
            ax.plot(X, H, color=col, lw=2.1)
        ax.set(xlim=(0, 600), ylim=(0, 135), xlabel="Distance from the joint (mm)")
        ax.set_title(name, fontsize=8.5, fontweight="bold", loc="left", pad=5)
    axs[0].set_ylabel("Hoop stress at mid-wall (MPa)")
    for y, s in ((109.6, "Bare"), (97.4, "0.2 mm gap"), (65.6, "0.1 mm gap"), (33.7, "No gap")):
        axs[1].text(608, y, s, fontsize=8, va="center", clip_on=False)
    done(fig, 3)


def figure4(R):
    """Contact pressure on the unrolled interface."""
    from matplotlib.tri import Triangulation
    fig, axs = plt.subplots(1, 3, figsize=(W, 2.75), sharey=True, gridspec_kw=dict(wspace=.1, left=.085, right=.90, top=.90, bottom=.165))
    cm, vmax = LinearSegmentedColormap.from_list("b", ["#e6f0fc", "#86b8f0", "#257de0", "#0b4a94", "#062a57"]), 2.5
    for ax, g in zip(axs, ("0", "0.2", "0.25")):
        s, f, p = (np.array(v) for v in R["map"][g])
        su, fu = np.unique(np.round(s, 2)), np.unique(np.round(f, 2))
        Z = np.full((len(fu), len(su)), np.nan)
        Z[np.searchsorted(fu, np.round(f, 2)), np.searchsorted(su, np.round(s, 2))] = p
        # the stored station s is measured from the joint along the leg axis; blend back to the true distance along the wall
        ax.set_facecolor("#f4f4f4")
        M = np.ma.masked_less_equal(Z, 1e-6)
        xe = np.r_[su[0], (su[1:] + su[:-1])/2, su[-1]]
        ye = np.r_[fu[0], (fu[1:] + fu[:-1])/2, fu[-1]]
        im = ax.pcolormesh(xe, ye, M, cmap=cm, vmin=0, vmax=vmax, rasterized=True)
        ax.set(xlim=(0, 300), ylim=(0, 180), yticks=[0, 45, 90, 135, 180], xticks=[0, 100, 200, 300])
        ax.grid(False)
        ax.set_title("Gap %s mm" % g if g != "0" else "No gap", fontsize=8.5, fontweight="bold", loc="left", pad=5)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(True)
    axs[0].set_ylabel("Angle φ (degrees)")
    axs[1].set_xlabel("Distance from the joint (mm)")
    axs[2].text(165, 55, "no contact", ha="center", va="center", fontsize=8, color=GREY)
    axs[2].text(290, 8, "inside of the bend", ha="right", va="center", fontsize=7.5, color=GREY)
    axs[2].text(290, 172, "outside of the bend", ha="right", va="center", fontsize=7.5, color=GREY)
    cb = fig.colorbar(im, cax=fig.add_axes([.915, .165, .016, .735]), extend="max")
    cb.set_label("Contact pressure (MPa)", fontsize=8)
    cb.outline.set_visible(False)
    done(fig, 4)


def figure6(R):
    """Three formulas against the contact model, for soft to stiff concrete."""
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True, gridspec_kw=dict(wspace=.07, left=.075, right=.985, top=.91, bottom=.155))
    E = np.logspace(3, np.log10(4.2e4), 60)
    pts = [1, 2.5, 5, 10, 20, 30, 40]
    for ax, g, name in ((axs[0], 0., "(a) No gap"), (axs[1], .1, "(b) Gap 0.1 mm")):
        ax.axvspan(3, 8, color="#f1f1f1", lw=0, zorder=0)
        ax.plot(E/1e3, [published(shell(Ec=e), g) for e in E], color=ORANGE, lw=1.9, ls=(0, (5, 1.8)), zorder=3)
        ax.plot(E/1e3, [straight(shell(Ec=e), g) + rise(shell(Ec=e), False) for e in E], color=GREEN, lw=1.9, ls=(0, (1.2, 1.6)), zorder=3)
        ax.plot(E/1e3, [straight(shell(Ec=e), g) + rise(shell(Ec=e)) for e in E], color=BLUE, lw=2, zorder=4)
        ax.plot(pts, [R["modulus"]["%g|%g" % (e, g)]["max"] for e in pts], ls="none", marker="o", ms=5.5, mfc="white", mec=INK, mew=1.2, zorder=5)
        ax.set(xscale="log", xlim=(.95, 43), ylim=(0, 135), xlabel="Modulus of the concrete (GPa)", xticks=[1, 2, 5, 10, 20, 40], xticklabels=["1", "2", "5", "10", "20", "40"])
        ax.minorticks_off()
        ax.set_title(name, fontsize=8.5, fontweight="bold", loc="left", pad=5)
    axs[0].text(4.9, 4, "rock moduli in\nLechner et al.", fontsize=7.5, color=GREY, ha="center", va="bottom")
    axs[0].set_ylabel("Peak hoop stress in the steel (MPa)")
    h = [plt.Line2D([], [], ls="none", marker="o", ms=5.5, mfc="white", mec=INK, mew=1.2), plt.Line2D([], [], color=BLUE, lw=2), plt.Line2D([], [], color=GREEN, lw=1.9, ls=(0, (1.2, 1.6))),
         plt.Line2D([], [], color=ORANGE, lw=1.9, ls=(0, (5, 1.8)))]
    axs[1].legend(h, ["Contact model", "Equation (9)", "Equation (9) with springs only", "Published formula"], loc="lower left", handlelength=2.4, labelspacing=.35)
    done(fig, 6)


def draw():
    R, Q = json.load(open("results_main.json")), json.load(open("results_param.json"))
    figure1()
    figure2(R, Q)
    figure3(R)
    figure4(R)
    figure5(R)
    figure6(R)


if __name__ == "__main__":
    draw()
