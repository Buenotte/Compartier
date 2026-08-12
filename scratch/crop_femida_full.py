import os
from PIL import Image

img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_femida_full_body_1024_png_1780267683153.png"
img = Image.open(img_path)

output_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(output_dir, exist_ok=True)

# Generate a crop that preserves the whole statue
# Let's crop from y=180 to y=756 (exactly 1024x576) which keeps the head and bottom
crop_16_9 = img.crop((0, 180, 1024, 756))
crop_16_9.save(os.path.join(output_dir, "background_navalny_femida_gesamt_16_9.png"))

print("Cropped full statue image saved successfully!")
