import os
import subprocess
import json

folder = r"C:\Projekte\Compartier\themes\google\assets\videos"
for file in os.listdir(folder):
    if file.endswith(".mp4"):
        path = os.path.join(folder, file)
        cmd = [
            "ffprobe", "-v", "quiet", 
            "-print_format", "json", 
            "-show_streams", 
            path
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(res.stdout)
            video_codec = None
            audio_codec = None
            for stream in data.get("streams", []):
                if stream.get("codec_type") == "video":
                    video_codec = stream.get("codec_name")
                elif stream.get("codec_type") == "audio":
                    audio_codec = stream.get("codec_name")
            print(f"File: {file} | Video Codec: {video_codec} | Audio Codec: {audio_codec}")
        except Exception as e:
            print(f"Error checking {file}: {e}")
