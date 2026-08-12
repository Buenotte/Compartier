import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

output_dir = r"C:\Projekte\Compartier\themes\stillermann\assets\videos"
os.makedirs(output_dir, exist_ok=True)

urls = [
    "https://www.youtube.com/watch?v=hscBvngx3iY",
    "https://www.youtube.com/watch?v=EfW0qp8DJyw",
    "https://www.youtube.com/watch?v=_OxyV-ifO-s",
    "https://www.youtube.com/watch?v=dO6VZd601qI",
    "https://www.youtube.com/watch?v=omSpmbraNjc",
]

# Force H.264 (avc1) video + AAC audio to avoid AV1/VP9 playback issues.
# Falls back to best available H.264 if 1080p is not present.
FORMAT = "bestvideo[ext=mp4][vcodec^=avc1]+bestaudio[ext=m4a]/bestvideo[ext=mp4][vcodec^=avc]+bestaudio[ext=m4a]/best[ext=mp4][vcodec^=avc1]/best[ext=mp4]"

for i, url in enumerate(urls, 1):
    print(f"\n[{i}/{len(urls)}] Downloading {url} ...")
    cmd = [
        "yt-dlp",
        "-f", FORMAT,
        "--merge-output-format", "mp4",
        "-o", os.path.join(output_dir, "%(id)s.%(ext)s"),
        url,
    ]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in process.stdout:
        print(line.strip())
    process.wait()
    if process.returncode == 0:
        print(f"-> OK: {url}")
    else:
        print(f"-> ERROR (exit {process.returncode}): {url}")

# Final codec verification
print("\n" + "=" * 60)
print("Final codec check:")
for f in sorted(os.listdir(output_dir)):
    if not f.endswith(".mp4"):
        continue
    path = os.path.join(output_dir, f)
    try:
        codec = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name",
             "-of", "default=noprint_wrappers=1:nokey=1", path],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception as e:
        codec = f"ERROR: {e}"
    size = os.path.getsize(path) / 1024 / 1024
    status = "OK" if codec == "h264" else f"PROBLEM ({codec})"
    print(f"  {f}: {codec}  {size:.0f} MB  [{status}]")

print("\nAll done!")
