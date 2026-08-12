import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
CUR_ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\520e8a3c-abc5-4e04-821c-27471070b5f8"
OLD_ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(OLD_ARTIFACT_DIR, "bg_documentary_collage_trump_1777199327795.png")
TRUMP_PATH = os.path.join(OLD_ARTIFACT_DIR, "trump_perfect_preview.png")
SOROS_PATH = os.path.join(CUR_ARTIFACT_DIR, "george_soros_portrait_1777201223471.png")
SIL_PATH = os.path.join(OLD_ARTIFACT_DIR, "trump_silhouette_preview.png")

OUT_PATH = os.path.join(CUR_ARTIFACT_DIR, "final_thumbnail_collage.jpg")

def process_soros(path):
    print(f"Processing Soros from {path}...")
    img = Image.open(path).convert("RGBA")
    
    # Simple cutout based on light background (Wikipedia)
    # We'll use a threshold on the average color
    data = np.array(img)
    r, g, b = data[:,:,0], data[:,:,1], data[:,:,2]
    
    # White/Light background threshold
    mask = (r < 230) | (g < 230) | (b < 230)
    data[:,:,3] = np.where(mask, 255, 0).astype(np.uint8)
    
    processed = Image.fromarray(data)
    # Smooth edges
    alpha = processed.getchannel("A")
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=1.5))
    processed.putalpha(alpha)
    
    # Crop to subject (approximate)
    return processed.crop((0, 0, img.width, int(img.height * 0.9)))

def create_final_collage():
    print("Step 1: Loading assets...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    trump = Image.open(TRUMP_PATH).convert("RGBA")
    soros = process_soros(SOROS_PATH)
    sil = Image.open(SIL_PATH).convert("RGBA")
    
    # 1. Scale assets
    s_t = (bg.height * 0.90) / trump.height
    trump = trump.resize((int(trump.width * s_t), int(trump.height * s_t)), Image.Resampling.LANCZOS)
    
    s_s = (bg.height * 0.85) / soros.height
    soros = soros.resize((int(soros.width * s_s), int(soros.height * s_s)), Image.Resampling.LANCZOS)
    
    s_sil = (bg.height * 0.85) / sil.height
    sil = sil.resize((int(sil.width * s_sil), int(sil.height * s_sil)), Image.Resampling.LANCZOS)
    
    # 2. Create Mystery Man (Center)
    mystery = sil.copy()
    enhancer = ImageEnhance.Brightness(mystery)
    mystery = enhancer.enhance(0.4) # Darker
    
    # Draw Mystery Mask (Paper + Question Mark)
    draw_mys = ImageDraw.Draw(mystery)
    cx, cy = mystery.width//2, 120
    points = []
    for i in range(0, 360, 30):
        r = 70 + np.random.randint(-15, 15)
        angle = np.deg2rad(i)
        points.append((cx + r * np.cos(angle), cy + r * np.sin(angle)))
    
    draw_mys.polygon(points, fill=(245, 245, 245, 255), outline=(220, 220, 220, 255))
    
    try:
        font = ImageFont.truetype("arialbd.ttf", 100)
        draw_mys.text((cx - 30, cy - 60), "?", fill=(255, 0, 0, 255), font=font)
    except:
        draw_mys.text((cx - 20, cy - 50), "?", fill=(255, 0, 0, 255))

    # 3. Compositing
    collage = bg.copy()
    
    # Left: Soros
    collage.paste(soros, (30, bg.height - soros.height - 20), soros)
    
    # Center: Mystery
    collage.paste(mystery, (420, bg.height - mystery.height), mystery)
    
    # Right: Trump
    collage.paste(trump, (bg.width - trump.width - 20, bg.height - trump.height), trump)
    
    # 4. Text Overlay "КТО УПРАВЛЯЕТ МИРОМ?"
    draw = ImageDraw.Draw(collage)
    try:
        font = ImageFont.truetype("arialbd.ttf", 85)
        text = "КТО УПРАВЛЯЕТ МИРОМ?"
        w_text = draw.textlength(text, font=font)
        # Shadow
        draw.text(((bg.width - w_text)//2 + 4, 454), text, fill="black", font=font)
        draw.text(((bg.width - w_text)//2, 450), text, fill="white", font=font)
    except:
        draw.text((350, 450), "KTO UPRAVLJAET MIROM?", fill="white")
    
    # 5. Minaev LIVE Logo (Top Left)
    try:
        # Simple placeholder for logo
        draw.rectangle([20, 20, 200, 80], outline="white", width=3)
        small_font = ImageFont.truetype("arialbd.ttf", 20)
        draw.text((30, 40), "МИНАЕВ LIVE", fill="white", font=small_font)
    except:
        pass

    # 6. Final Toning
    enhancer = ImageEnhance.Contrast(collage)
    collage = enhancer.enhance(1.2)
    enhancer = ImageEnhance.Brightness(collage)
    collage = enhancer.enhance(0.95)
    
    collage.save(OUT_PATH, "JPEG", quality=95)
    print(f"Final thumbnail collage saved: {OUT_PATH}")

if __name__ == "__main__":
    create_final_collage()
