import yt_dlp
import json
import sys

# Reconfigure stdout/stderr to use UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def search():
    # Search for AI-generated / AI art videos of wolves in winter
    query = '("ai generated" OR "sora" OR "runway" OR "midjourney" OR "ai art" OR "ai animation") (wolf OR wolves) (winter OR snow OR pack OR pride)'
    ydl_opts = {
        'default_search': 'ytsearch15',
        'noplaylist': True,
        'ignoreerrors': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch15:{query}", download=False)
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
        
        with open("scratch/ai_wolf_search_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print(f"Results written, found {len(results)} items")

if __name__ == "__main__":
    search()
