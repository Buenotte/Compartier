import os
import subprocess

# Paths
PROJECT_DIR = r"C:\Projekte\Compartier\themes\zummer"
MUSIC_DIR = os.path.join(PROJECT_DIR, "music")

QUERIES = [
    (25, "industrial electronic pulse no strings no copyright"),
    (26, "dark minimalist tech driving beat no copyright"),
    (27, "cinematic hybrid percussion synths no copyright"),
    (28, "glitchy IDM documentary background no copyright"),
    (29, "atmospheric dark synths deep textures no strings no copyright")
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
