import os
import numpy as np
from PIL import Image, ImageFilter, ImageOps

DATA_DIR = r"C:\Projekte\Compartier\data"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"

FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")
OUT_PATH = os.path.join(DATA_DIR, "trump_perfect.png")
PREVIEW_OUT = os.path.join(ARTIFACT_DIR, "trump_perfect_preview.png")

def create_perfect_cutout():
    print(f"Loading {FG_PATH}...")
    img = Image.open(FG_PATH).convert("RGBA")
    
    # NEW: Crop to top 60% (Head & Shoulders) to remove money/hands
    w, h = img.size
    img = img.crop((0, 0, w, int(h * 0.65)))
    
    data = np.array(img)
    
    # Target color: (38, 38, 38)
    r, g, b = data[:,:,0], data[:,:,1], data[:,:,2]
    
    # Multi-threshold to catch anti-aliased edges
    # We create a mask where 1.0 = subject, 0.0 = background
    bg_color = np.array([38, 38, 38])
    diff = np.sqrt(np.sum((data[:,:,:3] - bg_color)**2, axis=2))
    
    # Soft thresholding
    low_thresh = 10
    high_thresh = 25
    mask = np.clip((diff - low_thresh) / (high_thresh - low_thresh), 0, 1)
    
    # Apply mask to alpha
    data[:,:,3] = (mask * 255).astype(np.uint8)
    
    # Create the image
    perfect = Image.fromarray(data)
    
    # Edge refining: apply a very slight blur/erosion to the alpha channel
    alpha = perfect.getchannel("A")
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.5))
    perfect.putalpha(alpha)
    
    # Save realistic cutout
    perfect.save(OUT_PATH, "PNG")
    perfect.save(PREVIEW_OUT, "PNG")
    
    # NEW: Create Silhouette version
    silhouette = Image.new("RGBA", perfect.size, (0, 0, 0, 0))
    # Fill subject with black
    subject_only = perfect.getchannel("A")
    black_fill = Image.new("RGBA", perfect.size, (0, 0, 0, 255))
    silhouette.paste(black_fill, (0, 0), subject_only)
    
    # Optional: Add white outline (contour)
    outline = subject_only.filter(ImageFilter.MaxFilter(3))
    contour = Image.new("RGBA", perfect.size, (255, 255, 255, 255))
    final_sil = Image.new("RGBA", perfect.size, (0, 0, 0, 0))
    final_sil.paste(contour, (0, 0), outline)
    final_sil.paste(silhouette, (0, 0), silhouette)
    
    SIL_PATH = os.path.join(DATA_DIR, "trump_silhouette.png")
    SIL_PREVIEW = os.path.join(ARTIFACT_DIR, "trump_silhouette_preview.png")
    final_sil.save(SIL_PATH, "PNG")
    final_sil.save(SIL_PREVIEW, "PNG")
    
    print(f"Silhouette saved to {SIL_PATH}")

if __name__ == "__main__":
    create_perfect_cutout()
