import yt_dlp
import json

def search():
    query = '("Siberian wolf" OR "wolves of Siberia" OR "Siberia wolves" OR "siberian wolf pack") -Behemoth -song -metal -cover -live -lyrics -band'
    ydl_opts = {
        'default_search': 'ytsearch25',
        'noplaylist': True,
        'ignoreerrors': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch25:{query}", download=False)
        results = []
        if 'entries' in info:
            for i, entry in enumerate(info['entries'], 1):
                if entry is None:
                    continue
                res = {
                    "index": i,
                    "title": entry.get('title'),
                    "url": entry.get('webpage_url'),
                    "duration": entry.get('duration'),
                    "uploader": entry.get('uploader')
                }
                results.append(res)
        
        with open("scratch/clean_wolf_search_results_v2.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        print("Results written to scratch/clean_wolf_search_results_v2.json")

if __name__ == "__main__":
    search()
