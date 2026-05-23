from PIL import Image
import os

def pic2ico(pic_path, res_path, sizes=None):
    """
    Converts a PNG image to an ICO file.

    Args:
        png_path (str): The path to the input PNG image.
        ico_path (str): The path to the output ICO file.
        sizes (list of tuples, optional): A list of (width, height) tuples specifying the sizes to include in the ICO file.
                                          If None, it will include common sizes (16x16, 32x32, 48x48).
    """
    try:
        img = Image.open(pic_path)
        if sizes is None:
            sizes = [(16, 16), (32, 32), (48, 48)]  # Common ICO sizes

        img.save(res_path, format="ico", sizes=sizes)
        print(f"Successfully converted {pic_path} to {res_path} with sizes: {sizes}")

    except FileNotFoundError:
        print(f"Error: PNG file not found at {pic_path}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == '__main__':
    current_dir = os.path.dirname(__file__)
    pic_path = os.path.join(current_dir, 'amiya.jpg')
    res_path = os.path.join(current_dir, 'amiya.ico')

    # Example usage:
    pic2ico(pic_path, res_path) 