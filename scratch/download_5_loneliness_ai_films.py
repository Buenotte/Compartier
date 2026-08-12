import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=FzFhacFUkFo", # Gravity Of Loneliness | AI Short
        "https://www.youtube.com/watch?v=_PH9FDptKII", # Artificial Paradise | A Lonely Man in a Perfect AI City
        "https://www.youtube.com/watch?v=8GjPtrvc81s", # ADDICTED | Sci-Fi Thriller AI Short Film
        "https://www.youtube.com/watch?v=XmgoBT46VIs", # 2050: A World of AI and Isolation
        "https://www.youtube.com/watch?v=i1vQtRoa7GM"  # The AI That Felt Too Much | Digital Requiem Sci-Fi Trailer
    ]
    
    for link in links:
        match = re.search(r"(?:v=|\/v\/|embed\/|youtu\.be\/|\/shorts\/)([a-zA-Z0-9_-]{11})", link)
        if match:
            video_id = match.group(1)
            output_name = f"yt_{video_id}.mp4"
            output_path = os.path.join(downloads_dir, output_name)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 100_000:
                print(f"[SKIP] Already downloaded: {output_name}")
                continue
                
            print(f"[DOWNLOAD] Starting {link} -> {output_path}")
            # Force standard H264 video codec and M4A audio codec
            dl_cmd = [
                "yt-dlp",
                link,
                "-f", "bestvideo[height<=720][vcodec^=avc]+bestaudio[ext=m4a]/best[height<=720][vcodec^=avc]",
                "--merge-output-format", "mp4",
                "-o", output_path,
                "--no-playlist", "--quiet", "--no-warnings"
            ]
            try:
                subprocess.run(dl_cmd, check=True)
                print(f"[OK] Downloaded successfully: {output_name}")
            except Exception as e:
                print(f"[ERROR] Failed to download {link}: {e}")
        else:
            print(f"[ERROR] Could not parse video ID from link: {link}")

if __name__ == "__main__":
    main()
