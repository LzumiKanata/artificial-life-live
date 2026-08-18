<div align="center">

# 🌌 artificial-life-live

**看生命从混沌里自己长出来——实时直播版**

给 [artificial-life](https://github.com/Rabrg/artificial-life)（300 行 Python 的人工生命模拟）开了一扇窗：
原版跑完才出 GIF，这个版本让你盯着屏幕，看 32400 段代码互相吞噬、变异、进化。

![自我复制程序涌现](https://github.com/Rabrg/artificial-life/raw/main/universe.gif)

*上图为原项目输出演示（同一套模拟）。本工具把演化实时画进窗口，可暂停、可调速、永不停播。*

</div>

---

## 你会看到什么

网格里每个彩色小块，是一段 64 字节的 Brainfuck 程序——颜色是它的指令，黑色是它存的数据。
程序随机配对，磁带拼接，然后**互相执行对方的代码**。它们在吃掉彼此。

盯住看，神奇的事会自动发生：

1. 某段代码偶然发现自己能**复制自己** → 开始像病毒一样蔓延
2. 复制体扫过网格，把邻居改写成自己的副本，占领世界
3. 更高效的复制体变异出来 → 旧霸主被淘汰，江山易主

这不是写死的剧本，是**自己长出来的**。每次运行，进化的故事都不一样。
`seed 1` 早期就会涌现复制体，适合第一次看。

## 快速开始

```bash
git clone https://github.com/Rabrg/artificial-life.git
cd artificial-life
pip install numpy numba pillow tqdm matplotlib   # 原项目依赖 + matplotlib
cp live.py .   # 本仓库的 live.py 放到原项目目录（复用它的 numba 核心）
uv run python live.py --seed 1
```

> **Windows 用户注意**：如果全局 `PYTHONPATH` 指向了别的环境（比如 AI 桌面应用自带的 venv），
> numpy 会被劫持加载，报 `No module named 'numpy._core._multiarray_umath'`。
> 清掉再跑：`env -u PYTHONPATH uv run python live.py --seed 1`

## 控制直播

窗口聚焦时：

| 按键 | 作用 |
|---|---|
| `空格` | 暂停 / 继续（凑近看某片区域） |
| `→` / `←` | 跳代数翻倍 / 减半（快进看大趋势 / 慢放看细节） |
| `↑` / `↓` | 帧间隔减半 / 加倍（画面更流畅 / 更悠哉） |
| `R` | 换随机种子，重新开一局 |
| 关窗口 | 收工 |

## 常用参数

```bash
# 第一次看：seed 1，无限循环换种子
env -u PYTHONPATH uv run python live.py --seed 1

# 慢镜头：每帧只跳 3 代，间隔 0.2s，看复制体怎么一口一口吃邻居
env -u PYTHONPATH uv run python live.py --seed 3 --epochs-per-frame 3 --interval 0.2

# 快进：跑完一轮就停
env -u PYTHONPATH uv run python live.py --seed 5 --no-loop
```

| 参数 | 默认 | 说明 |
|---|---|---|
| `--seed` | 1 | 随机种子 |
| `--num-epochs` | 7500 | 每轮代数 |
| `--epochs-per-frame` | 8 | 每帧跳几代 |
| `--interval` | 0.08 | 帧间隔（秒） |
| `--scale` / `--downsample` | 0.7 / 2 | 窗口缩放 / 显示降采样 |
| `--no-loop` | 关 | 跑完一轮即退出（默认无限循环） |

## 为什么有这个东西

原项目 300 行，把「自我复制程序如何从简单交互中涌现」这篇论文（arXiv:2406.19108）变成了可以看的东西。
但它的输出是跑完才生成的 GIF——**过程被藏起来了**，而过程才是最好看的部分。
live.py 就是把过程还给你：演化不是结果，是直播。
