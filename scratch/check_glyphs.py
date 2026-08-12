from PIL import ImageFont

font_path = r"C:\Projekte\Compartier\assets\fonts\propaganda\PROPAGAN.ttf"
font = ImageFont.truetype(font_path, 60)

chars = ["П", "р", "о", "д", "a"]
for i, c in enumerate(chars):
    mask = font.getmask(c)
    bbox = mask.getbbox()
    is_cyrillic = i < 4
    print(f"Char index {i} (Cyrillic={is_cyrillic}): bbox={bbox}")
