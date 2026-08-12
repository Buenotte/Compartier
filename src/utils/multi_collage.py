import os
import numpy as np
from PIL import Image, ImageEnhance, ImageOps

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

# Using the original World Crisis BG (it has jets and world map)
BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG1_PATH = os.path.join(DATA_DIR, "trump_perfect.png")
# Using Silhouette for the second person (mirrored to face Trump)
FG2_PATH = os.path.join(DATA_DIR, "trump_silhouette.png") 

OUT_PATH = os.path.join(ARTIFACT_DIR, "war_collage_jets_preview.jpg")

def create_war_collage():
    print("Step 1: Loading assets...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    fg1 = Image.open(FG1_PATH).convert("RGBA")
    
    # Process second person (Silhouette flipped)
    fg2 = Image.open(FG2_PATH).convert("RGBA")
    fg2 = ImageOps.mirror(fg2)
    
    # Step 2: Scale
    s1 = (bg.height * 0.95) / fg1.height
    fg1 = fg1.resize((int(fg1.width * s1), int(fg1.height * s1)), Image.Resampling.LANCZOS)
    
    s2 = (bg.height * 0.85) / fg2.height
    fg2 = fg2.resize((int(fg2.width * s2), int(fg2.height * s2)), Image.Resampling.LANCZOS)
    
    # Step 3: Layering
    collage = bg.copy()
    
    # Person 2 (Left side, background)
    collage.paste(fg2, (50, bg.height - fg2.height), fg2)
    
    # Person 1 (Right side, foreground)
    collage.paste(fg1, (bg.width - fg1.width - 50, bg.height - fg1.height), fg1)
    
    # Step 4: Final filter (Minaev dramatic look)
    enhancer = ImageEnhance.Contrast(collage)
    collage = enhancer.enhance(1.2)
    
    # Step 5: Save
    collage.save(OUT_PATH, "JPEG", quality=95)
    print(f"War collage saved: {OUT_PATH}")

if __name__ == "__main__":
    create_war_collage()
