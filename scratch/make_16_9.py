import os
from PIL import Image, ImageFilter

# Load the newly generated image
img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_final_justitia_16_9_perfect_png_1780267173634.png"
img = Image.open(img_path)

output_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(output_dir, exist_ok=True)

# 1. Option A: Crop to 1024x576 (Center Crop)
crop_center = img.crop((0, 224, 1024, 800))
crop_center.save(os.path.join(output_dir, "background_final_perfect_16_9_crop_center.png"))

# 2. Option B: Crop to 1024x576 (Bottom-heavy Crop to keep the candle)
crop_bottom = img.crop((0, 448, 1024, 1024))
crop_bottom.save(os.path.join(output_dir, "background_final_perfect_16_9_crop_bottom.png"))

# 3. Option C: Crop to 1024x576 (Slightly shifted custom crop)
crop_custom = img.crop((0, 300, 1024, 876))
crop_custom.save(os.path.join(output_dir, "background_final_perfect_16_9_crop_custom.png"))

# 4. Option D: Blur-Border (16:9 aspect ratio, 1820x1024)
canvas_w, canvas_h = 1820, 1024
canvas = Image.new("RGB", (canvas_w, canvas_h))

bg = img.resize((canvas_w, canvas_w), Image.Resampling.LANCZOS)
bg_cropped = bg.crop((0, (canvas_w - canvas_h)//2, canvas_w, (canvas_w - canvas_h)//2 + canvas_h))
bg_blurred = bg_cropped.filter(ImageFilter.GaussianBlur(50))

canvas.paste(bg_blurred, (0, 0))
x_offset = (canvas_w - 1024) // 2
canvas.paste(img, (x_offset, 0))
canvas.save(os.path.join(output_dir, "background_final_perfect_16_9_blurred_borders.png"))

# 5. Option E: Soft stretch (squished)
squished = img.resize((1024, 576), Image.Resampling.LANCZOS)
squished.save(os.path.join(output_dir, "background_final_perfect_16_9_squished.png"))

print("All 16:9 options for the perfect final image generated successfully in assets!")
