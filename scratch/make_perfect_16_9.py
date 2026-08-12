import os
from PIL import Image

# Original generated image (which the generator outputs at 1024x1024)
img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_perfect_dalle_16_9_png_1780267561943.png"
img = Image.open(img_path)

output_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(output_dir, exist_ok=True)

# Directly crop the image to 1024x576 (which is 16:9 aspect ratio)
# To preserve the candle in the bottom right, we shift the vertical crop slightly downwards
# We crop from y=300 to y=876 (height of 576 pixels)
crop_16_9 = img.crop((0, 300, 1024, 876))
crop_16_9.save(os.path.join(output_dir, "background_navalny_perfect_16_9.png"))

print("Cropped 16:9 image created at C:\\Projekte\\Compartier\\themes\\navalny\\assets\\background_navalny_perfect_16_9.png")
