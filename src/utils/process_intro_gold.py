import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip, ColorClip
from moviepy.config import change_settings

# ImageMagick Konfiguration
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

# Pillow Patch
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS

SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = os.path.dirname(SRC_DIR)

def create_golden_text(text, fontsize, font_path):
    """
    Erstellt einen metallischen Gold-Look mit Glow und Sparkles.
    """
    try:
        font = ImageFont.truetype(font_path, fontsize)
    except:
        font = ImageFont.load_default()
        
    bbox = font.getbbox(text)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    
    padding = fontsize // 2
    canvas_w, canvas_h = w + padding*2, h + padding*2
    
    # 1. Background Layers (Glow & Shadow)
    img = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    
    # Schatten (Tiefschwarz, versetzt)
    draw.text((padding - bbox[0] + 6, padding - bbox[1] + 6), text, font=font, fill=(0, 0, 0, 220))
    img = img.filter(ImageFilter.GaussianBlur(radius=4))
    
    # Warm Golden Glow
    glow_warm = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_warm = ImageDraw.Draw(glow_warm)
    draw_warm.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(255, 180, 50, 150))
    glow_warm = glow_warm.filter(ImageFilter.GaussianBlur(radius=10))
    
    # Tight Inner Glow (Bright)
    glow_tight = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_tight = ImageDraw.Draw(glow_tight)
    draw_tight.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(255, 240, 200, 200))
    glow_tight = glow_tight.filter(ImageFilter.GaussianBlur(radius=3))
    
    # 2. Main Text with Gradient (Gold/Bronze)
    text_mask = Image.new("L", (canvas_w, canvas_h), 0)
    draw_mask = ImageDraw.Draw(text_mask)
    draw_mask.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=255)
    
    gradient = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_grad = ImageDraw.Draw(gradient)
    
    # Vertikaler Gold-Verlauf
    for y in range(canvas_h):
        # Ratio von 0.0 bis 1.0 innerhalb der Texthöhe
        rel_y = (y - padding) / h if h > 0 else 0
        if 0 <= rel_y <= 1:
            # Gold-Farben: Champagner (Helle Mitte) -> Bronze (Unten)
            if rel_y < 0.5: # Oben: Bronze zu Champagner
                r = int(180 + (255-180)*rel_y*2)
                g = int(130 + (220-130)*rel_y*2)
                b = int(50 + (150-50)*rel_y*2)
            else: # Unten: Champagner zu Dunkelgold
                r = int(255 - (255-200)*(rel_y-0.5)*2)
                g = int(220 - (220-150)*(rel_y-0.5)*2)
                b = int(150 - (150-50)*(rel_y-0.5)*2)
            draw_grad.line([(0, y), (canvas_w, y)], fill=(r, g, b, 255))
            
    # Maske anwenden
    gradient.putalpha(text_mask)
    
    # 3. Sparkles hinzufügen
    sparkle_img = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_spark = ImageDraw.Draw(sparkle_img)
    # Nur dort Sparkles wo Text ist
    text_pixels = np.array(text_mask)
    valid_coords = np.argwhere(text_pixels > 200)
    if len(valid_coords) > 0:
        for _ in range(15):
            y, x = random.choice(valid_coords)
            # Kleines Kreuz als Stern
            size = random.randint(3, 7)
            draw_spark.line([(x-size, y), (x+size, y)], fill=(255,255,255,200), width=1)
            draw_spark.line([(x, y-size), (x, y+size)], fill=(255,255,255,200), width=1)
    
    sparkle_img = sparkle_img.filter(ImageFilter.GaussianBlur(radius=0.5))
            
    # Alles kombinieren
    final = Image.alpha_composite(img, glow_warm)
    final = Image.alpha_composite(final, glow_tight)
    final = Image.alpha_composite(final, gradient)
    final = Image.alpha_composite(final, sparkle_img)
    
    return np.array(final)

def process_intro_gold():
    input_path = os.path.join(BASE_DIR, "assets", "intro", "intro.mp4")
    output_path = os.path.join(BASE_DIR, "assets", "intro", "intro_gold.mp4")
    
    clip = VideoFileClip(input_path)
    dur = clip.duration
    
    font_bold = r"C:\Windows\Fonts\arialbd.ttf"
    font_regular = r"C:\Windows\Fonts\arial.ttf"
    
    # 1. COMPARTIER in Gold
    logo_arr = create_golden_text("COMPARTIER", 150, font_bold)
    logo_clip = ImageClip(logo_arr)
    
    logo_clip = (logo_clip
                 .set_start(1.2)
                 .set_duration(dur - 1.2)
                 .set_position(('center', 'center'))
                 .crossfadein(1.0)
                 .resize(lambda t: 1.0 + 0.03 * t) # Sehr subtiler Zoom
                 .set_opacity(0.98))
    
    # 2. Slogan in Weiß mit Gold-Glow
    slogan_arr = create_premium_text_simple("Разделяя перспективы", 60, font_regular, glow_color=(255, 200, 100))
    slogan_clip = ImageClip(slogan_arr)
    
    slogan_clip = (slogan_clip
                   .set_start(1.8)
                   .set_duration(dur - 1.8)
                   .set_position(('center', clip.h/2 + 130))
                   .crossfadein(1.2)
                   .set_opacity(0.9))
    
    # 3. Goldener Flash (statt weiß)
    flash = ColorClip(size=clip.size, color=(255, 200, 50)).set_start(1.2).set_duration(0.5).set_opacity(0.12).crossfadeout(0.4)

    # Zusammenbau
    final = CompositeVideoClip([clip, flash, logo_clip, slogan_clip]).set_duration(dur)
    final = final.fadeout(1.0)
    
    print("Rendere GOLDENER LOOK...")
    final.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=clip.fps)
    print(f"Fertig: {output_path}")

def create_premium_text_simple(text, fontsize, font_path, glow_color=(255, 255, 255)):
    # Hilfsfunktion für den Slogan
    try: font = ImageFont.truetype(font_path, fontsize)
    except: font = ImageFont.load_default()
    bbox = font.getbbox(text)
    w, h = bbox[2]-bbox[0], bbox[3]-bbox[1]
    pad = fontsize // 2
    img = Image.new("RGBA", (w+pad*2, h+pad*2), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    draw.text((pad-bbox[0], pad-bbox[1]), text, font=font, fill=(*glow_color, 150))
    img = img.filter(ImageFilter.GaussianBlur(radius=5))
    txt = Image.new("RGBA", (w+pad*2, h+pad*2), (0,0,0,0))
    draw_t = ImageDraw.Draw(txt)
    draw_t.text((pad-bbox[0], pad-bbox[1]), text, font=font, fill=(255,255,255,255))
    return np.array(Image.alpha_composite(img, txt))

if __name__ == "__main__":
    process_intro_gold()
