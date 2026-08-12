import os
import numpy as np
from PIL import Image, ImageDraw
from moviepy.editor import ImageClip

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")
OUT_VID = os.path.join(DATA_DIR, "trump_final.mp4")

def create_perfect_animation():
    print("Step 1: Color-based background removal (Chroma Key style)...")
    fg = Image.open(FG_PATH).convert("RGBA")
    data = np.array(fg)
    
    # Target color: (38, 38, 38)
    # We remove anything that is very close to this gray
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Threshold: how much difference from (38,38,38) do we allow?
    # Increased tolerance to ensure cleanup
    tolerance = 15
    mask = (np.abs(r - 38) < tolerance) & (np.abs(g - 38) < tolerance) & (np.abs(b - 38) < tolerance)
    
    # Apply mask: set alpha to 0 for background
    data[mask, 3] = 0
    
    fg_clean = Image.fromarray(data)
    
    print("Step 2: Compositing onto World Crisis BG...")
    bg = Image.open(BG_PATH).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    
    # Scale FG
    scale = (bg.height * 0.98) / fg_clean.height
    new_size = (int(fg_clean.width * scale), int(fg_clean.height * scale))
    fg_clean = fg_clean.resize(new_size, Image.Resampling.LANCZOS)
    
    # Create final composite frame
    final_frame = bg.copy()
    pos_x = (bg.width - fg_clean.width) // 2
    pos_y = bg.height - fg_clean.height
    final_frame.paste(fg_clean, (pos_x, pos_y), fg_clean)
    
    # Save temp frame to verify
    TEMP_IMG = os.path.join(DATA_DIR, "temp_v4.jpg")
    final_frame.save(TEMP_IMG, "JPEG", quality=95)
    
    print("Step 3: Rendering Video...")
    clip = ImageClip(TEMP_IMG).set_duration(5)
    def zoom(t):
        return 1.0 + 0.1 * (t / 5.0)
        
    animated = clip.resize(zoom).crop(x_center=1280/2, y_center=720/2, width=1280, height=720)
    
    animated.write_videofile(
        OUT_VID, 
        fps=24, 
        codec="libx264", 
        audio=False, 
        ffmpeg_params=["-pix_fmt", "yuv420p"]
    )
    
    print(f"SUCCESS: {OUT_VID} created.")

if __name__ == "__main__":
    create_perfect_animation()
