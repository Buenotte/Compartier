import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

base_img_path = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail.png"
output_img_path = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail_titled.png"
output_img_path_main = r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail_titled.png"

if not os.path.exists(base_img_path):
    print(f"Error: Base image not found at {base_img_path}")
    exit(1)

# Open image
img = Image.open(base_img_path).convert("RGBA")
width, height = img.size
draw = ImageDraw.Draw(img)

# Choose fonts
# Latin font: Impact (standard Windows font, ultra-bold, perfect for thumbnails)
# Cyrillic font: Impact (supports Cyrillic perfectly and matches style)
# Or we can use Buran USSR for the Cyrillic part. Let's check Impact first since it's the standard for YouTube thumbnails.
font_path = r"C:\Windows\Fonts\impact.ttf"
if not os.path.exists(font_path):
    font_path = r"C:\Windows\Fonts\arialbd.ttf" # Fallback

# Font sizes
font_title = ImageFont.truetype(font_path, 110)
font_subtitle = ImageFont.truetype(font_path, 75)
font_cyrillic = ImageFont.truetype(font_path, 105)

# Text lines
lines = [
    {"text": "GOOGLE", "font": font_title, "color": (225, 15, 15, 255)},
    {"text": "TECHNO-THRILLER", "font": font_subtitle, "color": (225, 15, 15, 255)},
    {"text": "АЛГОРИТМ КОНТРОЛЯ", "font": font_cyrillic, "color": (225, 15, 15, 255)}
]

# Calculate heights
line_spacing = 15
total_h = 0
for line in lines:
    f = line["font"]
    if hasattr(f, "getbbox"):
        bbox = f.getbbox(line["text"])
        h = bbox[3] - bbox[1]
    else:
        _, h = f.getsize(line["text"])
    line["height"] = h
    total_h += h + line_spacing
total_h -= line_spacing

# Start drawing from centered Y position
y = (height - total_h) // 2

# Draw text with outline/glow
for line in lines:
    txt = line["text"]
    f = line["font"]
    col = line["color"]
    
    if hasattr(f, "getbbox"):
        bbox = f.getbbox(txt)
        w = bbox[2] - bbox[0]
    else:
        w, _ = f.getsize(txt)
        
    x = (width - w) // 2
    
    # Draw thick black outline (terror style, high legibility)
    outline_thickness = 7
    for dx in range(-outline_thickness, outline_thickness + 1):
        for dy in range(-outline_thickness, outline_thickness + 1):
            if dx*dx + dy*dy <= outline_thickness*outline_thickness:
                draw.text((x + dx, y + dy), txt, fill=(0, 0, 0, 255), font=f)
                
    # Draw text glow (red soft background glow)
    # We can overlay a red transparent text shifted slightly for 3D look
    draw.text((x + 3, y + 3), txt, fill=(80, 0, 0, 255), font=f)
    
    # Draw main text
    draw.text((x, y), txt, fill=col, font=f)
    
    # Move to next line
    y += line["height"] + line_spacing

# Save output
img_save = img.convert("RGB")
img_save.save(output_img_path, "PNG")
img_save.save(output_img_path_main, "PNG")

# Overwrite the default thumbnail file so it becomes the primary preview!
img_save.save(base_img_path, "PNG")
img_save.save(r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail.png", "PNG")

print("Title successfully overlaid on thumbnail and saved to assets.")
