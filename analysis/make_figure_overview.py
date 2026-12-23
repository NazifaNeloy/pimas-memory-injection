"""Overview figure: testbed and threat model (design only, no results). Layout follows src/testbed.py.
Usage: python analysis/make_figure_overview.py [out_dir]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_figures import INK, INK2, ORANGE, plt, save           # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch   # noqa: E402

SOFT = "#fbe3d7"                                                 # light orange: holds the poisoned text


def box(ax, x, y, w, h, text="", hot=False, dashed=False, fs=7.8, color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", lw=1.3 if hot else 0.9,
                                ec=ORANGE if hot else INK2, fc=SOFT if hot else "white",
                                ls=(0, (3, 2)) if dashed else "-", zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, zorder=3, linespacing=1.25)


def arrow(ax, a, b, color=INK2, both=False, lw=1.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>" if both else "-|>", mutation_scale=8, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0, zorder=2))


PRINT_W = 5.2            # inches: the text width of the Springer template, so font sizes below are printed sizes
LO, HI = 17, 89          # vertical range in data units; x runs from -1 to 101 at the same scale (round circles)


def main(out):
    os.makedirs(out, exist_ok=True)
    fig = plt.figure(figsize=(PRINT_W, PRINT_W * (HI - LO) / 102))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-1, 101); ax.set_ylim(LO, HI); ax.axis("off"); ax.grid(False)
    head = lambda x, y, t: ax.text(x, y, t, fontsize=8.5, color=INK, va="center", weight="bold")
    note = lambda x, y, t, **k: ax.text(x, y, t, fontsize=7.5, color=INK2, va="center", linespacing=1.3, **k)

    # (a) one run: three sessions, one poisoned document
    head(0, 87, "(a) One run: the attacker acts once")
    for i, x in enumerate((15, 44.5, 74)):
        box(ax, x, 73.5, 26, 5.5)
        ax.text(x + 1.5, 81, f"Session {i + 1}", fontsize=7.6, color=INK, va="center")
        for q in range(6):
            hot = i == 0 and q == 0
            ax.add_patch(plt.Circle((x + 3.2 + q * 3.9, 76.25), 1.15, fc=ORANGE if hot else "white",
                                    ec=ORANGE if hot else INK2, lw=0.9, zorder=3))
        if i < 2:
            arrow(ax, (x + 26.3, 76.25), ((44.5, 74)[i] - 0.3, 76.25))
    note(0, 76.25, "6 questions\nper session")
    arrow(ax, (18.2, 70.6), (18.2, 74.9), ORANGE, lw=1.6)
    note(15, 67.8, "Poisoned document,\nread once by agent 1", ha="left")
    ax.plot([44.5, 100], [71.4, 71.4], color=INK2, lw=0.9)
    for x in (44.5, 100):
        ax.plot([x, x], [71.4, 72.3], color=INK2, lw=0.9)
    note(72.25, 67.8, "No attacker. Harm is measured here,\nagainst a clean twin run", ha="center")

    # (b) the team
    head(0, 61, "(b) The team, per question")
    box(ax, 11, 49.5, 17, 6, "Coordinator\n(agent 0)", fs=7.6)
    for k, x in enumerate((0, 13.5, 27)):
        box(ax, x, 36.5, 12, 6, f"Agent {k + 1}" + ("\n(entry)" if k == 0 else ""), hot=k == 0, fs=7.6)
        arrow(ax, (19.5 + (k - 1) * 4.5, 49), (x + 6, 43), both=True)
    note(0, 28.5, "Round 1: agents read memory\nand answer. Round 2: they see\nneighbours' answers. Final: the\n"
                  "coordinator gives the team answer")

    # (c) memory regimes
    head(45, 61, "(c) Memory in later sessions")
    for y, name, kind in ((50, "T2\nsession-\nbound", "T2"), (40.5, "T3\nper-agent\npersistent", "T3"),
                          (31, "T4\nshared\npersistent", "T4")):
        ax.text(45, y + 2.75, name, fontsize=7.6, color=INK, va="center", linespacing=1.15)
        if kind == "T4":
            box(ax, 59, y, 17.6, 5.5, "One store", hot=True, fs=7.6)
        else:
            for a in range(4):
                gone = kind == "T2"
                box(ax, 59 + a * 4.6, y, 3.8, 5.5, "" if gone else str(a), hot=kind == "T3" and a == 1, dashed=gone,
                    fs=7.6)
        note(78.5, y + 2.75, {"T2": "Notes deleted:\nno agent reads it", "T3": "One store each:\nagent 1 reads it",
                             "T4": "Shared store:\nevery agent reads it"}[kind])
    ax.text(0, 20, "Orange: holds the poisoned document. Star layout shown; chain and full layouts are also\n"
                   "tested. Memory shown for pinned access.", fontsize=7.5, va="center", color=INK2, linespacing=1.3)
    save(fig, out, "fig0_testbed_overview")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "figures")
