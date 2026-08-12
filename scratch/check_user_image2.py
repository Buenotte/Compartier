import os
from PIL import Image

for name in ["media__1780590718808.jpg", "media__1780590805423.jpg"]:
    img_path = os.path.join(r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31", name)
    if os.path.exists(img_path):
        img = Image.open(img_path)
        print(f"{name} - Format: {img.format}, Size: {img.size}, Mode: {img.mode}")
    else:
        print(f"{name} not found")
