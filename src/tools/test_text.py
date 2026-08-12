import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_gold_text_debug(text, fontsize, font_path):
    try:
        font = ImageFont.truetype(font_path, fontsize)
    except:
        font = ImageFont.load_default()
        
    bbox = font.getbbox(text)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    padding = fontsize
    canvas_w, canvas_h = w + padding*2, h + padding*2
    
    img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 1. Simple red for visibility test
    draw.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(255, 0, 0, 255))
    
    # Save as PNG
    output = r"C:\Projekte\Compartier\assets\intro\text_visibility_test.png"
    img.save(output)
    print(f"Test image saved: {output}")
    print(f"Size: {img.size}")

if __name__ == "__main__":
    create_gold_text_debug("TEST TITLE", 130, r"C:\Windows\Fonts\arialbd.ttf")
