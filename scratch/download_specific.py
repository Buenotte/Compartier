import os
import subprocess

output_dir = r"C:\Projekte\Compartier\themes\google\assets\videos"
urls = [
    "https://www.youtube.com/watch?v=gDkqvqqjMAA",
    "https://www.youtube.com/watch?v=76-Z517SwtM"
]

for url in urls:
    print(f"Downloading {url}...")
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
