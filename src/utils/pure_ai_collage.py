import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# Paths
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"

# ONLY KI-GENERATED ASSETS
BG_PATH = os.path.join(ARTIFACT_DIR, "bg_documentary_collage_trump_1777199327795.png")
PERSON_1 = os.path.join(ARTIFACT_DIR, "trump_heroic_uniform_minaev_style_1777199490102.png")
PERSON_2 = os.path.join(ARTIFACT_DIR, "personage_business_lady_1777196427921.png")
PERSON_3 = os.path.join(ARTIFACT_DIR, "personage_young_businessman_1777196440434.png")

OUT_PATH = os.path.join(ARTIFACT_DIR, "pure_ai_collage_preview.jpg")

def create_pure_ai_collage():
    print("Loading AI assets...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    
    p1 = Image.open(PERSON_1).convert("RGBA")
    p2 = Image.open(PERSON_2).convert("RGBA")
    p3 = Image.open(PERSON_3).convert("RGBA")
    
    # Scale
    s1 = (bg.height * 0.95) / p1.height
    p1 = p1.resize((int(p1.width * s1), int(p1.height * s1)), Image.Resampling.LANCZOS)
    
    s2 = (bg.height * 0.85) / p2.height
    p2 = p2.resize((int(p2.width * s2), int(p2.height * s2)), Image.Resampling.LANCZOS)
    
    s3 = (bg.height * 0.85) / p3.height
    p3 = p3.resize((int(p3.width * s3), int(p3.height * s3)), Image.Resampling.LANCZOS)
    
    # Layering
    collage = bg.copy()
    
    # Left: Business Lady
    collage.paste(p2, (50, bg.height - p2.height), p2)
    
    # Right: Young Businessman
    collage.paste(p3, (bg.width - p3.width - 50, bg.height - p3.height), p3)
    
    # Center: Uniform Hero (P1)
    # We place him last so he is on top
    collage.paste(p1, ((bg.width - p1.width)//2, bg.height - p1.height), p1)
    
    # Dramatic Filter
    enhancer = ImageEnhance.Contrast(collage)
    collage = enhancer.enhance(1.4)
    
    # Add Text
    draw = ImageDraw.Draw(collage)
    try:
        font = ImageFont.truetype("arialbd.ttf", 60)
        text = "THE NEW WORLD ORDER"
        w_t = draw.textlength(text, font=font)
        draw.text(((bg.width-w_t)//2, 480), text, fill="white", font=font, stroke_width=2, stroke_fill="black")
    except:
        draw.text((400, 480), "THE NEW WORLD ORDER", fill="white")

    collage.save(OUT_PATH, "JPEG", quality=95)
    print(f"Pure AI collage saved: {OUT_PATH}")

if __name__ == "__main__":
    create_pure_ai_collage()
