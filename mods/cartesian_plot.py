from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, messagebox


def ask_axis_names() -> Tuple[str, str, Optional[float], Optional[float], Optional[Tuple[float, float, float, float]]]:
    root = tk.Tk()
    root.title("输入坐标轴名称")
    root.resizable(False, False)

    # cancelled flag when user closes the window
    root.cancelled = False

    def _on_cancel():
        root.cancelled = True
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_cancel)

    result = {
        "x": "x",
        "y": "F",
        "height_cm": None,
        "width_cm": None,
        "axis_limits": None,
    }

    tk.Label(root, text="X 轴名称（默认 x）：").grid(row=0, column=0, padx=10, pady=(10, 6), sticky="w")
    x_entry = tk.Entry(root, width=20)
    x_entry.insert(0, "x")
    x_entry.grid(row=0, column=1, padx=10, pady=(10, 6))

    tk.Label(root, text="Y 轴名称（默认 F）：").grid(row=1, column=0, padx=10, pady=6, sticky="w")
    y_entry = tk.Entry(root, width=20)
    y_entry.insert(0, "F")
    y_entry.grid(row=1, column=1, padx=10, pady=6)

    tk.Label(root, text="图片高度(cm)：").grid(row=2, column=0, padx=10, pady=6, sticky="w")
    height_entry = tk.Entry(root, width=10)
    height_entry.insert(0, "7")
    height_entry.grid(row=2, column=1, padx=10, pady=6, sticky="w")

    tk.Label(root, text="宽度(cm)：").grid(row=2, column=1, padx=(90, 10), pady=6, sticky="w")
    width_entry = tk.Entry(root, width=10)
    width_entry.insert(0, "7")
    width_entry.grid(row=2, column=1, padx=(150, 10), pady=6, sticky="w")

    lock_width_var = tk.BooleanVar(value=True)
    lock_height_var = tk.BooleanVar(value=True)

    def on_toggle_lock_width() -> None:
        if lock_width_var.get():
            width_entry.configure(state="normal")
        else:
            width_entry.configure(state="disabled")

    def on_toggle_lock_height() -> None:
        if lock_height_var.get():
            height_entry.configure(state="normal")
        else:
            height_entry.configure(state="disabled")

    on_toggle_lock_height()
    on_toggle_lock_width()

    tk.Checkbutton(
        root,
        text="锁定图片高度",
        variable=lock_height_var,
        command=on_toggle_lock_height,
    ).grid(row=3, column=0, columnspan=2, padx=10, pady=(2, 2), sticky="w")

    tk.Checkbutton(
        root,
        text="锁定图片宽度",
        variable=lock_width_var,
        command=on_toggle_lock_width,
    ).grid(row=4, column=0, columnspan=2, padx=10, pady=(2, 6), sticky="w")

    lock_axis_var = tk.BooleanVar(value=True)

    tk.Label(root, text="X范围: 最小").grid(row=5, column=0, padx=10, pady=4, sticky="w")
    x_min_entry = tk.Entry(root, width=10)
    x_min_entry.insert(0, "-12")
    x_min_entry.grid(row=5, column=1, padx=(10, 0), pady=4, sticky="w")
    tk.Label(root, text="最大").grid(row=5, column=1, padx=(90, 0), pady=4, sticky="w")
    x_max_entry = tk.Entry(root, width=10)
    x_max_entry.insert(0, "12")
    x_max_entry.grid(row=5, column=1, padx=(130, 10), pady=4, sticky="w")

    tk.Label(root, text="Y范围: 最小").grid(row=6, column=0, padx=10, pady=4, sticky="w")
    y_min_entry = tk.Entry(root, width=10)
    y_min_entry.insert(0, "-15")
    y_min_entry.grid(row=6, column=1, padx=(10, 0), pady=4, sticky="w")
    tk.Label(root, text="最大").grid(row=6, column=1, padx=(90, 0), pady=4, sticky="w")
    y_max_entry = tk.Entry(root, width=10)
    y_max_entry.insert(0, "15")
    y_max_entry.grid(row=6, column=1, padx=(130, 10), pady=4, sticky="w")

    def on_toggle_lock_axis() -> None:
        state = "normal" if lock_axis_var.get() else "disabled"
        x_min_entry.configure(state=state)
        x_max_entry.configure(state=state)
        y_min_entry.configure(state=state)
        y_max_entry.configure(state=state)

    tk.Checkbutton(
        root,
        text="锁定坐标轴范围",
        variable=lock_axis_var,
        command=on_toggle_lock_axis,
    ).grid(row=7, column=0, columnspan=2, padx=10, pady=(2, 6), sticky="w")

    on_toggle_lock_axis()

    def on_confirm() -> None:
        x_name = x_entry.get().strip() #or "x"
        y_name = y_entry.get().strip() #or "F"

        height_cm: Optional[float] = None
        if lock_height_var.get():
            try:
                height_cm = float(height_entry.get().strip())
            except ValueError:
                messagebox.showerror("输入错误", "锁定高度时，高度必须是数字", parent=root)
                return

            if height_cm <= 0:
                messagebox.showerror("输入错误", "锁定高度时，高度必须大于 0", parent=root)
                return

        width_cm: Optional[float] = None
        if lock_width_var.get():
            try:
                width_cm = float(width_entry.get().strip())
            except ValueError:
                messagebox.showerror("输入错误", "锁定宽度时，宽度必须是数字", parent=root)
                return

            if width_cm <= 0:
                messagebox.showerror("输入错误", "锁定宽度时，宽度必须大于 0", parent=root)
                return

        axis_limits: Optional[Tuple[float, float, float, float]] = None
        if lock_axis_var.get():
            try:
                x_min = float(x_min_entry.get().strip())
                x_max = float(x_max_entry.get().strip())
                y_min = float(y_min_entry.get().strip())
                y_max = float(y_max_entry.get().strip())
            except ValueError:
                messagebox.showerror("输入错误", "锁定坐标轴范围时，范围必须是数字", parent=root)
                return

            if x_min >= x_max:
                messagebox.showerror("输入错误", "X范围要求 最小值 < 最大值", parent=root)
                return

            if y_min >= y_max:
                messagebox.showerror("输入错误", "Y范围要求 最小值 < 最大值", parent=root)
                return

            axis_limits = (x_min, x_max, y_min, y_max)

        result["x"] = x_name
        result["y"] = y_name
        result["height_cm"] = height_cm
        result["width_cm"] = width_cm
        result["axis_limits"] = axis_limits
        root.destroy()

    tk.Button(root, text="确认", width=10, command=on_confirm).grid(
        row=8,
        column=0,
        columnspan=2,
        pady=(8, 12),
    )

    root.mainloop()
    if getattr(root, 'cancelled', False):
        return None
    return result["x"], result["y"], result["height_cm"], result["width_cm"], result["axis_limits"]


def parse_points(text: str) -> List[Tuple[float, float]]:
    points: List[Tuple[float, float]] = []
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]

    for line in raw_lines:
        if "," in line:
            parts = [p.strip() for p in line.split(",") if p.strip()]
        else:
            parts = [p.strip() for p in line.split() if p.strip()]

        if len(parts) != 2:
            raise ValueError(f"无法识别坐标：{line}，请使用 x,y 或 x y 格式")

        try:
            x = float(parts[0])
            y = float(parts[1])
        except ValueError as exc:
            raise ValueError(f"坐标必须是数字：{line}") from exc

        points.append((x, y))

    if len(points) < 2:
        raise ValueError("至少需要输入 2 个坐标点")

    return points


def ask_points() -> Optional[Tuple[List[Tuple[float, float]], bool, Optional[List[int]]]]:
    root = tk.Tk()
    root.title("输入坐标点")
    root.resizable(False, False)

    root.cancelled = False

    def _on_cancel():
        root.cancelled = True
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_cancel)

    points_result: List[Tuple[float, float]] = []

    tip = (
        "请输入坐标点，每行一个点，按顺序连接。\n"
        "支持格式：x,y 或 x y\n"
        "示例：\n"
        "0,0\n"
        "1,2\n"
        "3,1"
    )

    tk.Label(root, text=tip, justify="left", anchor="w").grid(
        row=0,
        column=0,
        padx=10,
        pady=(10, 6),
        sticky="w",
    )

    text_box = tk.Text(root, width=34, height=10)
    text_box.grid(row=1, column=0, padx=10, pady=6)

    # Arrow option: enable and choose which segment (1-based)
    arrow_var = tk.BooleanVar(value=False)
    tk.Checkbutton(
        root,
        text="在指定线段上添加箭头",
        variable=arrow_var,
    ).grid(row=2, column=0, padx=10, pady=(6, 2), sticky="w")

    tk.Label(root, text="线段编号（从1开始，逗号分隔，例如 1,3,4）：").grid(row=3, column=0, padx=10, pady=(2, 2), sticky="w")
    arrow_entry = tk.Entry(root, width=16)
    arrow_entry.insert(0, "1")
    arrow_entry.configure(state="disabled")
    arrow_entry.grid(row=3, column=1, padx=10, pady=(2, 2), sticky="w")

    def on_toggle_arrow():
        if arrow_var.get():
            arrow_entry.configure(state="normal")
        else:
            arrow_entry.configure(state="disabled")

    # Attach toggle behavior to the checkbox
    arrow_var.trace_add("write", lambda *_: on_toggle_arrow())

    def on_confirm() -> None:
        try:
            points = parse_points(text_box.get("1.0", "end"))
        except ValueError as err:
            messagebox.showerror("输入错误", str(err), parent=root)
            return

        arrow_enabled = bool(arrow_var.get())
        arrow_segments: Optional[List[int]] = None
        if arrow_enabled:
            raw = arrow_entry.get().strip()
            if not raw:
                messagebox.showerror("输入错误", "请填写线段编号", parent=root)
                return

            parts = [p.strip() for p in raw.replace(',', ' ').split() if p.strip()]
            try:
                nums = [int(p) for p in parts]
            except ValueError:
                messagebox.showerror("输入错误", "线段编号必须为整数，示例：1,3,4", parent=root)
                return

            max_seg = max(0, len(points) - 1)
            invalid = [n for n in nums if n < 1 or n > max_seg]
            if invalid:
                messagebox.showerror("输入错误", f"线段编号范围应为 1 到 {max_seg}，无效：{invalid}", parent=root)
                return

            # unique & keep order
            seen = set()
            uniq = []
            for n in nums:
                if n not in seen:
                    seen.add(n)
                    uniq.append(n)
            arrow_segments = uniq

        points_result.extend(points)
        # Return points plus arrow settings
        root.arrow_settings = (arrow_enabled, arrow_segments)
        root.cancelled = False
        root.destroy()

    tk.Button(root, text="确认", width=10, command=on_confirm).grid(
        row=4,
        column=0,
        columnspan=2,
        pady=(8, 12),
    )

    root.mainloop()
    if getattr(root, 'cancelled', False):
        return None
    # Extract arrow settings set in on_confirm (default: disabled)
    arrow_settings = getattr(root, 'arrow_settings', (False, None))
    return points_result, arrow_settings[0], arrow_settings[1]


def ask_output_path() -> Optional[Path]:
    root = tk.Tk()
    root.withdraw()
    selected_path = filedialog.asksaveasfilename(
        title="选择导出位置",
        defaultextension=".png",
        initialfile="output.png",
        filetypes=[("PNG 图像", "*.png")],
    )
    root.destroy()

    # If user cancelled the save dialog, return None to indicate cancellation.
    if not selected_path:
        return None

    selected = Path(selected_path)
    if selected.suffix.lower() != ".png":
        selected = selected.with_suffix(".png")

    return selected


def draw_and_save(
    points: List[Tuple[float, float]],
    x_label: str,
    y_label: str,
    output_path: Path,
    height_cm: Optional[float],
    width_cm: Optional[float],
    axis_limits: Optional[Tuple[float, float, float, float]],
    arrow_enabled: bool = True,
    arrow_segments: Optional[List[int]] = None,
) -> Path:
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    x_min_data, x_max_data = min(xs), max(xs)
    y_min_data, y_max_data = min(ys), max(ys)

    x_min = min(x_min_data, 0.0)
    x_max = max(x_max_data, 0.0)
    y_min = min(y_min_data, 0.0)
    y_max = max(y_max_data, 0.0)

    if axis_limits is not None:
        x_min, x_max, y_min, y_max = axis_limits

    x_span = x_max - x_min
    y_span = y_max - y_min

    if height_cm is not None:
        height_in = height_cm / 2.54
    else:
        height_in = 4.0 / 2.54

    if width_cm is not None:
        width_in = width_cm / 2.54
    else:
        width_ratio = x_span / y_span if y_span > 0 else 1.0
        width_in = height_in * width_ratio if width_ratio > 0 else height_in
        width_in = max(width_in, height_in * 0.6)

    if width_cm is not None and height_cm is None:
        inv_ratio = y_span / x_span if x_span > 0 else 1.0
        height_in = width_in * inv_ratio if inv_ratio > 0 else width_in
        height_in = max(height_in, width_in * 0.6)

    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=120)
    line_color = "#66ccff"
    # Keep the polyline above the coordinate axes.
    ax.plot(xs, ys, linewidth=0.8, color=line_color, zorder=3)

    # If user requested arrows on specific segments, draw on each specified segment.
    if arrow_enabled and arrow_segments:
        for seg in arrow_segments:
            seg_index = seg - 1
            if 0 <= seg_index < len(points) - 1:
                x_start, y_start = points[seg_index]
                x_end, y_end = points[seg_index + 1]
                dx = x_end - x_start
                dy = y_end - y_start
                if dx == 0 and dy == 0:
                    continue

                arrow_center_ratio = 2.0 / 3.0
                arrow_half_length_ratio = 0.05
                arrow_tail_x = x_start + dx * (arrow_center_ratio - arrow_half_length_ratio)
                arrow_tail_y = y_start + dy * (arrow_center_ratio - arrow_half_length_ratio)
                arrow_head_x = x_start + dx * (arrow_center_ratio + arrow_half_length_ratio)
                arrow_head_y = y_start + dy * (arrow_center_ratio + arrow_half_length_ratio)

                ax.annotate(
                    "",
                    xy=(arrow_head_x, arrow_head_y),
                    xytext=(arrow_tail_x, arrow_tail_y),
                    arrowprops={"arrowstyle": "->", "linewidth": 0.8, "color": line_color},
                    zorder=4,
                )

    if axis_limits is None:
        x_pad = x_span * 0.08 if x_span > 0 else 1.0
        y_pad = y_span * 0.08 if y_span > 0 else 1.0
        ax.set_xlim(x_min - x_pad, x_max + x_pad)
        ax.set_ylim(y_min - y_pad, y_max + y_pad)
    else:
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)

    # Ensure equal scaling on x and y so unit lengths match (lines at 45° appear correct)
    ax.set_aspect('equal', adjustable='box')

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.set_xticks([])
    ax.set_yticks([])

    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()

    ax.annotate(
        "",
        xy=(x1, 0),
        xytext=(x0, 0),
        arrowprops={"arrowstyle": "->", "linewidth": 0.8, "color": "black"},
        zorder=1,
        annotation_clip=False,
    )
    ax.annotate(
        "",
        xy=(0, y1),
        xytext=(0, y0),
        arrowprops={"arrowstyle": "->", "linewidth": 0.8, "color": "black"},
        zorder=1,
        annotation_clip=False,
    )

    x_offset = (x1 - x0) * 0.02
    y_offset = (y1 - y0) * 0.02

    # Position labels slightly offset from the axis arrows for better placement.
    ax.text(
        # place x label a bit left from the rightmost end, moved slightly higher above the x-axis
        x1 - (x1 - x0) * 0.06,
        0 + y_offset + (y1 - y0) * 0.01,
        x_label,
        ha="left",
        va="bottom",
        rotation=0,
        fontname="Times New Roman",
        fontstyle="italic",
        fontsize=10,
    )
    ax.text(
        # place y label just left of the y-axis arrow, moved further down
        0 - (x1 - x0) * 0.08,
        y1 - (y1 - y0) * 0.08,
        y_label,
        ha="left",
        va="bottom",
        rotation=0,
        fontname="Times New Roman",
        fontstyle="italic",
        fontsize=10,
    )
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    fig.savefig(output_path, dpi=300, transparent=True)
    plt.close(fig)
    return output_path


def main() -> None:
    res = ask_axis_names()
    if res is None:
        return
    x_label, y_label, height_cm, width_cm, axis_limits = res

    points_res = ask_points()
    if points_res is None:
        return
    points, arrow_enabled, arrow_segments = points_res

    output_path = ask_output_path()
    if output_path is None:
        return

    output_path = draw_and_save(
        points,
        x_label,
        y_label,
        output_path,
        height_cm,
        width_cm,
        axis_limits,
        arrow_enabled=arrow_enabled,
        arrow_segments=arrow_segments,
    )

    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo("完成", f"图像已导出：\n{output_path}")
    root.destroy()


if __name__ == "__main__":
    main()
