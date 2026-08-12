import subprocess
import os

# Paths
IMAGE_PATH = r"C:\Projekte\Compartier\assets\intro\debug_center_check.png"
OUTPUT_PATH = r"C:\Projekte\Compartier\assets\intro\debug_animated.mp4"

def animate_image_ffmpeg():
    print(f"Animating {IMAGE_PATH} with FFmpeg...")
    
    # 5 seconds at 24 fps = 120 frames
    # zoompan filter:
    # z: zoom factor per frame. zoom+0.001 means 0.1% zoom per frame.
    # d: duration in frames (120)
    # s: output resolution (1280x720)
    # x, y: centering logic
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", IMAGE_PATH,
        "-vf", "zoompan=z='zoom+0.0008':d=120:s=1280x720:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',format=yuv420p",
        "-c:v", "libx264", "-t", "5", "-preset", "slow", "-crf", "18",
        OUTPUT_PATH
    ]
    
    subprocess.run(cmd, check=True)
    print(f"Successfully created {OUTPUT_PATH}")

if __name__ == "__main__":
    animate_image_ffmpeg()
