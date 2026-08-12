import subprocess
import os
from imageio_ffmpeg import get_ffmpeg_exe

ffmpeg = get_ffmpeg_exe()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT = os.path.join(BASE_DIR, "themes", "echosoul")

input1 = os.path.join(BASE_DIR, "assets", "intro", "intro_final.mp4")
input2 = os.path.join(PROJECT, "intro", "echosoul_intro_text.mp4")
input3 = os.path.join(PROJECT, "output", "echosoul_5min.mp4")
output = os.path.join(PROJECT, "output", "echosoul_final_combined.mp4")

filter_complex = (
    "[0:v]scale=1280:720,fps=24,setsar=1,format=yuv420p[v0];"
    "[1:v]scale=1280:720,fps=24,setsar=1,format=yuv420p[v1];"
    "[2:v]scale=1280:720,fps=24,setsar=1,format=yuv420p[v2];"
    "[0:a]aresample=48000[a0];"
    "[1:a]aresample=48000[a1];"
    "[2:a]aresample=48000[a2];"
    "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]"
)

cmd = [
    ffmpeg,
    "-y",
    "-i", input1,
    "-i", input2,
    "-i", input3,
    "-filter_complex", filter_complex,
    "-map", "[v]",
    "-map", "[a]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-c:a", "aac",
    output
]

print("Running FFmpeg concatenation...")
subprocess.run(cmd, check=True)
print(f"Successfully created {output}")
