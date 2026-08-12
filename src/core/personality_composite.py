import os
import numpy as np
from PIL import Image, ImageDraw
from moviepy.editor import ImageClip

def create_personality_clip(person_name, bg_query, output_path, duration=5, base_dir="."):
    """
    Automated pipeline to composite a person onto a specific AI-generated background.
    """
    artifact_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
    data_dir = os.path.join(base_dir, "data")
    fg_path = os.path.join(data_dir, f"{person_name}_foto.png")
    
    # Mapping queries to generated backgrounds
    bg_mapping = {
        "world_crisis": "world_crisis_background_1777196786303.png",
        "oval_office": "bg_oval_office_cinematic_1777198003583.png",
        "rally": "bg_political_rally_night_1777198019412.png",
        "future_map": "bg_futuristic_world_map_dark_1777198033375.png",
        "nyc_finance": "bg_trump_nyc_finance_docu_1777199392697.png"
    }
    
    bg_file = bg_mapping.get(bg_query, "world_crisis_background_1777196786303.png")
    bg_path = os.path.join(artifact_dir, bg_file)
    
    if not os.path.exists(fg_path):
        print(f"Error: Foreground not found {fg_path}")
        return False
    if not os.path.exists(bg_path):
        print(f"Error: Background not found {bg_path}")
        return False
    
    # 1. Background Removal (Chroma Key style)
    fg = Image.open(fg_path).convert("RGBA")
    data = np.array(fg)
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    tolerance = 15
    mask = (np.abs(r - 38) < tolerance) & (np.abs(g - 38) < tolerance) & (np.abs(b - 38) < tolerance)
    data[mask, 3] = 0
    fg_clean = Image.fromarray(data)
    
    # 2. Composite
    bg = Image.open(bg_path).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    scale = (bg.height * 0.95) / fg_clean.height
    new_size = (int(fg_clean.width * scale), int(fg_clean.height * scale))
    fg_clean = fg_clean.resize(new_size, Image.Resampling.LANCZOS)
    
    final_frame = bg.copy()
    pos_x = (bg.width - fg_clean.width) // 2
    pos_y = bg.height - fg_clean.height
    final_frame.paste(fg_clean, (pos_x, pos_y), fg_clean)
    
    # Save temp frame
    temp_img = output_path + ".temp.jpg"
    final_frame.save(temp_img, "JPEG", quality=95)
    
    # 3. Animate (Ken Burns)
    clip = ImageClip(temp_img).set_duration(duration)
    def zoom(t): return 1.0 + 0.1 * (t / duration)
    animated = clip.resize(zoom).crop(x_center=1280/2, y_center=720/2, width=1280, height=720)
    
    animated.write_videofile(
        output_path, 
        fps=24, 
        codec="libx264", 
        audio=False, 
        ffmpeg_params=["-pix_fmt", "yuv420p"],
        logger=None
    )
    
    if os.path.exists(temp_img): os.remove(temp_img)
    return True
