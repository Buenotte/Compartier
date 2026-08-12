import os
from PIL import Image
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS
import numpy as np
from PIL import ImageDraw, ImageFont, ImageFilter
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip, ColorClip
from moviepy.config import change_settings

# ImageMagick Konfiguration
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

def create_premium_text(text, fontsize, font_path, color=(255, 255, 255), shadow_color=(0, 0, 0), glow_color=(255, 255, 255)):
    """
    Erstellt Text mit Glow UND Schatten für maximale Sichtbarkeit.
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
    
    img = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    
    # 1. Schatten (leicht versetzt, schwarz)
    draw.text((padding - bbox[0] + 4, padding - bbox[1] + 4), text, font=font, fill=(*shadow_color, 200))
    img = img.filter(ImageFilter.GaussianBlur(radius=3)) # Schatten weich machen
    
    # 2. Glow (weißer Schein)
    glow_layer = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_glow = ImageDraw.Draw(glow_layer)
    draw_glow.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(*glow_color, 180))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=6))
    
    # Ebenen verbinden
    img = Image.alpha_composite(img, glow_layer)
    
    # 3. Haupttext (Reinweiß)
    text_layer = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    draw_text = ImageDraw.Draw(text_layer)
    draw_text.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(*color, 255))
    
    final_img = Image.alpha_composite(img, text_layer)
    return np.array(final_img)

def process_intro_premium():
    input_path = r"C:\Projekte\Compartier\intro\intro.mp4"
    output_path = r"C:\Projekte\Compartier\intro\intro_premium.mp4"
    
    clip = VideoFileClip(input_path)
    dur = clip.duration
    
    # Schriftart: Arial Bold für das Hauptlogo (stärker)
    font_bold = r"C:\Windows\Fonts\arialbd.ttf"
    font_regular = r"C:\Windows\Fonts\arial.ttf"
    
    # 1. Haupt-Logo "COMPARTIER" (Mehr Impact durch Großbuchstaben und Größe)
    logo_arr = create_premium_text("COMPARTIER", 160, font_bold)
    logo_clip = ImageClip(logo_arr)
    
    # Animation: Sanftes Einblenden + ganz langsames Zoom-In für Tiefe
    logo_clip = (logo_clip
                 .set_start(1.2)
                 .set_duration(dur - 1.2)
                 .set_position(('center', 'center'))
                 .crossfadein(1.0)
                 .resize(lambda t: 1.0 + 0.05 * t) # 5% Zoom über die Zeit
                 .set_opacity(0.95))
    
    # 2. Slogan "Разделяя перспективы"
    slogan_arr = create_premium_text("Разделяя перспективы", 60, font_regular)
    slogan_clip = ImageClip(slogan_arr)
    
    slogan_clip = (slogan_clip
                   .set_start(1.8)
                   .set_duration(dur - 1.8)
                   .set_position(lambda t: ('center', clip.h/2 + 120 + 2*t)) # Leichtes Driften nach unten
                   .crossfadein(1.0)
                   .set_opacity(0.9))
    
    # 3. Cinematic Flash (Lichtblitz beim Auftauchen)
    flash = ColorClip(size=clip.size, color=(255,255,255)).set_start(1.2).set_duration(0.4).set_opacity(0.2).crossfadeout(0.4)

    # Zusammenbau
    final = CompositeVideoClip([clip, flash, logo_clip, slogan_clip]).set_duration(dur)
    
    # Fade Out
    final = final.fadeout(1.0)
    
    print("Rendere gefixte Premium-Version...")
    final.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=clip.fps)
    print(f"Fertig: {output_path}")

if __name__ == "__main__":
    process_intro_premium()
