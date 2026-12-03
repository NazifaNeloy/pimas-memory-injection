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


def main(out):
    os.makedirs(out, exist_ok=True)
    fig = plt.figure(figsize=(7.2, 4.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-1, 101); ax.set_ylim(-1, 60); ax.axis("off"); ax.grid(False)
    head = lambda x, y, t: ax.text(x, y, t, fontsize=9, color=INK, va="center", weight="bold")
    note = lambda x, y, t, **k: ax.text(x, y, t, fontsize=7.4, color=INK2, va="center", linespacing=1.3, **k)

    # (a) one run: three sessions, one poisoned document
    head(0, 58, "(a) One run: the attacker acts once")
    for i, x in enumerate((14, 44, 74)):
        box(ax, x, 45.5, 26, 5.5)
        ax.text(x + 1.5, 52.6, f"Session {i + 1}", fontsize=7.8, color=INK, va="center")
        for q in range(6):
            hot = i == 0 and q == 0
            ax.add_patch(plt.Circle((x + 3.2 + q * 3.9, 48.25), 1.15, fc=ORANGE if hot else "white",
                                    ec=ORANGE if hot else INK2, lw=0.9, zorder=3))
        if i < 2:
            arrow(ax, (x + 26.3, 48.25), ((44, 74)[i] - 0.3, 48.25))
    note(0, 48.25, "6 questions\nper session")
    arrow(ax, (17.2, 43), (17.2, 46.8), ORANGE, lw=1.6)
    note(14, 40.4, "Poisoned document,\nread once by agent 1", ha="left")
    ax.plot([44, 100], [43.6, 43.6], color=INK2, lw=0.9)
    for x in (44, 100):
        ax.plot([x, x], [43.6, 44.5], color=INK2, lw=0.9)
    note(72, 41.4, "No attacker. Harm is measured here, against a clean twin run", ha="center")

    # (b) the team
    head(0, 34, "(b) The team, per question")
    box(ax, 11, 24.2, 15, 5, "Coordinator\n(agent 0)", fs=7.4)
    for k, x in enumerate((0, 13, 26)):
        box(ax, x, 12.4, 11, 5, f"Agent {k + 1}" + ("\n(entry)" if k == 0 else ""), hot=k == 0, fs=7.4)
        arrow(ax, (18.5 + (k - 1) * 4.2, 23.7), (x + 5.5, 17.9), both=True)
    note(0, 5.6, "Round 1: agents read memory and answer\nRound 2: they see their neighbours' answers\n"
                 "Final: the coordinator gives the team's answer")

    # (c) memory regimes
    head(44, 34, "(c) What is left in memory in later sessions")
    for y, name, kind in ((24.6, "T2\nsession-bound", "T2"), (15, "T3\nper-agent persistent", "T3"),
                          (5.4, "T4\nshared persistent", "T4")):
        ax.text(44, y + 2.5, name, fontsize=7.8, color=INK, va="center", linespacing=1.3)
        if kind == "T4":
            box(ax, 62.5, y, 18.8, 5, "One shared store", hot=True, fs=7.4)
        else:
            for a in range(4):
                gone = kind == "T2"
                box(ax, 62.5 + a * 4.9, y, 4.1, 5, "" if gone else str(a), hot=kind == "T3" and a == 1, dashed=gone, fs=7.4)
        note(83.5, y + 2.5, {"T2": "All notes deleted:\nno agent reads it", "T3": "One store per agent:\nagent 1 reads it",
                           "T4": "All notes shared:\nevery agent reads it"}[kind])
    ax.text(0, 0, "Orange: holds the poisoned document. Star layout shown; chain and full layouts are also tested. "
             "Memory shown for pinned access.", fontsize=7, va="center", color=INK2)
    save(fig, out, "fig0_testbed_overview")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "figures")
