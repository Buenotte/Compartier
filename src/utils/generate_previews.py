import os
import numpy as np
from PIL import Image

ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = r"C:\Projekte\Compartier\data"

FG_PATH = os.path.join(DATA_DIR, "trump_perfect.png")
# Using the NEW NYC Finance BG
BG_PATH = os.path.join(ARTIFACT_DIR, "bg_trump_nyc_finance_docu_1777199392697.png")

OUT_PATH = os.path.join(ARTIFACT_DIR, "trump_preview_nyc.jpg")

def generate_preview():
    print(f"Loading FG: {FG_PATH}")
    fg = Image.open(FG_PATH).convert("RGBA")
    
    print(f"Loading BG: {BG_PATH}")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    
    scale = (bg.height * 0.95) / fg.height
    new_size = (int(fg.width * scale), int(fg.height * scale))
    fg = fg.resize(new_size, Image.Resampling.LANCZOS)
    
    bg.paste(fg, ((bg.width - fg.width)//2, bg.height - fg.height), fg)
    bg.save(OUT_PATH, "JPEG", quality=95)
    print(f"Saved NYC-style preview: {OUT_PATH}")

if __name__ == "__main__":
    generate_preview()
