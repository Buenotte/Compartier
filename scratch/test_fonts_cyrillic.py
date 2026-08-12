import os
from PIL import Image, ImageDraw, ImageFont

fonts_to_test = [
    r"C:\Projekte\Compartier\assets\fonts\buran_ussr\Buran USSR.ttf",
    r"C:\Projekte\Compartier\assets\fonts\propaganda\PROPAGAN.ttf",
    r"C:\Projekte\Compartier\scratch\BAD GRUNGE.ttf",
    r"C:\Projekte\Compartier\scratch\Blood Victim Zombie.ttf",
    r"C:\Projekte\Compartier\scratch\Danger Zone Warning.ttf",
    r"C:\Projekte\Compartier\scratch\Scream Again.ttf",
    r"C:\Projekte\Compartier\scratch\ZOMBI.TTF",
    r"C:\Projekte\Compartier\assets\fonts\grunge-vintage\Grunge Vintage.ttf"
]

print("Testing fonts for Cyrillic support:")
text = "Google Techno-Thriller Алгоритм Контроля"

for fp in fonts_to_test:
    if os.path.exists(fp):
        try:
            font = ImageFont.truetype(fp, 36)
            # Try to get bbox/size of the Cyrillic text
            if hasattr(font, "getbbox"):
                bbox = font.getbbox(text)
            else:
                bbox = font.getsize(text)
            print(f"Font: {os.path.basename(fp)} - Loaded successfully. Bbox: {bbox}")
        except Exception as e:
            print(f"Font: {os.path.basename(fp)} - Error: {e}")
    else:
        print(f"Font: {os.path.basename(fp)} - File not found at {fp}")
