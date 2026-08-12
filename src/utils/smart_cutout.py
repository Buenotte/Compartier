import os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

def smart_cutout(input_path, output_path, bg_type="light"):
    print(f"Processing {input_path} (bg_type={bg_type})...")
    img = Image.open(input_path).convert("RGBA")
    data = np.array(img).astype(float)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    if bg_type == "light":
        # Wikipedia-style (White/Light Gray)
        # We consider pixels with high brightness in all channels as background
        mask = (r > 200) & (g > 200) & (b > 200)
    elif bg_type == "arena":
        # Gladiator Arena (Brown/Dusty)
        # Harder, we'll try a different approach: everything that isn't roughly "person-colored"
        # Since it's a centered portrait, we can also use a center-weighted mask
        # Let's try simple thresholding for now
        mask = (r > 220) & (g > 200) & (b > 180) # Sky/Highlights
    else:
        # Default/Minaev (38, 38, 38)
        mask = (np.abs(r - 38) < 15) & (np.abs(g - 38) < 15) & (np.abs(b - 38) < 15)
        
    # Set background alpha to 0
    data[:,:,3] = np.where(mask, 0, 255).astype(np.uint8)
    
    processed = Image.fromarray(data.astype(np.uint8))
    
    # Smooth edges
    alpha = processed.getchannel("A")
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=1.5))
    processed.putalpha(alpha)
    
    # Save
    processed.save(output_path, "PNG")
    print(f"Saved cutout to {output_path}")

if __name__ == "__main__":
    CUR_ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\520e8a3c-abc5-4e04-821c-27471070b5f8"
    
    # Soros
    soros_in = os.path.join(CUR_ARTIFACT_DIR, "george_soros_portrait_1777201223471.png")
    soros_out = os.path.join(CUR_ARTIFACT_DIR, "soros_perfect.png")
    smart_cutout(soros_in, soros_out, bg_type="light")
    
    # Gladiator Trump
    trump_in = os.path.join(CUR_ARTIFACT_DIR, "media__1777201646759.png")
    trump_out = os.path.join(CUR_ARTIFACT_DIR, "trump_gladiator_perfect.png")
    # Gladiator image has a complex background, might be better to keep it atmospheric
    # But I'll try a soft cutout. Actually, for the "collage" effect, it's better if it's a cutout.
    smart_cutout(trump_in, trump_out, bg_type="arena")
