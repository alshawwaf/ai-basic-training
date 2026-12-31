"""
Colours and saving for the lecture pictures: one set for each look of the site.

Every picture is drawn twice, once for the light look ("x.png") and once for
the dark look ("x.dark.png"). The page shows the one that fits. Both have a
transparent background, so the colour of the page shows through, and every
colour comes from the palette of the look. Nothing is orange.

    from _look import each_look, save

    def draw_boundary(P):
        fig, ax = plt.subplots(figsize=(6.6, 3.8))
        ax.plot(x, y, color=P.c1)
        ax.axvline(0.5, color=P.warn, linestyle="--")
        save(fig, "decision_boundary", P)

    for P in each_look():      # sets the matplotlib defaults for that look
        draw_boundary(P)

Sizes: a picture is shown at most 920 px wide. With the dpi below that is a
figure 6.6 inches wide. Keep text at 10 pt or more at that width (it must
stay readable when the picture is shown 314 px wide on a phone: prefer few,
large labels over many small ones).
"""
from pathlib import Path
from types import SimpleNamespace

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = Path(__file__).resolve().parent
DPI = 140

# The values are the tokens of portal/static/refresh.css and kit.css.
_LOOKS = {
    "light": dict(
        page="#F3F0E7", card="#FFFDF7", raised="#FFFFFF",
        text="#161728", dim="#51526A", faint="#636478",
        line="#D9D6CE", line_strong="#BDBAB4",       # --border and --border-strong on the card
        c1="#6548CF", c2="#17A0B8", c3="#C2357B", c4="#A8861A",   # series, in this order
        good="#126B49", bad="#B82540", warn="#7A5D06", info="#0A6A87", neutral="#51526A",
        seal="#C9283F",
        s1="#6548CF", s2="#2C62C8", s3="#0A716F", s4="#C2357B", s5="#126B49", s6="#5C6A0A",
    ),
    "dark": dict(
        page="#0A0B13", card="#121523", raised="#1A1E30",
        text="#F2EDE1", dim="#B3B0B3", faint="#83828F",
        line="#272935", line_strong="#3F404B",
        c1="#8F78E8", c2="#35B0C4", c3="#D4548A", c4="#A88A2A",
        good="#6FD39A", bad="#F2707F", warn="#E3C567", info="#5CCFE0", neutral="#B3B0B3",
        seal="#E5475E",
        s1="#B9A7F5", s2="#6FA8F5", s3="#4FD1C5", s4="#F58FB4", s5="#6FD39A", s6="#D9E26A",
    ),
}


def _mix(a, b, t):
    """Colour between a and b: t = 0 gives a, t = 1 gives b."""
    a, b = matplotlib.colors.to_rgb(a), matplotlib.colors.to_rgb(b)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def palette(look):
    """The palette of one look ("light" or "dark") with a few helpers."""
    P = SimpleNamespace(look=look, dark=(look == "dark"), **_LOOKS[look])
    P.series = [P.c1, P.c2, P.c3, P.c4]
    # a soft fill of a colour on the card, for areas and boxes: P.soft(P.c1, 0.18)
    P.soft = lambda colour, amount=0.16: _mix(P.card, colour, amount)
    # heat map in one colour: from the card to the colour (low values stay quiet in both looks)
    P.cmap = lambda colour=None: LinearSegmentedColormap.from_list(
        "one", [P.soft(colour or P.c1, 0.04), P.soft(colour or P.c1, 0.55), colour or P.c1])
    # two directions around a quiet middle: bad on one side, good on the other
    P.cmap_two = lambda low=None, high=None: LinearSegmentedColormap.from_list(
        "two", [low or P.c3, P.soft(P.dim, 0.10), high or P.c2])
    # grey pictures (digits, feature maps): dark ink on paper, or light ink on the night page
    P.cmap_ink = LinearSegmentedColormap.from_list("ink", [P.card, P.text])
    return P


def use(look):
    """Set the matplotlib defaults for one look and return its palette."""
    P = palette(look)
    plt.rcdefaults()
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlepad": 10,
        "axes.labelsize": 10.5, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "legend.fontsize": 10, "legend.frameon": False,
        "text.color": P.text, "axes.labelcolor": P.dim, "axes.titlecolor": P.text,
        "xtick.color": P.dim, "ytick.color": P.dim,
        "axes.edgecolor": P.line_strong, "axes.linewidth": 0.9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": P.line, "grid.linewidth": 0.7, "axes.axisbelow": True,
        "axes.prop_cycle": matplotlib.cycler(color=P.series),
        "lines.linewidth": 2.0, "patch.edgecolor": P.card,
        "figure.facecolor": "none", "axes.facecolor": "none",
        "savefig.facecolor": "none", "savefig.transparent": True,
        "figure.dpi": DPI, "savefig.dpi": DPI,
    })
    return P


def each_look():
    """Yield the palette of the light look, then of the dark look."""
    for look in ("light", "dark"):
        yield use(look)


def save(fig, stem, P, **kwargs):
    """Save "stem.png" in the light look and "stem.dark.png" in the dark look."""
    name = stem + (".dark.png" if P.dark else ".png")
    opts = dict(dpi=DPI, bbox_inches="tight", pad_inches=0.12, transparent=True)
    opts.update(kwargs)
    fig.savefig(OUT / name, **opts)
    plt.close(fig)
    return OUT / name
