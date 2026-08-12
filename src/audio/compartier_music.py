import os
import requests
import sys
from google import genai

# UTF-8 Erzwingen fuer Windows
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


def analyze_mood_and_tags(script_text: str, api_key: str, project_dir: str = None) -> dict:
    """
    Liest die Stimmung (Mood) aus dem project_master.json aus, um Tokens zu sparen.
    """
    print("Lese Musik-Stimmung aus project_master.json (Zero Token Cost)...")
    fallback = {"mood": "tension", "tags": "epic,cinematic,dark", "search_query": "dark cinematic tension"}
    
    if not project_dir:
        return fallback
        
    master_path = os.path.join(project_dir, "data", "project_master.json")
    if os.path.exists(master_path):
        try:
            import json
            with open(master_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                meta = data.get("meta", {})
                mood = meta.get("music_mood", "tension")
                
                print(f"Erkannte Stimmung: '{mood}'")
                return {
                    "mood": mood,
                    "tags": f"epic,cinematic,{mood},documentary",
                    "search_query": f"hans zimmer style epic {mood} no copyright cinematic"
                }
        except Exception as e:
            print(f"Fehler beim Lesen der Musik-Metadaten: {e}")
    
    return fallback


def search_youtube_music(search_query: str) -> str | None:
    """
    Sucht auf YouTube nach epischer/cinematischer Musik und lädt als MP3.
    Bevorzugt lange Tracks (>2 Min) für Hintergrundmusik.
    """
    import subprocess
    queries = [
        f"{search_query} no copyright",
        "epic orchestral hans zimmer style no copyright cinematic",
        "dark cinematic epic orchestra dramatic no copyright",
    ]
    
    for i, q in enumerate(queries):
        try:
            print(f"YouTube Musik-Suche ({i+1}/{len(queries)}): '{q}'...")
            cmd = [
                "yt-dlp", "--flat-playlist", "--no-download",
                "--print", "%(id)s|%(title)s|%(duration)s",
                f"ytsearch8:{q}",
                "--match-filter", "duration>120 & duration<600",
                "--no-warnings", "--quiet"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            for line in result.stdout.strip().split("\n"):
                if "|" in line:
                    parts = line.split("|")
                    vid_id = parts[0]
                    title = parts[1] if len(parts) > 1 else ""
                    duration = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
                    if duration >= 120:
                        print(f"Gefunden: '{title}' ({duration}s)")
                        return vid_id
        except Exception as e:
            print(f"YouTube Musik-Fehler ({i+1}): {e}")
    return None


def download_youtube_audio(video_id: str, output_path: str) -> bool:
    """Lädt Audio von YouTube als MP3 herunter."""
    import subprocess
    try:
        print(f"Lade YouTube Audio: {video_id}...")
        cmd = [
            "yt-dlp",
            f"https://www.youtube.com/watch?v={video_id}",
            "-x", "--audio-format", "mp3",
            "--audio-quality", "5",
            "-o", output_path,
            "--no-warnings", "--quiet",
            "--no-playlist",
            "--socket-timeout", "20",
        ]
        subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if os.path.exists(output_path) and os.path.getsize(output_path) > 50_000:
            print(f"YouTube Musik heruntergeladen: {os.path.getsize(output_path) // 1024} KB")
            return True
    except Exception as e:
        print(f"YouTube Audio Download-Fehler: {e}")
    return False


def search_internet_archive(search_query: str, tags: str) -> str | None:
    """
    Sucht bei Internet Archive nach passender Musik (KEIN API-KEY noetig!).
    Gibt die Download-URL zurueck oder None.
    """
    queries = [
        search_query,
        tags.replace(",", " ").strip(),
        "dark ambient suspense documentary background",
        "tension cinematic news ambient background",
    ]
    
    for i, q in enumerate(queries):
        try:
            print(f"Internet Archive Suche ({i+1}/{len(queries)}): '{q}'...")
            url = (
                f"https://archive.org/advancedsearch.php?"
                f"q={q.replace(' ', '+')}"
                f"+AND+mediatype:audio+AND+licenseurl:*creativecommons*"
                f"&fl[]=identifier,title,creator"
                f"&rows=10&output=json"
            )
            resp = requests.get(url, timeout=20)
            if resp.status_code == 200:
                docs = resp.json().get("response", {}).get("docs", [])
                for doc in docs:
                    identifier = doc.get("identifier", "")
                    if not identifier:
                        continue
                    # Metadaten abrufen um MP3-Dateien zu finden
                    meta_url = f"https://archive.org/metadata/{identifier}/files"
                    meta_resp = requests.get(meta_url, timeout=15)
                    if meta_resp.status_code == 200:
                        files = meta_resp.json().get("result", [])
                        mp3_files = [
                            f for f in files 
                            if f.get("name", "").lower().endswith(".mp3")
                            and int(f.get("size", 0)) > 500000
                        ]
                        if mp3_files:
                            best = max(mp3_files, key=lambda f: int(f.get("size", 0)))
                            download_url = f"https://archive.org/download/{identifier}/{requests.utils.quote(best['name'])}"
                            title = doc.get("title", identifier)
                            creator = doc.get("creator", "Unbekannt")
                            size_mb = int(best.get("size", 0)) / 1024 / 1024
                            print(f"Gefunden: '{title}' von {creator} ({size_mb:.1f} MB)")
                            return download_url
        except Exception as e:
            print(f"Internet Archive Fehler ({i+1}): {e}")
    
    return None


def download_music(url: str, output_path: str) -> bool:
    """Laedt eine Musikdatei von der gegebenen URL herunter."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        print(f"Lade Musik herunter: {url[:80]}...")
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            file_size = os.path.getsize(output_path)
            if file_size > 10000:
                print(f"Musik heruntergeladen: {output_path} ({file_size // 1024} KB)")
                return True
            else:
                print(f"Datei zu klein ({file_size} Bytes)")
                os.remove(output_path)
    except Exception as e:
        print(f"Download-Fehler: {e}")
    return False


def check_local_music(mood: str, audio_dir: str) -> str | None:
    """Prueft ob eine lokale Musikdatei fuer die Stimmung vorhanden ist."""
    for ext in [".mp3", ".wav", ".m4a"]:
        path = os.path.join(audio_dir, f"{mood}{ext}")
        if os.path.exists(path) and os.path.getsize(path) > 10000:
            print(f"Lokale Musik gefunden: {path}")
            return path
    return None


def get_mood_music(script_text: str, api_key: str, output_path: str, config: dict = None, project_dir: str = None) -> str | None:
    """
    Kompletter Workflow:
    1. Liest Stimmung (Hans Zimmer Stil) aus project_master.json
    2. Prueft lokale Musikdateien in assets/audio/
    3. YouTube Suche (beste Quelle fuer epische Musik)
    4. Internet Archive als Fallback
    """
    if config is None:
        config = {}
    
    # 0. Feste Musik-URL aus Config?
    fixed_url = config.get("video", {}).get("music_url", "")
    if fixed_url:
        print(f"Verwende feste Musik-URL aus Config...")
        if download_music(fixed_url, output_path):
            return output_path
        print("Feste URL fehlgeschlagen, suche Alternative...")
    
    # 1. Stimmung und Tags ermitteln
    mood_data = analyze_mood_and_tags(script_text, api_key, project_dir=project_dir)
    mood = mood_data.get("mood", "tension")
    tags = "political,suspense,news,ambient"
    search_query = "suspense political documentary ambient background"
    
    # 2. Lokale Musik pruefen
    audio_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "audio")
    local = check_local_music(mood, audio_dir)
    if local:
        import shutil
        shutil.copy2(local, output_path)
        return output_path
    
    # 3. Internet Archive (beste Quelle fuer epische Musik)
    url = search_internet_archive(search_query, tags)
    if url and download_music(url, output_path):
        return output_path
    
    print("Keine Musik gefunden. Video wird ohne Hintergrundmusik erstellt.")
    return None
