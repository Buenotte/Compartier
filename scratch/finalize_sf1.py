import os, time, shutil, subprocess

videos_dir = r"C:\Projekte\Compartier\themes\kirienko\assets\videos"
temp = os.path.join(videos_dir, "SF1XS6ViMC0_temp_h264.mp4")
final = os.path.join(videos_dir, "SF1XS6ViMC0.mp4")

if os.path.exists(temp):
    print(f"Temp size: {os.path.getsize(temp) / 1024 / 1024:.0f} MB")
    # Copy instead of rename to bypass Windows lock
    print("Copying temp -> final...")
    shutil.copy2(temp, final)
    # Try to remove temp
    for i in range(10):
        try:
            os.remove(temp)
            print("Temp file removed.")
            break
        except PermissionError:
            print(f"  Temp still locked (attempt {i+1}), waiting 3s...")
            time.sleep(3)
    else:
        print("Warning: could not remove temp file, leaving it.")
else:
    print("No temp file found - already finalized or missing.")

print()
print("=== Final codec check ===")
for f in sorted(os.listdir(videos_dir)):
    if not f.endswith(".mp4") or "temp" in f:
        continue
    path = os.path.join(videos_dir, f)
    try:
        codec = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name",
             "-of", "default=noprint_wrappers=1:nokey=1", path],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception as e:
        codec = f"ERROR ({e})"
    size = os.path.getsize(path) / 1024 / 1024
    status = "✓ OK" if codec == "h264" else f"✗ PROBLEM: {codec}"
    print(f"  {f}: {codec}  ({size:.0f} MB)  [{status}]")
