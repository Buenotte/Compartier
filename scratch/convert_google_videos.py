import os
import subprocess
import json
import sys

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def get_video_info(file_path):
    cmd = [
        "ffprobe", "-v", "quiet", 
        "-print_format", "json", 
        "-show_streams", 
        file_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        codec = None
        height = None
        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video":
                codec = stream.get("codec_name")
                height = stream.get("height")
                break
        return codec, height
    except Exception as e:
        print(f"Error checking {file_path}: {e}")
    return None, None

def convert_to_h264_aac(file_path, height):
    temp_path = file_path.replace(".mp4", "_temp_h264.mp4")
    import time
    for _ in range(5):
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                break
            except PermissionError:
                time.sleep(1)
        else:
            break
        
    # Transcode video to H.264 (libx264) and audio to AAC
    # We use -preset ultrafast to speed up transcoding
    cmd = [
        "ffmpeg", "-y", 
        "-i", file_path
    ]
    
    # If resolution is larger than 720p, downscale to 720p to accelerate conversion & playability
    if height and height > 720:
        cmd.extend(["-vf", "scale=-2:720"])
        
    cmd.extend([
        "-c:v", "libx264", 
        "-preset", "ultrafast", 
        "-crf", "23", 
        "-c:a", "aac", 
        "-b:a", "192k",
        temp_path
    ])
    
    print(f"Running conversion for: {os.path.basename(file_path)} (Height: {height}p) -> H.264 720p...")
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Remove original and rename temp
        if os.path.exists(file_path):
            os.remove(file_path)
        os.rename(temp_path, file_path)
        print(f"✓ Successfully converted {os.path.basename(file_path)} to H.264 / AAC")
        return True
    except Exception as e:
        print(f"✗ Failed to convert {os.path.basename(file_path)}: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False

def main():
    folder = r"C:\Projekte\Compartier\themes\google\assets\videos"
    print("Scanning for non-H.264 encoded videos in:", folder)
    print("-" * 80)
    
    incompatible_files = []
    for file in os.listdir(folder):
        if file.endswith(".mp4") and "_temp_h264" not in file:
            path = os.path.join(folder, file)
            codec, height = get_video_info(path)
            print(f"File: {file} - Codec: {codec} - Height: {height}")
            if codec and codec != "h264":
                incompatible_files.append((path, codec, height))
                
    if not incompatible_files:
        print("\nNo incompatible videos found! All videos are already using H.264.")
        return
        
    print("-" * 80)
    print(f"Found {len(incompatible_files)} video(s) that need conversion (non-H.264):")
    for f, c, h in incompatible_files:
        print(f" - {os.path.basename(f)} ({c}, {h}p)")
    print("-" * 80)
    
    # Convert them one by one
    converted_count = 0
    for f, _, h in incompatible_files:
        if convert_to_h264_aac(f, h):
            converted_count += 1
            
    print(f"\nFinished! Converted {converted_count}/{len(incompatible_files)} videos to universally compatible H.264 / AAC.")

if __name__ == "__main__":
    main()
