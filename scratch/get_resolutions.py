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
            width = None
            height = None
            for stream in data.get("streams", []):
                if stream.get("codec_type") == "video":
                    width = stream.get("width")
                    height = stream.get("height")
            print(f"File: {file} | Width: {width} | Height: {height}")
        except Exception as e:
            print(f"Error: {e}")
