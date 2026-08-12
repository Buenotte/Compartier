import os
import subprocess

folder = r"C:\Projekte\Compartier\themes\google\assets\videos"
files = ['76-Z517SwtM.mp4', '7Kn-KxCQjI8.mp4', 'gDkqvqqjMAA.mp4', 'gjVX47dLlN8.mp4', 'sYK2SJ7WRU8.mp4']

for f in files:
    path = os.path.join(folder, f)
    if os.path.exists(path):
        cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            duration = float(res.stdout.strip())
            print(f"File: {f} | Duration: {duration:.2f}s ({duration/60:.2f}m)")
        except Exception as e:
            print(f"Error checking {f}: {e}")
    else:
        print(f"File: {f} does not exist")
