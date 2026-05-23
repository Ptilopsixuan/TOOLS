from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from PIL import Image, ImageDraw, ImageEnhance
import numpy as np
from sklearn.cluster import DBSCAN
import pandas as pd
import os


def detect_plot_frame(image_path: str,
                      axis_color_threshold: int = 200,
                      scan_fraction: float = 0.25,
                      dark_ratio: float = 0.6,
                      enhance_contrast: float = 1.5) -> Dict[str, Any]:
    """Detect the plotting frame (tight borders) of an image.

    Returns a dict with keys:
      - 'plot_area': (left, top, right, bottom)
      - 'borders': {'top': y, 'bottom': y, 'left': x, 'right': x}
      - 'debug_img': PIL.Image (annotated)

    This version scans a small fractional band at each edge and selects
    the line with the largest number of 'dark' pixels as the border.
    """
    img = Image.open(image_path).convert("RGB")
    width, height = img.size

    # optional contrast enhancement to make borders more visible
    if enhance_contrast != 1.0:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(enhance_contrast)

    gray = np.array(img.convert("L"))

    def scan_edge(axis: str) -> Optional[int]:
        # axis in {'top','bottom','left','right'}
        if axis in ("top", "bottom"):
            band_h = max(1, int(height * scan_fraction))
            if axis == "top":
                rows = range(0, band_h)
            else:
                rows = range(height - band_h, height)

            scores = {}
            for r in rows:
                dark_pixels = np.count_nonzero(gray[r, :] < axis_color_threshold)
                scores[r] = dark_pixels

            if not scores:
                return None
            # pick the row with maximum dark pixel count
            return max(scores.items(), key=lambda kv: kv[1])[0]

        else:
            band_w = max(1, int(width * scan_fraction))
            if axis == "left":
                cols = range(0, band_w)
            else:
                cols = range(width - band_w, width)

            scores = {}
            for c in cols:
                dark_pixels = np.count_nonzero(gray[:, c] < axis_color_threshold)
                scores[c] = dark_pixels

            if not scores:
                return None
            return max(scores.items(), key=lambda kv: kv[1])[0]

    top = scan_edge("top")
    bottom = scan_edge("bottom")
    left = scan_edge("left")
    right = scan_edge("right")

    # Fallbacks if any edge missing: use full image border
    top = 0 if top is None else int(top)
    bottom = height - 1 if bottom is None else int(bottom)
    left = 0 if left is None else int(left)
    right = width - 1 if right is None else int(right)

    # ensure sensible ordering
    if top > bottom:
        top, bottom = 0, height - 1
    if left > right:
        left, right = 0, width - 1

    borders = {"top": top, "bottom": bottom, "left": left, "right": right}
    plot_area = (left, top, right, bottom)

    # debug image with yellow border lines
    debug_img = img.copy()
    draw = ImageDraw.Draw(debug_img)
    draw.line([(left, top), (right, top)], fill=(255, 255, 0), width=2)
    draw.line([(left, bottom), (right, bottom)], fill=(255, 255, 0), width=2)
    draw.line([(left, top), (left, bottom)], fill=(255, 255, 0), width=2)
    draw.line([(right, top), (right, bottom)], fill=(255, 255, 0), width=2)

    return {"plot_area": plot_area, "borders": borders, "debug_img": debug_img}


def get_points(image_path: str,
               relations: List[str] = ("<", "<", "<"),
               thresholds: List[int] = (255, 255, 255),
               min_distance: int = 25,
               visualize: bool = True,
               border: Optional[Dict[str, int]] = None,
               origin: str = "math") -> Dict[str, Any]:
    """Extract colored points inside the detected border and merge nearby points.

    - `relations`: list of 3 operators for (R,G,B) (one of '>', '<', '>=', '<=', '==')
    - `thresholds`: list of 3 integer thresholds for (R,G,B)
    - `min_distance`: clustering eps in pixels
    - `origin`: 'math' (origin bottom-left) or 'image' (origin top-left)

    Returns {'merged_points': [(x,y),...], 'merged_image': PIL.Image (if visualize)}
    Coordinates are integers.
    """
    # validate operators
    op_map = {
        '>': np.greater,
        '<': np.less,
        '>=': np.greater_equal,
        '<=': np.less_equal,
        '==': np.equal,
        '!=': np.not_equal,
    }

    relations = list(relations)
    thresholds = list(thresholds)
    for i, op in enumerate(relations):
        if op not in op_map:
            relations[i] = '<='
    for i, t in enumerate(thresholds):
        if not isinstance(t, int) or t < 0 or t > 255:
            thresholds[i] = 255

    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    arr = np.array(img)

    if border is None:
        frame = detect_plot_frame(image_path)
        borders = frame['borders']
    else:
        borders = border

    # clip ROI to valid ranges
    l = max(0, int(borders['left']))
    r = min(width - 1, int(borders['right']))
    t = max(0, int(borders['top']))
    b = min(height - 1, int(borders['bottom']))

    if l >= r or t >= b:
        return {'error': 'Invalid border ROI'}

    roi = arr[t:b + 1, l:r + 1]
    r_ch, g_ch, b_ch = roi[:, :, 0], roi[:, :, 1], roi[:, :, 2]

    mask_r = op_map[relations[0]](r_ch, thresholds[0])
    mask_g = op_map[relations[1]](g_ch, thresholds[1])
    mask_b = op_map[relations[2]](b_ch, thresholds[2])

    mask = mask_r & mask_g & mask_b
    ys, xs = np.where(mask)

    points: List[Tuple[int, int]] = []
    for y_rel, x_rel in zip(ys, xs):
        x_abs = int(x_rel + l)
        y_abs = int(y_rel + t)
        if origin == 'math':
            points.append((x_abs, height - y_abs))
        else:
            points.append((x_abs, y_abs))

    if not points:
        return {'merged_points': [], 'merged_image': None} if visualize else {'merged_points': []}

    pts_arr = np.array(points)

    clustering = DBSCAN(eps=max(1, min_distance), min_samples=1).fit(pts_arr)
    labels = clustering.labels_

    merged_points = []
    for lbl in sorted(set(labels)):
        cluster = pts_arr[labels == lbl]
        mean_pt = tuple(np.round(cluster.mean(axis=0)).astype(int))
        merged_points.append(mean_pt)

    result: Dict[str, Any] = {'merged_points': merged_points}

    if visualize:
        vis = img.copy()
        draw = ImageDraw.Draw(vis)
        for x, y in merged_points:
            # when origin is math, convert back for drawing
            y_draw = (height - y) if origin == 'math' else y
            draw.ellipse([(x - 5, y_draw - 5), (x + 5, y_draw + 5)], outline='green', width=2)
        result['merged_image'] = vis

    return result


def detect(path: str = "original",
           ext: str = ".png",
           colors: Optional[Dict[str, List[Any]]] = None,
           min_distance: int = 25,
           visualize: bool = True,
           out_dir: str = "result") -> None:
    """Detect points for each color spec in `colors` and export results to Excel.

    `colors` should be a dict mapping a name to a list/tuple where first 3 items
    are relations for R,G,B and next 3 items are thresholds for R,G,B.
    Example: {"red": [">", "<", "<", 200, 100, 100]}
    """
    p = Path(path)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    if colors is None:
        raise ValueError("`colors` must be provided as a dict of color detection specs")

    files = [f for f in p.iterdir() if f.suffix.lower() == ext.lower() and f.is_file()]
    if not files:
        print(f"No files with extension {ext} in {path}")
        return

    # Prepare Excel writer destination
    excel_path = out / "result.xlsx"

    for file in files:
        print(f"Processing {file.name}")
        frame = detect_plot_frame(str(file))
        borders = frame['borders']

        # base data
        base = {
            'Name': file.stem,
            'O_X': borders['left'],
            'O_Y': borders['bottom'],
            'U_X': borders['right'],
            'U_Y': borders['top']
        }

        df_data = {k: [v] for k, v in base.items()}

        for color_name, spec in colors.items():
            relations = spec[:3]
            thresholds = [int(x) for x in spec[3:6]]
            res = get_points(str(file), relations=relations, thresholds=thresholds,
                             min_distance=min_distance, visualize=visualize, border=borders,
                             origin='math')

            merged = res.get('merged_points', [])
            # save image
            save_dir = out / f"{color_name}_coor"
            save_dir.mkdir(parents=True, exist_ok=True)
            if visualize and res.get('merged_image') is not None:
                res['merged_image'].save(save_dir / f"{file.stem}.png")

            xs = [pt[0] for pt in merged]
            ys = [pt[1] for pt in merged]

            # pad to equal length later; for now store as columns with single-entry lists
            df_data[f"{color_name.upper()}_X"] = xs or [0]
            df_data[f"{color_name.upper()}_Y"] = ys or [0]

        # Normalize column lengths for DataFrame
        max_len = max(len(v) for v in df_data.values())
        for k, v in list(df_data.items()):
            if len(v) < max_len:
                df_data[k] = v + [0] * (max_len - len(v))

        df = pd.DataFrame(df_data)

        # write to Excel (append/replace sheet if exists)
        if excel_path.exists():
            with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                sheet_name = (file.stem[:31])
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        else:
            with pd.ExcelWriter(excel_path, engine='openpyxl', mode='w') as writer:
                sheet_name = (file.stem[:31])
                df.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"Results written to {excel_path}")
