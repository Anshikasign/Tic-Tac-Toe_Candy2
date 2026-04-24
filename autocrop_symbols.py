from PIL import Image
import os

def autocrop_transparent(in_path, out_path=None):
    """
    Automatically crops a PNG by removing all fully transparent pixels around the edges.
    """
    img = Image.open(in_path).convert("RGBA")

    # Detect the bounding box of non-transparent pixels
    bbox = img.getbbox()

    if bbox:
        cropped = img.crop(bbox)
    else:
        # If entire image is transparent
        cropped = img

    # If user didn't specify new name, overwrite original
    if out_path is None:
        out_path = in_path

    # Save the cropped image
    cropped.save(out_path)
    print(f"Cropped: {in_path} → {out_path}")


# ---- Batch cropping all images in folder ----

folder = "assets/symbols"   # <-- your folder with PNG files

for filename in os.listdir(folder):
    if filename.lower().endswith(".png"):
        file_path = os.path.join(folder, filename)

        # Overwrite original image with cropped image
        autocrop_transparent(file_path)

print("✔ All PNG files cropped successfully!")
