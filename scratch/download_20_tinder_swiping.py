import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder2\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=vonikhSNM5U", # The Swipe: The irresistible habit and addiction of swiping online with dating apps.
        "https://www.youtube.com/watch?v=ufFNAmNzXJU", # Addiction to Hook-Up and Dating Apps: Breaking Free from the Swipe Cycle
        "https://www.youtube.com/watch?v=RgnGxd5NjIQ", # Swiping thru Bumble in your hometown
        "https://www.youtube.com/watch?v=HzUrhcV4cwU", # Stop Swiping: Breaking Short Video Addiction
        "https://www.youtube.com/watch?v=SWorM6Ll6YU", # The Truth About Online Love and Dating
        "https://www.youtube.com/watch?v=nr61U-EIs5c", # OFFLife
        "https://www.youtube.com/watch?v=9ES66zjFdd0", # Online dating stock footage
        "https://www.youtube.com/watch?v=xwwDxARlFbI", # Woman Swipes Cellphone | Copyright Free Video Footage
        "https://www.youtube.com/watch?v=pqNIDC-YRAQ", # Dating App Explainer Video
        "https://www.youtube.com/watch?v=dgPmr5Ysfgg", # Online Dating Animation Stock Motion Graphics
        "https://www.youtube.com/watch?v=NyL2MMbcy7g", # Tinder Commercial
        "https://www.youtube.com/watch?v=SrXfg6ho56E", # People Using Social Media Stock Videos
        "https://www.youtube.com/watch?v=1d-vk39ADvk", # Nighttime Social Media Phone Scrolling Free Stock Video Background for Edits
        "https://www.youtube.com/watch?v=thLHZeGYi8g", # A Person Scrolling through the TikTok Feed on a Smartphone
        "https://www.youtube.com/watch?v=PBfbPudy4Zo", # a tinder love story footage week 1
        "https://www.youtube.com/watch?v=W8p51ngHH5g", # Tinder Swipe Match : After effects template
        "https://www.youtube.com/watch?v=rB89oJOnCOw", # Tinder Swipe Match After Effects Templates
        "https://www.youtube.com/watch?v=ZtXtFrcJSCo", # Tinder Swipe Match: DaVinci Resolve template
        "https://www.youtube.com/watch?v=gOlH8AKSesQ", # Tinder Apps Animation 03
        "https://www.youtube.com/watch?v=O9ZOIJgbick"  # Tinder Demo Video
    ]
    
    for i, link in enumerate(links, 1):
        match = re.search(r"(?:v=|\/v\/|embed\/|youtu\.be\/|\/shorts\/)([a-zA-Z0-9_-]{11})", link)
        if match:
            video_id = match.group(1)
            output_name = f"yt_{video_id}.mp4"
            output_path = os.path.join(downloads_dir, output_name)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 100_000:
                print(f"[{i}/20] [SKIP] Already exists: {output_name}")
                continue
                
            print(f"[{i}/20] [DOWNLOAD] Starting {link} -> {output_path}")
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
                print(f"[{i}/20] [OK] Downloaded successfully: {output_name}")
            except Exception as e:
                print(f"[{i}/20] [ERROR] Failed to download {link}: {e}")
                
            # Handle potential Windows rename file locking issues
            temp_path = os.path.join(downloads_dir, f"yt_{video_id}.temp.mp4")
            if os.path.exists(temp_path) and not os.path.exists(output_path):
                try:
                    os.rename(temp_path, output_path)
                    print(f"[{i}/20] [OK] Manually renamed temp file to {output_name}")
                except Exception as e:
                    print(f"[{i}/20] [ERROR] Failed manual rename for {video_id}: {e}")
                    
            # Clean up residual streams if left behind due to rename errors
            for ext in ['.f136.mp4', '.f140.m4a', '.f140.m4a.part', '.part', '.temp.mp4']:
                residual = os.path.join(downloads_dir, f"yt_{video_id}{ext}")
                if os.path.exists(residual):
                    try:
                        os.remove(residual)
                    except:
                        pass
        else:
            print(f"[{i}/20] [ERROR] Could not parse video ID from link: {link}")

if __name__ == "__main__":
    main()
