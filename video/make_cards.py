# Makes the thumbnail and the video's title, models and data cards, in the same look as the figures.
# Run from the project folder: python3 video/make_cards.py
import random
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "video" / "scenes"
SCENES.mkdir(parents=True, exist_ok=True)
SURFACE, INK, INK_2, GRID, RULE, BLUE = "#f8f7f4", "#16181d", "#5e636e", "#e4e2dc", "#c9c6be", "#2563c9"  # as in rain/analysis.py
plt.rcParams.update({"font.family": ["Lato", "DejaVu Sans"], "text.color": INK, "mathtext.fontset": "custom",
                     "mathtext.rm": "Lato", "mathtext.it": "Lato:italic", "mathtext.bf": "Lato:bold"})


def test_calibration():
    """(predicted, real) per group of days for the winner, from the test section of rain/results.txt."""
    text = (ROOT / "rain" / "results.txt").read_text(encoding="utf-8")
    test_part = text.split("== Test")[1].split("Average gap:")[0]
    pairs = re.findall(r"Predicted=([\d.]+) Real=([\d.]+)", test_part)
    assert len(pairs) >= 5, "test calibration not found in rain/results.txt"
    return [float(p) for p, _ in pairs], [float(r) for _, r in pairs]


def thumbnail():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=SURFACE)  # 1280x720
    px = lambda x, y_from_top: (x / 1280, 1 - y_from_top / 720)
    fig.text(*px(96, 262), "Will it rain", fontsize=64, fontweight="semibold")
    fig.text(*px(96, 358), "tomorrow?", fontsize=64, fontweight="semibold")
    fig.text(*px(96, 432), "Tingo María, Peru", fontsize=28, fontweight="semibold", color=BLUE)
    fig.text(*px(96, 480), "Logistic regression vs. a small neural network", fontsize=19, color=INK_2)

    predicted, real = test_calibration()
    ax = fig.add_axes((800 / 1280, 1 - 520 / 720, 340 / 1280, 340 / 720), facecolor=SURFACE)
    ax.plot([0, 100], [0, 100], color=INK_2, linewidth=1.5, linestyle=(0, (6, 4)))
    ax.plot([100 * p for p in predicted], [100 * r for r in real], "-o", color=BLUE, linewidth=4,
            markersize=10, markeredgecolor=SURFACE, markeredgewidth=2.5)
    ax.set(xlim=(0, 100), ylim=(0, 100), xticks=[0, 50, 100], yticks=[0, 50, 100])
    ax.grid(color=GRID, linewidth=1.2)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, colors=INK_2, labelsize=13, pad=6)
    ax.set_xlabel("The model said (%)", color=INK_2, fontsize=14)
    ax.set_ylabel("It rained (%)", color=INK_2, fontsize=14)
    ax.set_title("Locked test, 2023–2026", fontsize=15, fontweight="semibold", loc="left", pad=12)
    fig.savefig(ROOT / "thumbnail" / "thumbnail.png", facecolor=SURFACE)
    plt.close(fig)


def card():
    fig = plt.figure(figsize=(12, 6.75), dpi=160, facecolor=SURFACE)  # 1920x1080
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    return fig, ax


def rain(ax, seed, n, x0, x1, y0, y1):
    """Thin slanted strokes, the only decoration."""
    rng = random.Random(seed)
    for _ in range(n):
        x, y, length = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(50, 130)  # length in pixels
        ax.plot([x, x - length * 0.26 / 1920], [y, y - length * 0.97 / 1080], color=BLUE,
                alpha=rng.uniform(0.18, 0.5), linewidth=2.2, solid_capstyle="round")


def title_card():
    fig, ax = card()
    rain(ax, 7, 48, 0.62, 0.95, 0.16, 0.9)
    for y, line, color in ((0.70, "Will it rain", INK), (0.565, "tomorrow in", INK), (0.43, "Tingo María?", BLUE)):
        ax.text(0.07, y, line, fontsize=60, fontweight="semibold", color=color, va="center")
    ax.text(0.07, 0.25, "Probability for AI · final project", fontsize=22, color=INK_2, va="center")
    fig.savefig(SCENES / "01_title.png", facecolor=SURFACE)
    plt.close(fig)


def block(ax, x, y, w, h, color="#ffffff", edge=RULE, rounding=0.02):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rounding}",
                                mutation_aspect=16 / 9, facecolor=color, edgecolor=edge, linewidth=1.5))


def arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="-|>", color=INK_2, lw=1.8, mutation_scale=20, shrinkA=0, shrinkB=0))


def models_card():
    fig, ax = card()
    ax.text(0.05, 0.945, "Two models, the same inputs", fontsize=27, fontweight="semibold", va="top")
    ax.text(0.05, 0.87, "Rain tomorrow (1 mm or more) is a yes/no outcome. Each model turns today into its probability.",
            fontsize=16, color=INK_2, va="top")

    ax.text(0.05, 0.705, "Today", fontsize=19, fontweight="semibold", va="center")
    ax.plot([0.05, 0.29], [0.665, 0.665], color=RULE, linewidth=1.5)
    inputs = ["Did it rain? (1 mm or more)", "How much it rained", "Humidity", "Pressure",
              "Max and min temperature", "Month (12 inputs)", "El Niño (ONI)"]
    for i, name in enumerate(inputs):
        y = 0.625 - i * 0.07
        ax.text(0.05, y, name, fontsize=17, va="center")
        if i < len(inputs) - 1:
            ax.plot([0.05, 0.29], [y - 0.035, y - 0.035], color=GRID, linewidth=1.2)
    ax.plot([0.305, 0.312, 0.312, 0.305], [0.645, 0.645, 0.185, 0.185], color=INK_2, linewidth=1.5)  # all of them

    block(ax, 0.36, 0.50, 0.36, 0.23)
    ax.text(0.385, 0.675, "Logistic regression", fontsize=20, fontweight="semibold", va="center")
    ax.text(0.385, 0.598, r"$p = \sigma(w \cdot x)$", fontsize=25, va="center")
    ax.text(0.385, 0.535, "19 parameters, learned from 1980–2018", fontsize=14, color=INK_2, va="center")

    block(ax, 0.36, 0.11, 0.36, 0.32)
    ax.text(0.385, 0.385, "Neural network", fontsize=20, fontweight="semibold", va="center")
    ax.text(0.385, 0.33, "8 hidden neurons (tanh)", fontsize=15, color=INK_2, va="center")
    ax.scatter([0.395 + i * 0.03 for i in range(8)], [0.268] * 8, s=330, color=BLUE, edgecolor="#ffffff", linewidth=2)
    ax.text(0.385, 0.195, r"$p = \sigma(w_2 \cdot \tanh(W_1 x + b_1) + b_2)$", fontsize=20, va="center")
    ax.text(0.385, 0.138, "169 parameters, learned from 1980–2018", fontsize=14, color=INK_2, va="center")

    block(ax, 0.755, 0.40, 0.21, 0.10, color=BLUE, edge=BLUE, rounding=0.028)  # a pill: radius = half its height
    ax.text(0.86, 0.45, "P(rain tomorrow)", fontsize=19, fontweight="semibold", color="#ffffff", ha="center", va="center")

    arrow(ax, (0.312, 0.615), (0.355, 0.615))
    arrow(ax, (0.312, 0.27), (0.355, 0.27))
    arrow(ax, (0.725, 0.615), (0.752, 0.47))
    arrow(ax, (0.725, 0.27), (0.752, 0.43))
    fig.savefig(SCENES / "03_models.png", facecolor=SURFACE)
    plt.close(fig)


def sources_card():
    fig, ax = card()
    rain(ax, 11, 16, 0.80, 0.95, 0.70, 0.92)
    ax.text(0.07, 0.66, "Data", fontsize=30, fontweight="semibold", va="center")
    rows = [("Weather", "Open-Meteo Historical Weather API · ERA5 reanalysis · CC BY 4.0"),
            ("El Niño", "NOAA Climate Prediction Center · Oceanic Niño Index · public domain")]
    for i, (what, source) in enumerate(rows):
        y = 0.53 - i * 0.1
        ax.text(0.07, y, what, fontsize=19, color=INK_2, va="center")
        ax.text(0.19, y, source, fontsize=19, va="center")
    ax.plot([0.07, 0.93], [0.28, 0.28], color=GRID, linewidth=1.5)
    ax.text(0.07, 0.21, "Will it rain tomorrow in Tingo María?  ·  Probability for AI", fontsize=16, color=INK_2,
            va="center")
    fig.savefig(SCENES / "06b_sources.png", facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    thumbnail()
    title_card()
    models_card()
    sources_card()
    print("Made thumbnail/thumbnail.png and video/scenes/01_title.png, 03_models.png, 06b_sources.png")
