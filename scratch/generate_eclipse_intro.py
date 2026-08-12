import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageChops, ImageFilter

# Paths
logo_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
scratch_dir = r"c:\Projekte\Compartier\scratch"
frames_dir = os.path.join(scratch_dir, "temp_frames_eclipse")
os.makedirs(frames_dir, exist_ok=True)

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro_eclipse.mp4"

# Settings
width, height = 1920, 1080
fps = 30
duration_sec = 6
total_frames = fps * duration_sec  # 180 frames

if not os.path.exists(logo_path):
    print(f"Error: Logo not found at {logo_path}")
    exit(1)
logo_img = Image.open(logo_path).convert("RGBA")

# Embers drifting in background
random.seed(999)
embers = []
for _ in range(40):
    embers.append({
        'x': random.uniform(200, 1720),
        'y': random.uniform(0, 1080),
        'size': random.uniform(2, 6),
        'speed_y': random.uniform(-0.8, -2.5),
        'max_alpha': random.randint(60, 160)
    })

print("Generating Improved Eclipse Rim-Light Intro frames (without horizontal bar)...")
for f in range(total_frames):
    t = f / fps

    # 1. Base pure black background
    bg = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Scale logo
    logo_scale = 1.0 + 0.05 * (t / 6.0)
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    logo_resized = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
    
    lx = cx - current_w // 2
    ly = cy - current_w // 2

    # Eclipse / Corona Backlight Glow behind the logo
    # Intensity fluctuates slightly like a plasma corona
    plasma_osc = 1.0 + 0.08 * math.sin(t * math.pi * 4.0)
    backlight_size = int(current_w * 1.18)
    
    backlight_mask = Image.new("L", (backlight_size, backlight_size), 0)
    draw_back = ImageDraw.Draw(backlight_mask)
    for r in range(backlight_size):
        # Extremely hot rim glow
        alpha = int(140 * plasma_osc * (1 - (r / (backlight_size/2))**3)) if r < backlight_size/2 else 0
        draw_back.ellipse((backlight_size/2 - r, backlight_size/2 - r, backlight_size/2 + r, backlight_size/2 + r), outline=alpha)
    
    # Blazing golden orange backlight color
    backlight = Image.new("RGBA", (backlight_size, backlight_size), (255, 180, 50, 255))
    bg.paste(backlight, (cx - backlight_size//2, cy - backlight_size//2), mask=backlight_mask)

    # REMOVED HORIZONTAL LENS FLARE LINES AS REQUESTED

    # Draw background embers
    ember_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw_ember = ImageDraw.Draw(ember_mask)
    for e in embers:
        e['y'] += e['speed_y']
        if e['y'] < -20:
            e['y'] = 1100
            e['x'] = random.uniform(200, 1720)
        alpha = int(e['max_alpha'] * (0.5 + 0.5 * math.sin(t * 2.5 + e['y'])))
        sz = int(e['size'])
        ex, ey = int(e['x']), int(e['y'])
        if 0 < ex < width and 0 < ey < height:
            draw_ember.ellipse((ex - sz, ey - sz, ex + sz, ey + sz), fill=(255, 150, 50, alpha))
    bg = Image.alpha_composite(bg, ember_mask)

    # Logo lighting transition:
    # 0.0s - 2.0s: Silhouette phase. Logo is dark silhouette, with ONLY a bright golden rim light on the edge.
    # 2.0s - 3.5s: Light leak transition. Front light sweeps, illuminating the full logo details.
    # 3.5s - 6.0s: Fully revealed state.
    
    # Separate channels of logo to build silhouette and rim light
    r_l, g_l, b_l, a_l = logo_resized.split()
    
    # 1. Silhouette Logo (very dark gray)
    silhouette = Image.new("RGBA", (current_w, current_w), (15, 15, 15, 255))
    logo_silhouette = Image.new("RGBA", (current_w, current_w))
    logo_silhouette.paste(silhouette, (0, 0), mask=a_l)

    # 2. Rim Light (Outline) of the logo in bright gold
    # We get outline by expanding alpha
    rim_outline = a_l.filter(ImageFilter.MaxFilter(5))
    rim_edge = ImageChops.difference(rim_outline, a_l)
    
    rim_color = Image.new("RGBA", (current_w, current_w), (255, 215, 0, 255))
    logo_rim = Image.new("RGBA", (current_w, current_w))
    logo_rim.paste(rim_color, (0, 0), mask=rim_edge)

    # Combine silhouette and rim
    logo_dark_state = Image.alpha_composite(logo_silhouette, logo_rim)

    # Determine blend factor
    if t < 2.0:
        blend_factor = 0.0
    elif 2.0 <= t < 3.5:
        blend_factor = (t - 2.0) / 1.5
    else:
        blend_factor = 1.0

    # Blend between dark silhouette state and full detail state
    if blend_factor == 0.0:
        final_logo = logo_dark_state
    elif blend_factor == 1.0:
        final_logo = logo_resized
    else:
        final_logo = Image.blend(logo_dark_state, logo_resized, blend_factor)

    # Paste Logo
    logo_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    logo_layer.paste(final_logo, (lx, ly), mask=a_l)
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
print("Eclipse Intro (no horizontal bar) completed successfully!")
