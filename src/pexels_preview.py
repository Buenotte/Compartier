"""
Pexels Keyword-Vorschau Tool
=============================
Teste beliebige Suchbegriffe und sieh sofort was Pexels liefert.

Verwendung:
  python src/pexels_preview.py "Sternenhimmel"
  python src/pexels_preview.py "mother holding baby"
  python src/pexels_preview.py "Explosion Feuer" "Kriegsschiff" "Protest"
  
Ohne Argumente: Interaktiver Modus (tippe Keywords ein, Enter zum Suchen, 'q' zum Beenden)
"""

import sys, os, json, requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_config():
    with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
        return json.load(f)

def load_mapping():
    path = os.path.join(BASE_DIR, "assets", "pexels_mapping.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def search_pexels(query, api_key, per_page=5):
    """Sucht auf Pexels nach Videos und gibt Ergebnisse zurueck."""
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": api_key}
    params = {"query": query, "per_page": per_page, "size": "medium", "orientation": "landscape"}
    try:
        r = requests.get(url, headers=headers, params=params, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return data.get("videos", []), data.get("total_results", 0)
    except Exception as e:
        print(f"  Fehler: {e}")
    return [], 0

def check_mapping(query, mapping):
    """Prueft ob das Keyword im lokalen Katalog ist."""
    # Exakter Treffer
    if query.lower() in {k.lower() for k in mapping}:
        for k in mapping:
            if k.lower() == query.lower():
                videos = mapping[k]
                return k, len(videos), videos[:3]
    
    # Teilwort-Match
    query_words = set(query.lower().split())
    best_key, best_score = None, 0
    for k in mapping:
        k_words = set(k.lower().split())
        overlap = len(query_words & k_words)
        if overlap > best_score:
            best_score = overlap
            best_key = k
    
    if best_key and best_score > 0:
        videos = mapping[best_key]
        return best_key, len(videos), videos[:3]
    
    return None, 0, []

def preview_keyword(query, api_key, mapping):
    """Zeigt Vorschau fuer ein Keyword."""
    print(f"\n{'='*60}")
    print(f"  Suche: \"{query}\"")
    print(f"{'='*60}")
    
    # 1. Katalog pruefen
    match_key, match_count, match_videos = check_mapping(query, mapping)
    if match_key:
        print(f"\n  📦 KATALOG-TREFFER: \"{match_key}\" ({match_count} Videos)")
        for v in match_videos:
            w = v.get("width", "?")
            h = v.get("height", "?")
            dur = v.get("duration", "?")
            desc = v.get("description", "")[:60]
            print(f"     • {w}x{h}, {dur}s — {desc}")
        print(f"     → Kein API-Call noetig, sofort verfuegbar!")
    else:
        print(f"\n  ❌ Nicht im Katalog")
    
    # 2. Pexels API live
    print(f"\n  🔍 Pexels API Live-Suche...")
    videos, total = search_pexels(query, api_key, per_page=5)
    
    if total == 0:
        print(f"  ⚠️  KEINE ERGEBNISSE! Dieses Keyword funktioniert NICHT.")
        print(f"  💡 Versuche ein anderes Wort.")
    else:
        print(f"  ✅ {total} Videos gefunden! Top {len(videos)}:")
        for i, v in enumerate(videos, 1):
            dur = v.get("duration", "?")
            w = v.get("width", "?")
            h = v.get("height", "?")
            url = v.get("url", "")
            print(f"     {i}. {w}x{h}, {dur}s — {url}")
    
    # 3. Bewertung
    print()
    if total >= 50:
        print(f"  ⭐ PERFEKT — viele Videos, gutes Keyword!")
    elif total >= 10:
        print(f"  👍 GUT — genug Videos vorhanden")
    elif total >= 1:
        print(f"  ⚠️  WENIG — funktioniert, aber wenig Auswahl")
    else:
        print(f"  ❌ SCHLECHT — kein Video, bitte anderes Wort waehlen")
    
    return total


def interactive_mode(api_key, mapping):
    """Interaktiver Modus: Keywords eingeben und testen."""
    print("\n" + "="*60)
    print("  PEXELS KEYWORD-VORSCHAU (Interaktiv)")
    print("  Tippe ein Keyword und druecke Enter.")
    print("  Mehrere Woerter = eine Suche (z.B. 'Kriegsschiff Ozean')")
    print("  'q' = Beenden")
    print("="*60)
    
    while True:
        try:
            query = input("\n🔎 Keyword: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not query or query.lower() == 'q':
            break
        preview_keyword(query, api_key, mapping)


def main():
    config = load_config()
    api_key = config.get("pexels_api_key", "")
    mapping = load_mapping()
    
    print(f"📦 Katalog: {len(mapping)} Keywords geladen")
    
    if len(sys.argv) > 1:
        # Kommandozeilen-Modus
        for query in sys.argv[1:]:
            preview_keyword(query, api_key, mapping)
    else:
        # Interaktiver Modus
        interactive_mode(api_key, mapping)


if __name__ == "__main__":
    main()
