import os
from PIL import Image, ImageDraw

# Source image
src_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\youtube_avatar_padded.png"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

if not os.path.exists(src_path):
    print("Source image not found!")
    exit(1)

img = Image.open(src_path).convert("RGBA")
w, h = img.size # 1024 x 1024

# Create circular mask
mask = Image.new("L", (w, h), 0)
draw_mask = ImageDraw.Draw(mask)
# Draw filled circle with white (255)
draw_mask.ellipse((0, 0, w, h), fill=255)

# Put mask as alpha channel
circular_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
circular_img.paste(img, (0, 0), mask=mask)

# Draw a premium golden circular border around the edge of the circle
draw_border = ImageDraw.Draw(circular_img)
# 212, 175, 55 is metallic gold. Let's make it a thick golden border
border_width = 8
draw_border.ellipse((border_width//2, border_width//2, w - border_width//2, h - border_width//2), outline=(212, 175, 55, 255), width=border_width)

# Save the final circular PNG with transparent background
circular_img.save(os.path.join(output_dir, "youtube_avatar_circular.png"), "PNG")
print("Circular transparent avatar generated!")
