import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder2\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=VxznItqYNs0", # The Happiness Of Life AI Video made using Midjourney and VEO3
        "https://www.youtube.com/watch?v=B3kVSjot3gM", # Be Kind AI Music Video about Joy
        "https://www.youtube.com/watch?v=e1pNijcQo-I", # AI Music Video | Pure Joy 4K
        "https://www.youtube.com/watch?v=KJTN-OHA37A", # AI People In Their Elements
        "https://www.youtube.com/watch?v=7u4GEzRoy60", # Joyful AI Generated Video Animation: 'Happy People' - Created by Artificial Intelligence
        "https://www.youtube.com/watch?v=edvPrDCWwOk", # AI Film Compilation: Kelly Boesch's AI Short Films & Music Videos - 4k
        "https://www.youtube.com/watch?v=PwG5k8mPZcY", # AI Surreal Dance Video 4K: I Found Happiness (Joyful Motion)
        "https://www.youtube.com/watch?v=tGOvEDg2tSE", # Scenic AI Music Video | "Golden In The Sun" - Kelly Boesch | 4K
        "https://www.youtube.com/watch?v=28z0mAxIDQw", # A Story About Aging - AI Video
        "https://www.youtube.com/watch?v=Vx1UGA_T1nI", # Surreal AI Music Video - "A Very Unusual Town" - Kelly Boesch | 4K
        "https://www.youtube.com/watch?v=D8C8ADuTtCU", # AI Christmas Song | "Christmas Magic" 4K
        "https://www.youtube.com/watch?v=wPsjZXy2Ldg", # 100% AI Video | The Science of Happiness: Discovering the Secrets to Joy
        "https://www.youtube.com/watch?v=tkYzhHbgdOk", # Bizarre AI Short Film | "It's La Vida Loca" - Kelly Boesch | 4K
        "https://www.youtube.com/watch?v=CKVgSYqAts4", # Here are 10 Secret Habits of Happy People
        "https://www.youtube.com/watch?v=mfKHCkRG6yc", # AI Dance Video made with Midjourney and VEO3
        "https://www.youtube.com/watch?v=pHkTprUv8cs", # Be happy in every situation and enjoy the joy of life | AI
        "https://www.youtube.com/watch?v=vacnFY94V0M", # Happy Indian Family in Garden | Family picnic video | Sora Video
        "https://www.youtube.com/watch?v=7Byfmfo4-20", # 3 Minutes of AI Joy Cute Babies, Funny Animals & Feel-Good Vibes
        "https://www.youtube.com/watch?v=c04dVJjm-4Q", # Can AI Handle a Rom-Com? | Lighting, Emotion & Consistency Tests
        "https://www.youtube.com/watch?v=0WvR-X2BD-Y"  # i made people so happy they died (AI animation/comedy)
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
