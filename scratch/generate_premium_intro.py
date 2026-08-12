import os
import math
import random
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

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

# Initialize particles in the background
# Each particle: [x, y, size, speed_y, max_alpha, speed_x, phase]
random.seed(42) # Deterministic particles for consistency
particles = []
for _ in range(60):
    particles.append({
        'x': random.uniform(200, 1720),
        'y': random.uniform(1080, 1500),
        'size': random.uniform(4, 12),
        'speed_y': random.uniform(1.5, 4.0),
        'max_alpha': random.randint(30, 150),
        'speed_x': random.uniform(-0.5, 0.5),
        'phase': random.uniform(0, 2 * math.pi)
    })

print("Generating frames...")
# Frame-by-frame loop
for f in range(total_frames):
    t = f / fps # Time in seconds

    # 1. Create Background (solid dark teal/black color)
    # Background base: #0b1514 (11, 21, 20)
    bg = Image.new("RGBA", (width, height), (11, 21, 20, 255))
    draw_bg = ImageDraw.Draw(bg)

    # 2. Draw central radial glow
    # The glow pulses over time (3Hz)
    glow_pulse = math.sin(t * math.pi * 1.5) * 0.15 + 0.85 # between 0.7 and 1.0
    glow_size = int(600 * glow_pulse)
    
    # Create radial glow mask
    glow_mask = Image.new("L", (glow_size, glow_size), 0)
    draw_glow = ImageDraw.Draw(glow_mask)
    for r in range(glow_size):
        # Quadratic falloff for smooth radial gradient
        alpha = int(80 * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
        draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha)
    
    # Yellow/Gold glow
    glow_color = Image.new("RGBA", (glow_size, glow_size), (212, 175, 55, 255))
    bg.paste(glow_color, (width//2 - glow_size//2, height//2 - glow_size//2), mask=glow_mask)

    # 3. Animate and draw background particles (rising dust)
    for p in particles:
        # Update y position
        p['y'] -= p['speed_y']
        # Reset if it goes off screen
        if p['y'] < -50:
            p['y'] = random.uniform(1080, 1150)
            p['x'] = random.uniform(200, 1720)
        
        # Sinuous horizontal movement
        p['x'] += p['speed_x'] + math.sin(t * 2 + p['phase']) * 0.2
        
        # Calculate current alpha based on height (fade in at bottom, fade out at top)
        height_pct = max(0.0, min(1.0, p['y'] / 1080.0))
        alpha = int(p['max_alpha'] * math.sin(height_pct * math.pi))
        
        # Draw soft glowing particle (draw a small circle, then a larger faint glow around it)
        px, py = int(p['x']), int(p['y'])
        sz = int(p['size'])
        if 0 < px < width and 0 < py < height:
            # Draw particle core
            draw_bg.ellipse((px - sz//2, py - sz//2, px + sz//2, py + sz//2), fill=(212, 175, 55, alpha))
            # Draw particle outer glow
            draw_bg.ellipse((px - sz, py - sz, px + sz, py + sz), fill=(212, 175, 55, int(alpha * 0.3)))

    # 4. Animate Logo scale, position, and transparency
    # - Entrance (0s to 1.5s): Smooth exponential scale up and fade in
    # - Ambient (1.5s to 6s): Very slow continuous Ken Burns zoom
    if t <= 1.5:
        # Smooth step / ease-out cubic
        k = t / 1.5
        ease = 1 - (1 - k) ** 3
        logo_scale = 0.5 + 0.5 * ease # scale from 0.5 to 1.0
        logo_alpha = int(255 * ease)
    else:
        # Very slow zoom from 1.0 to 1.08
        k = (t - 1.5) / 4.5
        logo_scale = 1.0 + 0.08 * k
        logo_alpha = 255

    # Apply scaling
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    logo_resized = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
    
    # Apply alpha if fading in
    if logo_alpha < 255:
        r, g, b, a = logo_resized.split()
        a = a.point(lambda x: int(x * (logo_alpha / 255.0)))
        logo_resized = Image.merge("RGBA", (r, g, b, a))

    # 5. Apply Golden Shine Sweep Effect across the Logo
    # Sweep occurs between 1.5s (frame 45) and 4.0s (frame 120)
    if 1.5 <= t <= 4.0:
        sweep_pct = (t - 1.5) / 2.5 # 0.0 to 1.0
        # The sweep line moves diagonally from top-left to bottom-right of the logo
        # Sweep center moves from -150 to logo width + 100
        sweep_center = -150 + (current_w + 300) * sweep_pct
        
        # Create a light sweep overlay
        sweep_overlay = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        draw_sweep = ImageDraw.Draw(sweep_overlay)
        
        # Draw diagonal gradient lines for the shine sweep
        # Angled at 45 degrees
        sweep_width = 80
        for offset in range(-sweep_width, sweep_width):
            dist = abs(offset)
            intensity = int(180 * (1 - (dist / sweep_width))) # Peak in center
            if intensity > 0:
                # Coordinate mapping for diagonal line y = x - sweep_center + offset
                x1, y1 = 0, int(-sweep_center + offset)
                x2, y2 = current_w, int(current_w - sweep_center + offset)
                draw_sweep.line((x1, y1, x2, y2), fill=(255, 240, 180, intensity), width=2)
        
        # Mask the sweep to only overlay on the non-transparent parts of the logo
        r_l, g_l, b_l, a_l = logo_resized.split()
        r_s, g_s, b_s, a_s = sweep_overlay.split()
        
        # Intersect the logo's alpha channel with the sweep's alpha channel
        combined_alpha = Image.merge("L", (a_l,)).copy()
        combined_alpha.paste(a_s, (0, 0), mask=a_s)
        
        # Blend the shine sweep onto the logo
        logo_with_shine = Image.new("RGBA", (current_w, current_w))
        logo_with_shine.paste(logo_resized, (0, 0))
        logo_with_shine.paste(sweep_overlay, (0, 0), mask=combined_alpha)
        logo_resized = logo_with_shine

    # Paste Logo onto background in center
    logo_x = width // 2 - current_w // 2
    logo_y = height // 2 - current_w // 2
    bg.paste(logo_resized, (logo_x, logo_y), mask=logo_resized)

    # 6. Apply overall video Fade-In (0-0.5s) and Fade-Out (5.2s-6s)
    final_img = bg
    if t < 0.5:
        fade_pct = t / 0.5
        final_img = ImageEnhance.Brightness(bg).enhance(fade_pct)
    elif t > 5.2:
        fade_pct = max(0.0, (6.0 - t) / 0.8)
        final_img = ImageEnhance.Brightness(bg).enhance(fade_pct)

    # Save frame as actual JPEG with .jpg extension
    frame_path = os.path.join(frames_dir, f"frame_{f:04d}.jpg")
    final_img.convert("RGB").save(frame_path, "JPEG", quality=95)

print("Frames generated! Compiling video using ffmpeg...")

# Compile frames to MP4
ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-r", str(fps),
    "-i", os.path.join(frames_dir, "frame_%04d.jpg"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-b:v", "5000k",
    output_video_path
]

result = subprocess.run(ffmpeg_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

if result.returncode == 0:
    print(f"Premium Video generated successfully at: {output_video_path}")
    # Clean up temporary frames
    shutil.rmtree(frames_dir)
    print("Cleaned up temporary frames.")
else:
    print("Error during video compilation:")
    print(result.stderr)
