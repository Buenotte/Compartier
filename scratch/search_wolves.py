import yt_dlp
import json

def search():
    query = "siberian wolf pack pride wilderness"
    ydl_opts = {
        'default_search': 'ytsearch10',
        'noplaylist': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch10:{query}", download=False)
        results = []
        if 'entries' in info:
            for i, entry in enumerate(info['entries'], 1):
                res = {
                    "index": i,
                    "title": entry.get('title'),
                    "url": entry.get('webpage_url'),
                    "duration": entry.get('duration'),
                    "uploader": entry.get('uploader')
                }
                results.append(res)
        
        with open("scratch/wolf_search_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print("Results written to scratch/wolf_search_results.json")

if __name__ == "__main__":
    search()
