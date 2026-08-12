import yt_dlp
import os
import sys
import concurrent.futures

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

videos = [
    {
        "url": "https://www.youtube.com/watch?v=V1g3ejbHUDg",
        "filename": "AI — Wolves of the North.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=_yJTUItEAEE",
        "filename": "AI — Winter Howls.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=tvAx_3qEHeQ",
        "filename": "AI — The Wolf King.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=UD6VZaZ1Orw",
        "filename": "AI — Enchanted Clearing with Wolf.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=UUJMr5FZ00Q",
        "filename": "AI — The Wolves Awakening.mp4"
    }
]

def download_video(url, filename, out_dir):
    outtmpl = os.path.join(out_dir, filename.replace(".mp4", ".%(ext)s"))
    # Format: best H.264 video + best AAC audio (maximum compatibility)
    ydl_opts = {
        'format': 'bestvideo[vcodec^=avc1][height<=1080]+bestaudio[ext=m4a]/best[vcodec^=avc1][height<=1080]/best[vcodec^=avc1]/best',
        'merge_output_format': 'mp4',
        'outtmpl': outtmpl,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }
    
    print(f"Starting download: {filename}")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"✓ Successfully downloaded: {filename}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {filename}: {e}")
        return False

def main():
    out_dir = r"C:\Projekte\Compartier\themes\navalny\downloads"
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Starting parallel download of another {len(videos)} AI-generated wolf videos (H.264)...")
    success_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(download_video, v["url"], v["filename"], out_dir): v for v in videos}
        for future in concurrent.futures.as_completed(futures):
            v = futures[future]
            try:
                success = future.result()
                if success:
                    success_count += 1
            except Exception as e:
                print(f"Thread for {v['filename']} threw exception: {e}")
                
    print(f"\nCompleted! Downloaded {success_count}/{len(videos)} AI-generated wolf videos.")

if __name__ == "__main__":
    main()
