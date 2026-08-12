"""compartier_downloader.py - Pexels B-Roll Downloader
Quelle: Pexels (CC-Lizenz) - hochwertige dramatische Stock-Videos
"""
import os
import json
import requests
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed


def load_config(config_path=None):
    if config_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        config_path = os.path.join(base_dir, "config.json")
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def _check_video_resolution(path, min_height=480):
    """Prüft ob ein Video mindestens min_height Pixel hoch ist."""
    try:
        from moviepy.editor import VideoFileClip
        c = VideoFileClip(path)
        h = c.h
        c.close()
        return h >= min_height
    except Exception:
        return False


def download_video(url, output_path, max_retries=3, timeout=60):
    """Lädt ein Video per HTTP herunter mit Retry-Logik."""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, stream=True, timeout=timeout,
                                    headers={"User-Agent": "Mozilla/5.0"})
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=1024 * 512):
                        f.write(chunk)
                if os.path.getsize(output_path) > 100_000:
                    return True
            print(f"    HTTP {response.status_code} (Versuch {attempt+1})")
        except Exception as e:
            print(f"    Fehler (Versuch {attempt+1}): {e}")
        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)
    return False


# ─── Direkt-Download für px:/pb: URLs ──────────────────────────────
def _download_direct_url(url, output_path, max_retries=3, timeout=60):
    """Lädt eine direkte MP4-URL herunter (aus dem Browser-Override)."""
    print(f"    Direkt-Download: {url[:80]}...")
    return download_video(url, output_path, max_retries=max_retries, timeout=timeout)


# ─── YouTube CC ──────────────────────────────────────────────────────
def _search_youtube_cc(query, max_results=3):
    """Sucht YouTube nach Creative-Commons-lizenzierten Videos."""
    try:
        cmd = [
            "yt-dlp", "--flat-playlist", "--no-download",
            "--print", "%(id)s|%(title)s|%(duration)s",
            f"ytsearch{max_results}:{query}",
            "--match-filter", "duration<300",  # Max 5 Min Videos
            "--no-warnings", "--quiet"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        videos = []
        for line in result.stdout.strip().split("\n"):
            if "|" in line:
                parts = line.split("|")
                vid_id = parts[0]
                duration = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
                if 5 < duration < 300:
                    videos.append(vid_id)
        return videos
    except Exception:
        return []


def _download_youtube_clip(video_id_with_timing, output_path, max_duration=60):
    """
    Lädt ein YouTube-Video komplett herunter (Cache) und schneidet lokal den gewünschten Teil aus.
    """
    parts = video_id_with_timing.split(":")
    video_id = parts[0]
    start_time = 0
    duration = max_duration

    if len(parts) > 1 and parts[1].strip().isdigit():
        start_time = int(parts[1].strip())
    if len(parts) > 2 and parts[2].strip().isdigit():
        duration = int(parts[2].strip())
        
    # Cache-Pfad für das volle Video
    p_broll = os.path.dirname(output_path)
    p_theme = os.path.dirname(p_broll)
    cache_dir = os.path.join(p_theme, "downloads")
    os.makedirs(cache_dir, exist_ok=True)
    full_video_path = os.path.join(cache_dir, f"yt_{video_id}.mp4")

    try:
        # 1. Schritt: Ganzes Video laden (falls nicht im Cache)
        # BUGFIX: Vorher prüfen, ob Datei existiert, um WinError 32 zu vermeiden
        if os.path.exists(full_video_path) and os.path.getsize(full_video_path) > 100_000:
             print(f"    ✓ Cache verwendet: {video_id}")
        else:
            print(f"    📥 Lade volles Video für Cache: {video_id}...")
            # Falls eine alte .temp Datei existiert, löschen
            temp_file = full_video_path + ".temp.mp4"
            if os.path.exists(temp_file): 
                try: os.remove(temp_file)
                except: pass

            dl_cmd = [
                "yt-dlp",
                f"https://www.youtube.com/watch?v={video_id}",
                "-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]",
                "--merge-output-format", "mp4",
                "-o", full_video_path,
                "--no-playlist", "--quiet", "--no-warnings"
            ]
            subprocess.run(dl_cmd, capture_output=True)
            # Windows-Sicherheit: Falls yt-dlp die Datei noch im Zugriff hat, kurz warten
            import time, shutil
            for retry in range(5):
                try:
                    if os.path.exists(full_video_path) and os.path.getsize(full_video_path) > 100_000:
                        break
                    time.sleep(2) # Warte auf Windows
                except:
                    time.sleep(2)
            
            if not os.path.exists(full_video_path):
                # Fallback: Suche nach .mp4 oder .mkv die yt-dlp evtl. hinterlassen hat
                for f in os.listdir(cache_dir):
                    if video_id in f and (f.endswith(".mp4") or f.endswith(".mkv")) and not f.endswith(".part"):
                        shutil.move(os.path.join(cache_dir, f), full_video_path)
                        break

        # 2. Schritt: Lokal schneiden mit FFmpeg
        if os.path.exists(full_video_path):
            import imageio_ffmpeg
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
            print(f"    ✂️ Lokaler Schnitt: {start_time}s - {start_time+duration}s")
            cut_cmd = [
                ffmpeg, "-y",
                "-ss", str(start_time),
                "-i", full_video_path,
                "-t", str(duration),
                "-vf", "hflip,scale=trunc(1.1*iw/2)*2:-2,crop=iw:ih,eq=brightness=0.03:contrast=1.05:saturation=1.1,setpts=1.01*PTS",
                "-af", "atempo=0.99",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
                "-c:a", "aac",
                output_path
            ]
            subprocess.run(cut_cmd, capture_output=True, check=True)
            return True
    except Exception as e:
        print(f"    ⚠️ YouTube Fehler (Download/Schnitt): {e}")
    
    if os.path.exists(output_path):
        os.remove(output_path)
    return False


def _check_video_duration(path, min_seconds=3):
    """Prüft ob ein Video mindestens min_seconds lang ist (kein Standbild)."""
    try:
        from moviepy.editor import VideoFileClip
        c = VideoFileClip(path)
        dur = c.duration
        c.close()
        return dur >= min_seconds
    except Exception:
        return False


def fetch_youtube_cc(query, output_path):
    """Versucht ein YouTube-Video zu finden und herunterzuladen (720p, kurzer Clip)."""
    video_ids = _search_youtube_cc(query, max_results=3)
    for vid_id in video_ids:
        print(f"    🎬 YouTube: {vid_id}")
        if _download_youtube_clip(vid_id, output_path):
            if not _check_video_resolution(output_path, min_height=480):
                print(f"    ⚠ Zu niedrige Auflösung, übersprungen")
                os.remove(output_path)
            elif not _check_video_duration(output_path, min_seconds=3):
                print(f"    ⚠ Zu kurz (<3s), übersprungen")
                os.remove(output_path)
            else:
                return True
    return False


# ─── Internet Archive ────────────────────────────────────────────────
def fetch_internet_archive(query, output_path):
    """Sucht und lädt ein Video vom Internet Archive (Public Domain)."""
    try:
        search_url = (
            f"https://archive.org/advancedsearch.php?"
            f"q={requests.utils.quote(query)}+mediatype:movies&fl[]=identifier,title"
            f"&rows=5&output=json&sort[]=downloads+desc"
        )
        res = requests.get(search_url, timeout=10).json()
        docs = res.get("response", {}).get("docs", [])

        for doc in docs:
            identifier = doc["identifier"]
            meta_url = f"https://archive.org/metadata/{identifier}/files"
            files = requests.get(meta_url, timeout=10).json().get("result", [])
            # Nur Dateien > 5MB (kleine = niedrige Auflösung, unbrauchbar)
            mp4s = [f for f in files if f.get("name", "").endswith(".mp4")
                    and 5_000_000 < int(f.get("size", 0)) < 100_000_000]
            mp4s.sort(key=lambda x: int(x.get("size", 0)), reverse=True)  # Größte zuerst = beste Qualität
            for mp4 in mp4s[:2]:
                dl_url = f"https://archive.org/download/{identifier}/{mp4['name']}"
                print(f"    📦 Archive.org: {identifier}/{mp4['name']} ({int(mp4.get('size',0))//1_000_000}MB)")
                if download_video(dl_url, output_path, max_retries=2, timeout=30):
                    if not _check_video_resolution(output_path, min_height=480):
                        print(f"    ⚠ Zu niedrige Auflösung, übersprungen")
                        os.remove(output_path)
                    elif not _check_video_duration(output_path, min_seconds=3):
                        print(f"    ⚠ Zu kurz (<3s), übersprungen")
                        os.remove(output_path)
                    else:
                        return True

    except Exception:
        pass
    return False


# ─── Pexels Mapping Cache ─────────────────────────────────────────────
_pexels_mapping = None

def _get_pexels_mapping():
    """Laedt das Pexels-Mapping (gecacht)."""
    global _pexels_mapping
    if _pexels_mapping is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        mapping_path = os.path.join(base_dir, "assets", "pexels_mapping.json")
        try:
            with open(mapping_path, encoding="utf-8") as f:
                _pexels_mapping = json.load(f)
            print(f"  📦 Pexels-Mapping geladen: {len(_pexels_mapping)} Keywords")
        except Exception:
            _pexels_mapping = {}
    return _pexels_mapping


def fetch_pexels_from_mapping(query, output_path, used_ids=None, max_retries=3, timeout=60):
    """Versucht ein Video aus dem lokalen Mapping zu laden (kein API-Call)."""
    if used_ids is None:
        used_ids = set()
    mapping = _get_pexels_mapping()
    if not mapping:
        return False
    
    # Exakter Match
    candidates = mapping.get(query, [])
    
    # Fuzzy: Keywords die Query-Woerter enthalten
    if not candidates:
        q_words = set(query.lower().split())
        best_match = None
        best_score = 0
        for keyword, videos in mapping.items():
            k_words = set(keyword.lower().split())
            overlap = len(q_words & k_words)
            if overlap > best_score and videos:
                best_score = overlap
                best_match = keyword
        if best_match and best_score >= 1:
            candidates = mapping[best_match]
            print(f"    📦 Mapping-Match: '{query}' → '{best_match}' ({len(candidates)} Videos)")
    
    # Aus Kandidaten ein unbenutztes Video waehlen
    import random
    random.shuffle(candidates)
    for video in candidates:
        vid_id = video.get("id")
        if vid_id in used_ids:
            continue
        if video.get("duration", 0) < 4:
            continue
        url = video.get("url", "")
        if not url:
            continue
        print(f"    📦 Mapping: id:{vid_id} ({video.get('width','?')}x{video.get('height','?')}, {video.get('duration',0)}s)")
        if download_video(url, output_path, max_retries, timeout):
            used_ids.add(vid_id)
            return True
    return False


# ─── Pixabay ─────────────────────────────────────────────────────────
def fetch_pixabay(query, output_path, pixabay_key, max_retries=3, timeout=60, used_ids=None):
    """Sucht und lädt ein Video von Pixabay."""
    if used_ids is None:
        used_ids = set()
    
    # Query säubern
    q = query.replace(" ", "+")
    url = f"https://pixabay.com/api/videos/?key={pixabay_key}&q={q}&video_type=film&orientation=horizontal&per_page=15"
    
    try:
        res = requests.get(url, timeout=15).json()
        if "hits" not in res or not res["hits"]:
            return False
            
        for hit in res["hits"]:
            vid_id = hit.get("id")
            if vid_id in used_ids:
                continue
            
            # Dauer prüfen (Pixabay gibt Sekunden an)
            duration = hit.get("duration", 0)
            if duration < 3:
                continue
                
            videos = hit.get("videos", {})
            # Bevorzugte Auflösung: medium oder small (für 720p ausreichend)
            v_data = videos.get("medium") or videos.get("small") or videos.get("tiny")
            if not v_data or not v_data.get("url"):
                continue
                
            dl_url = v_data["url"]
            print(f"    🌟 Pixabay: '{query}' ({v_data.get('width')}x{v_data.get('height')}, {duration}s) [id:{vid_id}]")
            if download_video(dl_url, output_path, max_retries, timeout):
                used_ids.add(vid_id)
                return True
    except Exception as e:
        print(f"    ⚠️ Pixabay Error: {e}")
    
    return False


# ─── Pexels ──────────────────────────────────────────────────────────

def fetch_pexels(query, output_path, pexels_key, max_retries=3, timeout=60, used_ids=None):
    """Sucht und lädt ein Video von Pexels. Vermeidet Duplikate, probiert mehrere Seiten."""
    if used_ids is None:
        used_ids = set()
    headers = {"Authorization": pexels_key}
    
    # Mehrere Query-Varianten: Original, gekuerzt, einzelne Woerter
    words = query.split()
    queries = [query]
    if len(words) > 3:
        queries.append(' '.join(words[:3]))
        queries.append(' '.join(words[-3:]))
    if len(words) > 2:
        queries.append(' '.join(words[:2]))
    
    for q in queries:
        for page in [1, 2]:
            url = f"https://api.pexels.com/videos/search?query={q}&per_page=15&orientation=landscape&size=medium&page={page}"
            try:
                res = requests.get(url, headers=headers, timeout=15).json()
                if "videos" not in res or not res["videos"]:
                    break  # Keine Ergebnisse fuer diesen Query
                for video in res["videos"]:
                    vid_id = video.get("id")
                    if vid_id in used_ids:
                        continue
                    # Mindestdauer 4 Sekunden (keine Standbilder/Thumbnails)
                    duration = video.get("duration", 0)
                    if duration < 4:
                        continue
                    video_files = video.get("video_files", [])
                    mp4s = [f for f in video_files if f.get("file_type") == "video/mp4" and f.get("link")]
                    if not mp4s:
                        mp4s = [f for f in video_files if f.get("link")]
                    by_res = sorted(mp4s, key=lambda x: x.get("height", 0))
                    good = [f for f in by_res if 720 <= f.get("height", 0) <= 1080]
                    if not good:
                        good = [f for f in by_res if f.get("height", 0) >= 480]
                    if not good:
                        continue
                    chosen = good[0]["link"]
                    print(f"    📸 Pexels: '{q}' ({good[0].get('height', '?')}p, {duration}s) [id:{vid_id}]")
                    if download_video(chosen, output_path, max_retries, timeout):
                        used_ids.add(vid_id)
                        return True
            except Exception:
                pass
    return False


# ─── Multi-Source Scene Fetcher ──────────────────────────────────────
def _fetch_single_scene(scene, pexels_key, pixabay_key, download_dir, max_retries, timeout, used_ids=None):
    """Lädt eine Szene: Pexels → Pixabay → YouTube CC."""
    scene_id = scene["scene_id"]
    query = scene["pexels_search_query"]
    output_file = os.path.join(download_dir, f"scene_{scene_id:02d}.mp4")

    if os.path.exists(output_file) and os.path.getsize(output_file) > 100_000:
        return scene_id, output_file

    print(f"  🔍 Szene {scene_id:02d}: '{query}'")
    # 0. YouTube Direkt (yt: ID)
    if query.startswith("yt:"):
        vid_id = query[3:]
        if _download_youtube_clip(vid_id, output_file):
            return scene_id, output_file
        return scene_id, None
    
    # 1. Pexels
    if fetch_pexels(query, output_file, pexels_key, max_retries, timeout, used_ids=used_ids):
        return scene_id, output_file

    # 2. Pixabay
    if pixabay_key and fetch_pixabay(query, output_file, pixabay_key, max_retries, timeout, used_ids=used_ids):
        return scene_id, output_file

    # 3. YouTube Creative Commons (Fallback)
    if fetch_youtube_cc(query, output_file):
        return scene_id, output_file

    return scene_id, None


def check_local_downloads(query, downloads_dir, output_path):
    """Prüft ob ein Video bereits im lokalen Download-Ordner existiert und schneidet es ggf."""
    if not downloads_dir or not os.path.exists(downloads_dir):
        return False
    
    # Parse ID und Timing (z.B. yt:ID:START:DURATION)
    parts = query.split(":")
    if len(parts) < 2:
        return False
        
    search_term = parts[1]
    start_time = 0
    duration = 0
    
    if len(parts) > 2 and parts[2].strip().isdigit():
        start_time = int(parts[2].strip())
    if len(parts) > 3 and parts[3].strip().isdigit():
        duration = int(parts[3].strip())
    
    # Suche im Downloads-Ordner nach Dateien, die den Suchbegriff (ID) enthalten
    try:
        import shutil
        for filename in os.listdir(downloads_dir):
            if search_term in filename and filename.endswith(".mp4"):
                local_src = os.path.join(downloads_dir, filename)
                if os.path.getsize(local_src) > 100_000:
                    print(f"    ✓ Lokal gefunden: {filename}")
                    
                    if start_time > 0 or duration > 0:
                        print(f"    ✂️ Schneide lokale Datei (Start: {start_time}s, Dauer: {duration or 'Ende'}s)...")
                        try:
                            import imageio_ffmpeg
                            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                            cmd = [ffmpeg, "-y", "-ss", str(start_time)]
                            cmd += ["-i", local_src]
                            if duration > 0:
                                cmd += ["-t", str(duration)]
                            # Schnelles Kopieren ohne Re-Encoding für MP4
                            cmd += ["-c", "copy", output_path]
                            subprocess.run(cmd, capture_output=True, check=True)
                            return True
                        except Exception as fe:
                            print(f"    ⚠️ FFmpeg Schnitt fehlgeschlagen, kopiere stattdessen: {fe}")
                    
                    shutil.copy(local_src, output_path)
                    return True
    except Exception as e:
            print(f"    ⚠️ Fehler beim lokalen Check/Schnitt: {e}")
    return False


def fetch_broll_assets(storyboard, pexels_key, pixabay_key=None, download_dir=None, config=None, theme_downloads_dir=None, force=False, log=None):
    """Lädt B-Roll aus mehreren Quellen parallel herunter. Prüft zuerst lokale Theme-Downloads."""
    if config is None:
        try:
            config = load_config()
        except:
            config = {}

    if download_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        download_dir = os.path.join(base_dir, config.get("paths", {}).get("broll", "assets/broll"))

    os.makedirs(download_dir, exist_ok=True)

    max_retries = config.get("download", {}).get("max_retries", 3)
    timeout = config.get("download", {}).get("timeout_seconds", 60)

    if log:
        log.info(f"   📥 B-Roll Download ({len(storyboard)} Szenen)")
        log.info(f"   Quellen: Pexels, Pixabay, YouTube")
    else:
        print(f"\n📥 B-Roll Download ({len(storyboard)} Szenen)")
        print(f"   Quellen: Pexels, Pixabay, YouTube\n")

    used_ids = set()
    all_scenes_paths = []
    total_clips = 0
    
    for scene in storyboard:
        scene_id = scene.get("scene_id") or scene.get("segment_id", 0)
        raw_query = scene.get("q") or scene.get("pexels_search_query") or scene.get("query") or ""
        scene_paths = []
        
        # 1. Zuerst prüfen, ob bereits Dateien für diese Szene im Ordner liegen (Auto-Clips)
        prefix = f"scene_{scene_id:02d}"
        existing = sorted([os.path.join(download_dir, f) for f in os.listdir(download_dir) 
                          if f.startswith(prefix) and f.endswith(".mp4") and os.path.getsize(os.path.join(download_dir, f)) > 100_000])
        
        if existing and not raw_query:
            all_scenes_paths.append(existing)
            total_clips += len(existing)
            continue

        queries = [q.strip() for q in raw_query.split(",")] if "," in raw_query else ([raw_query] if raw_query else [])
        if not queries and not existing:
            all_scenes_paths.append([])
            continue
        
        for q_idx, query in enumerate(queries):
            suffix = f"_{q_idx+1}" if len(queries) > 1 else ""
            output_file = os.path.join(download_dir, f"scene_{scene_id:02d}{suffix}.mp4")
            found = False

            # Manuelle Overrides
            is_manual = any(query.startswith(p) for p in ["px:", "pb:", "yt:", "file:"])
            if not force and not is_manual and os.path.exists(output_file) and os.path.getsize(output_file) > 100_000:
                found = True
            
            if not found:
                # Local check
                if check_local_downloads(query, theme_downloads_dir, output_file):
                    found = True
                # File copy
                elif query.startswith("file:"):
                    local_src = os.path.join(download_dir, query[5:])
                    if os.path.exists(local_src):
                        if os.path.abspath(local_src) != os.path.abspath(output_file):
                            import shutil
                            shutil.copy(local_src, output_file)
                        found = True

                # Download Check
                no_download = config.get("video", {}).get("no_download", False)
                if not found and no_download and not is_manual:
                    continue

                # Direct URL
                if not found and (query.startswith("px:") or query.startswith("pb:")):
                    if _download_direct_url(query[3:], output_file, max_retries=max_retries, timeout=timeout):
                        found = True
                # YouTube
                elif query.startswith("yt:"):
                    if _download_youtube_clip(query[3:], output_file):
                        found = True
                # Search
                elif len(query) > 2:
                    if fetch_pexels(query, output_file, pexels_key, max_retries, timeout, used_ids=used_ids):
                        found = True
                    elif pixabay_key and fetch_pixabay(query, output_file, pixabay_key, max_retries, timeout, used_ids=used_ids):
                        found = True
                    elif fetch_youtube_cc(query, output_file):
                        found = True

            if found:
                scene_paths.append(output_file)
                if log: log.info(f"   ✓ Szene {scene_id:02d}{suffix}: OK")
                else: print(f"  ✓ Szene {scene_id:02d}{suffix}: OK")
            else:
                msg = f"   ✗ Szene {scene_id:02d}{suffix}: Fehlgeschlagen ({query[:30]})"
                if log: log.error(msg)
                else: print(msg)

        all_scenes_paths.append(scene_paths)

    total_clips = sum(len(p) for p in all_scenes_paths)
    msg = f"   ✅ Download: {total_clips} Clips für {len(all_scenes_paths)} Szenen erfolgreich."
    if log: log.info(msg)
    else: print(f"\n{msg}\n")
    return all_scenes_paths
