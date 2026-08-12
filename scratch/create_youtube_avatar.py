import os
from PIL import Image, ImageOps

# Source image
src_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\stone_face_compartier_gold_straight_large_1780595687840.png"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

if not os.path.exists(src_path):
    print("Source image not found!")
    exit(1)

img = Image.open(src_path)
w, h = img.size # 1024 x 1024

# Shrink the image so it fits within a 70% circular safe zone
# 1024 * 0.70 = 716
new_size = 720
img_resized = img.resize((new_size, new_size), Image.Resampling.LANCZOS)

# Create a new 1024x1024 canvas filled with the average color of the corners of the original image
# Let's sample the corners to get the dark background color
corner_colors = [
    img.getpixel((10, 10)),
    img.getpixel((w - 10, 10)),
    img.getpixel((10, h - 10)),
    img.getpixel((w - 10, h - 10))
]
avg_r = sum(c[0] for c in corner_colors) // len(corner_colors)
avg_g = sum(c[1] for c in corner_colors) // len(corner_colors)
avg_b = sum(c[2] for c in corner_colors) // len(corner_colors)
bg_color = (avg_r, avg_g, avg_b)

# Alternatively, since the background is dark green/black, let's use a very dark color or (14, 18, 18)
print(f"Sampled average background color: {bg_color}")

canvas = Image.new("RGB", (w, h), bg_color)

# Paste the resized image in the center
offset = (w - new_size) // 2 # (1024 - 720) // 2 = 152
canvas.paste(img_resized, (offset, offset))

# Let's save a clean version
canvas.save(os.path.join(output_dir, "youtube_avatar_padded.png"))

# Also save one with a subtle golden circular frame to show where the circle crop is
from PIL import ImageDraw
preview_canvas = canvas.copy()
draw = ImageDraw.Draw(preview_canvas)
# Draw the circle boundary (r = 512, center = 512, 512)
# We draw it with a thin golden line
draw.ellipse((0, 0, 1024, 1024), outline=(212, 175, 55), width=4)
preview_canvas.save(os.path.join(output_dir, "youtube_avatar_with_circle_preview.png"))

print("YouTube optimized avatars generated!")
