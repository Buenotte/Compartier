import os
import numpy as np
from moviepy.editor import ImageClip, CompositeVideoClip, ColorClip, TextClip
from moviepy.video.fx.all import resize, fadein, fadeout

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
CUR_ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\520e8a3c-abc5-4e04-821c-27471070b5f8"
OLD_ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"

BG_PATH = os.path.join(OLD_ARTIFACT_DIR, "bg_documentary_collage_trump_1777199327795.png")
SOROS_PATH = os.path.join(CUR_ARTIFACT_DIR, "soros_perfect.png")
MYSTERY_PATH = os.path.join(OLD_ARTIFACT_DIR, "trump_silhouette_preview.png")
TRUMP_PATH = os.path.join(CUR_ARTIFACT_DIR, "media__1777201646759.png") # Gladiator Trump

OUTPUT_VIDEO = os.path.join(CUR_ARTIFACT_DIR, "conspiracy_intro_cinematic.mp4")

def ken_burns(clip, duration, scale_start=1.0, scale_end=1.1):
    """Applies a simple zoom-in effect."""
    return clip.resize(lambda t: scale_start + (scale_end - scale_start) * (t / duration))

def create_animated_collage():
    DURATION = 8
    RES = (1280, 720)
    
    print("Loading assets...")
    # 1. Background
    bg = ImageClip(BG_PATH).set_duration(DURATION).resize(RES)
    bg = ken_burns(bg, DURATION, 1.0, 1.05)
    
    # 2. George Soros (Left)
    soros = ImageClip(SOROS_PATH).set_duration(DURATION)
    s_s = (RES[1] * 0.85) / soros.h
    soros = soros.resize(height=int(RES[1] * 0.85))
    soros = soros.set_position((50, RES[1] - soros.h - 20))
    soros = ken_burns(soros, DURATION, 1.0, 1.08).set_start(0.5).crossfadein(1.0)
    
    # 3. Mystery Man (Center)
    # We need to add the question mark if not already in the asset
    # Let's assume we use the silhouetted one
    mystery = ImageClip(MYSTERY_PATH).set_duration(DURATION)
    mystery = mystery.resize(height=int(RES[1] * 0.80))
    mystery = mystery.set_position(("center", "bottom"))
    # Apply a dark tint via color_gradient or similar? 
    # For now, just Ken Burns
    mystery = ken_burns(mystery, DURATION, 1.02, 1.12).set_start(1.0).crossfadein(1.0)
    
    # 4. Gladiator Trump (Right)
    # Since it has a background, we'll give it a soft edge or just place it
    trump = ImageClip(TRUMP_PATH).set_duration(DURATION)
    trump = trump.resize(height=int(RES[1] * 0.95))
    trump = trump.set_position((RES[0] - trump.w - 20, RES[1] - trump.h))
    trump = ken_burns(trump, DURATION, 1.05, 1.0).set_start(1.5).crossfadein(1.5)
    
    # 5. Text "КТО УПРАВЛЯЕТ МИРОМ?" (Rendered via PIL)
    from PIL import Image, ImageDraw, ImageFont
    text_str = "КТО УПРАВЛЯЕТ МИРОМ?"
    font_path = "arialbd.ttf"
    
    # Create text image with alpha
    txt_img = Image.new("RGBA", (1000, 200), (0, 0, 0, 0))
    draw = ImageDraw.Draw(txt_img)
    try:
        font = ImageFont.truetype(font_path, 80)
    except:
        font = ImageFont.load_default()
        
    w_t = draw.textlength(text_str, font=font)
    # Shadow
    draw.text(((1000-w_t)//2 + 5, 55), text_str, fill="black", font=font)
    # Main White Text
    draw.text(((1000-w_t)//2, 50), text_str, fill="white", font=font)
    
    txt_path = os.path.join(CUR_ARTIFACT_DIR, "intro_text.png")
    txt_img.save(txt_path)
    
    text = ImageClip(txt_path).set_duration(DURATION - 3).set_start(3).set_position(('center', 500))
    text = text.resize(lambda t: 1.0 + 0.05 * (t / (DURATION - 3))) # Subtle text zoom
    text = text.crossfadein(1.0).crossfadeout(1.0)

    # 6. Atmosphere / Grain Overlay (Simulated)
    # Just a subtle dark vignette or similar
    vignette = ColorClip(size=RES, color=(0,0,0)).set_duration(DURATION).set_opacity(0.2)

    # Assemble
    final = CompositeVideoClip([bg, soros, mystery, trump, vignette, text], size=RES)
    
    print(f"Rendering to {OUTPUT_VIDEO}...")
    # Using low fps for faster preview
    final.write_videofile(OUTPUT_VIDEO, fps=12, codec="libx264", audio=False)
    print("Done!")

if __name__ == "__main__":
    create_animated_collage()
