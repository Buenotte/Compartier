import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageChops, ImageFilter

# Paths
logo_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
scratch_dir = r"c:\Projekte\Compartier\scratch"
frames_dir = os.path.join(scratch_dir, "temp_frames_glitch")
os.makedirs(frames_dir, exist_ok=True)

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro_glitch.mp4"

# Settings
width, height = 1920, 1080
fps = 30
duration_sec = 6
total_frames = fps * duration_sec  # 180 frames

if not os.path.exists(logo_path):
    print(f"Error: Logo not found at {logo_path}")
    exit(1)
logo_img = Image.open(logo_path).convert("RGBA")

print("Generating Glitch Intro frames...")
for f in range(total_frames):
    t = f / fps

    # 1. Base Black Background
    bg = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Draw technical grid pattern in background (cyan/blue lines, fading out by 3.5s)
    if t < 3.5:
        grid_alpha = int(45 * (1 - t / 3.5))
        grid_spacing = 60
        for x in range(0, width, grid_spacing):
            draw_bg.line((x, 0, x, height), fill=(0, 150, 200, grid_alpha), width=1)
        for y in range(0, height, grid_spacing):
            draw_bg.line((0, y, width, y), fill=(0, 150, 200, grid_alpha), width=1)

    # Zoom scaling
    logo_scale = 1.0 + 0.05 * (t / 6.0)
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    logo_resized = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)

    # Center coordinates of logo placement
    lx = cx - current_w // 2
    ly = cy - current_w // 2

    # Create temporary layer for logo
    logo_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    logo_layer.paste(logo_resized, (lx, ly), mask=logo_resized)

    # Glitch Phase (0.0s - 3.0s): Frequent glitch blocks and chromatic aberration
    # After 3.0s: Logo is stable with occasional micro-glitches or scans
    is_glitching = False
    glitch_intensity = 0.0

    if t < 3.0:
        # Glitch is active in bursts
        # Frequency of bursts
        burst = math.sin(t * math.pi * 3.5)
        if burst > 0.4 or random.random() < 0.15:
            is_glitching = True
            glitch_intensity = random.uniform(0.1, 0.9)
    else:
        # Rare micro glitches
        if random.random() < 0.04:
            is_glitching = True
            glitch_intensity = random.uniform(0.05, 0.2)

    if is_glitching:
        # 1. Chromatic Aberration (Split RGB channels)
        # Shift Red channel left/up, Blue channel right/down
        shift = int(12 * glitch_intensity)
        r, g, b, a = logo_layer.split()
        
        # Red shifted
        r_shifted = ImageChops.offset(r, -shift, -shift // 2)
        # Blue shifted
        b_shifted = ImageChops.offset(b, shift, shift // 2)
        
        logo_glitched = Image.merge("RGBA", (r_shifted, g, b_shifted, a))
        
        # 2. Slice/Offset Glitch
        # Crop horizontal bars and shift them
        glitched_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        num_slices = random.randint(4, 15)
        last_y = 0
        for i in range(num_slices):
            curr_y = random.randint(last_y, height)
            if curr_y <= last_y:
                curr_y = last_y + 10
            if curr_y > height:
                curr_y = height
            
            slice_h = curr_y - last_y
            if slice_h > 0:
                box = (0, last_y, width, curr_y)
                slice_img = logo_glitched.crop(box)
                
                # Apply offset to this slice
                x_offset = int(random.uniform(-40, 40) * glitch_intensity)
                glitched_img.paste(slice_img, (x_offset, last_y))
            last_y = curr_y
            
        if last_y < height:
            box = (0, last_y, width, height)
            slice_img = logo_glitched.crop(box)
            x_offset = int(random.uniform(-40, 40) * glitch_intensity)
            glitched_img.paste(slice_img, (x_offset, last_y))

        # 3. Add glowing digital bars on top
        draw_glitch = ImageDraw.Draw(glitched_img)
        for _ in range(random.randint(2, 6)):
            gy = random.randint(100, 980)
            gw = random.randint(100, 1500)
            gh = random.randint(2, 15)
            gx = random.randint(100, 800)
            # Neon cyan or magenta bars
            color = random.choice([(0, 255, 255, 120), (255, 0, 255, 120), (255, 220, 0, 150)])
            draw_glitch.rectangle((gx, gy, gx + gw, gy + gh), fill=color)

        bg = Image.alpha_composite(bg, glitched_img)
    else:
        # Clean logo draw
        bg = Image.alpha_composite(bg, logo_layer)

    # Scanline overlay (fading by 4s)
    if t < 4.0:
        scanline_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_scan = ImageDraw.Draw(scanline_mask)
        alpha = int(18 * (1 - t / 4.0))
        for y in range(0, height, 4):
            draw_scan.line((0, y, width, y), fill=(255, 255, 255, alpha), width=1)
        bg = Image.alpha_composite(bg, scanline_mask)

    # Global Fade Out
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
print("Glitch Intro completed successfully!")
