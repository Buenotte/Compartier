import yt_dlp
import json

def list_formats():
    url = "https://www.youtube.com/watch?v=pJVmSfdki0s"
    ydl_opts = {}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        formats = info.get('formats', [])
        print(f"Total formats: {len(formats)}")
        
        # Let's save standard format info
        format_list = []
        for f in formats:
            format_list.append({
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "resolution": f.get("resolution"),
                "vcodec": f.get("vcodec"),
                "acodec": f.get("acodec"),
                "filesize": f.get("filesize"),
                "format_note": f.get("format_note"),
                "tbr": f.get("tbr")
            })
            
        with open("scratch/formats.json", "w", encoding="utf-8") as f_out:
            json.dump(format_list, f_out, indent=4)
        print("Formats written to scratch/formats.json")

if __name__ == "__main__":
    list_formats()
