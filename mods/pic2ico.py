from PIL import Image, UnidentifiedImageError
import subprocess
import tempfile
import os
from pathlib import Path
import shutil

def pic2ico(pic_path, res_path, sizes=None):
    """Convert an image to an ICO file.

    If Pillow cannot open an AVIF file, this uses `ffmpeg` (if available) to
    convert the AVIF to a temporary PNG and then creates the ICO.
    """
    src = Path(pic_path)
    if sizes is None:
        sizes = [(16, 16), (32, 32), (48, 48)]

    try:
        try:
            with Image.open(pic_path) as im:
                img = im.copy()
        except (UnidentifiedImageError, OSError):
            # Only attempt ffmpeg fallback for AVIF files
            if src.suffix.lower() != '.avif':
                raise

            if shutil.which('ffmpeg') is None:
                raise RuntimeError('AVIF not supported by Pillow and ffmpeg not found; install pillow-avif-plugin or ffmpeg')

            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                tmp_png = tmp.name

            cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', str(pic_path), tmp_png]
            subprocess.run(cmd, check=True)

            try:
                with Image.open(tmp_png) as im:
                    img = im.copy()
            finally:
                try:
                    os.unlink(tmp_png)
                except Exception:
                    pass

        img.save(res_path, format='ICO', sizes=sizes)
        print(f'Converted: {src} -> {res_path}')

    except FileNotFoundError:
        print(f'File not found: {pic_path}')
    except subprocess.CalledProcessError:
        print('ffmpeg failed to convert AVIF; check the input file and ffmpeg installation')
    except Exception as e:
        print(f'Error: {e}')


if __name__ == '__main__':
    # minimal demo (won't run during import)
    here = Path(__file__).parent
    src = here / 'amiya.jpg'
    dst = here / 'amiya.ico'
    if src.exists():
        pic2ico(str(src), str(dst))