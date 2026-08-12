import os
from PIL import Image, ImageDraw
from moviepy.editor import ImageClip, ColorClip, CompositeVideoClip

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")
OUT_VID = os.path.join(DATA_DIR, "trump_ken_burns_v2.mp4")

def create_animation():
    print("Processing images...")
    # 1. Process FG (remove background)
    fg_img = Image.open(FG_PATH).convert("RGBA")
    mask = Image.new("L", fg_img.size, 0)
    # Floodfill to remove background
    ImageDraw.floodfill(mask, (0, 0), 255, thresh=15)
    
    fg_data = fg_img.getdata()
    mask_data = mask.getdata()
    new_data = []
    for i in range(len(fg_data)):
        if mask_data[i] == 255: new_data.append((0, 0, 0, 0))
        else: new_data.append(fg_data[i])
    
    fg_proc = Image.new("RGBA", fg_img.size)
    fg_proc.putdata(new_data)
    
    # 2. Load BG
    bg_img = Image.open(BG_PATH).convert("RGB")
    bg_w, bg_h = bg_img.size
    
    # Scale FG
    scale = (bg_h * 0.9) / fg_proc.height
    new_size = (int(fg_proc.width * scale), int(fg_proc.height * scale))
    fg_proc = fg_proc.resize(new_size, Image.Resampling.LANCZOS)
    
    # 3. Create MoviePy Clips
    # Use ImageClip from the Pillow images directly
    import numpy as np
    bg_clip = ImageClip(np.array(bg_img)).set_duration(5)
    fg_clip = ImageClip(np.array(fg_proc), ismask=False).set_duration(5)
    
    # Position FG
    fg_clip = fg_clip.set_position(("center", "bottom"))
    
    # Combine
    main_clip = CompositeVideoClip([bg_clip, fg_clip], size=(bg_w, bg_h))
    
    # 4. Apply Animation (Robust Zoom)
    # Instead of complex lambda, we use a simple resize over time
    # Final resolution 1280x720 is standard
    main_clip = main_clip.resize(height=720) # Normalize size
    
    # Ken Burns Zoom-In (Slow scaling)
    def anim_zoom(t):
        return 1.0 + 0.1 * (t / 5.0) # 1.0 to 1.1 zoom over 5s
    
    final_animated = main_clip.resize(anim_zoom)
    
    # Crop back to center if zoom exceeds bounds? 
    # CompositeVideoClip usually handles this, but let's be safe
    final_animated = final_animated.crop(x_center=final_animated.w/2, y_center=final_animated.h/2, width=1280, height=720)
    
    print(f"Writing video to {OUT_VID}...")
    final_animated.write_videofile(OUT_VID, fps=24, codec="libx264", audio=False, preset="ultrafast")
    print("Done!")

if __name__ == "__main__":
    create_animation()
