"""Vẽ lại biểu đồ so sánh bốn cấu hình từ data/ (bản cũ có hai nhãn trục đè lên nhau)."""
import json, math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data"
rows = json.loads((DATA / "report_study/runs.json").read_text())["rows"]


def study(name):
    got = [json.loads(line) for line in (DATA / f"method_study/{name}.jsonl").read_text().splitlines()]
    return sum(r["success"] for r in got), len(got)


def vla(name):
    got = [r for r in rows if r[0] == "SmolVLA" and r[1] == name]
    return sum(r[4] == "Đạt" for r in got), len(got)


def wilson(k, n, z=1.96):
    p, w = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / w, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / w
    return 100 * max(0, c - h), 100 * (c + h)


SERIES = [("Hệ phân tầng, bản đầu", "#257de0", "", [study("pipeline_narrow"), study("pipeline_wide")]),
          ("Kịch bản cố định", "#f47230", "//", [study("fixed_narrow"), study("fixed_wide")]),
          ("SmolVLA v4", "#00b894", "..", [vla("SmolVLA v4, cảnh quen"), vla("SmolVLA v4, cảnh lạ")]),
          ("SmolVLA v5", "#f2a600", "xx", [vla("SmolVLA v5, cảnh quen"), vla("SmolVLA v5, cảnh lạ")])]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
figure, ax = plt.subplots(figsize=(6.6, 3.4))
for j, (name, color, hatch, values) in enumerate(SERIES):
    for g, (k, n) in enumerate(values):
        x = g + (j - 1.5) * 0.21
        low, high = wilson(k, n)
        ax.bar(x, 100 * k / n, 0.19, color=color, hatch=hatch, edgecolor="white", linewidth=0, label=name if g == 0 else None)
        ax.plot([x, x], [low, high], color="#191919", lw=1)
        ax.text(x, high + 2, f"{k}/{n}", ha="center", va="bottom", fontsize=8.5)
ax.set_xticks([0, 1], ["Cảnh quen\n(vật lệch tối đa 2 cm)", "Cảnh lạ\n(vị trí bất kỳ trong vùng chính)"])
ax.set(ylim=(0, 112), ylabel="Tỉ lệ thành công (%)", yticks=range(0, 101, 20))
ax.grid(axis="y", color="#e6e6e6")
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=4, frameon=False, fontsize=8, columnspacing=1.2, handlelength=1.4)
figure.savefig(HERE / "so-sanh-bon-cau-hinh.png", dpi=300, bbox_inches="tight")
