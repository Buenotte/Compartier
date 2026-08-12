import os
from PIL import Image

img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\media__1780590581536.png"
if os.path.exists(img_path):
    img = Image.open(img_path)
    print(f"Format: {img.format}")
    print(f"Size: {img.size}")
    print(f"Mode: {img.mode}")
else:
    print("File not found")
