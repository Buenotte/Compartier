import os
import urllib.request
import zipfile
import io
from PIL import Image, ImageDraw, ImageFont

# 1. Download and extract DS Zombie Cyr font
font_url = "https://www.fonts2u.com/download/ds-zombie-cyr.font"
print(f"Downloading DS Zombie Cyr font from {font_url}...")

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Referer': 'https://www.fonts2u.com/ds-zombie-cyr.font'
}
req = urllib.request.Request(font_url, headers=headers)
font_filename = None

try:
    with urllib.request.urlopen(req) as response:
        zip_data = response.read()
    
    with zipfile.ZipFile(io.BytesIO(zip_data)) as z:
        ttf_files = [f for f in z.namelist() if f.lower().endswith(".ttf") or f.lower().endswith(".otf")]
        if not ttf_files:
            raise FileNotFoundError("No font file found in the zip archive.")
        
        os.makedirs("scratch", exist_ok=True)
        for ttf in ttf_files:
            # Clean up the output filename (remove subfolders if any)
            base_name = os.path.basename(ttf)
            font_bytes = z.read(ttf)
            font_path = os.path.join("scratch", base_name)
            with open(font_path, "wb") as f:
                f.write(font_bytes)
            print(f"Extracted: {base_name}")
            if "zombie" in base_name.lower() or not font_filename:
                font_filename = base_name
except Exception as e:
    print(f"Error downloading/extracting font: {e}")
    exit(1)

# 2. Render Cyrillic using the downloaded font
base_image_path = r"C:\Projekte\Compartier\themes\navalny\assets\background_navalny_double_exposure_smiling_16_9.png"
mb_underground_path = r"scratch\MB_Underground.ttf"
zombie_font_path = os.path.join("scratch", font_filename)

if not os.path.exists(base_image_path):
    print("Base image missing!")
    exit(1)

img = Image.open(base_image_path)
draw = ImageDraw.Draw(img)
width, height = img.size

title_font = ImageFont.truetype(mb_underground_path, 90)
subtitle_font = ImageFont.truetype(zombie_font_path, 75)  # Much larger size 75!

def draw_text_centered_spaced(text_to_draw, y_pos, font, color, spacing, shadow_color=(0, 0, 0)):
    total_w = 0
    char_sizes = []
    for char in text_to_draw:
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
    
    for i, char in enumerate(text_to_draw):
        w, h = char_sizes[i]
        if shadow_color:
            # 8-direction shadow offset
            for dx, dy in [(-3,-3), (-3,3), (3,-3), (3,3), (-4,0), (4,0), (0,-4), (0,4)]:
                draw.text((curr_x + dx, y_pos + dy), char, font=font, fill=shadow_color)
        draw.text((curr_x, y_pos), char, font=font, fill=color)
        curr_x += w + spacing

# Draw Title (Top Center)
draw_text_centered_spaced("АЛЕКСЕЙ НАВАЛЬНЫЙ", 30, title_font, (255, 255, 255), 3)

# Draw Subtitle on two lines (Bottom Center) - Red, size 75, spacing 3
draw_text_centered_spaced("ЗАТРАВЛЕННЫЙ,", height - 190, subtitle_font, (220, 30, 30), 3)
draw_text_centered_spaced("НО НЕ СЛОМЛЕННЫЙ", height - 100, subtitle_font, (220, 30, 30), 3)

output_path = r"C:\Projekte\Compartier\themes\navalny\assets\navalny_poster_zombie.png"
img.save(output_path)
print(f"Saved: {output_path}")
