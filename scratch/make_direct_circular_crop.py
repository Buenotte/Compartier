import os
from PIL import Image, ImageDraw

# Source image (the newly uploaded image by the user)
src_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\media__1780596012567.jpg"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

if not os.path.exists(src_path):
    print("Source image not found!")
    exit(1)

img = Image.open(src_path).convert("RGBA")
w, h = img.size # should be 1024 x 1024

# Create circular mask
mask = Image.new("L", (w, h), 0)
draw_mask = ImageDraw.Draw(mask)
draw_mask.ellipse((0, 0, w, h), fill=255)

# Put mask as alpha channel
circular_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
circular_img.paste(img, (0, 0), mask=mask)

# Save the final circular PNG with transparent background
output_file = os.path.join(output_dir, "stone_face_direct_circular.png")
circular_img.save(output_file, "PNG")
print("Direct circular crop with transparency completed!")
