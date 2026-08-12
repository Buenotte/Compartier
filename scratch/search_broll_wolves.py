import yt_dlp
import json

def search():
    # Search for clean b-roll/footage/drone videos of wolves in winter/taiga/snow
    query = '(wolf OR wolves) (footage OR "b-roll" OR broll OR drone OR "no copyright" OR stock) (snow OR winter OR siberia OR taiga) -slots -casino -game'
    ydl_opts = {
        'default_search': 'ytsearch20',
        'noplaylist': True,
        'ignoreerrors': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch20:{query}", download=False)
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
        
        with open("scratch/broll_wolf_search_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print(f"Results written, found {len(results)} items")

if __name__ == "__main__":
    search()
