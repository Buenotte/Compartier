import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

# Paths
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"

# ASSETS
BG_PATH = os.path.join(ARTIFACT_DIR, "bg_documentary_collage_trump_1777199327795.png")
UNIFORM_TRUMP = os.path.join(ARTIFACT_DIR, "trump_uniform_faceswap.jpg")
REAL_TRUMP = os.path.join(ARTIFACT_DIR, "trump_perfect_preview.png")
SIL_PATH = os.path.join(ARTIFACT_DIR, "trump_silhouette_preview.png")

OUT_PATH = os.path.join(ARTIFACT_DIR, "mix_and_match_preview.jpg")

def create_mix_match_collage():
    print("Loading assets...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    
    # 1. Right: Uniform Trump (JPG, need to treat as semi-opaque or just paste)
    u_trump = Image.open(UNIFORM_TRUMP).convert("RGBA")
    # Since it's a JPG composite originally, we need to cut it or just scale it
    # For this demo, we'll use it as a 'framed' element or just scale it
    s_u = (bg.height * 0.90) / u_trump.height
    u_trump = u_trump.resize((int(u_trump.width * s_u), int(u_trump.height * s_u)), Image.Resampling.LANCZOS)
    
    # 2. Left: Real Trump Cutout
    r_trump = Image.open(REAL_TRUMP).convert("RGBA")
    s_r = (bg.height * 0.85) / r_trump.height
    r_trump = r_trump.resize((int(r_trump.width * s_r), int(r_trump.height * s_r)), Image.Resampling.LANCZOS)
    
    # 3. Center: Mystery Man (Generated on the fly from silhouette)
    sil = Image.open(SIL_PATH).convert("RGBA")
    s_s = (bg.height * 0.80) / sil.height
    sil = sil.resize((int(sil.width * s_s), int(sil.height * s_s)), Image.Resampling.LANCZOS)
    mystery = sil.copy()
    enhancer = ImageEnhance.Brightness(mystery)
    mystery = enhancer.enhance(0.4)
    draw_mys = ImageDraw.Draw(mystery)
    cx, cy = mystery.width//2, 80
    points = [(cx-50, cy-40), (cx+45, cy-35), (cx+55, cy+50), (cx-45, cy+60)] # Jagged box
    draw_mys.polygon(points, fill=(240, 240, 240, 255))
    try:
        font = ImageFont.truetype("arialbd.ttf", 70)
        draw_mys.text((cx-15, cy-30), "?", fill=(255, 0, 0, 255), font=font)
    except:
        draw_mys.text((cx-15, cy-30), "?", fill=(255, 0, 0, 255))

    # COLLAGE ASSEMBLY
    collage = bg.copy()
    
    # Left: Real Trump
    collage.paste(r_trump, (50, bg.height - r_trump.height), r_trump)
    
    # Right: Uniform Trump 
    # (Note: u_trump has a background, so we just paste it as a layer or crop it)
    collage.paste(u_trump, (bg.width - u_trump.width - 50, bg.height - u_trump.height))
    
    # Center: Mystery Man
    collage.paste(mystery, (440, bg.height - mystery.height), mystery)
    
    # TEXT
    draw = ImageDraw.Draw(collage)
    try:
        font = ImageFont.truetype("arialbd.ttf", 60)
        text = "THE ULTIMATE ALLIANCE?"
        w_t = draw.textlength(text, font=font)
        draw.text(((bg.width-w_t)//2, 480), text, fill="white", font=font, stroke_width=2, stroke_fill="black")
    except:
        draw.text((400, 480), "THE ULTIMATE ALLIANCE?", fill="white")

    collage.save(OUT_PATH, "JPEG", quality=95)
    print(f"Mix & Match collage saved: {OUT_PATH}")

if __name__ == "__main__":
    create_mix_match_collage()
