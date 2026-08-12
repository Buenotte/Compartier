import yt_dlp
import json
import sys

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def search():
    query = '("ai generated" OR "midjourney" OR "cinematic AI" OR "sora AI") (wolf OR wolves) (winter OR snow OR pack OR forest) -lyrics -song -tutorial'
    ydl_opts = {
        'default_search': 'ytsearch30',
        'noplaylist': True,
        'ignoreerrors': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch30:{query}", download=False)
        results = []
        if 'entries' in info:
            for entry in info['entries']:
                if entry is None:
                    continue
                results.append({
                    "title": entry.get('title'),
                    "url": entry.get('webpage_url'),
                    "duration": entry.get('duration'),
                    "uploader": entry.get('uploader')
                })
        
        with open("scratch/ai_wolf_search_results_v3.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print(f"Results written, found {len(results)} items")

if __name__ == "__main__":
    search()
