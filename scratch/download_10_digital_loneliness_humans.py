import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=dD5NoCchjnI", # Digital Love - Swipe Left swipe right
        "https://www.youtube.com/watch?v=ulnGx6MPxeY", # Digital Loneliness | ObaVerse AI
        "https://www.youtube.com/watch?v=dvxQrtYKIZ8", # Loneliness | AI Short-movie
        "https://www.youtube.com/watch?v=3QuGag8xomI", # TO BE SEEN | AI short film (Screen isolation)
        "https://www.youtube.com/watch?v=79p2PrsuL_E", # Scroll to Darkness | Screen Addiction AI Film
        "https://www.youtube.com/watch?v=VqaGAARp6hQ", # Stop Scrolling | Phone Addiction AI Short
        "https://www.youtube.com/watch?v=DbmXWtwly4o", # Addict | Phone Addiction AI Mini Film
        "https://www.youtube.com/watch?v=gwdTx6D__qE", # Post-Reality: The Digital Mirage | AI Film Trailer
        "https://www.youtube.com/watch?v=spc4Y9KvPLI", # Offline Love | Social Media & AI Dating
        "https://www.youtube.com/watch?v=WcOowCucHo4"  # BLUE BUDDHA | Human Loneliness AI Drama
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
                
            # Handle potential Windows rename file locking issues
            temp_path = os.path.join(downloads_dir, f"yt_{video_id}.temp.mp4")
            if os.path.exists(temp_path) and not os.path.exists(output_path):
                try:
                    os.rename(temp_path, output_path)
                    print(f"[OK] Manually renamed temp file to {output_name}")
                except Exception as e:
                    print(f"[ERROR] Failed manual rename for {video_id}: {e}")
        else:
            print(f"[ERROR] Could not parse video ID from link: {link}")

if __name__ == "__main__":
    main()
