import os
from PIL import Image

img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_femida_letterbox_16_9_png_1780267762261.png"
img = Image.open(img_path)

output_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(output_dir, exist_ok=True)

# The image is 1024x1024. The prompt generated a letterboxed 16:9 area inside it.
# A 16:9 aspect ratio at 1024 width is 1024x576 height.
# Let's find the active area. The black bars are usually at the top and bottom.
# We will crop from y = (1024 - 576) // 2 = 224 to y = 224 + 576 = 800.
# If the generator aligned it differently, we crop to 1024x576. Let's do a couple of crops to be safe.

# Standard center crop (224 to 800) which should extract the exact 16:9 letterbox area
crop_16_9 = img.crop((0, 224, 1024, 800))
crop_16_9.save(os.path.join(output_dir, "background_navalny_letterbox_crop_16_9.png"))

print("Letterboxed 16:9 crop generated successfully!")
