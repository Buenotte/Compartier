import os
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (1200, 600), (30, 30, 30))
draw = ImageDraw.Draw(img)

text_latin = "Google Techno-Thriller"
text_cyrillic = "Алгоритм Контроля"

fonts = {
    "Buran USSR": r"C:\Projekte\Compartier\assets\fonts\buran_ussr\Buran USSR.ttf",
    "Propagand": r"C:\Projekte\Compartier\assets\fonts\propaganda\PROPAGAN.ttf",
    "Bad Grunge": r"C:\Projekte\Compartier\scratch\BAD GRUNGE.ttf",
    "Blood Victim": r"C:\Projekte\Compartier\scratch\Blood Victim Zombie.ttf",
    "Impact (System)": r"C:\Windows\Fonts\impact.ttf",
    "Arial Bold (System)": r"C:\Windows\Fonts\arialbd.ttf"
}

y = 20
for name, fp in fonts.items():
    if os.path.exists(fp):
        try:
            font = ImageFont.truetype(fp, 28)
            draw.text((20, y), f"{name}: {text_latin} - {text_cyrillic}", fill=(220, 30, 30), font=font)
        except Exception as e:
            draw.text((20, y), f"{name} Error: {e}", fill=(255, 255, 255))
    else:
        draw.text((20, y), f"{name} not found", fill=(255, 255, 255))
    y += 80

img.save(r"C:\Projekte\Compartier\scratch\font_test_render.png")
print("Font test render saved.")
