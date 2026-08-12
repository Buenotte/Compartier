import yt_dlp
import os
import sys
import concurrent.futures

# Reconfigure stdout/stderr to use UTF-8 to avoid UnicodeEncodeError in Windows cmd/powershell
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

videos = [
    {
        "url": "https://www.youtube.com/watch?v=-o-b-cHyFS4",
        "filename": "ALONE： The Wolf Kingdom of Siberia.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=VaMLuhAoQ6w",
        "filename": "Super Wolves of Siberia： Nature’s Apex Predators.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=oQvRvTIUyCc",
        "filename": "400 Super Pack Alpha Wolves Threaten Town ｜ Man-Eating Wolves.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=pwJnpu6xNKk",
        "filename": "Siberian Wolf Pack Encounter — Elena Alone in the Forest At -71°F ｜ Extreme Winter Survival.mp4"
    },
    {
        "url": "https://www.youtube.com/watch?v=MYOU4RWJUNE",
        "filename": "Surviving Yakutia： Hunting With The Wolves Of Siberia’s Deadliest Region.mp4"
    }
]

def download_video(url, filename, out_dir):
    outtmpl = os.path.join(out_dir, filename.replace(".mp4", ".%(ext)s"))
    # We want to force mp4 output
    ydl_opts = {
        'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]/best',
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
    
    print(f"Starting download of {len(videos)} wolf videos in parallel...")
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
                
    print(f"\nCompleted! Downloaded {success_count}/{len(videos)} videos.")

if __name__ == "__main__":
    main()
