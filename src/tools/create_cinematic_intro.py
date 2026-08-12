import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import ImageClip, CompositeVideoClip, ColorClip, AudioFileClip
from moviepy.config import change_settings

# ImageMagick configuration (adjust path if needed)
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

def create_gold_text(text, fontsize, font_path):
    """
    Creates a premium gold text with enhanced visibility using strong shadows and glow.
    """
    try:
        font = ImageFont.truetype(font_path, fontsize)
    except:
        font = ImageFont.load_default()
        
    bbox = font.getbbox(text)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    
    padding = fontsize // 1
    canvas_w, canvas_h = w + padding*2, h + padding*2
    
    img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 1. Strong Black Outline/Shadow (Multiple offsets for thickness)
    shadow_color = (0, 0, 0, 255)
    for offset in range(1, 8):
        for dx, dy in [(-1,-1), (1,1), (-1,1), (1,-1), (0,1), (1,0), (0,-1), (-1,0)]:
            draw.text((padding - bbox[0] + dx*offset, padding - bbox[1] + dy*offset), text, font=font, fill=shadow_color)
    
    img = img.filter(ImageFilter.GaussianBlur(radius=4))
    
    # 2. Golden Glow
    glow_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw_glow = ImageDraw.Draw(glow_layer)
    # Intense gold glow
    glow_color = (255, 191, 0, 220) 
    draw_glow.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=glow_color)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=10))
    
    img = Image.alpha_composite(img, glow_layer)
    
    # 3. Main Gold Text
    text_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw_text = ImageDraw.Draw(text_layer)
    # Bright Gold
    draw_text.text((padding - bbox[0], padding - bbox[1]), text, font=font, fill=(255, 223, 0, 255)) 
    
    # Shine highlight
    highlight_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw_highlight = ImageDraw.Draw(highlight_layer)
    draw_highlight.text((padding - bbox[0], padding - bbox[1] - 2), text, font=font, fill=(255, 255, 255, 150))
    
    text_layer = Image.alpha_composite(text_layer, highlight_layer)
    final_img = Image.alpha_composite(img, text_layer)
    
    return np.array(final_img)


def generate_intro():
    source_img_path = r"C:\Users\Administrador\Pictures\Screenshots\trump_imp.png"
    output_path = r"C:\Projekte\Compartier\assets\intro\intro_hurricane_V4.mp4"
    duration = 8.0 
    canvas_size = (1080, 1920) 
    
    if not os.path.exists(source_img_path):
        print(f"Error: Source image not found at {source_img_path}")
        return

    # 1. Background
    # Prepare background image
    pil_bg = Image.open(source_img_path).convert("RGB")
    pil_bg = pil_bg.resize((1080, int(1080 * pil_bg.height / pil_bg.width)), Image.Resampling.LANCZOS)
    
    # We'll create a canvas and paste the image in center
    canvas = Image.new("RGB", (1080, 1920), (0, 0, 0))
    bg_y = (1920 - pil_bg.height) // 2
    canvas.paste(pil_bg, (0, bg_y))
    
    # Create the background clip with simpler Ken Burns
    bg_clip = ImageClip(np.array(canvas)).set_duration(duration)
    bg_clip = bg_clip.resize(lambda t: 1.0 + 0.04 * t) 
    bg_clip = bg_clip.set_position(('center', 'center'))

    # 2. Text
    text_str = "В центре золотого\nурагана:\nХроника человека-\nгромоотвода"
    font_path = r"C:\Windows\Fonts\arialbd.ttf"
    
    text_arr = create_gold_text(text_str, 120, font_path) # Slightly smaller but clear
    text_clip = ImageClip(text_arr).set_duration(duration - 0.5).set_start(0.5)
    
    # Force top layer and center
    text_clip = text_clip.set_position(('center', 'center')).set_opacity(1.0)
    
    # 3. Dramatic Impact (Simple White Flashes)
    flash = ColorClip(size=canvas_size, color=(255,255,255)).set_start(0.5).set_duration(0.2).set_opacity(0.4).crossfadeout(0.2)
    
    # Audio fallback
    audio_path = r"C:\Projekte\Compartier\assets\music\omega_scott_buckley.webm"
    if not os.path.exists(audio_path):
        music_dir = r"C:\Projekte\Compartier\assets\music"
        if os.path.exists(music_dir):
            # Check for multiple extensions
            files = [f for f in os.listdir(music_dir) if f.endswith(('.mp3', '.webm', '.wav'))]
            if files: audio_path = os.path.join(music_dir, files[0])
            else: audio_path = None
        else: audio_path = None

    # Assembly - Clear order: Background -> Flash -> Text
    final_video = CompositeVideoClip([bg_clip, flash, text_clip], size=canvas_size).set_duration(duration)
    final_video = final_video.fadeout(1.0)
    
    if audio_path and os.path.exists(audio_path):
        print(f"Using audio: {audio_path}")
        audio = AudioFileClip(audio_path).subclip(0, duration)
        final_video = final_video.set_audio(audio)
    
    print(f"Rendering intro to {output_path}...")
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=30)
    print("Done!")

if __name__ == "__main__":
    generate_intro()
