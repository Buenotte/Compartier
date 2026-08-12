import os
from PIL import Image

src_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

for f in os.listdir(src_dir):
    if f.startswith("media__") and (f.endswith(".jpg") or f.endswith(".png")):
        img_path = os.path.join(src_dir, f)
        img = Image.open(img_path)
        print(f"File: {f}, Format: {img.format}, Size: {img.size}")
