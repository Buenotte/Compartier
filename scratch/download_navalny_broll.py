import os
import subprocess
import concurrent.futures
import time

def clean_filename(s):
    return "".join([c if c.isalnum() else "_" for c in s]).strip("_")

def download_video(part_name, idx, query, output_dir):
    safe_query = clean_filename(query)
    # File name will be e.g. video_1_Arctic_wilderness_drone_footage.mp4
    filename = f"video_{idx}_{safe_query}.mp4"
    part_dir = os.path.join(output_dir, part_name)
    os.makedirs(part_dir, exist_ok=True)
    out_path = os.path.join(part_dir, filename)
    
    if os.path.exists(out_path):
        print(f"[{part_name}] Video {idx} already exists: {filename}")
        return True
        
    print(f"[{part_name}] Starting download {idx}/5: '{query}'")
    cmd = [
        r".venv\Scripts\python.exe", "-m", "yt_dlp",
        "--js-runtimes", "node",
        "--remote-components", "ejs:github",
        "--format", "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best[height<=360]/worst",
        "--download-sections", "*00:00-00:15",
        "--force-keyframes-at-cuts",
        "--no-playlist",
        "--output", out_path,
        f"ytsearch1:{query}"
    ]
    
    try:
        # Run with a 90 second timeout per download
        subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=True)
        print(f"[{part_name}] \u2713 Successfully downloaded {filename}")
        return True
    except Exception as e:
        print(f"[{part_name}] \u2717 Failed to download '{query}': {e}")
        # Retry once
        try:
            print(f"[{part_name}] Retrying '{query}'...")
            subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=True)
            print(f"[{part_name}] \u2713 Successfully downloaded {filename} on retry")
            return True
        except Exception as retry_e:
            print(f"[{part_name}] \u2717 Double failure for '{query}': {retry_e}")
            return False

def main():
    base_dir = r"C:\Projekte\Compartier\themes\navalny\downloads"
    
    parts = {
        "part1": [
            "Arctic wilderness drone footage",
            "Siberian taiga winter",
            "wolf pack hunting snow",
            "intense blizzard nature",
            "survival instinct animals"
        ],
        "part2": [
            "Kremlin aerial view night winter",
            "lone wolf on cliff",
            "aging dictator silhouette",
            "terrified subordinates",
            "authoritarian leader alone"
        ],
        "part3": [
            "Alexei Navalny smiling archive",
            "young vs old leader contrast",
            "Putin serious face close up",
            "energy vs stagnation political",
            "Alexey Navalny youth speech"
        ],
        "part4": [
            "Russian oligarch luxury lifestyle",
            "corrupt officials nervous",
            "Navalny laughing at protest",
            "golden interiors Kremlin style",
            "decadent elite luxury"
        ],
        "part5": [
            "Censorship concept media",
            "Navalny poisoning Omsk hospital",
            "Charite Berlin Navalny",
            "Putin's palace Gelendzhik drone footage",
            "investigation corruption Russia"
        ],
        "part6": [
            "Russian prison transfer winter",
            "Siberian prison colony drone",
            "barbed wire snow",
            "Gulag conditions",
            "IK-3 Polar Wolf prison"
        ],
        "part7": [
            "Navalny in court cage smiling emaciated",
            "Putin long table meeting",
            "defiant political prisoner",
            "Kremlin isolation",
            "Navalny smile court"
        ],
        "part8": [
            "Navalny death news report",
            "candle in snow storm",
            "mourning protesters Moscow flowers",
            "eternal flame",
            "lonely dictator looking out window"
        ]
    }
    
    tasks = []
    for part_name, queries in parts.items():
        for idx, query in enumerate(queries, 1):
            tasks.append((part_name, idx, query, base_dir))
            
    print(f"Starting download of {len(tasks)} videos using 2 parallel threads...")
    start_time = time.time()
    
    success_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(download_video, *task): task for task in tasks}
        for future in concurrent.futures.as_completed(futures):
            task = futures[future]
            try:
                success = future.result()
                if success:
                    success_count += 1
            except Exception as exc:
                print(f"Task {task} generated an exception: {exc}")
                
    elapsed = time.time() - start_time
    print(f"\n==========================================")
    print(f"Downloaded {success_count}/{len(tasks)} videos successfully in {elapsed:.1f} seconds.")
    print(f"==========================================")

if __name__ == "__main__":
    main()
