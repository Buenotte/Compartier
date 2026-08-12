import os
from PIL import Image, ImageFilter

input_path = r"C:\Projekte\Compartier\themes\google\assets\fotos\google_techno_thriller_thumbnail.png"
output_dir = r"C:\Projekte\Compartier\themes\google\assets\fotos"
os.makedirs(output_dir, exist_ok=True)

# Open image
img = Image.open(input_path)
w, h = img.size # 1024 x 1024

# 1. Option A: Crop to 1024x576 (Center Crop)
crop_center = img.crop((0, 224, 1024, 800))
crop_center.save(os.path.join(output_dir, "google_16_9_crop_center.png"))

# 2. Option B: Crop to 1024x576 (Top Crop)
crop_top = img.crop((0, 0, 1024, 576))
crop_top.save(os.path.join(output_dir, "google_16_9_crop_top.png"))

# 3. Option C: Crop to 1024x576 (Bottom Crop)
crop_bottom = img.crop((0, 448, 1024, 1024))
crop_bottom.save(os.path.join(output_dir, "google_16_9_crop_bottom.png"))

# 4. Option D: Blur-Border (16:9 aspect ratio, 1820x1024)
canvas_w, canvas_h = 1820, 1024
canvas = Image.new("RGB", (canvas_w, canvas_h))

bg = img.resize((canvas_w, canvas_w), Image.Resampling.LANCZOS)
bg_cropped = bg.crop((0, (canvas_w - canvas_h)//2, canvas_w, (canvas_w - canvas_h)//2 + canvas_h))
bg_blurred = bg_cropped.filter(ImageFilter.GaussianBlur(50))

canvas.paste(bg_blurred, (0, 0))
x_offset = (canvas_w - w) // 2
canvas.paste(img, (x_offset, 0))
canvas.save(os.path.join(output_dir, "google_16_9_blurred_borders.png"))

# 5. Option E: Soft stretch (squished)
squished = img.resize((1024, 576), Image.Resampling.LANCZOS)
squished.save(os.path.join(output_dir, "google_16_9_squished.png"))

print("All 16:9 versions generated successfully!")
