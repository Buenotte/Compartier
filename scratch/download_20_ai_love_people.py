import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder2\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=UICB_eZ0xpU", # Love Algorithm | AI Animated Trailer
        "https://www.youtube.com/watch?v=F2bayRLu8xM", # 3D AI Animation Love Story | Romantic Animated Short Film
        "https://www.youtube.com/watch?v=cUMjySwOmFM", # EVANGELINE - FULL MOVIE | AI LOVE STORY SHORT FILM
        "https://www.youtube.com/watch?v=4XC6FkMho-k", # Starry Night | AI Short Film (Intro) | Multiverse Love Story Animated with AI Tools
        "https://www.youtube.com/watch?v=dl8IztF_B0Q", # AI 3D Animated Short Film Love Story | TITANIC
        "https://www.youtube.com/watch?v=VgyU-LQWrKo", # Anime Short Films With AI | Step By Step Tutorial
        "https://www.youtube.com/watch?v=JFgzJWPyTnM", # AI Animated Short Film: Love Story 1990 | FREE Text to Video AI
        "https://www.youtube.com/watch?v=pZj0MwEOuRY", # AI Animated Teen Love Short Film
        "https://www.youtube.com/watch?v=KFPo-8RDu9k", # Strawberry & Banana Love Story | Emotional Cartoon Romance | Viral AI Short Film 2026
        "https://www.youtube.com/watch?v=27_xQlLcNpo", # Ghibli-Style Love Story by the Sea | AI Animation
        "https://www.youtube.com/watch?v=0FHPTtTipYs", # My Love ( love story, romantic AI video)
        "https://www.youtube.com/watch?v=2Jr8eEjPzaw", # The Wind Is Our Blessing | AI Short Film | Iceland Elopement Love Story
        "https://www.youtube.com/watch?v=4KYobFZ3DZo", # Love Story | Romantic AI Love Song
        "https://www.youtube.com/watch?v=7KSjh6gYcTo", # Maria - A Love Beyond Time | A Cinematic AI Love Story | 4K
        "https://www.youtube.com/watch?v=4q9exMT4D5M", # Dreamlike AI Dance Short Film - I Love The Dance - Kelly Boesch | 4K
        "https://www.youtube.com/watch?v=WJLIrRbE3v0", # Did I tell you how Couch Love Scene | AI Short Film Love and Destiny
        "https://www.youtube.com/watch?v=f4nCwKeSUtk", # Our Honeymoon Memories: Part 1 | Two Hearts, One Room (Lesbian AI Short Film)
        "https://www.youtube.com/watch?v=TBJ4k2ns9Ww", # When Memories Ride Back | A Romantic Ai Short Film That Brings Back Love & Memories
        "https://www.youtube.com/watch?v=prtJnLv86sg", # "What If We Never Met?" | Library Romance Scene | AI Short Film | Love and Destiny
        "https://www.youtube.com/watch?v=F2FrjK34PWk"  # Create 3D Animated Love Story With Free AI Tools in 5 Mins.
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
