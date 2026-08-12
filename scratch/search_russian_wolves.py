import yt_dlp
import json

def search():
    query = '("сибирский волк" OR "волки в тайге" OR "волки сибири") -фильм -сериал -песня'
    ydl_opts = {
        'default_search': 'ytsearch25',
        'noplaylist': True,
        'ignoreerrors': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch25:{query}", download=False)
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
        
        with open("scratch/russian_wolf_search_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print(f"Results written, found {len(results)} items")

if __name__ == "__main__":
    search()
