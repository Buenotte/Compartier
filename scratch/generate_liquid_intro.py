import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageChops, ImageFilter

# Paths
logo_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
scratch_dir = r"c:\Projekte\Compartier\scratch"
frames_dir = os.path.join(scratch_dir, "temp_frames_liquid")
os.makedirs(frames_dir, exist_ok=True)

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro_liquid.mp4"

# Settings
width, height = 1920, 1080
fps = 30
duration_sec = 6
total_frames = fps * duration_sec  # 180 frames

if not os.path.exists(logo_path):
    print(f"Error: Logo not found at {logo_path}")
    exit(1)
logo_img = Image.open(logo_path).convert("RGBA")

print("Generating Liquid Gold Intro frames...")
for f in range(total_frames):
    t = f / fps

    # 1. Base dark blue-black background
    bg = Image.new("RGBA", (width, height), (5, 8, 12, 255))
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Draw fluid background light glow
    glow_size = 1400
    glow_mask = Image.new("L", (glow_size, glow_size), 0)
    draw_glow = ImageDraw.Draw(glow_mask)
    for r in range(glow_size):
        alpha = int(75 * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
        draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha)
    glow_color = Image.new("RGBA", (glow_size, glow_size), (15, 60, 95, 255))
    bg.paste(glow_color, (cx - glow_size//2, cy - glow_size//2), mask=glow_mask)

    # Zoom scaling
    logo_scale = 0.96 + 0.06 * (t / 6.0)
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    logo_resized = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)

    # Position logo centered
    lx = cx - current_w // 2
    ly = cy - current_w // 2

    # Liquid fluid swirl phase (0.0s - 3.0s): Displacement mapping
    if t < 3.0:
        pct = t / 3.0
        # Ease out the swirl amplitude from 140 to 0
        amplitude = 140 * ((1 - pct) ** 2.5)
        frequency = 0.05 + 0.08 * pct
        phase = t * 6.5
        
        # Apply displacement map to logo_resized
        # We process pixel by pixel
        swirled_logo = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        logo_pixels = logo_resized.load()
        swirled_pixels = swirled_logo.load()
        
        for y in range(current_w):
            # Apply wavy coordinates offset
            dx = int(amplitude * math.sin(frequency * y + phase))
            for x in range(current_w):
                dy = int(amplitude * math.cos(frequency * x + phase))
                
                src_x = x + dx
                src_y = y + dy
                
                if 0 <= src_x < current_w and 0 <= src_y < current_w:
                    swirled_pixels[x, y] = logo_pixels[src_x, src_y]
                    
        # Apply slight blur to fluid logo to make it look smooth and liquid
        blur_radius = max(0, int(6 * (1 - pct)))
        if blur_radius > 0:
            swirled_logo = swirled_logo.filter(ImageFilter.GaussianBlur(blur_radius))
            
        logo_to_paste = swirled_logo
        
        # Overlay liquid golden shine highlight
        shine_overlay = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        draw_shine = ImageDraw.Draw(shine_overlay)
        # Liquid golden lines morphing
        draw_shine.ellipse((current_w//2 - 150, current_w//2 - 150, current_w//2 + 150, current_w//2 + 150),
                           outline=(255, 235, 140, int(150 * (1 - pct))), width=8)
        
        # Displace the shine overlay too
        displaced_shine = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        ds_pixels = displaced_shine.load()
        sh_pixels = shine_overlay.load()
        for y in range(current_w):
            dx = int(amplitude * math.sin(frequency * y + phase + 1))
            for x in range(current_w):
                dy = int(amplitude * math.cos(frequency * x + phase + 1))
                src_x = x + dx
                src_y = y + dy
                if 0 <= src_x < current_w and 0 <= src_y < current_w:
                    ds_pixels[x, y] = sh_pixels[src_x, src_y]
        
        # Blend shine onto swirled logo
        logo_to_paste = Image.alpha_composite(logo_to_paste, displaced_shine)
    else:
        # Fully solidified logo
        logo_to_paste = logo_resized

    # Paste Logo
    logo_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    logo_layer.paste(logo_to_paste, (lx, ly), mask=logo_to_paste)
    bg = Image.alpha_composite(bg, logo_layer)

    # 4. Global Outro Fade Out (last second)
    final_img = bg
    if t > 5.0:
        fade_pct = max(0.0, (6.0 - t) / 1.0)
        final_img = ImageEnhance.Brightness(bg).enhance(fade_pct)

    # Save frame
    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.jpg")
    final_img.convert("RGB").save(frame_path, "JPEG", quality=95)

print("Frames generated! Compiling video with ffmpeg...")
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-r", str(fps),
    "-i", os.path.join(frames_dir, "frame_%04d.jpg"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-b:v", "6000k",
    output_video_path
]
subprocess.run(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
shutil.rmtree(frames_dir)
print("Liquid Gold Intro completed successfully!")
