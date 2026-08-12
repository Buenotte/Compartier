import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageChops, ImageFilter

# Paths
logo_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
scratch_dir = r"c:\Projekte\Compartier\scratch"
frames_dir = os.path.join(scratch_dir, "temp_frames")
os.makedirs(frames_dir, exist_ok=True)

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro.mp4"

# Settings
width, height = 1920, 1080
fps = 30
duration_sec = 6
total_frames = fps * duration_sec  # 180 frames

# Load base logo
if not os.path.exists(logo_path):
    print(f"Error: Logo not found at {logo_path}")
    exit(1)
logo_img = Image.open(logo_path).convert("RGBA")

# Initialize sparks for the light explosion (no white flash, just shockwaves and sparks)
random.seed(888)
sparks = []
for _ in range(120):
    angle = random.uniform(0, 2 * math.pi)
    speed = random.uniform(10.0, 32.0)
    sparks.append({
        'angle': angle,
        'speed': speed,
        'size': random.uniform(4, 9),
        'max_life': random.uniform(0.5, 1.6), # seconds
        'color': random.choice([
            (255, 225, 130), # Gold
            (212, 175, 55),  # Metallic Gold
            (240, 110, 30)   # Orange
        ])
    })

print("Generating no-rotation explosion frames...")
for f in range(total_frames):
    t = f / fps

    # 1. Background transition (blue/green to black between 2.0s and 3.2s)
    if t < 2.0:
        bg_color = (11, 21, 20, 255)
    elif 2.0 <= t < 3.2:
        pct = (t - 2.0) / 1.2
        r = int(11 * (1 - pct))
        g = int(21 * (1 - pct))
        b = int(20 * (1 - pct))
        bg_color = (r, g, b, 255)
    else:
        bg_color = (0, 0, 0, 255)

    bg = Image.new("RGBA", (width, height), bg_color)
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Draw soft blue/green glow that fades
    if t < 3.2:
        light_pct = max(0.0, 1.0 - (t / 3.2)) if t > 2.0 else 1.0
        glow_size = 1200
        glow_mask = Image.new("L", (glow_size, glow_size), 0)
        draw_glow = ImageDraw.Draw(glow_mask)
        for r in range(glow_size):
            alpha = int(70 * light_pct * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
            draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha)
        glow_color = Image.new("RGBA", (glow_size, glow_size), (45, 105, 125, 255))
        bg.paste(glow_color, (cx - glow_size//2, cy - glow_size//2), mask=glow_mask)

    # Timing:
    # 0.0s - 2.0s: Slow, extreme close-up panning (no rotation)
    # 2.0s - 3.0s: Rapid pull-back (zoom out) in a straight line (no rotation)
    # 3.0s: The light explosion peaks (no white-out flash, just shockwaves and sparks shooting out)
    # 3.0s - 4.5s: Sparks expand, logo settles into final zoom
    # 4.5s - 6.0s: Final zoom, fade to black

    if t < 2.0:
        # Panning close-up
        pct = t / 2.0
        logo_scale = 3.5 - 0.5 * pct  # Zoom from 3.5x to 3.0x
        shift_x = int(-200 + 100 * pct)
        shift_y = int(-100 + 50 * pct)
    elif 2.0 <= t < 3.0:
        # Rapid straight pull-back (No rotation!)
        pct = (t - 2.0) / 1.0
        ease = 1 - (1 - pct)**3  # cubic ease-out
        logo_scale = 3.0 - 2.0 * ease  # Snap back to 1.0x
        shift_x = int(-100 * (1 - ease))
        shift_y = int(-50 * (1 - ease))
    else:
        # Final slow zoom
        pct = (t - 3.0) / 3.0
        logo_scale = 1.0 + 0.08 * pct
        shift_x = 0
        shift_y = 0

    # Draw logo
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    if current_w > 0:
        logo_temp = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
        lw, lh = logo_temp.size
        lx = cx - lw // 2 + shift_x
        ly = cy - lh // 2 + shift_y
        
        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_temp, (lx, ly), mask=logo_temp)
        bg = Image.alpha_composite(bg, logo_canvas)

    # 4. LIGHT EXPLOSION EFFECTS AT 3.0s (No white screen flash!)
    if t >= 3.0:
        time_since_exp = t - 3.0

        # A. Expanding Shockwave Rings
        for ring_delay in [0.0, 0.2]:
            ring_t = time_since_exp - ring_delay
            if 0 < ring_t < 1.3:
                ring_radius = int(50 + 1100 * (1 - math.exp(-3.5 * ring_t)))
                ring_alpha = int(220 * (1 - ring_t / 1.3))
                ring_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                draw_ring = ImageDraw.Draw(ring_mask)
                border_w = int(10 * (1 - ring_t / 1.3)) + 1
                draw_ring.ellipse(
                    (cx - ring_radius, cy - ring_radius, cx + ring_radius, cy + ring_radius),
                    outline=(255, 230, 140, ring_alpha),
                    width=border_w
                )
                bg = Image.alpha_composite(bg, ring_mask)

        # B. Exploding Light Rays
        if time_since_exp < 0.8:
            ray_alpha = int(180 * (1 - time_since_exp / 0.8))
            ray_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw_ray = ImageDraw.Draw(ray_mask)
            
            num_rays = 32
            for i in range(num_rays):
                angle = (i / num_rays) * 2 * math.pi
                length = (400 + 350 * math.sin(angle * 6 + time_since_exp * 8)) * (1 - time_since_exp / 0.8)
                x2 = cx + int(length * math.cos(angle))
                y2 = cy + int(length * math.sin(angle))
                draw_ray.line((cx, cy, x2, y2), fill=(255, 245, 180, ray_alpha), width=2)
            bg = Image.alpha_composite(bg, ray_mask)

        # C. Flying Sparks Particles
        spark_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_spark = ImageDraw.Draw(spark_mask)
        for s in sparks:
            if time_since_exp < s['max_life']:
                life_pct = time_since_exp / s['max_life']
                dist = s['speed'] * time_since_exp * 24
                alpha = int(255 * (1 - life_pct))
                
                sx = cx + int(dist * math.cos(s['angle']))
                sy = cy + int(dist * math.sin(s['angle']))
                current_sz = max(1, int(s['size'] * (1 - life_pct * 0.7)))
                
                tail_len = max(2, int(s['speed'] * 0.35 * (1 - life_pct)))
                tx = sx - int(tail_len * math.cos(s['angle']))
                ty = sy - int(tail_len * math.sin(s['angle']))
                
                if 0 < sx < width and 0 < sy < height:
                    # Core spark line
                    draw_spark.line((tx, ty, sx, sy), fill=s['color'] + (alpha,), width=current_sz)
                    # Ambient spark glow
                    draw_spark.line((tx, ty, sx, sy), fill=(255, 220, 120, int(alpha * 0.3)), width=current_sz + 4)
        bg = Image.alpha_composite(bg, spark_mask)

    # 5. Global Fade Out in the last second
    final_img = bg
    if t > 5.0:
        fade_pct = max(0.0, (6.0 - t) / 1.0)
        final_img = ImageEnhance.Brightness(bg).enhance(fade_pct)

    # Save frame
    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.jpg")
    final_img.convert("RGB").save(frame_path, "JPEG", quality=95)

print("Frames generated! Compiling video with ffmpeg...")

# Compile frames to MP4
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-r", str(fps),
    "-i", os.path.join(frames_dir, "frame_%04d.jpg"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-b:v", "6500k",
    output_video_path
]

result = subprocess.run(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

if result.returncode == 0:
    print(f"Explosion Reveal Video generated successfully at: {output_video_path}")
    shutil.rmtree(frames_dir)
    print("Cleaned up temporary frames.")
else:
    print("Error during video compilation:")
    print(result.stderr)
