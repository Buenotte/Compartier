import os
from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip
import moviepy.video.fx.all as vfx
from PIL import Image, ImageDraw, ImageFont

def create_text_image(text, size=(1280, 720)):
    img = Image.new('RGBA', size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arialbd.ttf", 120)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 120)
        except:
            font = ImageFont.load_default()
            
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    x = (size[0] - text_w) // 2
    y = (size[1] - text_h) // 2
    
    # Glowing/Shadow effect
    shadow_offset = 4
    draw.text((x+shadow_offset, y+shadow_offset), text, font=font, fill=(0, 0, 0, 180))
    
    outline_color = (0, 0, 0, 255)
    outline_width = 3
    for dx in range(-outline_width, outline_width+1):
        for dy in range(-outline_width, outline_width+1):
            if dx*dx + dy*dy > 0:
                draw.text((x+dx, y+dy), text, font=font, fill=outline_color)
                
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
    img.save("temp_text.png")

print("Generating text image...")
create_text_image("ЭХО ДУШИ")

import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT = os.path.join(BASE_DIR, "themes", "echosoul")

print("Loading video...")
clip = VideoFileClip(os.path.join(PROJECT, "intro", "echosoul_intro.mp4"))

print("Loading text clip...")
# Duration slightly less or equal to clip
txt_clip = ImageClip("temp_text.png").set_duration(clip.duration)

# Fade in and out
txt_clip = txt_clip.crossfadein(1.0).crossfadeout(1.0)

print("Compositing...")
final_clip = CompositeVideoClip([clip, txt_clip])

output_path = os.path.join(PROJECT, "intro", "echosoul_intro_text.mp4")
print(f"Writing to {output_path}...")
final_clip.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac")

clip.close()
final_clip.close()
if os.path.exists("temp_text.png"):
    os.remove("temp_text.png")
print("Done!")
