import os
from PIL import Image

img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\media__1780594093900.jpg"
if os.path.exists(img_path):
    img = Image.open(img_path)
    print(f"Format: {img.format}, Size: {img.size}, Mode: {img.mode}")
else:
    print("File not found")
