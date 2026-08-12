import os
from PIL import Image

# Absolute paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")
DEBUG_OUT = os.path.join(DATA_DIR, "debug_trump.jpg")

def debug_composite():
    print("Loading FG & BG...")
    fg = Image.open(FG_PATH).convert("RGB")
    bg = Image.open(BG_PATH).convert("RGB")
    
    # Scale FG to 50% of BG height to be safe
    scale = (bg.height * 0.5) / fg.height
    fg = fg.resize((int(fg.width * scale), int(fg.height * scale)), Image.Resampling.LANCZOS)
    
    # Simple paste (NO MASK)
    bg.paste(fg, (100, 100))
    
    bg.save(DEBUG_OUT, "JPEG")
    print(f"Debug image saved: {DEBUG_OUT}")

if __name__ == "__main__":
    debug_composite()
