import os
from PIL import Image, ImageFilter

# Paths
input_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\media__1780590581536.png"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

img = Image.open(input_path)
w, h = img.size

# Target size 1024 x 576 (16:9)
target_w, target_h = 1024, 576

# 1. Option 1: Blurred Borders
# Scale original to fit height 576
scale_factor = target_h / h
fg_w = int(w * scale_factor)
fg_h = target_h
fg_img = img.resize((fg_w, fg_h), Image.Resampling.LANCZOS)

# Create blurred background
bg_img = img.resize((target_w, target_w), Image.Resampling.LANCZOS)
bg_crop = bg_img.crop((0, (target_w - target_h)//2, target_w, (target_w - target_h)//2 + target_h))
bg_blurred = bg_crop.filter(ImageFilter.GaussianBlur(30))

canvas_blurred = Image.new("RGB", (target_w, target_h))
canvas_blurred.paste(bg_blurred, (0, 0))
x_offset = (target_w - fg_w) // 2
# Convert fg_img to RGB to paste correctly if it's RGBA
if fg_img.mode == 'RGBA':
    canvas_blurred.paste(fg_img, (x_offset, 0), fg_img)
else:
    canvas_blurred.paste(fg_img, (x_offset, 0))
canvas_blurred.save(os.path.join(output_dir, "option1_blurred.png"))

# 2. Resized image for cropping (width fits target_w)
scale_w_factor = target_w / w
resized_for_crop_w = target_w
resized_for_crop_h = int(h * scale_w_factor)
resized_for_crop = img.resize((resized_for_crop_w, resized_for_crop_h), Image.Resampling.LANCZOS)

# Convert to RGB just in case
if resized_for_crop.mode == 'RGBA':
    resized_for_crop = resized_for_crop.convert('RGB')

# Option 2: Center Crop
y_offset = (resized_for_crop_h - target_h) // 2
crop_center = resized_for_crop.crop((0, y_offset, target_w, y_offset + target_h))
crop_center.save(os.path.join(output_dir, "option2_center_crop.png"))

# Option 3: Top Crop
crop_top = resized_for_crop.crop((0, 0, target_w, target_h))
crop_top.save(os.path.join(output_dir, "option3_top_crop.png"))

# Option 4: Bottom Crop
crop_bottom = resized_for_crop.crop((0, resized_for_crop_h - target_h, target_w, resized_for_crop_h))
crop_bottom.save(os.path.join(output_dir, "option4_bottom_crop.png"))

# Option 5: Squished
squished = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
if squished.mode == 'RGBA':
    squished = squished.convert('RGB')
squished.save(os.path.join(output_dir, "option5_squished.png"))

print("All PIL-based 16:9 images created successfully!")
