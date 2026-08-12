import os
import re
import subprocess

def main():
    downloads_dir = r"C:\Projekte\Compartier\themes\trevel\downloads"
    os.makedirs(downloads_dir, exist_ok=True)
    
    links = [
        "https://www.youtube.com/watch?v=wnI8TA8XCt4", # If travel influencers were HONEST - Currently Hannah
        "https://www.youtube.com/watch?v=1nV3-7AVnJM", # Cringe Travel Influencers Parody - Ultimate Asia Adventure Vlog
        "https://www.youtube.com/watch?v=OINa46HeWg8", # I Forgot My Phone - charstarleneTV
        "https://www.youtube.com/watch?v=0EFHbruKEmw", # Are You Living an Insta Lie? Social Media Vs. Reality - Ditch the Label
        "https://www.youtube.com/watch?v=fFzKi-o4rHw", # Instagram Husband - The Mystery Hour
        "https://www.youtube.com/watch?v=GXdVPLj_pIk", # A Social Life | Award Winning Short Film | Social Media Depression
        "https://www.youtube.com/watch?v=rBT1q82oJtM", # Why I STOPPED being a Digital Nomad - Nordic Adam
        "https://www.youtube.com/watch?v=s6--5sozqaE", # The Truth About Being a Digital Nomad - Tom Gregory
        "https://www.youtube.com/watch?v=-emtuVSvds4", # Is Instagram ruining #Bali? | Foreign Correspondent - ABC News
        "https://www.youtube.com/watch?v=ioaY1z2trx4", # CGI Animated Short Film: "Like and Follow" - CGMeetup
        "https://www.youtube.com/watch?v=WZk1WHJ_fwo", # Your Rich Friend Who Travels All the Time - Dropout
        "https://www.youtube.com/watch?v=LOLFW67JWeU", # Inside Out - Vancouver Film School (VFS)
        "https://www.youtube.com/watch?v=1NQcQMxR2zE", # The Dark Side of Being a Digital Nomad (Why I'm Quitting) - Ty Livezey
        "https://www.youtube.com/watch?v=tvuVIm7ZVWQ", # The Dark Side of Becoming a Digital Nomad - Brett Dev
        "https://www.youtube.com/watch?v=YVqR0Jfjsj8", # The "Instagram Effect" Is Driving Too Many Tourists To Some Destinations - TODAY
        "https://www.youtube.com/watch?v=REjIUoLJwD0", # Can You Trust Travel Influencers? - Wolters World
        "https://www.youtube.com/watch?v=uBG0Rr3g0B8"  # The Biggest Lies Travel Influencers Tell - Wolters World
    ]
    
    for i, link in enumerate(links, 1):
        match = re.search(r"(?:v=|\/v\/|embed\/|youtu\.be\/|\/shorts\/)([a-zA-Z0-9_-]{11})", link)
        if match:
            video_id = match.group(1)
            output_name = f"yt_{video_id}.mp4"
            output_path = os.path.join(downloads_dir, output_name)
            
            if os.path.exists(output_path) and os.path.getsize(output_path) > 100_000:
                print(f"[{i}/{len(links)}] [SKIP] Already exists: {output_name}")
                continue
                
            print(f"[{i}/{len(links)}] [DOWNLOAD] Starting {link} -> {output_path}")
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
                print(f"[{i}/{len(links)}] [OK] Downloaded successfully: {output_name}")
            except Exception as e:
                print(f"[{i}/{len(links)}] [ERROR] Failed to download {link}: {e}")
                
            # Handle potential Windows rename file locking issues
            temp_path = os.path.join(downloads_dir, f"yt_{video_id}.temp.mp4")
            if os.path.exists(temp_path) and not os.path.exists(output_path):
                try:
                    os.rename(temp_path, output_path)
                    print(f"[{i}/{len(links)}] [OK] Manually renamed temp file to {output_name}")
                except Exception as e:
                    print(f"[{i}/{len(links)}] [ERROR] Failed manual rename for {video_id}: {e}")
                    
            # Clean up residual streams if left behind due to rename errors
            for ext in ['.f136.mp4', '.f140.m4a', '.f140.m4a.part', '.part', '.temp.mp4']:
                residual = os.path.join(downloads_dir, f"yt_{video_id}{ext}")
                if os.path.exists(residual):
                    try:
                        os.remove(residual)
                    except:
                        pass
        else:
            print(f"[{i}/{len(links)}] [ERROR] Could not parse video ID from link: {link}")

if __name__ == "__main__":
    main()
