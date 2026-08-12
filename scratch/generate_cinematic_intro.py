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

# We want to create:
# - A wise stone face profile close-up zoom.
# - A sudden, rapid zoom-out (pull-back) and rotation at 2.0s to 3.0s.
# - The COMPARTIER text emerges from cracks (represented by golden energy lines) and solidifies into 3D gold.
# - A transition from a blurry blue-green background to a clean, minimalist dark/black background.
# Let's generate this creatively!

# Background colors
# Start: Dark blue/green (11, 21, 20) with blue/green elements
# End: Pitch black (0, 0, 0)
# We will blend these backgrounds over time.

print("Generating creative reveal frames...")
for f in range(total_frames):
    t = f / fps

    # Create Background Canvas
    # Transition background from dark-greenish-blue to pure black between 2.0s and 3.5s
    if t < 2.0:
        bg_color = (11, 21, 20, 255)
    elif 2.0 <= t < 3.5:
        pct = (t - 2.0) / 1.5
        r = int(11 * (1 - pct))
        g = int(21 * (1 - pct))
        b = int(20 * (1 - pct))
        bg_color = (r, g, b, 255)
    else:
        bg_color = (0, 0, 0, 255)

    bg = Image.new("RGBA", (width, height), bg_color)
    draw_bg = ImageDraw.Draw(bg)
    cx, cy = width // 2, height // 2

    # Draw a moody soft blue/green spotlight in the background that fades out during transition
    if t < 3.5:
        light_pct = max(0.0, 1.0 - (t / 3.5)) if t > 2.0 else 1.0
        glow_size = 1200
        glow_mask = Image.new("L", (glow_size, glow_size), 0)
        draw_glow = ImageDraw.Draw(glow_mask)
        for r in range(glow_size):
            alpha = int(70 * light_pct * (1 - (r / (glow_size/2))**2)) if r < glow_size/2 else 0
            draw_glow.ellipse((glow_size/2 - r, glow_size/2 - r, glow_size/2 + r, glow_size/2 + r), outline=alpha)
        glow_color = Image.new("RGBA", (glow_size, glow_size), (40, 100, 120, 255))
        bg.paste(glow_color, (cx - glow_size//2, cy - glow_size//2), mask=glow_mask)

    # Timing variables:
    # 0.0s - 2.0s: Slow, extreme close-up panning across the texture of the stone face.
    # 2.0s - 3.0s: Rapid pull-back (zoom out) and fast rotation.
    # 3.0s - 4.5s: COMPARTIER golden energy lines emerge from the face and solidify.
    # 4.5s - 6.0s: Final cinematic showcase, slow zoom, fade out.

    if t < 2.0:
        # Panning across the face close-up
        pct = t / 2.0
        # Logo is extremely large
        logo_scale = 3.5 - 0.5 * pct  # Zoom from 3.5x to 3.0x
        # Off-center coordinate to look like we are looking at the cracks/profile closely
        shift_x = int(-200 + 100 * pct)
        shift_y = int(-100 + 50 * pct)
        logo_rot = 5 + 3 * pct  # Slight tilt
        logo_alpha = 255
    elif 2.0 <= t < 3.0:
        # Rapid pull-back and rotation
        pct = (t - 2.0) / 1.0
        # Ease-out cubic for rapid snap
        ease = 1 - (1 - pct)**3
        
        logo_scale = 3.0 - 2.0 * ease  # Shrink from 3.0x to 1.0x
        shift_x = int(-100 * (1 - ease))
        shift_y = int(-50 * (1 - ease))
        # Spin rotation from 8 degrees to 0 degrees (with a slight overshoot or dramatic rotation)
        logo_rot = 8 * (1 - ease) + 360 * ease # Rotate full circle
        logo_alpha = 255
    else:
        # Final slow zoom
        pct = (t - 3.0) / 3.0
        logo_scale = 1.0 + 0.08 * pct
        shift_x = 0
        shift_y = 0
        logo_rot = 0
        logo_alpha = 255

    # Process Logo frame image
    base_logo_w = 600
    current_w = int(base_logo_w * logo_scale)
    
    if current_w > 0:
        # Scale logo
        logo_temp = logo_img.resize((current_w, current_w), Image.Resampling.LANCZOS)
        
        # Rotate logo
        if logo_rot != 0:
            logo_temp = logo_temp.rotate(logo_rot, resample=Image.Resampling.BICUBIC, expand=True)
        
        # Get final dimensions of transformed logo
        lw, lh = logo_temp.size
        
        # Paste centered with shifts
        lx = cx - lw // 2 + shift_x
        ly = cy - lh // 2 + shift_y
        
        # Create a temp frame just for the logo to blend
        logo_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        logo_canvas.paste(logo_temp, (lx, ly), mask=logo_temp)
        
        # Combine
        bg = Image.alpha_composite(bg, logo_canvas)

    # 5. Text emergence: "COMPARTIER" emerging from cracks
    # In the original logo, the text is already present.
    # To make it "emerge from cracks and solidify", we can overlay a glowing golden energy map or write the text over it with custom effect.
    # Between 3.0s and 4.2s: glowing golden energy lines.
    # We will draw a glowing golden mask of the text area.
    # Let's locate the text area. In our circular logo, the text "COMPARTIER" is centered at the bottom.
    # We can create a glowing sweep or draw golden crack lines spreading out.
    if 2.8 <= t < 5.0:
        # Draw golden energy cracks propagating across the screen
        energy_pct = (t - 2.8) / 1.5
        if energy_pct > 1.0:
            energy_pct = 1.0
        
        crack_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_cracks = ImageDraw.Draw(crack_mask)
        
        # Draw lightning-like cracks emanating from the face to the text
        random.seed(12345)
        for i in range(12):
            # Start near center (the face)
            start_x, start_y = cx + random.randint(-100, 100), cy + random.randint(-150, 50)
            curr_x, curr_y = start_x, start_y
            
            # Walk towards bottom where text is
            steps = int(25 * energy_pct)
            for s in range(steps):
                next_x = curr_x + random.randint(-25, 25)
                next_y = curr_y + random.randint(5, 35) # Propagate downwards
                
                # Fading brightness
                brightness = int(255 * (1 - s / 25.0) * (1 - energy_pct * 0.3))
                # Golden color
                draw_cracks.line(
                    (curr_x, curr_y, next_x, next_y),
                    fill=(255, 220, 100, brightness),
                    width=max(1, int(4 * (1 - s / 25.0)))
                )
                curr_x, curr_y = next_x, next_y
        
        bg = Image.alpha_composite(bg, crack_mask)

    # Add a massive lens flare / shockwave light burst at 3.0s (reveal peak)
    if 3.0 <= t < 4.0:
        flare_t = t - 3.0
        flare_intensity = int(200 * math.exp(-4 * flare_t))
        if flare_intensity > 0:
            flare_mask = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw_flare = ImageDraw.Draw(flare_mask)
            # Center light burst
            draw_flare.ellipse((cx - 300, cy - 300, cx + 300, cy + 300), fill=(255, 245, 200, int(flare_intensity * 0.6)))
            # Horizontal flare lines
            draw_flare.rectangle((0, cy - 10, width, cy + 10), fill=(255, 230, 150, int(flare_intensity * 0.4)))
            bg = Image.alpha_composite(bg, flare_mask)

    # 6. Global Fade Out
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
    print(f"Cinematic Reveal Video generated successfully at: {output_video_path}")
    # Clean up temporary frames
    shutil.rmtree(frames_dir)
    print("Cleaned up temporary frames.")
else:
    print("Error during video compilation:")
    print(result.stderr)
