"""
Baut eine grosse Mapping-Datei: Keyword -> Pexels Video-IDs + URLs + deutsche Beschreibung
Fuer dramatische Dokumentarfilm-Videos
"""
import json
import requests
import time
import os
import sys

# UTF-8
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except: pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
    config = json.load(f)

API_KEY = config["pexels_api_key"]
GEMINI_KEY = config["gemini_api_key"]
HEADERS = {"Authorization": API_KEY}

# Alle relevanten Keywords fuer Kriegs-/Dokumentarfilm-Videos
KEYWORDS = [
    # Krieg & Militaer
    "military soldiers", "soldiers silhouette", "military helicopter",
    "military tank desert", "military convoy", "military aircraft",
    "military cemetery", "war ruins", "war destruction",
    "abandoned building ruins", "destroyed city", "rubble debris",
    "bombing aftermath", "smoke destruction", "burning building",
    # Explosionen & Feuer
    "explosion fire", "fire dark night", "flames dramatic",
    "smoke dark sky", "smoke trail sky", "fire blast",
    "burning debris", "sparks fire dark", "inferno blaze",
    # Dunkel & Dramatisch
    "dark storm clouds", "lightning storm", "dark sky dramatic",
    "dark ocean storm", "dark clouds sunset", "ominous sky",
    "dark tunnel underground", "dark alley night", "fog dark",
    "silhouette dramatic sunset", "shadow dark figure",
    # Protest & Massen
    "protest crowd angry", "crowd fire protest", "riot street",
    "angry mob", "protest signs crowd", "demonstration march",
    "crowd running panic", "people fleeing", "evacuation crowd",
    # Naher Osten & Religion
    "jerusalem western wall", "jerusalem old city", "jerusalem skyline",
    "star of david", "menorah candle", "synagogue interior",
    "mosque dark night", "mosque minaret", "middle east city",
    "desert landscape dramatic", "ancient ruins middle east",
    "church dramatic light", "cross dramatic", "cathedral interior dark",
    # Trauer & Gedenken
    "cemetery gravestones fog", "memorial candles dark", "vigil candles",
    "person crying", "funeral dark", "mourning grief",
    "empty playground abandoned", "teddy bear abandoned",
    "broken glass debris", "tears face close up",
    # Nacht & Himmel
    "night sky dark", "light trails night", "bright lights night sky",
    "city lights night", "searchlight night", "anti aircraft night",
    "dark night city", "streetlight fog night", "neon dark city",
    # Gebaeude & Architektur
    "government building dark", "capitol building dramatic",
    "prison dark", "barbed wire fence", "concrete wall dark",
    "bunker underground", "shelter underground", "dark basement",
    # Natur dramatisch
    "ocean storm waves", "tsunami wave", "earthquake destruction",
    "volcano eruption", "wildfire forest", "flood disaster",
    "tornado dramatic", "hurricane wind", "drought desert",
    # Fahrzeuge
    "warship ocean", "aircraft carrier", "navy ship dramatic",
    "jet fighter sky", "helicopter dark sky", "armored vehicle",
    "tank battlefield", "submarine underwater", "patrol boat",
    # Menschen
    "soldier face close up", "masked figure dark", "refugee camp",
    "child alone dark", "woman crying rain", "old man sad",
    "hands praying", "fist raised protest", "eye close up dramatic",
    # Symbole
    "barbed wire", "chain link fence", "broken chain",
    "shattered glass", "bullet holes wall", "graffiti war",
    "flag burning", "smoke signal", "red cross medical",
    # Abstrakt dramatisch
    "time lapse clouds dark", "slow motion fire", "slow motion explosion",
    "dust particles light", "rain dramatic", "blood red sky sunset",
    "red smoke dramatic", "sparks welding dark", "embers fire dark",
]

def search_pexels(keyword, pages=3):
    """Sucht Pexels nach einem Keyword, gibt Liste von Videos zurueck."""
    videos = []
    for page in range(1, pages + 1):
        url = f"https://api.pexels.com/videos/search?query={keyword}&per_page=15&orientation=landscape&size=medium&page={page}"
        try:
            res = requests.get(url, headers=HEADERS, timeout=15).json()
            if "videos" not in res or not res["videos"]:
                break
            for v in res["videos"]:
                vid_id = v.get("id")
                duration = v.get("duration", 0)
                if duration < 4:
                    continue
                # Beste MP4-Datei finden (720p bevorzugt)
                files = v.get("video_files", [])
                mp4s = [f for f in files if f.get("file_type") == "video/mp4" and f.get("link")]
                by_res = sorted(mp4s, key=lambda x: x.get("height", 0))
                good = [f for f in by_res if 720 <= f.get("height", 0) <= 1080]
                if not good:
                    good = [f for f in by_res if f.get("height", 0) >= 480]
                if not good:
                    continue
                videos.append({
                    "id": vid_id,
                    "duration": duration,
                    "width": good[0].get("width", 0),
                    "height": good[0].get("height", 0),
                    "url": good[0]["link"],
                })
        except Exception as e:
            print(f"  Fehler bei '{keyword}' Seite {page}: {e}")
            break
        time.sleep(0.2)  # Rate-Limit respektieren
    return videos


if __name__ == "__main__":
    from google import genai
    
    mapping = {}
    total = len(KEYWORDS)
    
    print(f"Durchsuche Pexels nach {total} Keywords...\n")
    
    for i, kw in enumerate(KEYWORDS):
        print(f"[{i+1}/{total}] '{kw}'...", end=" ", flush=True)
        results = search_pexels(kw, pages=2)
        if results:
            mapping[kw] = results
            print(f"{len(results)} Videos")
        else:
            print("0 Videos")
        time.sleep(0.3)  # Rate-Limit
    
    # Deutsche Beschreibungen per Gemini generieren
    print(f"\nGeneriere deutsche Beschreibungen fuer {len(mapping)} Keywords...\n")
    client = genai.Client(api_key=GEMINI_KEY)
    
    # In Batches von 30 Keywords (Prompt-Limit)
    kw_list = list(mapping.keys())
    descriptions = {}
    
    for batch_start in range(0, len(kw_list), 30):
        batch = kw_list[batch_start:batch_start+30]
        batch_text = "\n".join([f"- {kw} ({len(mapping[kw])} Videos, z.B. {mapping[kw][0]['duration']}s)" for kw in batch])
        
        prompt = f"""Beschreibe jedes der folgenden Pexels Stock-Video Keywords auf Deutsch.
Pro Keyword GENAU eine Zeile im Format: keyword|||Deutsche Beschreibung (was man im Video sieht, 10-20 Woerter)

Beispiel:
military helicopter|||Militaerhubschrauber fliegt dramatisch ueber dunkle Landschaft, Rotorblaetter im Gegenlicht
dark storm clouds|||Bedrohliche Gewitterwolken tuermen sich auf, Blitze am dunklen Himmel

Keywords:
{batch_text}

Antworte NUR mit den Zeilen, kein anderer Text:"""

        try:
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            for line in response.text.strip().split("\n"):
                if "|||" in line:
                    parts = line.split("|||", 1)
                    kw_clean = parts[0].strip().lstrip("- ")
                    desc = parts[1].strip()
                    descriptions[kw_clean] = desc
            print(f"  Batch {batch_start//30 + 1}: {len(batch)} Keywords beschrieben")
        except Exception as e:
            print(f"  Gemini-Fehler: {e}")
        time.sleep(1)
    
    # Beschreibungen in Mapping einfuegen
    for kw in mapping:
        desc = descriptions.get(kw, "")
        for vid in mapping[kw]:
            vid["beschreibung_de"] = desc
    
    # Speichern
    output_path = os.path.join(BASE_DIR, "assets", "pexels_mapping.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=2, ensure_ascii=False)
    
    # Auch als lesbare Textdatei speichern
    txt_path = os.path.join(BASE_DIR, "assets", "pexels_katalog.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("PEXELS VIDEO-KATALOG\n")
        f.write(f"Erstellt: {time.strftime('%Y-%m-%d %H:%M')}\n")
        f.write("=" * 80 + "\n\n")
        for kw in sorted(mapping.keys()):
            desc = descriptions.get(kw, "")
            vids = mapping[kw]
            f.write(f"🔍 {kw.upper()}\n")
            if desc:
                f.write(f"   Beschreibung: {desc}\n")
            f.write(f"   Anzahl Videos: {len(vids)}\n")
            for j, v in enumerate(vids):
                f.write(f"   [{j+1}] ID:{v['id']} | {v['width']}x{v['height']} | {v['duration']}s\n")
                f.write(f"       URL: {v['url']}\n")
            f.write("\n")
    
    # Statistik
    total_videos = sum(len(v) for v in mapping.values())
    unique_ids = set()
    for vids in mapping.values():
        for v in vids:
            unique_ids.add(v["id"])
    
    print(f"\n{'='*50}")
    print(f"Gesamt: {len(mapping)} Keywords, {total_videos} Videos ({len(unique_ids)} unique)")
    print(f"Beschreibungen: {len(descriptions)} Keywords auf Deutsch")
    print(f"JSON: {output_path} ({os.path.getsize(output_path) // 1024} KB)")
    print(f"Katalog: {txt_path} ({os.path.getsize(txt_path) // 1024} KB)")
