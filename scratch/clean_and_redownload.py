import os
import subprocess

output_dir = r"C:\Projekte\Compartier\themes\google\assets\videos"

# Delete partial files for gDkqvqqjMAA
for ext in [".f140.m4a", ".f397.mp4.part", ".mp4.part", ".temp.mp4", ".mp4"]:
    fp = os.path.join(output_dir, f"gDkqvqqjMAA{ext}")
    if os.path.exists(fp):
        try:
            os.remove(fp)
            print(f"Removed partial file: {fp}")
        except Exception as e:
            print(f"Could not remove {fp}: {e}")

# Try to download again cleanly
url = "https://www.youtube.com/watch?v=gDkqvqqjMAA"
print(f"Downloading {url} cleanly...")
cmd = [
    "yt-dlp",
    "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "--merge-output-format", "mp4",
    "-o", os.path.join(output_dir, "%(id)s.%(ext)s"),
    url
]
res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode == 0:
    print(f"Successfully downloaded {url}")
else:
    print(f"Error downloading {url}:")
    print(res.stderr)
