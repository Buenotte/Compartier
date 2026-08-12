import os
from PIL import Image, ImageDraw, ImageFilter
from moviepy.editor import ImageClip, vfx

# Paths
BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")
TEMP_COMPOSITE = os.path.join(DATA_DIR, "temp_composite.jpg")
OUT_VID = os.path.join(DATA_DIR, "trump_foto.mp4") # Renamed as requested

def create_rock_solid_animation():
    print("Step 1: Creating a high-quality flattened RGB composite...")
    # Load and process FG
    fg = Image.open(FG_PATH).convert("RGBA")
    mask = Image.new("L", fg.size, 0)
    ImageDraw.floodfill(mask, (0, 0), 255, thresh=15)
    
    # Process FG transparency
    fg_data = fg.getdata()
    mask_data = mask.getdata()
    new_fg_data = []
    for i in range(len(fg_data)):
        if mask_data[i] == 255: new_fg_data.append((0, 0, 0, 0))
        else: new_fg_data.append(fg_data[i])
    fg.putdata(new_fg_data)
    
    # Load BG and composite
    bg = Image.open(BG_PATH).convert("RGB")
    bg = bg.resize((1280, 720), Image.Resampling.LANCZOS)
    
    # Scale FG to fit
    scale = (bg.height * 0.95) / fg.height
    new_fg_size = (int(fg.width * scale), int(fg.height * scale))
    fg = fg.resize(new_fg_size, Image.Resampling.LANCZOS)
    
    # Paste FG on BG
    bg.paste(fg, ((bg.width - fg.width)//2, bg.height - fg.height), fg)
    
    # Save as standard JPEG (no alpha, high compatibility)
    bg.save(TEMP_COMPOSITE, "JPEG", quality=95)
    print(f"Saved temp composite to {TEMP_COMPOSITE}")
    
    print("Step 2: Animating the static image...")
    # Load the static image into MoviePy
    clip = ImageClip(TEMP_COMPOSITE).set_duration(5)
    
    # Simple zoom-in effect (1.0 to 1.1)
    def effect_zoom(t):
        return 1.0 + 0.1 * (t / 5.0)
        
    animated = clip.resize(effect_zoom)
    # Ensure it stays at 1280x720
    animated = animated.crop(x_center=animated.w/2, y_center=animated.h/2, width=1280, height=720)
    
    print(f"Rendering final video to {OUT_VID}...")
    animated.write_videofile(
        OUT_VID, 
        fps=24, 
        codec="libx264", 
        audio=False, 
        preset="medium", 
        ffmpeg_params=["-pix_fmt", "yuv420p"] # Force standard color space
    )
    
    # Cleanup temp image
    if os.path.exists(TEMP_COMPOSITE):
        os.remove(TEMP_COMPOSITE)
        
    print("SUCCESS: Video created as trump_foto.mp4")

if __name__ == "__main__":
    create_rock_solid_animation()
