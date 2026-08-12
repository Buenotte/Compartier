import os
import re
import subprocess

links_file = r"C:\Projekte\Compartier\themes\google\assets\videos\links.txt"
output_dir = r"C:\Projekte\Compartier\themes\google\assets\videos"

os.makedirs(output_dir, exist_ok=True)

if not os.path.exists(links_file):
    print(f"Error: Links file not found at {links_file}")
    exit(1)

with open(links_file, "r", encoding="utf-8") as f:
    content = f.read()

# Parse YouTube URLs using regex
# We handle both standard watch?v= and short urls, with or without &t= parameters
urls = re.findall(r"https://www\.youtube\.com/watch\?v=[a-zA-Z0-9_-]+", content)
# Deduplicate links preserving order
urls = list(dict.fromkeys(urls))

print(f"Found {len(urls)} unique YouTube video URLs to download:")
for i, url in enumerate(urls, 1):
    print(f"{i}. {url}")

print("\nStarting download using yt-dlp...")

for i, url in enumerate(urls, 1):
    print(f"\n[{i}/{len(urls)}] Downloading {url}...")
    
    # We download in mp4 format, bestvideo+bestaudio merged, or best single file
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", os.path.join(output_dir, "%(id)s.%(ext)s"),
        url
    ]
    
    try:
        # Run yt-dlp
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0:
            print(f"-> Successfully downloaded to {output_dir}")
        else:
            print(f"-> Error downloading video:")
            print(result.stderr)
    except Exception as e:
        print(f"-> Exception occurred: {e}")

print("\nAll downloads finished!")
