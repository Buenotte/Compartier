"""
Pexels Storyboard-Editor
=========================
python src/pexels_browser.py
Browser: http://localhost:8899
"""

import os, sys, json, http.server, socketserver, urllib.request, urllib.parse, threading

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
    CONFIG = json.load(f)
API_KEY = CONFIG.get("pexels_api_key", "")
PIXABAY_KEY = CONFIG.get("pixabay_api_key", "")
PORT = CONFIG.get("port", 8901)

def _get_projects():
    projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
    d = os.path.join(BASE_DIR, projects_subdir)
    print(f"  [DEBUG] Suche Themen in: {d}")
    if not os.path.isdir(d): 
        print(f"  [DEBUG] Verzeichnis nicht gefunden: {d}")
        return []
    projs = sorted([n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))])
    print(f"  [DEBUG] Gefundene Themen: {projs}")
    return projs


def _load_segments(project_name):
    from core.compartier_orchestrator import split_text_into_segments
    projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
    data_dir = os.path.join(BASE_DIR, "data")
    project_dir = os.path.join(BASE_DIR, projects_subdir, project_name)
    
    # 1. VERSUCH: Aus existierendem Storyboard laden (Konsistenz!)
    storyboard_path = os.path.join(project_dir, "data", "storyboard.json")
    if os.path.exists(storyboard_path):
        try:
            with open(storyboard_path, encoding="utf-8") as f:
                sb = json.load(f)
                segs = []
                # Wir brauchen nur text und segment_id (scene_id)
                for item in sb:
                    # In storyboard.json heisst es scene_id, wir brauchen segment_id fuer die UI
                    segs.append({
                        "segment_id": item.get("id") or item.get("scene_id") or item.get("segment_id", 0),
                        "text": item.get("t") or item.get("text", "Text nicht gefunden"),
                        "word_count": item.get("w") or item.get("word_count", 0),
                        "query": item.get("q") or item.get("pexels_search_query") or item.get("query", "")
                    })
                # Falls 'text' fehlt, muessen wir doch splitten (oder wir laden das Skript)
                if segs and all(s["text"] != "Text nicht gefunden (storyboard.json hat kein 'text' Feld)" for s in segs):
                    return segs
        except Exception as e:
            print(f"Fehler beim Laden von storyboard.json: {e}")

    # 2. FALLBACK: Skript laden und neu splitten
    script_path = None
    for f in os.listdir(data_dir):
        if f.endswith(".txt") and os.path.splitext(f)[0] == project_name:
            script_path = os.path.join(data_dir, f); break
    if not script_path:
        for f in os.listdir(data_dir):
            if project_name in f and f.endswith(".txt"):
                script_path = os.path.join(data_dir, f); break
    if not script_path: return []
    
    with open(script_path, encoding="utf-8") as fh: text = fh.read()
    pcfg_path = os.path.join(project_dir, "config.json")
    num_scenes = CONFIG.get("video", {}).get("num_scenes", 40)
    if os.path.exists(pcfg_path):
        with open(pcfg_path, encoding="utf-8") as fh: pcfg = json.load(fh)
        num_scenes = pcfg.get("video", {}).get("num_scenes", pcfg.get("num_scenes", num_scenes))
    
    return split_text_into_segments(text, num_scenes)


def _load_overrides(pn):
    projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
    p = os.path.join(BASE_DIR, projects_subdir, pn, "data", "storyboard_overrides.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f: return json.load(f)
    return {}


def _save_overrides(pn, ov):
    projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
    p = os.path.join(BASE_DIR, projects_subdir, pn, "data", "storyboard_overrides.json")
    # Ordner erstellen falls er nicht existiert
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(ov, f, indent=2, ensure_ascii=False)




class H(http.server.BaseHTTPRequestHandler):
    # def log_message(self, *a): pass

    def do_GET(self):
        print(f"  [REQ] GET {self.path}")
        if self.path in ('/', '/index.html'):
            # Serverseitiges Rendern der Themen-Liste als Fallback!
            try:
                with open(os.path.join(BASE_DIR, 'src', 'index.html'), 'r', encoding='utf-8') as f:
                    html_content = f.read()
                themes = _get_projects()
                options_html = "".join([f"<option>{t}</option>" for t in themes])
                mod_html = html_content.replace('<select id="pj" onchange="loadP()"></select>', f'<select id="pj" onchange="loadP()">{options_html}</select>')
                self._s(200, 'text/html', mod_html)
            except Exception as e:
                self._s(500, 'text/plain', f"Error loading index.html: {e}")
        elif self.path.startswith('/api/themes') or self.path.startswith('/api/projects'):
            self._j(_get_projects())
        elif self.path.startswith('/api/load'):
            p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get('theme', [''])[0]
            try:
                # Capture and suppress the print from split_text_into_segments
                import io, sys
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                segs = _load_segments(p)
                sys.stdout = old_stdout
                
                # Timings laden falls vorhanden
                timings_path = os.path.join(BASE_DIR, CONFIG.get("paths", {}).get("projects", "projects"), p, "data", "project_timings.json")
                if os.path.exists(timings_path):
                    try:
                        with open(timings_path, encoding="utf-8") as tf:
                            tdata = json.load(tf)
                            tmap = {str(b["id"]): {"duration": b["duration"], "start": b.get("start_time", 0)} for b in tdata.get("blocks", [])}
                            for s in segs:
                                sid = str(s["segment_id"])
                                if sid in tmap:
                                    s["duration"] = tmap[sid]["duration"]
                                    s["start_time"] = tmap[sid]["start"]
                                    s["end_time"] = s["start_time"] + s["duration"]
                    except: pass

                self._j({"segments": segs, "overrides": _load_overrides(p)})
            except Exception as e:
                self._j({"segments": [], "overrides": {}, "error": str(e)})
        elif self.path.startswith('/api/broll-files'):
            p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get('theme', [''])[0]
            projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
            broll_dir = os.path.join(BASE_DIR, projects_subdir, p, "broll")
            files = []
            if os.path.isdir(broll_dir):
                files = [f for f in os.listdir(broll_dir) if f.endswith(".mp4")]
            self._j({"files": files})
        elif self.path.startswith('/themes/'):
            # Wir erlauben Zugriff auf B-Roll und Audio fuer die Vorschau
            rel_path = self.path[1:] # Entferne führenden Slash
            full_path = os.path.join(BASE_DIR, rel_path)
            if os.path.isfile(full_path):
                ext = os.path.splitext(full_path)[1].lower()
                ctype = 'video/mp4' if ext == '.mp4' else 'audio/mpeg' if ext == '.mp3' else 'application/octet-stream'
                with open(full_path, 'rb') as f:
                    self._s(200, ctype, f.read())
            else:
                self.send_error(404)
        elif self.path.startswith('/api/search'):
            query_params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            q = query_params.get('q', [''])[0]
            src = query_params.get('src', ['px'])[0]
            page = int(query_params.get('page', ['1'])[0])
            if src == 'yt':
                self._j(self._yt(q, page=page))
            elif src == 'pb':
                self._j(self._pb(q, page=page))
            else:
                self._j(self._px(q, page=page))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/api/save':
            b = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))).decode())
            _save_overrides(b["theme"], b["overrides"])
            self._j({"ok": True})
        elif self.path.startswith('/api/delete-broll'):
            params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            p = params.get('theme', [''])[0]
            f = params.get('file', [''])[0]
            if p and f:
                projects_subdir = CONFIG.get("paths", {}).get("projects", "projects")
                full_path = os.path.join(BASE_DIR, projects_subdir, p, "broll", f)
                if os.path.isfile(full_path):
                    try:
                        os.remove(full_path)
                        self._j({"ok": True})
                        return
                    except Exception as e:
                        self._j({"ok": False, "error": str(e)})
                        return
            self._j({"ok": False, "error": "Datei nicht gefunden"})

    def _s(self, c, ct, body):
        self.send_response(c)
        self.send_header('Content-Type', ct + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body.encode('utf-8') if isinstance(body, str) else body)

    def _j(self, d):
        self._s(200, 'application/json', json.dumps(d, ensure_ascii=False))

    def _yt(self, q, n=50, page=1):
        import subprocess, json, sys, re
        # YouTube URL Erkennung (Extrahiere ID)
        yt_match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", q)
        if yt_match:
            yid = yt_match.group(1)
            # Check for timing in URL (e.g. &t=254s)
            start_match = re.search(r"[&?]t=(\d+)", q)
            start = start_match.group(1) if start_match else "0"
            return {"total": 1, "videos": [{
                "id": f"yt:{yid}:{start}",
                "duration": 0,
                "width": 1280,
                "height": 720,
                "preview": "",
                "thumb": f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg"
            }]}
        if q.startswith("yt:"):
            yid = q[3:].split(":")[0]
            return {"total": 1, "videos": [{
                "id": f"yt:{yid}",
                "duration": 0,
                "width": 1280,
                "height": 720,
                "preview": "",
                "thumb": f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg"
            }]}
        try:
            cmd = [sys.executable, "-m", "yt_dlp", "--flat-playlist", "--no-download", "--dump-json", 
                   "--match-filter", "duration<400 & width > height", f"ytsearch{n*3*page}:{q} creative commons", "--no-warnings", "--quiet"]
            res = subprocess.check_output(cmd, timeout=30).decode().strip().split('\n')
            vids = []
            skip = (page - 1) * n
            for line in res:
                if not line: continue
                item = json.loads(line)
                thumb = item.get('thumbnails', [{}])[-1].get('url', '') if item.get('thumbnails') else ''
                if skip > 0:
                    skip -= 1
                    continue
                vids.append({
                    "id": f"yt:{item.get('id')}",
                    "duration": int(item.get('duration', 0) or 0),
                    "width": item.get('width') or 1280,
                    "height": item.get('height') or 720,
                    "preview": "",
                    "thumb": thumb or f"https://i.ytimg.com/vi/{item.get('id')}/hqdefault.jpg"
                })
                if len(vids) >= n:
                    break
            return {"total": len(res), "videos": vids}
        except Exception as e:
            return {"total": 0, "videos": [], "error": str(e)}

    def _pb(self, q, n=50, page=1):
        import requests
        if not PIXABAY_KEY:
            return {"total": 0, "videos": [], "error": "Kein Pixabay API-Key in config.json gefunden (pixabay_api_key)"}
        url = f"https://pixabay.com/api/videos/?key={PIXABAY_KEY}&q={urllib.parse.quote(q)}&per_page=50&page={page}"
        try:
            r = requests.get(url, timeout=10)
            if r.status_code != 200:
                return {"total": 0, "videos": [], "error": f"HTTP {r.status_code}"}
            data = r.json()
            vids = []
            for v in data.get("hits", []):
                v_data = v.get("videos", {}).get("medium") or v.get("videos", {}).get("large") or v.get("videos", {}).get("small")
                if not v_data or not v_data.get("url"): continue
                
                # Robust fallback for Pixabay Thumbnails (tiny -> small -> medium -> older picture_id fallback logic)
                thumb = v.get("videos", {}).get("tiny", {}).get("thumbnail", "")
                if not thumb: thumb = v.get("videos", {}).get("small", {}).get("thumbnail", "")
                if not thumb: thumb = v.get("videos", {}).get("medium", {}).get("thumbnail", "")
                if not thumb and v.get("picture_id"): thumb = f"https://i.vimeocdn.com/video/{v.get('picture_id')}_640x360.jpg"
                
                vids.append({
                    "id": f"pb:{v_data['url']}",
                    "duration": v.get("duration", 0),
                    "width": v_data.get("width", 1280),
                    "height": v_data.get("height", 720),
                    "preview": v_data.get("url"),
                    "thumb": thumb
                })
            return {"total": data.get("totalHits", 0), "videos": vids}
        except Exception as e:
             return {"total": 0, "videos": [], "error": str(e)}

    def _px(self, q, n=50, page=1):
        import requests
        url = "https://api.pexels.com/videos/search?query={}&per_page={}&page={}&size=medium&orientation=landscape&locale=de-DE".format(
            urllib.parse.quote(q), n, page)
        try:
            r = requests.get(url, headers={"Authorization": API_KEY, "User-Agent": "Mozilla/5.0"}, timeout=10)
            if r.status_code != 200:
                return {"total": 0, "videos": [], "error": "HTTP {}".format(r.status_code)}
            data = r.json()
            vids = []
            for v in data.get("videos", []):
                pv, th = "", v.get("image", "")
                for vf in v.get("video_files", []):
                    if 600 <= vf.get("width", 0) <= 1280 and vf.get("link"):
                        pv = vf["link"]; break
                if not pv:
                    for vf in v.get("video_files", []):
                        if vf.get("link"):
                            pv = vf["link"]; break
                vids.append({"id": v.get("id"), "duration": v.get("duration"),
                             "width": v.get("width"), "height": v.get("height"),
                             "preview": pv, "thumb": th})
            return {"total": data.get("total_results", 0), "videos": vids}
        except Exception as e:
            return {"total": 0, "videos": [], "error": str(e)}


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    print("\n" + "!"*50)
    print("!!! SERVER STARTING WITH THEMES UPDATE !!!")
    print("!"*50 + "\n")
    server = ThreadedHTTPServer(("0.0.0.0", PORT), H)
    print("\n  Themen-Editor: http://localhost:{}\n".format(PORT))
    try:
        server.serve_forever()
    except Exception as e:
        print(f"\nServer gestoppt: {e}")
