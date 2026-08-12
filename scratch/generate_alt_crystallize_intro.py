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

output_video_path = r"C:\Projekte\Compartier\assets\compartier_intro_alt.mp4"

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

# Generate 3D drifting embers / gold dust
random.seed(777)
embers = []
for _ in range(80):
    embers.append({
        'x': random.uniform(0, 1920),
        'y': random.uniform(0, 1080),
        'size': random.uniform(2, 7),
        'speed_x': random.uniform(-1.0, 1.0),
        'speed_y': random.uniform(-0.5, -2.0), # Drift upwards
        'max_alpha': random.randint(50, 180),
        'depth': random.uniform(0.5, 1.5) # Parallax factor
    })

print("Generating alternative 'Crystallization & Gold Veins' frames...")
for f in range(total_frames):
    t = f / fps

    # 1. Background transition (vignette dark-teal to black)
    # Background base
    if t < 2.5:
        bg_color = (8, 16, 15, 255)
    elif 2.5 <= t < 4.0:
        pct = (t - 2.5) / 1.5
        r = int(8 * (1 - pct))
        g = int(16 * (1 - pct))
        b = int(15 * (1 - pct))
        bg_color = (r, g, b, 255)
    else:
        bg_color = (0, 0, 0, 255)

    bg = Image.new("RGBA", (width, height), bg_color)
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Draw background vignette glow
    if t < 4.0:
        light_pct = max(0.0, 1.0 - (t / 4.0)) if t > 2.5 else 1.0
        glow_size = 1300
        glow_mask = Image.new("L", (glow_size, glow_size), 0)
        draw_glow = ImageDraw.Draw(glow_mask)
        for r in range(glow_size):
            alpha = int(85 * light_pct * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
            draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha)
        glow_color = Image.new("RGBA", (glow_size, glow_size), (30, 90, 105, 255))
        bg.paste(glow_color, (cx - glow_size//2, cy - glow_size//2), mask=glow_mask)

    # 2. Embers / Dust particle simulation
    ember_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw_ember = ImageDraw.Draw(ember_mask)
    for e in embers:
        # Move particle based on depth
        e['x'] += e['speed_x'] * e['depth']
        e['y'] += e['speed_y'] * e['depth']
        
        # Wrap around edges
        if e['y'] < -20:
            e['y'] = 1100
            e['x'] = random.uniform(0, 1920)
        if e['x'] < -20 or e['x'] > 1940:
            e['x'] = random.uniform(0, 1920)

        # Pulse alpha over time
        alpha = int(e['max_alpha'] * (0.6 + 0.4 * math.sin(t * 3 + e['x'])))
        # Draw soft amber dot
        sz = int(e['size'] * e['depth'])
        ex, ey = int(e['x']), int(e['y'])
        if 0 < ex < width and 0 < ey < height:
            draw_ember.ellipse((ex - sz, ey - sz, ex + sz, ey + sz), fill=(255, 200, 80, alpha))
            draw_ember.ellipse((ex - sz*2, ey - sz*2, ex + sz*2, ey + sz*2), fill=(255, 200, 80, int(alpha * 0.2)))
    bg = Image.alpha_composite(bg, ember_mask)

    # 3. Logo & Text rendering with different phases
    # Slow continuous zoom in
    logo_scale = 0.95 + 0.08 * (t / 6.0)
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    logo_temp = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
    
    # Coordinates of logo placement
    lx = cx - current_w // 2
    ly = cy - current_w // 2

    # Draw phases:
    # Phase 1 (0.0s - 1.8s): The stone face crystallizes out of golden energy veins
    # Phase 2 (1.8s - 2.8s): The face is solid, but the text is still just glowing lines
    # Phase 3 (2.8s - 3.8s): Gold sweep transforms text into solid 3D gold
    # Phase 4 (3.8s - 6.0s): Solid state, slow zoom, fade out

    if t < 1.8:
        # Growing golden cracks mask
        crack_pct = t / 1.8
        
        # Separate alpha of logo
        r_l, g_l, b_l, a_l = logo_temp.split()
        
        # Multiply logo alpha with growing pattern
        # Let's fade in the logo gradually but keep the cracks glowing bright gold
        logo_fade_alpha = int(255 * (crack_pct ** 2))
        a_faded = a_l.point(lambda x: int(x * (logo_fade_alpha / 255.0)))
        logo_faded = Image.merge("RGBA", (r_l, g_l, b_l, a_faded))

        # Paste faded logo
        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_faded, (lx, ly), mask=logo_faded)
        bg = Image.alpha_composite(bg, logo_canvas)

        # Draw glowing growing veins on top of the logo
        vein_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_veins = ImageDraw.Draw(vein_mask)
        random.seed(444)
        num_veins = int(35 * crack_pct)
        for i in range(num_veins):
            # Veins spreading from center of logo
            sx, sy = cx + random.randint(-80, 80), cy + random.randint(-120, 40)
            curr_x, curr_y = sx, sy
            for s in range(15):
                angle = random.uniform(0, 2*math.pi)
                length = random.uniform(10, 25)
                nx = curr_x + int(length * math.cos(angle))
                ny = curr_y + int(length * math.sin(angle))
                
                alpha_val = int(255 * (1 - s / 15.0) * (1 - crack_pct * 0.3))
                draw_veins.line((curr_x, curr_y, nx, ny), fill=(255, 215, 0, alpha_val), width=max(1, int(3 * (1 - s/15.0))))
                curr_x, curr_y = nx, ny
        
        bg = Image.alpha_composite(bg, vein_mask)

    elif 1.8 <= t < 2.8:
        # Face is fully visible, text is glowing gold lines
        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_temp, (lx, ly), mask=logo_temp)
        
        # Make the text at the bottom overlayed with an intense golden glow
        text_glow = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        draw_glow = ImageDraw.Draw(text_glow)
        # Text region is approximately at the bottom 25% of the logo
        # Draw a bright glowing yellow overlay on the text
        draw_glow.rectangle((0, int(current_w * 0.72), current_w, int(current_w * 0.92)), fill=(255, 230, 100, 150))
        
        # Intersect with logo alpha
        r_t, g_t, b_t, a_t = text_glow.split()
        r_l, g_l, b_l, a_l = logo_temp.split()
        combined_alpha = Image.merge("L", (a_l,)).copy()
        combined_alpha.paste(a_t, (0, 0), mask=a_t)
        
        logo_glowing_text = Image.new("RGBA", (current_w, current_w))
        logo_glowing_text.paste(logo_temp, (0, 0))
        logo_glowing_text.paste(text_glow, (0, 0), mask=combined_alpha)
        
        logo_canvas.paste(logo_glowing_text, (lx, ly), mask=logo_glowing_text)
        bg = Image.alpha_composite(bg, logo_canvas)

    elif 2.8 <= t < 3.8:
        # Transformation sweep moving from left to right
        sweep_pct = (t - 2.8) / 1.0
        sweep_x = int(lx + current_w * sweep_pct)

        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_temp, (lx, ly), mask=logo_temp)

        # To the left of sweep_x: fully solidified gold logo (base logo)
        # To the right of sweep_x: glowing text logo
        # We will split the logo image into two parts at sweep_x
        # 1. Glowing text part
        text_glow = Image.new("RGBA", (current_w, current_w), (0, 0, 0, 0))
        draw_glow = ImageDraw.Draw(text_glow)
        draw_glow.rectangle((0, int(current_w * 0.72), current_w, int(current_w * 0.92)), fill=(255, 230, 100, 150))
        r_l, g_l, b_l, a_l = logo_temp.split()
        combined_alpha = Image.merge("L", (a_l,)).copy()
        combined_alpha.paste(text_glow.split()[3], (0, 0), mask=text_glow.split()[3])
        
        glowing_logo = Image.new("RGBA", (current_w, current_w))
        glowing_logo.paste(logo_temp, (0, 0))
        glowing_logo.paste(text_glow, (0, 0), mask=combined_alpha)

        # Crop them horizontally
        local_sweep_x = int(current_w * sweep_pct)
        
        final_logo_temp = Image.new("RGBA", (current_w, current_w))
        
        # Left side (solidified)
        solid_part = logo_temp.crop((0, 0, local_sweep_x, current_w))
        final_logo_temp.paste(solid_part, (0, 0))
        
        # Right side (glowing)
        glow_part = glowing_logo.crop((local_sweep_x, 0, current_w, current_w))
        final_logo_temp.paste(glow_part, (local_sweep_x, 0))

        # Draw the bright sweep line at the dividing point
        draw_sweep = ImageDraw.Draw(final_logo_temp)
        sweep_line_w = 20
        for offset in range(-sweep_line_w, sweep_line_w):
            dist = abs(offset)
            intensity = int(255 * (1 - dist / sweep_line_w))
            draw_sweep.line((local_sweep_x + offset, 0, local_sweep_x + offset, current_w), fill=(255, 240, 200, intensity), width=1)

        logo_canvas.paste(final_logo_temp, (lx, ly), mask=logo_temp)
        bg = Image.alpha_composite(bg, logo_canvas)

    else:
        # Full solidified state
        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_temp, (lx, ly), mask=logo_temp)
        bg = Image.alpha_composite(bg, logo_canvas)

    # 4. Global Outro Fade Out (last second)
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
    print(f"Alternative Intro generated successfully at: {output_video_path}")
    shutil.rmtree(frames_dir)
    print("Cleaned up temporary frames.")
else:
    print("Error during video compilation:")
    print(result.stderr)
