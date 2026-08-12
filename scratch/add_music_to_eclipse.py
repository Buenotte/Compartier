import os
import subprocess

video_path = r"C:\Projekte\Compartier\assets\compartier_intro_eclipse.mp4"
music_dir = r"C:\Projekte\Compartier\themes\navalny\music"
output_dir = r"C:\Projekte\Compartier\assets"

# 3 different music file names
music_variants = ["music_01.mp3", "music_02.mp3", "music_03.mp3"]

for i, m_name in enumerate(music_variants, 1):
    music_path = os.path.join(music_dir, m_name)
    output_video_path = os.path.join(output_dir, f"compartier_intro_eclipse_music{i}.mp4")
    
    if not os.path.exists(music_path):
        print(f"Error: Music file {music_path} not found.")
        continue

    print(f"Adding {m_name} to intro (Variant {i})...")
    
    # FFmpeg command:
    # 1. Takes video and music inputs
    # 2. Maps video from input 0, and audio from input 1
    # 3. Applies audio fade-in (0-1s) and fade-out (5-6s)
    # 4. Sets duration to 6 seconds (-t 6)
    # 5. Codes audio as aac and copies video stream directly (-c:v copy)
    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", music_path,
        "-filter_complex", "[1:a]afade=t=in:ss=0:d=1,afade=t=out:st=5:d=1[aout]",
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", "6",
        output_video_path
    ]
    
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode == 0:
        print(f"Successfully generated: {output_video_path}")
    else:
        print(f"Error mixing Variant {i}:")
        print(result.stderr)
