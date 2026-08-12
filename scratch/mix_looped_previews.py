import os
import subprocess
from imageio_ffmpeg import get_ffmpeg_exe

# Paths
PROJECT_DIR = r"C:\Projekte\Compartier\themes\zummer"
VO_PATH = os.path.join(PROJECT_DIR, "audio", "voiceover.mp3")
MUSIC_DIR = os.path.join(PROJECT_DIR, "music")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output", "music_previews")
os.makedirs(OUTPUT_DIR, exist_ok=True)

FFMPEG = get_ffmpeg_exe()

def mix_loop_preview(idx):
    music_path = os.path.join(MUSIC_DIR, f"variant_{idx}.mp3")
    output_path = os.path.join(OUTPUT_DIR, f"preview_{idx}_looped.mp3")
    
    if not os.path.exists(music_path):
        print(f"Music variant {idx} missing.")
        return
        
    print(f"Mixing looped preview {idx}...")
    
    # -stream_loop -1 loops the music input
    # amix duration=first ensures it stops when VO ends
    cmd = [
        FFMPEG, "-y",
        "-i", VO_PATH,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex", "[1:a]volume=0.15[a1];[0:a][a1]amix=inputs=2:duration=first:dropout_transition=2",
        "-c:a", "libmp3lame", "-q:a", "4",
        output_path
    ]
    
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"Success: {output_path}")
    except Exception as e:
        print(f"Error mixing {idx}: {e}")

if __name__ == "__main__":
    if not os.path.exists(VO_PATH):
        print("Voiceover missing!")
    else:
        for i in [5, 13]:
            mix_loop_preview(i)
