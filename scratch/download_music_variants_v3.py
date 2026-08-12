import os
import subprocess

# Paths
PROJECT_DIR = r"C:\Projekte\Compartier\themes\zummer"
MUSIC_DIR = os.path.join(PROJECT_DIR, "music")

QUERIES = [
    (5, "ethereal electronic cinematic no copyright"),
    (6, "cinematic lo-fi documentary no copyright"),
    (7, "dark bass ambient background music no copyright"),
    (8, "techno documentary background music no copyright"),
    (9, "modern minimalist strings cinematic no copyright")
]

def download_variant(idx, query):
    output_file = os.path.join(MUSIC_DIR, f"variant_{idx+1}.mp3")
    if os.path.exists(output_file):
        print(f"Variant {idx+1} already exists.")
        return
        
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
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    for idx, q in QUERIES:
        download_variant(idx, q)
