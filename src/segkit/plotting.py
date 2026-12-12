"""Shared chart style so every figure in the project looks consistent."""
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, YELLOW, VIOLET, RED = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ec4647"
GREY, INK, INK2 = "#bdbdbd", "#191919", "#666666"


def apply_style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "axes.edgecolor": "#cccccc", "axes.labelcolor": INK2, "axes.titleweight": "bold",
        "axes.titlesize": 13, "axes.titlelocation": "left", "axes.grid": True,
        "grid.color": "#eeeeee", "grid.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2,
        "font.size": 10, "lines.linewidth": 2, "legend.frameon": False,
    })
