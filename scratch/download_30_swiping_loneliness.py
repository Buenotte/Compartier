import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\tinder\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=sGaJjCpWkWE", # OkStupid - a short film about online dating
        "https://www.youtube.com/watch?v=oXTIHJwO4QE", # Short film on dating apps and online love | "97%"
        "https://www.youtube.com/watch?v=bDkdOidK3fo", # Zeal | Online Dating Short Film
        "https://www.youtube.com/watch?v=GXdVPLj_pIk", # A Social Life | Social Media Depression
        "https://www.youtube.com/watch?v=e1fqC9nbmc4", # OFFLINE DATING - online vs offline dating short film
        "https://www.youtube.com/watch?v=6nni0Wfqlno", # One Swipe Left : A Tinder Love Story
        "https://www.youtube.com/watch?v=HlDYMQXL36U", # Don't swipe left - One Minute Short Film
        "https://www.youtube.com/watch?v=lZhYGnJuyKk", # Swipe Left - A thriller short film about dating app
        "https://www.youtube.com/watch?v=QbQfkV4dQqI", # Swipe left - short film
        "https://www.youtube.com/watch?v=BMHK_Cl_hGI", # Swipe Left Short Film Trailer
        "https://www.youtube.com/watch?v=qTsdNX3hsSQ", # SWIPE: Left Not A Love Story (2025)
        "https://www.youtube.com/watch?v=thpF81-wrMs", # The Loop | Short Film
        "https://www.youtube.com/watch?v=OINa46HeWg8", # I Forgot My Phone
        "https://www.youtube.com/watch?v=cRKOVLsuc1c", # Swipe Right - A Short Film in A Day
        "https://www.youtube.com/watch?v=A7m6LGCcPaI", # Swipe Right (Short Film)
        "https://www.youtube.com/watch?v=Q0PRWzNFcLQ", # Swipe Right Short Film
        "https://www.youtube.com/watch?v=dtpkXeAMpk8", # swipe left or swipe right? | a digital love story
        "https://www.youtube.com/watch?v=bTVEJrx_XDc", # Swipe Right (2019) | Full | Comedy Short Film
        "https://www.youtube.com/watch?v=spc4Y9KvPLI", # Offline Love | Gen Z & AI Decisions
        "https://www.youtube.com/watch?v=MVKW40PGrRI", # lovestory in the Age of AI modern lovebuster-love in NYC
        "https://www.youtube.com/watch?v=96dM8cDtsDQ", # The Algorithm of Us
        "https://www.youtube.com/watch?v=SBcGv08ydpw", # tAInted love teaser
        "https://www.youtube.com/watch?v=QugooaNRnsk", # Social Media addiction - Short Movie
        "https://www.youtube.com/watch?v=r8010LW9J8E", # A Short Film About Phone Addiction | Caleb Shaw
        "https://www.youtube.com/watch?v=ygkNsiZmqSQ", # Phone Addiction Short Film
        "https://www.youtube.com/watch?v=A8NYCVPCocI", # Break Free From The Screen | Phone Addiction Short Film
        "https://www.youtube.com/watch?v=QFRiz3UTk64", # Living with a Phone Addiction
        "https://www.youtube.com/watch?v=Bo1kk5wDGSU", # Connection | A Dystopian AI Short Film About Loneliness
        "https://www.youtube.com/watch?v=d7hzlvZB3_8", # Digital Loneliness
        "https://www.youtube.com/watch?v=JzKwZ2Nt1cQ"  # No more limits - Story of phone addiction
    ]
    
    for i, link in enumerate(links, 1):
        match = re.search(r"(?:v=|\/v\/|embed\/|youtu\.be\/|\/shorts\/)([a-zA-Z0-9_-]{11})", link)
        if match:
            video_id = match.group(1)
            output_name = f"yt_{video_id}.mp4"
            output_path = os.path.join(downloads_dir, output_name)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 100_000:
                print(f"[{i}/30] [SKIP] Already downloaded: {output_name}")
                continue
                
            print(f"[{i}/30] [DOWNLOAD] Starting {link} -> {output_path}")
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
                print(f"[{i}/30] [OK] Downloaded successfully: {output_name}")
            except Exception as e:
                print(f"[{i}/30] [ERROR] Failed to download {link}: {e}")
                
            # Handle potential Windows rename file locking issues
            temp_path = os.path.join(downloads_dir, f"yt_{video_id}.temp.mp4")
            if os.path.exists(temp_path) and not os.path.exists(output_path):
                try:
                    os.rename(temp_path, output_path)
                    print(f"[{i}/30] [OK] Manually renamed temp file to {output_name}")
                except Exception as e:
                    print(f"[{i}/30] [ERROR] Failed manual rename for {video_id}: {e}")
                    
            # Clean up residual streams if left behind due to rename errors
            for ext in ['.f136.mp4', '.f140.m4a', '.f140.m4a.part', '.part', '.temp.mp4']:
                residual = os.path.join(downloads_dir, f"yt_{video_id}{ext}")
                if os.path.exists(residual):
                    try:
                        os.remove(residual)
                    except:
                        pass
        else:
            print(f"[{i}/30] [ERROR] Could not parse video ID from link: {link}")

if __name__ == "__main__":
    main()
