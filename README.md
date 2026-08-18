# artificial-life-live

[artificial-life](https://github.com/Rabrg/artificial-life)（300 行人工生命模拟）的**实时可视化增强版**：不用等跑完，直接看程序在屏幕上演化——自我复制程序如何从混沌中涌现、蔓延、再被更高效的复制体淘汰。

原项目跑完才输出 GIF；本脚本用 matplotlib 开一个直播窗口，边演化边刷新，并支持调速/暂停/换种子。

## 依赖

- 原项目 https://github.com/Rabrg/artificial-life （`live.py` 复用其 `main.py` 的 numba 核心，需放在原项目目录下运行）
- Python ≥ 3.12
- `numpy` `numba` `matplotlib`（原项目依赖 + matplotlib）

## 安装

```bash
git clone https://github.com/Rabrg/artificial-life.git
cd artificial-life
# 原项目 requires-python 写死 >=3.14，实测 3.12 即可（3.14 上 numpy 轮子易出问题）：
#   pyproject.toml: requires-python = ">=3.12"
uv sync   # 或 pip install numpy numba pillow tqdm
pip install matplotlib
cp /path/to/live.py .
```

## 运行

```bash
uv run python live.py --seed 1
```

> **Windows 踩坑**：若全局环境变量 `PYTHONPATH` 指向了别的 venv（如 AI 桌面应用自带的环境），会劫持独立 venv 的 numpy 加载，报
> `No module named 'numpy._core._multiarray_umath'`。运行前清掉即可：
> ```bash
> env -u PYTHONPATH uv run python live.py --seed 1
> ```

## 键盘控制（窗口聚焦时）

| 按键 | 作用 |
|---|---|
| `空格` | 暂停 / 继续 |
| `→` | 跳代数 ×2（更快看到演化） |
| `←` | 跳代数 ÷2 |
| `↑` | 帧间隔减半（更流畅） |
| `↓` | 帧间隔加倍（放慢） |
| `R` | 立即换随机种子重开一轮 |
| 关窗口 | 退出 |

## 参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `--seed` | 1 | 随机种子（seed 1 早期即涌现复制体） |
| `--num-epochs` | 7500 | 每轮代数 |
| `--epochs-per-frame` | 8 | 每刷新一帧跳几代 |
| `--interval` | 0.08 | 每帧间隔秒 |
| `--scale` | 0.7 | 窗口缩放 |
| `--downsample` | 2 | 显示降采样（2=半分辨率，更快） |
| `--no-loop` | 关 | 跑完一轮即退出（默认无限循环换种子） |

## 示例

```bash
# 默认：seed 1 无限循环，看复制体涌现
env -u PYTHONPATH uv run python live.py --seed 1

# 更慢更细：每帧只跳 3 代，间隔 0.2s
env -u PYTHONPATH uv run python live.py --seed 3 --epochs-per-frame 3 --interval 0.2

# 跑完一轮就停
env -u PYTHONPATH uv run python live.py --seed 5 --no-loop
```
