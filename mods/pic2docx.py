import os
import math
from typing import Iterable, Tuple
from docx import Document
from docx.shared import Inches, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_ALIGN_VERTICAL
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT


def images_to_docx(
    output_path: str,
    images_dir: str,
    rows: int = None,
    cols: int = 2,
    cell_height_cm: float = None,
    image_width_cm: float = 5.08,
    extensions: Tuple[str, ...] = (".jpg", ".jpeg", ".png"),
    sort: bool = True,
    include_filename: bool = True,
    table_style: str = "Table Grid",
    align_center: bool = True,
    overwrite: bool = True,
):
    """Create a .docx file containing images laid out in a grid.

    Parameters:
    - output_path: path to save the generated .docx
    - images_dir: directory containing images
    - rows, cols: grid size. If `rows` is None, it's computed from `cols` and image count
    - cell_height_cm: if provided, sets each table row's exact height in centimeters
    - image_width_cm: maximum width for inserted images (centimeters)
    - extensions: allowed image extensions (lowercased)
    - sort: whether to sort filenames alphabetically
    - include_filename: whether to add the filename below each image
    - table_style: Word table style name to apply
    - align_center: center the table on the page
    - overwrite: overwrite output file if exists

    Returns the output_path on success.
    """
    images_dir = os.path.abspath(images_dir)
    if not os.path.isdir(images_dir):
        raise FileNotFoundError(f"images_dir not found: {images_dir}")

    files = [f for f in os.listdir(images_dir) if f.lower().endswith(tuple(e.lower() for e in extensions))]
    if sort:
        files.sort()

    total = len(files)
    if total == 0:
        raise ValueError(f"no images found in {images_dir} matching {extensions}")

    if cols <= 0:
        raise ValueError("cols must be >= 1")

    if rows is None:
        rows = math.ceil(total / cols)

    # We'll create two Word rows per image-row: first for the image, second for the filename.
    total_table_rows = rows * 2

    doc = Document()
    table = doc.add_table(rows=total_table_rows, cols=cols)
    table.style = table_style
    if align_center:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # set height for image rows only (every 2nd row starting at 0)
    if cell_height_cm is not None and cell_height_cm > 0:
        for r_idx in range(0, total_table_rows, 2):
            row = table.rows[r_idx]
            row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
            row.height = Cm(cell_height_cm)

    for idx, fname in enumerate(files):
        image_row = (idx // cols) * 2
        label_row = image_row + 1
        c = idx % cols

        img_cell = table.cell(image_row, c)
        label_cell = table.cell(label_row, c)

        # center vertically in each cell
        img_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        label_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        img_path = os.path.join(images_dir, fname)
        paragraph = img_cell.paragraphs[0]
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = paragraph.add_run()
        try:
            run.add_picture(img_path, width=Cm(image_width_cm))
        except Exception:
            # if picture insertion fails, leave image cell empty and put filename in label cell
            if include_filename:
                lbl_para = label_cell.paragraphs[0]
                lbl_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                lbl_para.text = fname
            continue

        if include_filename:
            lbl_para = label_cell.paragraphs[0]
            lbl_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            lbl_para.text = fname

    # Save document
    output_path = os.path.abspath(output_path)
    if os.path.exists(output_path):
        if overwrite:
            try:
                os.remove(output_path)
            except Exception:
                pass
        else:
            raise FileExistsError(f"output file exists and overwrite=False: {output_path}")

    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Create a .docx file from images in a folder using images_to_docx()."
    )
    default_output = os.path.join(os.path.abspath(os.getcwd()), "图片汇总.docx")
    default_images = os.path.join(os.path.abspath(os.path.dirname(__file__)), "pic")

    parser.add_argument("-o", "--output", default=default_output, help="输出 docx 路径 (default: 图片汇总.docx)")
    parser.add_argument("-i", "--images", default=default_images, help="图片文件夹路径 (default: ./pic)")
    parser.add_argument("--cols", type=int, default=2, help="每行图片列数 (default: 2)")
    parser.add_argument("--rows", type=int, default=None, help="行数（可选，默认自动计算）")
    parser.add_argument("--cell-height", type=float, default=7.0, help="单元格行高（cm），若不需要可设为0或省略）")
    parser.add_argument("--img-width-cm", type=float, default=5.08, help="图片宽度（厘米），默认5.08")
    parser.add_argument("--extensions", default=".jpg,.jpeg,.png", help="允许的图片扩展名，逗号分隔")
    parser.add_argument("--no-sort", action="store_true", help="禁用按文件名排序")
    parser.add_argument("--no-filename", action="store_true", help="不在单元格下方写入文件名")
    # 永远覆盖输出文件（无提示）

    args = parser.parse_args()

    exts = tuple(e if e.startswith(".") else "." + e for e in [s.strip() for s in args.extensions.split(",") if s.strip()])

    try:
        out = images_to_docx(
            output_path=args.output,
            images_dir=args.images,
            cols=args.cols,
            rows=args.rows,
            cell_height_cm=(args.cell_height if hasattr(args, 'cell_height') else args.cell_height),
            image_width_cm=args.img_width_cm,
            extensions=exts,
            sort=(not args.no_sort),
            include_filename=(not args.no_filename),
            overwrite=True,
        )
        print(f"已生成文档: {out}")
    except Exception as e:
        print(f"发生错误: {e}")
        raise
