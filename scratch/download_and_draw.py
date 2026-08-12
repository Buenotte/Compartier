import os
from PIL import Image, ImageDraw, ImageFont

# 1. Load the font
font_filename = "Capture it.ttf"
font_path = os.path.join("scratch", font_filename)

# 2. Load the base image
img_path = r"C:\Projekte\Compartier\themes\navalny\assets\background_navalny_double_exposure_smiling_16_9.png"
if not os.path.exists(img_path):
    print("Base image not found!")
    exit(1)

img = Image.open(img_path)
draw = ImageDraw.Draw(img)
width, height = img.size

# 3. Setup fonts and sizes
if font_path and os.path.exists(font_path):
    title_font = ImageFont.truetype(font_path, 54)
    # Increased subtitle font size from 34 to 44
    subtitle_font = ImageFont.truetype(font_path, 44)
else:
    title_font = ImageFont.load_default()
    subtitle_font = ImageFont.load_default()

# 4. Helper function to draw centered text with custom spacing
def draw_text_centered_spaced(text, y_pos, font, color, spacing, shadow_color=(0, 0, 0)):
    total_w = 0
    char_sizes = []
    
    for char in text:
        if hasattr(font, "getbbox"):
            bbox = font.getbbox(char)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
        else:
            w, h = font.getsize(char)
        char_sizes.append((w, h))
        total_w += w + spacing
        
    total_w -= spacing
    curr_x = (width - total_w) // 2
    
    for i, char in enumerate(text):
        w, h = char_sizes[i]
        if shadow_color:
            draw.text((curr_x + 2, y_pos + 2), char, font=font, fill=shadow_color)
            draw.text((curr_x + 1, y_pos + 1), char, font=font, fill=shadow_color)
            draw.text((curr_x - 1, y_pos + 1), char, font=font, fill=shadow_color)
            draw.text((curr_x + 1, y_pos - 1), char, font=font, fill=shadow_color)
        draw.text((curr_x, y_pos), char, font=font, fill=color)
        curr_x += w + spacing

# 5. Draw the texts (Option A)
# Main Title (Top Center) - White
draw_text_centered_spaced("АЛЕКСЕЙ НАВАЛЬНЫЙ", 50, title_font, (255, 255, 255), 4)

# Subtitle (Bottom Center) - Red (220, 30, 30) and even larger font size (44)
# Adjust y-position slightly to y = height - 100 to account for larger size
draw_text_centered_spaced("ЗАТРАВЛЕННЫЙ, НО НЕ СЛОМЛЕННЫЙ", height - 100, subtitle_font, (220, 30, 30), 4)

# Save the final poster image
output_path = r"C:\Projekte\Compartier\themes\navalny\assets\navalny_poster_option_a.png"
img.save(output_path)
print(f"Updated poster saved to: {output_path}")
