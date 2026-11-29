from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt

from experiment import DESIGNS, collect

DOCS = Path(__file__).resolve().parent.parent / "docs"

res, _ = collect()
shown = DESIGNS[1:][::-1]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for k, (ax, title) in enumerate(zip(axes, ["работа на заказ, %", "опоздания, п.п."])):
    for i, d in enumerate(shown):
        vals = [r[k] for r in res[d]]
        ax.errorbar(mean(vals), i, xerr=stdev(vals), fmt="o", color="C0", capsize=4)
    ax.axvline(mean(r[k] for r in res["истина"]), color="r", ls="--", label="правильный ответ")
    ax.set_yticks(range(len(shown)), shown)
    ax.set_title(title)
    ax.grid(alpha=0.3)
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(DOCS / "estimates.png", dpi=150)
