import yt_dlp
import os
import sys
import concurrent.futures

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# The videos that were AV1 and need to be redownloaded in H.264 format
videos_to_redownload = [
    {
        "url": "https://www.youtube.com/watch?v=pJVmSfdki0s",
        "filename": "Волчья стратегия： Почему от волка невозможно убежать？.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=-o-b-cHyFS4",
        "filename": "ALONE： The Wolf Kingdom of Siberia.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=oQvRvTIUyCc",
        "filename": "400 Super Pack Alpha Wolves Threaten Town ｜ Man-Eating Wolves.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=MYOU4RWJUNE",
        "filename": "Surviving Yakutia： Hunting With The Wolves Of Siberia’s Deadliest Region.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=Q3QCarHLAww",
        "filename": "Voyageurs Wolf Project — Large wolf pack in northern Minnesota.mp4"
    }
]

def download_h264(url, filename, out_dir):
    # Temp name during download
    outtmpl = os.path.join(out_dir, filename.replace(".mp4", ".%(ext)s"))
    # Format: best H.264 video + best AAC audio
    ydl_opts = {
        'format': 'bestvideo[vcodec^=avc1][height<=1080]+bestaudio[ext=m4a]/best[vcodec^=avc1][height<=1080]/best[vcodec^=avc1]/best',
        'merge_output_format': 'mp4',
        'outtmpl': outtmpl,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'overwrites': True  # Allow overwriting existing AV1 files
    }
    
    print(f"Starting H.264 download: {filename}")
    try:
        # Pre-delete the original AV1 file to avoid conflicts or merging issues
        original_path = os.path.join(out_dir, filename)
        if os.path.exists(original_path):
            os.remove(original_path)
            
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"✓ Completed download (H.264): {filename}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {filename}: {e}")
        return False

def main():
    out_dir = r"C:\Projekte\Compartier\themes\navalny\downloads"
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Redownloading {len(videos_to_redownload)} videos in H.264 format in parallel...")
    success_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(download_h264, v["url"], v["filename"], out_dir): v for v in videos_to_redownload}
        for future in concurrent.futures.as_completed(futures):
            v = futures[future]
            try:
                success = future.result()
                if success:
                    success_count += 1
            except Exception as e:
                print(f"Thread for {v['filename']} threw exception: {e}")
                
    print(f"\nCompleted! Redownloaded {success_count}/{len(videos_to_redownload)} videos in H.264 format.")

if __name__ == "__main__":
    main()
