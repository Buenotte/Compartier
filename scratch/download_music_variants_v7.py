import os
import subprocess

# Paths
PROJECT_DIR = r"C:\Projekte\Compartier\themes\zummer"
MUSIC_DIR = os.path.join(PROJECT_DIR, "music")

QUERIES = [
    (15, "cinematic atmospheric dark strings background no copyright"),
    (16, "futuristic documentary suspense strings cinematic no copyright"),
    (17, "melancholic cinematic orchestral strings no copyright"),
    (18, "modern classical strings documentary background no copyright"),
    (19, "deep atmospheric strings cinematic no copyright")
]

def download_variant(idx, query):
    output_file = os.path.join(MUSIC_DIR, f"variant_{idx+1}.mp3")
    print(f"Searching for variant {idx+1}: {query}")
    
    search_cmd = [
        "yt-dlp", "--flat-playlist", "--no-download",
        "--print", "%(id)s",
        f"ytsearch1:{query}",
        "--no-warnings", "--quiet"
    ]
    
    try:
        res = subprocess.run(search_cmd, capture_output=True, text=True, timeout=30)
        video_id = res.stdout.strip()
        
        if video_id:
            print(f"Downloading ID: {video_id} to {output_file}")
            dl_cmd = [
                "yt-dlp",
                f"https://www.youtube.com/watch?v={video_id}",
                "-x", "--audio-format", "mp3",
                "-o", output_file,
                "--no-warnings", "--quiet",
                "--no-playlist"
            ]
            subprocess.run(dl_cmd, timeout=120)
            if os.path.exists(output_file):
                print(f"Success: {output_file}")
                return True
    except Exception as e:
        print(f"Error: {e}")
    return False

if __name__ == "__main__":
    for idx, q in QUERIES:
        download_variant(idx, q)
