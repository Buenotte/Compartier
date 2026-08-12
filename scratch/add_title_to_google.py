import os
from PIL import Image, ImageDraw, ImageFont

img_path = r"C:\Projekte\Compartier\themes\google\assets\fotos\google_techno_thriller_thumbnail_16_9_hq_small_center_crop.png"
output_path = r"C:\Projekte\Compartier\themes\google\assets\fotos\google_techno_thriller_thumbnail_16_9_titled.png"

# Verify image exists
if not os.path.exists(img_path):
    print(f"Error: Image not found at {img_path}")
    exit(1)

# Open image
img = Image.open(img_path).convert("RGBA")
width, height = img.size

# Draw setup
draw = ImageDraw.Draw(img)

# Custom Feast of Flesh Font
font_path = r"C:\Projekte\Compartier\assets\fonts\Feast of Flesh С (sherbackoffalex)\Feast of Flesh С (sherbackoffalex).otf"
if not os.path.exists(font_path):
    print("Warning: Feast of Flesh font not found. Falling back to Impact.")
    font_path = r"C:\Windows\Fonts\impact.ttf"


# Function to get font size that fits 85% of image width
def get_fitting_font(text, path, max_w, max_h):
    size = 110
    while size > 15:
        font = ImageFont.truetype(path, size)
        bbox = font.getbbox(text)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        if w <= max_w and h <= max_h:
            return font, w, h
        size -= 2
    return ImageFont.truetype(path, 15), 15, 15

# Calculate fonts and sizes
max_width = int(width * 0.85)
max_line_height = int(height * 0.15)

font_top, w_top, h_top = get_fitting_font("ПРОЕКТ ПАУТИНА", font_path, max_width, max_line_height)
font_bot, w_bot, h_bot = get_fitting_font("ВЛАСТЬ АЛГОРИТМА", font_path, max_width, max_line_height)

# Positions
y_top = 12
x_top = (width - w_top) // 2


y_bot = height - h_bot - 45
x_bot = (width - w_bot) // 2

# Draw function with outline
def draw_text_with_outline(draw, text, x, y, font, fill_color, outline_thickness=5):
    # Draw outline
    for dx in range(-outline_thickness, outline_thickness + 1):
        for dy in range(-outline_thickness, outline_thickness + 1):
            if dx*dx + dy*dy <= outline_thickness*outline_thickness:
                draw.text((x + dx, y + dy), text, fill=(0, 0, 0, 255), font=font)
    # Draw main text
    draw.text((x, y), text, fill=fill_color, font=font)

# Draw top line in Red (as requested: "oben title rote farbe")
draw_text_with_outline(draw, "ПРОЕКТ ПАУТИНА", x_top, y_top, font_top, (220, 20, 20, 255))

# Draw bottom line in Neon Cyan
draw_text_with_outline(draw, "ВЛАСТЬ АЛГОРИТМА", x_bot, y_bot, font_bot, (0, 255, 255, 255))


# Convert back to RGB and save
final_img = img.convert("RGB")
final_img.save(output_path, "PNG")
print(f"Titled image saved successfully to {output_path}")
