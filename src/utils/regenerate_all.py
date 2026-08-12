import os
from PIL import Image, ImageDraw
from moviepy.editor import ImageClip

BASE_DIR = r"C:\Projekte\Compartier"
ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
DATA_DIR = os.path.join(BASE_DIR, "data")

BG_PATH = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
FG_PATH = os.path.join(DATA_DIR, "trump_foto.png")

IMG_OUT = os.path.join(DATA_DIR, "trump_large.jpg")
VID_OUT = os.path.join(DATA_DIR, "trump_ken_burns.mp4")

def process_and_composite():
    print(f"Loading FG: {FG_PATH}")
    img = Image.open(FG_PATH).convert("RGBA")
    mask = Image.new("L", img.size, 0)
    ImageDraw.floodfill(mask, (0, 0), 255, thresh=10) # Safe threshold
    
    data = img.getdata()
    mask_data = mask.getdata()
    new_data = []
    for i in range(len(data)):
        if mask_data[i] == 255: new_data.append((0, 0, 0, 0))
        else: new_data.append(data[i])
    
    proc = Image.new("RGBA", img.size)
    proc.putdata(new_data)
    
    print(f"Loading BG: {BG_PATH}")
    bg = Image.open(BG_PATH).convert("RGBA")
    
    scale = (bg.height * 0.95) / proc.height
    new_size = (int(proc.width * scale), int(proc.height * scale))
    proc = proc.resize(new_size, Image.Resampling.LANCZOS)
    
    bg.paste(proc, ((bg.width - proc.width)//2, bg.height - proc.height), proc)
    bg.convert("RGB").save(IMG_OUT, "JPEG", quality=95)
    print(f"Saved Image: {IMG_OUT}")
    return IMG_OUT

def animate():
    print(f"Animating Image: {IMG_OUT}")
    clip = ImageClip(IMG_OUT).set_duration(5)
    def zoom(t):
        return 1.0 + 0.04 * t # 1.0 -> 1.2 over 5s
    
    # Use resize and filter out alpha issues
    animated = clip.resize(zoom) 
    animated.write_videofile(VID_OUT, fps=24, codec="libx264", audio=False)
    print(f"Saved Video: {VID_OUT}")

if __name__ == "__main__":
    process_and_composite()
    animate()
