import os
import numpy as np
from PIL import Image, ImageFilter

ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = r"C:\Projekte\Compartier\data"

# Sources
FACE_SRC = os.path.join(DATA_DIR, "trump_foto.png")
BODY_SRC = os.path.join(ARTIFACT_DIR, "trump_heroic_uniform_minaev_style_1777199490102.png")
OUT_PATH = os.path.join(ARTIFACT_DIR, "trump_uniform_faceswap.jpg")

def manual_faceswap():
    print("Loading images...")
    face_img = Image.open(FACE_SRC).convert("RGBA")
    body_img = Image.open(BODY_SRC).convert("RGBA")
    
    # 1. Crude crop of the face area from trump_foto
    # Basing on 365x678 size, head is roughly at (80, 50) to (280, 250)
    # We use a soft elliptical mask for the face
    face_w, face_h = face_img.size
    face_crop = face_img.crop((70, 40, 300, 280)) # Extract head area
    
    # 2. Prepare Soft Mask for blending
    mask = Image.new("L", face_crop.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, face_crop.width, face_crop.height), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(10))
    face_crop.putalpha(mask)
    
    # 3. Scale face to fit the body image
    # Body is 1280x720, head in the generation is roughly at center-left
    # This requires manual alignment or estimation
    target_scale = 1.2
    face_final = face_crop.resize((int(face_crop.width * target_scale), int(face_crop.height * target_scale)), Image.Resampling.LANCZOS)
    
    # Position: Experimental alignment
    # In the generation, the head center is around (530, 230)
    pos_x = 510 - (face_final.width // 2)
    pos_y = 210 - (face_final.height // 2)
    
    # 4. Color match (very basic: match mean brightness)
    # TBD if needed
    
    # 5. Composite
    body_img.paste(face_final, (pos_x, pos_y), face_final)
    
    # Save preview
    final_rgb = body_img.convert("RGB")
    final_rgb.save(OUT_PATH, "JPEG", quality=95)
    print(f"Face-swap preview saved: {OUT_PATH}")

if __name__ == "__main__":
    from PIL import ImageDraw # Late import
    manual_faceswap()
