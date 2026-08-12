import os
import subprocess
import sys

# Paths
PROJECT_DIR = r"C:\Projekte\Compartier\themes\zummer"
MUSIC_DIR = os.path.join(PROJECT_DIR, "music")
os.makedirs(MUSIC_DIR, exist_ok=True)

QUERIES = [
    "cyber-cinematic futuristic orchestral no copyright no piano",
    "dark synthwave ambient documentary no copyright",
    "industrial minimalist pulse cinematic no copyright",
    "modern cinematic ambient electronic no copyright no piano",
    "atmospheric futuristic strings documentary no copyright"
]

def download_variant(idx, query):
    output_file = os.path.join(MUSIC_DIR, f"variant_{idx+1}.mp3")
    print(f"Searching for variant {idx+1}: {query}")
    
    # Search for top result
    search_cmd = [
        "yt-dlp", "--flat-playlist", "--no-download",
        "--print", "%(id)s",
        f"ytsearch1:{query}",
        "--match-filter", "duration>120 & duration<600",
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
                "--audio-quality", "5",
                "-o", output_file,
                "--no-warnings", "--quiet",
                "--no-playlist"
            ]
            subprocess.run(dl_cmd, timeout=120)
            if os.path.exists(output_file):
                print(f"Success: {output_file}")
                return True
        else:
            print(f"No results found for variant {idx+1}")
    except Exception as e:
        print(f"Error downloading variant {idx+1}: {e}")
    return False

if __name__ == "__main__":
    for i, q in enumerate(QUERIES):
        download_variant(i, q)
