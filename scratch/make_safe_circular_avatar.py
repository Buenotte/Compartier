import os
import shutil
from PIL import Image, ImageDraw

# Input image (the newly generated safe-circle image)
src_file = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\stone_face_compartier_safe_circle_1780596106143.png"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

if not os.path.exists(src_file):
    print("Source image not found!")
    exit(1)

# 1. Open image and convert to RGBA
img = Image.open(src_file).convert("RGBA")
w, h = img.size

# 2. Create circular mask
mask = Image.new("L", (w, h), 0)
draw_mask = ImageDraw.Draw(mask)
draw_mask.ellipse((0, 0, w, h), fill=255)

# 3. Apply mask to transparent background
circular_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
circular_img.paste(img, (0, 0), mask=mask)

# 4. Save circular crop locally
circ_output_path = os.path.join(output_dir, "stone_face_safe_circular.png")
circular_img.save(circ_output_path, "PNG")
print("Saved circular image locally.")

# 5. Define destination folders
dst_dir1 = r"C:\Projekte\Compartier\themes\navalny\assets"
dst_dir2 = r"C:\Projekte\Compartier\assets"

os.makedirs(dst_dir1, exist_ok=True)
os.makedirs(dst_dir2, exist_ok=True)

# Copy square safe version
shutil.copy(src_file, os.path.join(dst_dir1, "stone_face_safe_square.png"))
shutil.copy(src_file, os.path.join(dst_dir2, "stone_face_safe_square.png"))

# Copy circular transparent version
shutil.copy(circ_output_path, os.path.join(dst_dir1, "stone_face_safe_circular.png"))
shutil.copy(circ_output_path, os.path.join(dst_dir2, "stone_face_safe_circular.png"))

print("All safe version files copied to assets!")
