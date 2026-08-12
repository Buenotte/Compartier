import os
from PIL import Image

folder = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c"
for file in os.listdir(folder):
    if file.endswith(".png") and ("composite" in file or "justitia" in file):
        try:
            img = Image.open(os.path.join(folder, file))
            print(f"{file}: Size={img.size}, Aspect Ratio={img.size[0]/img.size[1]:.3f}")
        except:
            pass
