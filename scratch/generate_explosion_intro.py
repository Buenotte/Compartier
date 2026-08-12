import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageChops

# Set up paths
logo_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
scratch_dir = r"c:\Projekte\Compartier\scratch"
frames_dir = os.path.join(scratch_dir, "temp_frames")
os.makedirs(frames_dir, exist_ok=True)

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro.mp4"

# Animation parameters
width, height = 1920, 1080
fps = 30
duration_sec = 6
total_frames = fps * duration_sec # 180 frames

# Load the circular logo
if not os.path.exists(logo_path):
    print(f"Error: Logo not found at {logo_path}")
    exit(1)
logo_img = Image.open(logo_path).convert("RGBA")

# Initialize shockwave particles and sparks
# For a light explosion, we want expanding radial shockwaves, light rays, and fast-flying glowing sparks.
random.seed(99)
sparks = []
for _ in range(150):
    angle = random.uniform(0, 2 * math.pi)
    speed = random.uniform(8.0, 35.0)
    sparks.append({
        'angle': angle,
        'speed': speed,
        'size': random.uniform(3, 10),
        'max_life': random.uniform(0.6, 2.0), # seconds of life
        'color': random.choice([
            (255, 230, 150), # Pale gold
            (212, 175, 55),  # Gold
            (255, 255, 255), # White hot
            (240, 100, 30)   # Orange sparks
        ])
    })

print("Generating explosion frames...")
for f in range(total_frames):
    t = f / fps # Time in seconds

    # 1. Create Base Background (#0b1514)
    bg = Image.new("RGBA", (width, height), (11, 21, 20, 255))
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Explosion phases:
    # Phase A: Accumulation (0.0s - 1.2s) -> Screen goes completely dark, logo starts glowing intensely with energy sucking in.
    # Phase B: The Explosion Peak (1.2s - 1.3s) -> Massive flash of light, expanding shockwave, rays shooting out.
    # Phase C: Shockwave and Sparks Expansion (1.3s - 4.5s) -> Sparks shoot out, smoke/glow fades, logo emerges shining.
    # Phase D: Outro Fade (4.5s - 6.0s) -> Logo stays solid, ambient dust rises, fades to black.

    # 2. Draw radial glow behind logo
    # Ambient glow is small at first, gets huge and hot at 1.2s, then settles.
    if t < 1.2:
        # Energy condensing
        condense = t / 1.2
        glow_size = int(100 + 400 * condense)
        glow_alpha = int(180 * condense)
    elif 1.2 <= t < 1.5:
        # Mega flash
        flash_progress = (t - 1.2) / 0.3
        glow_size = int(1500 - 900 * flash_progress)
        glow_alpha = int(255 - 150 * flash_progress)
    else:
        # Settling down
        glow_size = int(600)
        glow_alpha = 105

    # Render radial glow mask
    if glow_size > 0:
        glow_mask = Image.new("L", (glow_size, glow_size), 0)
        draw_glow = ImageDraw.Draw(glow_mask)
        for r in range(glow_size):
            # Quadratic smooth falloff
            alpha_val = int(glow_alpha * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
            draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha_val)
        
        glow_color = Image.new("RGBA", (glow_size, glow_size), (255, 220, 120, 255))
        bg.paste(glow_color, (cx - glow_size//2, cy - glow_size//2), mask=glow_mask)

    # 3. Logo scaling and entrance
    # The logo is invisible, then appears violently from the light flash at 1.2s.
    logo_alpha = 0
    logo_scale = 1.0

    if t < 1.2:
        # Logo slowly scales down as it condenses energy, alpha is low
        pct = t / 1.2
        logo_scale = 1.2 - 0.3 * pct
        logo_alpha = int(40 * pct)
    elif 1.2 <= t < 1.6:
        # Violent blast expansion
        # Scales up from 0.7 to 1.1 very rapidly
        flash_pct = (t - 1.2) / 0.4
        logo_scale = 0.7 + 0.45 * (1 - math.exp(-6 * flash_pct))
        logo_alpha = int(255 * (0.3 + 0.7 * flash_pct))
    else:
        # Slow Ken Burns zoom-in
        zoom_pct = (t - 1.6) / 4.4
        logo_scale = 1.15 + 0.05 * zoom_pct
        logo_alpha = 255

    # Render Logo
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    if current_w > 0 and logo_alpha > 0:
        logo_resized = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
        # Apply alpha
        if logo_alpha < 255:
            r, g, b, a = logo_resized.split()
            a = a.point(lambda x: int(x * (logo_alpha / 255.0)))
            logo_resized = Image.merge("RGBA", (r, g, b, a))
        
        # Paste Logo
        lx = cx - current_w // 2
        ly = cy - current_w // 2
        bg.paste(logo_resized, (lx, ly), mask=logo_resized)

    # 4. LIGHT EXPLOSION EFFECTS (1.2s onwards)
    if t >= 1.2:
        time_since_exp = t - 1.2

        # A. Radial shockwave rings (Expanding circle outlines)
        # We draw 2 rings moving outward
        for ring_delay in [0.0, 0.25]:
            ring_t = time_since_exp - ring_delay
            if 0 < ring_t < 1.5:
                # Ring radius expands quickly
                ring_radius = int(50 + 1200 * (1 - math.exp(-3 * ring_t)))
                ring_alpha = int(255 * (1 - ring_t / 1.5))
                # Draw thick glowing ring
                ring_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                draw_ring = ImageDraw.Draw(ring_mask)
                border_w = int(12 * (1 - ring_t / 1.5)) + 1
                draw_ring.ellipse(
                    (cx - ring_radius, cy - ring_radius, cx + ring_radius, cy + ring_radius),
                    outline=(255, 240, 180, ring_alpha),
                    width=border_w
                )
                bg = Image.alpha_composite(bg, ring_mask)

        # B. Exploding Light Rays (Radial streaks)
        # Strongest at 1.2s, fading by 2.2s
        if time_since_exp < 1.0:
            ray_alpha = int(200 * (1 - time_since_exp / 1.0))
            ray_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw_ray = ImageDraw.Draw(ray_mask)
            
            # Draw 36 radial lines
            num_rays = 36
            for i in range(num_rays):
                angle = (i / num_rays) * 2 * math.pi
                # Length varies based on angle and time
                length = (500 + 400 * math.sin(angle * 5 + time_since_exp * 10)) * (1 - time_since_exp / 1.0)
                x2 = cx + int(length * math.cos(angle))
                y2 = cy + int(length * math.sin(angle))
                draw_ray.line((cx, cy, x2, y2), fill=(255, 250, 220, ray_alpha), width=3)
            bg = Image.alpha_composite(bg, ray_mask)

        # C. Flying Sparks Particles
        spark_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_spark = ImageDraw.Draw(spark_mask)
        for s in sparks:
            # Particle lifetime check
            if time_since_exp < s['max_life']:
                life_pct = time_since_exp / s['max_life']
                # Distance traveled (s = v * t)
                dist = s['speed'] * time_since_exp * 25 # Scale factor for speed
                
                # S-curve fade (fades out at the end of its life)
                alpha = int(255 * (1 - life_pct))
                
                # Sparks position
                sx = cx + int(dist * math.cos(s['angle']))
                sy = cy + int(dist * math.sin(s['angle']))
                
                # Spark size shrinks over time
                current_sz = max(1, int(s['size'] * (1 - life_pct * 0.7)))
                
                # Draw spark with tail (motion blur)
                tail_len = max(2, int(s['speed'] * 0.4 * (1 - life_pct)))
                tx = sx - int(tail_len * math.cos(s['angle']))
                ty = sy - int(tail_len * math.sin(s['angle']))
                
                if 0 < sx < width and 0 < sy < height:
                    # Draw glowing core line
                    draw_spark.line((tx, ty, sx, sy), fill=s['color'] + (alpha,), width=current_sz)
                    # Outer blur glow
                    draw_spark.line((tx, ty, sx, sy), fill=(255, 230, 150, int(alpha * 0.4)), width=current_sz + 4)
                    
        bg = Image.alpha_composite(bg, spark_mask)

        # D. Mega Explosion Center Flash (Peak bright white overlay at 1.2s - 1.4s)
        if time_since_exp < 0.2:
            flash_intensity = int(255 * (1 - time_since_exp / 0.2))
            flash_layer = Image.new("RGBA", (width, height), (255, 255, 255, flash_intensity))
            bg = Image.alpha_composite(bg, flash_layer)

    # 5. Outro screen fade (4.5s onwards)
    final_img = bg
    if t > 5.0:
        fade_pct = max(0.0, (6.0 - t) / 1.0)
        final_img = ImageEnhance.Brightness(bg).enhance(fade_pct)

    # Save frame as JPEG
    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.jpg")
    final_img.convert("RGB").save(frame_path, "JPEG", quality=95)

print("Explosion frames generated! Compiling video using ffmpeg...")

# Compile frames to MP4
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-r", str(fps),
    "-i", os.path.join(frames_dir, "frame_%04d.jpg"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-b:v", "6000k",
    output_video_path
]

result = subprocess.run(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

if result.returncode == 0:
    print(f"Explosion Intro generated successfully at: {output_video_path}")
    # Clean up temporary frames
    shutil.rmtree(frames_dir)
    print("Cleaned up temporary frames.")
else:
    print("Error during video compilation:")
    print(result.stderr)
