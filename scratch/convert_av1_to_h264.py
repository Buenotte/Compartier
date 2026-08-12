import os
import subprocess
import json
import sys

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def is_av1(file_path):
    cmd = [
        "ffprobe", "-v", "quiet", 
        "-print_format", "json", 
        "-show_streams", 
        file_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video":
                return stream.get("codec_name") == "av1"
    except Exception as e:
        print(f"Error checking {file_path}: {e}")
    return False

def convert_to_h264(file_path):
    temp_path = file_path.replace(".mp4", "_temp_h264.mp4")
    # Transcode to H.264 using h264_mf (Windows Media Foundation hardware acceleration), copy audio
    cmd = [
        "ffmpeg", "-y", 
        "-i", file_path, 
        "-c:v", "h264_mf", 
        "-b:v", "5M", 
        "-c:a", "copy", 
        temp_path
    ]
    print(f"Running conversion for: {os.path.basename(file_path)}")
    try:
        subprocess.run(cmd, check=True)
        # Remove original and rename temp
        os.remove(file_path)
        os.rename(temp_path, file_path)
        print(f"✓ Successfully converted {os.path.basename(file_path)} to H.264")
        return True
    except Exception as e:
        print(f"✗ Failed to convert {os.path.basename(file_path)}: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False

def main():
    folder = r"C:\Projekte\Compartier\themes\kirienko\assets\videos"
    print("Scanning for AV1 encoded videos in:", folder)
    print("-" * 80)
    
    av1_files = []
    for file in os.listdir(folder):
        if file.endswith(".mp4"):
            path = os.path.join(folder, file)
            if is_av1(path):
                av1_files.append(path)
                
    # Sort by file size so the shorter video (10m) transcodes first
    av1_files.sort(key=lambda p: os.path.getsize(p))
                
    if not av1_files:
        print("No AV1 videos found! All videos are already using compatible codecs.")
        return
        
    print(f"Found {len(av1_files)} AV1 video(s):")
    for f in av1_files:
        print(f" - {os.path.basename(f)}")
    print("-" * 80)
    
    # We will convert them one by one
    converted_count = 0
    for f in av1_files:
        if convert_to_h264(f):
            converted_count += 1
            
    print(f"\nFinished! Converted {converted_count}/{len(av1_files)} videos to H.264.")

if __name__ == "__main__":
    main()
