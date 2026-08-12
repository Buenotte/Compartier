import os
import random
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# Paths
base_img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_thriller_two_men_table_1780737982149.png"
output_img_path = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail.png"
output_img_path_main = r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail.png"
output_img_path_suff = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail_titled.png"
output_img_path_suff_main = r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail_titled.png"
brain_dest = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_techno_thriller_thumbnail_titled.png"

if not os.path.exists(base_img_path):
    print(f"Error: Base image not found at {base_img_path}")
    exit(1)

# Open base image
base_img = Image.open(base_img_path).convert("RGBA")
width, height = base_img.size

# Create a high-res overlay canvas to draw tilted text
overlay = Image.new("RGBA", (width * 2, height * 2), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# Choose font: PROPAGAN.ttf is perfect for the blocky, tall, distressed look.
# If it fails, fall back to Impact.
font_path = r"C:\Projekte\Compartier\assets\fonts\propaganda\PROPAGAN.ttf"
if not os.path.exists(font_path):
    font_path = r"C:\Windows\Fonts\impact.ttf"

# Setup font sizes (since we draw on 2x size canvas to rotate smoothly, we double the font sizes)
font_title = ImageFont.truetype(font_path, 170)
font_subtitle = ImageFont.truetype(font_path, 120)
font_cyrillic = ImageFont.truetype(font_path, 155)

lines = [
    {"text": "GOOGLE", "font": font_title, "color": (255, 255, 255, 255)},
    {"text": "TECHNO-THRILLER", "font": font_subtitle, "color": (215, 25, 25, 255)},
    {"text": "АЛГОРИТМ КОНТРОЛЯ", "font": font_cyrillic, "color": (255, 255, 255, 255)}
]

# Calculate sizes of lines on 2x canvas
line_spacing = 30
total_h = 0
for line in lines:
    f = line["font"]
    if hasattr(f, "getbbox"):
        bbox = f.getbbox(line["text"])
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    else:
        w, h = f.getsize(line["text"])
    line["width"] = w
    line["height"] = h
    total_h += h + line_spacing
total_h -= line_spacing

# Position in the center of the 2x canvas
cx, cy = overlay.width // 2, overlay.height // 2
x_start = cx - 750 # Offset to the left side of the screen
y_start = cy - total_h // 2 - 100

# Draw background banner behind the text (distressed black block like the image)
padding_x = 50
padding_y = 40
banner_w = max(line["width"] for line in lines) + padding_x * 2
banner_h = total_h + padding_y * 2
bx = x_start - padding_x
by = y_start - padding_y

# Draw distressed black card (rough borders)
draw.rectangle((bx, by, bx + banner_w, by + banner_h), fill=(0, 0, 0, 240))

# Add grunge noise / torn edges to the banner
for _ in range(120):
    # Random small polygons/rectangles on edges
    edge_x = random.choice([bx, bx + banner_w]) + random.randint(-15, 15)
    edge_y = random.randint(by, by + banner_h)
    sz = random.randint(10, 30)
    draw.rectangle((edge_x - sz//2, edge_y - sz//2, edge_x + sz//2, edge_y + sz//2), fill=(0, 0, 0, 0)) # subtract

# Draw the text lines on overlay
curr_y = y_start
for line in lines:
    txt = line["text"]
    f = line["font"]
    col = line["color"]
    w = line["width"]
    h = line["height"]
    
    # Left-aligned text inside the banner
    tx = x_start
    
    # Draw double shadow/outline
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            draw.text((tx + dx, curr_y + dy), txt, fill=(0, 0, 0, 255), font=f)
            
    # Draw main text
    draw.text((tx, curr_y), txt, fill=col, font=f)
    
    # Add distressed cracks on the text (eating away with transparent/black strokes)
    random.seed(999)
    for _ in range(25):
        # Draw thin crack lines across the text
        cx1 = random.randint(tx, tx + w)
        cy1 = random.randint(curr_y, curr_y + h)
        cx2 = cx1 + random.randint(-20, 20)
        cy2 = cy1 + random.randint(-15, 15)
        # Stroke with transparent alpha or black
        draw.line((cx1, cy1, cx2, cy2), fill=(10, 10, 10, 150), width=random.randint(2, 4))
        
    curr_y += h + line_spacing

# Rotate the entire overlay (slight counter-clockwise tilt of -4.5 degrees)
# Using BICUBIC for high quality anti-aliasing
rotated_overlay = overlay.rotate(4.5, resample=Image.Resampling.BICUBIC, center=(cx, cy))

# Crop the rotated overlay back to 1920x1080
# The center of the 2x canvas aligns with the center of the base image
crop_x = cx - width // 2
crop_y = cy - height // 2
cropped_text = rotated_overlay.crop((crop_x, crop_y, crop_x + width, crop_y + height))

# Merge the text overlay onto the base image
final_img = Image.alpha_composite(base_img, cropped_text).convert("RGB")

# Save outputs
os.makedirs(os.path.dirname(output_img_path), exist_ok=True)
os.makedirs(os.path.dirname(output_img_path_main), exist_ok=True)

final_img.save(output_img_path, "PNG")
final_img.save(output_img_path_main, "PNG")
final_img.save(output_img_path_suff, "PNG")
final_img.save(output_img_path_suff_main, "PNG")
final_img.save(brain_dest, "PNG")

print("Distressed Title and Silhouettes layout created successfully!")
