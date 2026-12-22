# Makes the thumbnail and the video's title, models and sources cards.
# Run from the project folder: python3 video/make_cards.py
import random
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "video" / "scenes"
SCENES.mkdir(parents=True, exist_ok=True)
NAVY, SKY, YELLOW, LIGHT = "#1f2a44", "#75cefa", "#ffd166", "#c8d3e6"


def test_calibration():
    """(predicted, real) per group of days for the winner, from the test section of rain/results.txt."""
    text = (ROOT / "rain" / "results.txt").read_text(encoding="utf-8")
    test_part = text.split("== Test")[1].split("Average gap:")[0]
    pairs = re.findall(r"Predicted=([\d.]+) Real=([\d.]+)", test_part)
    assert len(pairs) >= 5, "test calibration not found in rain/results.txt"
    return [float(p) for p, _ in pairs], [float(r) for _, r in pairs]


def thumbnail():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=NAVY)  # 1280x720
    px = lambda x, y_from_top: (x / 1280, 1 - y_from_top / 720)
    fig.text(*px(104, 150), "Probability for AI · final project", color=LIGHT, fontsize=19)
    fig.text(*px(104, 300), "Will it rain", color="white", fontsize=60, fontweight="bold")
    fig.text(*px(104, 400), "tomorrow?", color="white", fontsize=60, fontweight="bold")
    fig.text(*px(104, 470), "Tingo María, Peru", color=SKY, fontsize=25)
    fig.text(*px(104, 530), "Logistic regression vs a neural network", color=LIGHT, fontsize=19)

    predicted, real = test_calibration()
    ax = fig.add_axes((760 / 1280, 1 - 520 / 720, 360 / 1280, 360 / 720), facecolor=NAVY)
    ax.plot([0, 100], [0, 100], "--", color="#9aa4b8", linewidth=3)
    ax.plot([100 * p for p in predicted], [100 * r for r in real], "o-", color=YELLOW, linewidth=5, markersize=11)
    ax.set(xlim=(0, 100), ylim=(0, 100), xticks=[0, 50, 100], yticks=[0, 50, 100])
    ax.set_xlabel("Model said (%)", color=LIGHT, fontsize=15)
    ax.set_ylabel("It rained (%)", color=LIGHT, fontsize=15)
    ax.set_title("Locked test set, 2023-2026", color=LIGHT, fontsize=15)
    ax.tick_params(colors=LIGHT, labelsize=13)
    for spine in ax.spines.values():
        spine.set_color(LIGHT)
    fig.savefig(ROOT / "thumbnail" / "thumbnail.png", facecolor=NAVY)
    plt.close(fig)


def card(dark=True):
    fig = plt.figure(figsize=(12, 6.75), dpi=160, facecolor=NAVY if dark else "white")  # 1920x1080
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    return fig, ax


def title_card():
    fig, ax = card()
    rng = random.Random(3)
    for _ in range(40):  # a few raindrops
        x, y = rng.uniform(0.55, 0.97), rng.uniform(0.70, 0.95)
        ax.plot([x, x - 0.012], [y, y - 0.05], color=SKY, alpha=0.45, linewidth=3, solid_capstyle="round")
    ax.text(0.07, 0.52, "Will it rain tomorrow\nin Tingo María?", color="white", fontsize=50,
            fontweight="bold", va="center", linespacing=1.15)
    ax.text(0.07, 0.25, "Probability for AI · final project", color=SKY, fontsize=24)
    fig.savefig(SCENES / "01_title.png", facecolor=NAVY)
    plt.close(fig)


def box(ax, x, y, w, h, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                facecolor=color, edgecolor="#3a4a6b", linewidth=2))


def arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color="#3a4a6b", lw=3, mutation_scale=28))


def models_card():
    fig, ax = card(dark=False)
    ax.text(0.5, 0.92, "Two models, the same inputs", ha="center", fontsize=30, fontweight="bold", color=NAVY)

    box(ax, 0.03, 0.10, 0.29, 0.70, "#eef3fb")
    ax.text(0.175, 0.74, "Today", ha="center", fontsize=24, fontweight="bold", color=NAVY)
    inputs = ["did it rain? (≥ 1 mm)", "how much it rained", "humidity", "pressure",
              "max and min temperature", "month (12 inputs)", "El Niño (ONI)"]
    for i, name in enumerate(inputs):
        ax.text(0.05, 0.655 - i * 0.075, "• " + name, fontsize=17, color=NAVY, va="center")

    box(ax, 0.41, 0.53, 0.36, 0.27, "#fff4d6")
    ax.text(0.59, 0.73, "Logistic regression", ha="center", fontsize=24, fontweight="bold", color=NAVY)
    ax.text(0.59, 0.61, r"$p = \sigma(w \cdot x)$", ha="center", fontsize=28, color=NAVY)

    box(ax, 0.41, 0.10, 0.36, 0.33, "#e3f4fd")
    ax.text(0.59, 0.37, "Neural network", ha="center", fontsize=24, fontweight="bold", color=NAVY)
    ax.text(0.59, 0.305, "8 hidden neurons (tanh)", ha="center", fontsize=17, color=NAVY)
    for i in range(8):
        ax.add_patch(Ellipse((0.485 + i * 0.03, 0.235), 0.022, 0.022 * 1920 / 1080,  # round on a 16:9 card
                             facecolor=SKY, edgecolor=NAVY, linewidth=1.5))
    ax.text(0.59, 0.145, r"$p = \sigma(w_2 \cdot \tanh(W_1 x + b_1) + b_2)$", ha="center", fontsize=19, color=NAVY)

    box(ax, 0.83, 0.38, 0.14, 0.18, "#d9f2e3")
    ax.text(0.90, 0.47, "P(rain\ntomorrow)", ha="center", va="center", fontsize=21, fontweight="bold", color=NAVY)

    arrow(ax, (0.335, 0.67), (0.40, 0.67))
    arrow(ax, (0.335, 0.27), (0.40, 0.27))
    arrow(ax, (0.785, 0.67), (0.825, 0.53))
    arrow(ax, (0.785, 0.27), (0.825, 0.41))
    fig.savefig(SCENES / "03_models.png", facecolor="white")
    plt.close(fig)


def sources_card():
    fig, ax = card()
    ax.text(0.5, 0.70, "Data", ha="center", fontsize=34, fontweight="bold", color=SKY)
    ax.text(0.5, 0.52, "Open-Meteo Historical Weather API (ERA5, CC BY 4.0)", ha="center", fontsize=25, color="white")
    ax.text(0.5, 0.40, "NOAA CPC Oceanic Niño Index", ha="center", fontsize=25, color="white")
    ax.text(0.5, 0.18, "Will it rain tomorrow in Tingo María?", ha="center", fontsize=19, color=LIGHT)
    fig.savefig(SCENES / "06b_sources.png", facecolor=NAVY)
    plt.close(fig)


if __name__ == "__main__":
    thumbnail()
    title_card()
    models_card()
    sources_card()
    print("Made thumbnail/thumbnail.png and video/scenes/01_title.png, 03_models.png, 06b_sources.png")
