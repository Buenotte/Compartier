import os
import subprocess

video_path = r"C:\Projekte\Compartier\assets\compartier_intro_eclipse.mp4"
music_dir = r"C:\Projekte\Compartier\themes\navalny\music"
output_dir = r"C:\Projekte\Compartier\assets"

# 5 more music file names (music_07, music_08, music_09, music_10, music_11)
music_variants = ["music_07.mp3", "music_08.mp3", "music_09.mp3", "music_10.mp3", "music_11.mp3"]

for i, m_name in enumerate(music_variants, 7):
    music_path = os.path.join(music_dir, m_name)
    output_video_path = os.path.join(output_dir, f"compartier_intro_eclipse_music{i}.mp4")
    
    if not os.path.exists(music_path):
        print(f"Error: Music file {music_path} not found.")
        continue

    print(f"Adding {m_name} to intro (Variant {i})...")
    
    # FFmpeg command to merge audio and apply fade-in/fade-out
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
