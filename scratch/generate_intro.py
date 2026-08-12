import os
import subprocess

# Paths
avatar_path = r"C:\Projekte\Compartier\assets\avatar\stone_face_safe_circular.png"
output_dir = r"C:\Projekte\Compartier\assets"
os.makedirs(output_dir, exist_ok=True)
output_video_path = os.path.join(output_dir, "compartier_intro.mp4")

# Let's create a 6-second video using ffmpeg with:
# 1. 1080p output (1920x1080)
# 2. A dark textured background (scale the avatar down and center it)
# 3. A smooth zoom-in effect (from scale 0.9 to 1.1)
# 4. Fade-in at start (1s) and Fade-out at end (1s)
# 5. Output format H.264 (MP4) compatible with YouTube

# Command with ffmpeg zoompan filter
# The avatar is PNG with transparent corners. We overlay it on a dark green/black solid background color (11, 21, 20).
# Zoompan formula: zoom in from 1.0 to 1.1 over 150 frames (6 seconds at 25 fps).
# zoom_step = 0.1 / 150 = 0.000666
# Zoompan will crop a sub-region, so we need to set zoompan scale properly.
# To keep the image clean, we set input size to 1920x1080 and overlay the avatar.
# Let's write a filter script.

# Background color: #0b1514 (from the average color of original avatar corners: 11, 21, 20)
# To create a premium look, we create a 1920x1080 canvas, scale the avatar to 600x600, then zoom it.
cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", avatar_path,
    "-f", "lavfi", "-i", "color=c=0x0b1514:s=1920x1080:d=6",
    "-filter_complex", (
        "[0:v]scale=600:600[logo];"
        "[logo]pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x00000000[padded_logo];"
        "[padded_logo]zoompan=z='zoom+0.0007':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1920x1080[zoomed];"
        "[1:v][zoomed]overlay=x=0:y=0:shortest=1[video];"
        "[video]fade=t=in:st=0:d=1,fade=t=out:st=5:d=1[outv]"
    ),
    "-map", "[outv]",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-r", "25",
    output_video_path
]

print("Running command: " + " ".join(cmd))
result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

if result.returncode == 0:
    print(f"Video generated successfully at: {output_video_path}")
else:
    print("Error during video generation:")
    print(result.stderr)
