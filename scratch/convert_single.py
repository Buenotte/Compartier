import os
import subprocess
import time

input_path = r"C:\Projekte\Compartier\themes\google\assets\videos\7Kn-KxCQjI8.mp4"
temp_path = r"C:\Projekte\Compartier\themes\google\assets\videos\7Kn-KxCQjI8_temp_h264.mp4"

if not os.path.exists(input_path):
    print(f"Error: Input file {input_path} does not exist.")
    exit(1)

# Clean up any leftover temp files
for _ in range(5):
    if os.path.exists(temp_path):
        try:
            os.remove(temp_path)
            break
        except PermissionError:
            time.sleep(1)

print(f"Starting conversion for 7Kn-KxCQjI8.mp4 to H.264 (720p)...")

# Build ffmpeg command
cmd = [
    "ffmpeg", "-y",
    "-i", input_path,
    "-vf", "scale=-2:720",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-c:a", "aac",
    "-b:a", "192k",
    temp_path
]

try:
    # Run ffmpeg redirecting stdout/stderr to DEVNULL to prevent deadlock
    res = subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Check if conversion output is generated and has size
    if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
        # Delete original
        for _ in range(5):
            try:
                os.remove(input_path)
                break
            except PermissionError:
                print("Waiting for file lock on original to release...")
                time.sleep(2)
                
        # Rename temp to original
        os.rename(temp_path, input_path)
        print("✓ Successfully converted 7Kn-KxCQjI8.mp4 to H.264 (720p).")
    else:
        print("✗ Error: Output file was not generated or is empty.")
except Exception as e:
    print(f"✗ Failed to convert: {e}")
    if os.path.exists(temp_path):
        try:
            os.remove(temp_path)
        except:
            pass
