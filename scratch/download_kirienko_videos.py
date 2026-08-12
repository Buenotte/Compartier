import os
import subprocess
import glob

output_dir = r"C:\Projekte\Compartier\themes\kirienko\assets\videos"
os.makedirs(output_dir, exist_ok=True)

urls = [
    "https://www.youtube.com/watch?v=SF1XS6ViMC0",
    "https://www.youtube.com/watch?v=HWa5rDMRFcY&t=625s",
    "https://www.youtube.com/watch?v=5za-snWHhxA",
    "https://www.youtube.com/watch?v=vL7T_uR5QRM"
]

# Clean up any residual incomplete files from previous attempts
print("Cleaning up old temporary files in output directory...")
temp_patterns = ["*.temp.mp4", "*.part", "*.f140.m4a", "*.f399.mp4"]
for pattern in temp_patterns:
    for f in glob.glob(os.path.join(output_dir, pattern)):
        try:
            print(f"Removing {os.path.basename(f)}")
            os.remove(f)
        except Exception as e:
            print(f"Could not remove {f}: {e}")

for i, url in enumerate(urls, 1):
    print(f"\n[{i}/{len(urls)}] Downloading {url}...")
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", os.path.join(output_dir, "%(id)s.%(ext)s"),
        url
    ]
    try:
        # Run yt-dlp and print output live
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            print(line.strip())
        process.wait()
        if process.returncode == 0:
            print(f"-> Successfully downloaded/merged {url}")
        else:
            print(f"-> Error downloading video (exit code {process.returncode})")
    except Exception as e:
        print(f"-> Exception occurred: {e}")

print("\nDone downloading Kirienko theme videos!")
