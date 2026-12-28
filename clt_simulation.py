"""任務 A：用公平骰子模擬中央極限定理
執行：python clt_simulation.py（需要 numpy、matplotlib）
"""
import csv
import numpy as np
import matplotlib.pyplot as plt

SEED = 20260929          # 亂數種子：固定它，別人重跑會得到一樣的數字
GROUPS = 1000            # 每種情況重複幾組
ROLLS = [1, 5, 30]       # 每組擲幾次
BIN_WIDTH = {1: 1.0, 5: 0.2, 30: 0.1}   # 直方圖每一格的寬度

rng = np.random.default_rng(SEED)

means = {}
summary = []
for n in ROLLS:
    # 真的擲骰子：1000 列（組）× n 欄（次），每格是 1~6 的整數
    rolls = rng.integers(1, 7, size=(GROUPS, n))
    means[n] = rolls.mean(axis=1)        # 每一組算出一個平均

    # 存下每一次的點數，讓別人可以驗算平均
    with open(f"rolls_n{n}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["group"] + [f"roll_{i+1}" for i in range(n)] + ["mean"])
        for g in range(GROUPS):
            w.writerow([g + 1, *rolls[g].tolist(), round(float(means[n][g]), 4)])

    summary.append([n, GROUPS,
                    round(float(means[n].mean()), 3),
                    round(float(means[n].std(ddof=1)), 3),
                    round((35 / 12) ** 0.5 / n ** 0.5, 3),   # 理論值 σ/√n
                    round(float(means[n].min()), 3),
                    round(float(means[n].max()), 3)])

header = ["rolls_per_group", "groups", "mean_of_means", "sd_of_means",
          "theory_sd", "min", "max"]
with open("summary.csv", "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([header] + summary)

print("seed =", SEED)
print(*header, sep="\t")
for row in summary:
    print(*row, sep="\t")

# 三張圖共用同一條 x 軸，才能直接比較寬窄
fig, axes = plt.subplots(3, 1, figsize=(8, 9.5), sharex=True)
for ax, n, row in zip(axes, ROLLS, summary):
    bw = BIN_WIDTH[n]
    # 格子邊界避開可能出現的平均值，避免歸錯格
    edges = (np.arange(1 - bw / 2, 6 + bw, bw) if n < 30
             else 3.5 + bw * (np.arange(-26, 27) - 0.5))
    ax.hist(means[n], bins=edges, color="#2a78d6", edgecolor="white", linewidth=1)
    ax.axvline(3.5, color="#52514e", linestyle="--", linewidth=1.2)
    ax.set_title(f"n = {n} roll{'s' if n > 1 else ''} per group   "
                 f"(mean = {row[2]:.2f}, SD = {row[3]:.2f})", loc="left")
    ax.set_ylabel("Number of groups")
    ax.grid(axis="y", color="#e1e0d9", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
axes[-1].set_xlabel("Average points of one group (dashed line = 3.5)")
axes[-1].set_xlim(0.4, 6.6)
fig.suptitle(f"Fair die: {GROUPS} simulated group averages, seed {SEED}")
fig.tight_layout()
fig.savefig("clt_histograms.png", dpi=150)
