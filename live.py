"""live.py — 实时观看人工生命演化（可视化窗口版，带速度控制 + 无限循环）

用法（在 E:\\artificial-life 下，必须清 PYTHONPATH）：
    env -u PYTHONPATH .venv/Scripts/python.exe live.py --seed 1

默认无限循环：跑完一轮自动换随机 seed 重新演化，关窗口才退出。

键盘控制：
    空格  暂停 / 继续
    →     跳代数 ×2（更快看到演化）
    ←     跳代数 ÷2
    ↑     帧间隔减半（画面更流畅）
    ↓     帧间隔加倍（放慢）
    R     立即换种子重开一轮
    关闭窗口即退出
"""
import argparse
import time

import numpy as np

import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

from main import (
    apply_background_mutation,
    build_color_lut,
    build_neighborhood,
    opcode_token_percent,
    render_program_frame,
    run_epoch_pairs,
    select_pairs,
)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--num-epochs", type=int, default=7_500)
    p.add_argument("--mutation-rate", type=float, default=0.024 / 100.0)
    p.add_argument("--grid-width", type=int, default=240)
    p.add_argument("--grid-height", type=int, default=135)
    p.add_argument("--epochs-per-frame", type=int, default=8, help="每刷新一帧跳几代")
    p.add_argument("--interval", type=float, default=0.08, help="每帧间隔秒数")
    p.add_argument("--scale", type=float, default=0.7, help="窗口缩放比例")
    p.add_argument("--downsample", type=int, default=2, help="显示降采样倍数(2=半分辨率,更快)")
    p.add_argument("--no-loop", action="store_true", help="跑完一轮就退出(默认无限循环)")
    return p.parse_args()


def init_world(rng, width, height):
    programs = rng.integers(0, 256, size=(width, height, 64), dtype=np.uint8)
    flat = programs.reshape(width * height, 64)
    return programs, flat


def main():
    args = parse_args()
    num_programs = args.grid_width * args.grid_height
    neighbors, neighbor_counts = build_neighborhood(args.grid_width, args.grid_height)
    rows = np.arange(num_programs, dtype=np.int32)
    valid_rows = rows[neighbor_counts > 0]
    valid_neighbor_counts = neighbor_counts[valid_rows]
    all_rows_are_valid = valid_rows.size == num_programs
    pairs = np.empty((num_programs // 2, 2), dtype=np.int32)
    proposals = np.empty(num_programs, dtype=np.int32)
    taken = np.empty(num_programs, dtype=np.uint8)
    color_lut = build_color_lut()

    # ---- 初始化窗口 ----
    rng0 = np.random.default_rng(args.seed)
    programs, flat_programs = init_world(rng0, args.grid_width, args.grid_height)
    first_frame = render_program_frame(programs, color_lut)
    if args.downsample > 1:
        first_frame = first_frame[:: args.downsample, :: args.downsample]
    fig, ax = plt.subplots(
        figsize=(args.scale * 24, args.scale * 13.5), num="Artificial Life"
    )
    img = ax.imshow(first_frame, interpolation="nearest")
    ax.axis("off")
    fig.tight_layout(pad=0)

    state = {
        "closed": False,
        "paused": False,
        "jump": args.epochs_per_frame,
        "interval": args.interval,
        "reset": False,
    }

    def on_close(_evt):
        state["closed"] = True

    def on_key(evt):
        if evt.key == " ":
            state["paused"] = not state["paused"]
        elif evt.key == "right":
            state["jump"] = min(200, state["jump"] * 2)
        elif evt.key == "left":
            state["jump"] = max(1, state["jump"] // 2)
        elif evt.key == "up":
            state["interval"] = max(0.005, state["interval"] / 2)
        elif evt.key == "down":
            state["interval"] = min(2.0, state["interval"] * 2)
        elif evt.key.lower() == "r":
            state["reset"] = True

    fig.canvas.mpl_connect("close_event", on_close)
    fig.canvas.mpl_connect("key_press_event", on_key)
    plt.show(block=False)
    fig.canvas.draw()

    nepochs = args.num_epochs
    round_no = 1
    seed = args.seed

    def run_one_round(rng, round_no):
        nonlocal seed
        programs, flat_programs = init_world(rng, args.grid_width, args.grid_height)
        epoch = 0
        while epoch < nepochs and not state["closed"]:
            if state["reset"]:
                state["reset"] = False
                return "reset"
            if state["paused"]:
                fig.canvas.flush_events()
                time.sleep(0.05)
                continue

            order = rng.permutation(num_programs).astype(np.int32, copy=False)
            if all_rows_are_valid:
                choices = rng.integers(0, neighbor_counts)
                proposals[:] = neighbors[rows, choices]
            else:
                proposals.fill(-1)
                choices = rng.integers(0, valid_neighbor_counts)
                proposals[valid_rows] = neighbors[valid_rows, choices]

            pair_count = select_pairs(order, proposals, pairs, taken)
            run_epoch_pairs(flat_programs, pairs, pair_count)
            apply_background_mutation(programs, args.mutation_rate, rng)
            epoch += 1

            if epoch % state["jump"] == 0:
                frame = render_program_frame(programs, color_lut)
                if args.downsample > 1:
                    frame = frame[:: args.downsample, :: args.downsample]
                img.set_data(frame)
                pause_tag = " ⏸ PAUSED" if state["paused"] else ""
                ax.set_title(
                    f"round {round_no} (seed {seed})  epoch {epoch}/{nepochs}  |  "
                    f"opcode {opcode_token_percent(programs):.2f}%  |  "
                    f"jump {state['jump']}  |  {state['interval']*1000:.0f}ms{pause_tag}",
                    fontsize=11,
                )
                fig.canvas.draw_idle()
                fig.canvas.flush_events()
                time.sleep(state["interval"])
        return "done"

    try:
        while not state["closed"]:
            rng = np.random.default_rng(seed)
            print(f"--- round {round_no} starting (seed {seed}) ---", flush=True)
            result = run_one_round(rng, round_no)
            if state["closed"]:
                break
            if result == "done":
                print(f"--- round {round_no} finished: {nepochs} epochs ---", flush=True)
                if args.no_loop:
                    break
                seed = int(np.random.default_rng().integers(0, 2**31))
            round_no += 1
    except KeyboardInterrupt:
        pass
    finally:
        print(f"exited after round {round_no}")
        plt.close(fig)


if __name__ == "__main__":
    main()
