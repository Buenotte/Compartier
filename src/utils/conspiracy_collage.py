import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

# Using the more grunge-like collage background
BG_PATH = os.path.join(ARTIFACT_DIR, "bg_documentary_collage_trump_1777199327795.png")
FG_PATH = os.path.join(DATA_DIR, "trump_perfect.png")
SIL_PATH = os.path.join(DATA_DIR, "trump_silhouette.png")

OUT_PATH = os.path.join(ARTIFACT_DIR, "conspiracy_preview.jpg")

def create_mystery_collage():
    print("Step 1: Loading images...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    trump = Image.open(FG_PATH).convert("RGBA")
    sil = Image.open(SIL_PATH).convert("RGBA")
    
    # 1. Prepare Trump (Right)
    s_t = (bg.height * 0.95) / trump.height
    trump = trump.resize((int(trump.width * s_t), int(trump.height * s_t)), Image.Resampling.LANCZOS)
    
    # 2. Prepare Placeholder (Left)
    s_s = (bg.height * 0.90) / sil.height
    sil = sil.resize((int(sil.width * s_s), int(sil.height * s_s)), Image.Resampling.LANCZOS)
    
    # 3. Create Mystery Man (Center)
    # We use a darkened silhouette with a white "torn paper" rectangle on face
    mystery = sil.copy()
    enhancer = ImageEnhance.Brightness(mystery)
    mystery = enhancer.enhance(0.5) # Darker
    
    # Draw "JAGGED TORN PAPER" mask
    draw_mys = ImageDraw.Draw(mystery)
    # Create a random jagged polygon for the paper
    cx, cy = mystery.width//2, 100
    points = []
    for i in range(0, 360, 30):
        r = 60 + np.random.randint(-15, 15)
        angle = np.deg2rad(i)
        points.append((cx + r * np.cos(angle), cy + r * np.sin(angle)))
    
    draw_mys.polygon(points, fill=(240, 240, 240, 255), outline=(200, 200, 200, 255))
    
    # Draw Red Question Mark with GLOW
    try:
        font = ImageFont.truetype("arialbd.ttf", 90)
        text = "?"
        # Subtle glow
        for offset in range(3, 0, -1):
            draw_mys.text((cx - 25, cy - 50), text, fill=(255, 0, 0, 50), font=font, stroke_width=offset, stroke_fill=(255, 0, 0, 100))
        draw_mys.text((cx - 25, cy - 50), text, fill=(255, 0, 0, 255), font=font)
    except:
        draw_mys.text((cx - 25, cy - 50), "?", fill=(255, 0, 0, 255))

    # Step 4: Layering
    collage = bg.copy()
    
    # Left: Shadow figure
    collage.paste(sil, (50, bg.height - sil.height), sil)
    
    # Center: Mystery figure
    collage.paste(mystery, (440, bg.height - mystery.height), mystery)
    
    # Right: Trump
    collage.paste(trump, (bg.width - trump.width - 50, bg.height - trump.height), trump)
    
    # Step 5: Add Text Overlay "КТО УПРАВЛЯЕТ МИРОМ?"
    draw = ImageDraw.Draw(collage)
    try:
        # We use a large bold font
        font = ImageFont.truetype("arialbd.ttf", 80)
        text = "КТО УПРАВЛЯЕТ МИРОМ?" 
        w_text = draw.textlength(text, font=font)
        # Shadow for text
        draw.text(((bg.width - w_text)//2 + 4, 454), text, fill="black", font=font)
        draw.text(((bg.width - w_text)//2, 450), text, fill="white", font=font)
    except:
        draw.text((400, 450), "KTO UPRAVLJAET MIROM?", fill="white")
        
    # Step 6: Final Toning
    enhancer = ImageEnhance.Contrast(collage)
    collage = enhancer.enhance(1.3)
    
    collage.save(OUT_PATH, "JPEG", quality=95)
    print(f"Conspiracy collage saved: {OUT_PATH}")

if __name__ == "__main__":
    create_mystery_collage()
