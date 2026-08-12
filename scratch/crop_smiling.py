import os
from PIL import Image

img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_full_double_exposure_smiling_16_9_png_1780268849067.png"
img = Image.open(img_path)

output_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(output_dir, exist_ok=True)

# Standard center crop (224 to 800) to extract the active 16:9 region
crop_16_9 = img.crop((0, 224, 1024, 800))
crop_16_9.save(os.path.join(output_dir, "background_navalny_double_exposure_smiling_16_9.png"))

print("Double exposure smiling 16:9 crop generated successfully!")
