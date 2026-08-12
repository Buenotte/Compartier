import os
import json
import re
from google import genai
from google.genai import types


def split_text_into_segments(text: str, num_segments: int) -> list[dict]:
    """
    Teilt den Text in Segmente basierend auf ABSÄTZEN (Textblöcken).
    Gibt Liste von {segment_id, text, word_count} zurueck.
    """
    # Nach Absätzen/Blöcken splitten (ein oder mehrere Zeilenumbrüche)
    paragraphs = [p.strip() for p in re.split(r'\n+', text) if p.strip()]
    
    if not paragraphs:
        # Fallback auf Sätze falls keine Absätze da sind
        paragraphs = re.split(r'(?<=[.!?])\s+', text.strip())
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

    segments = []
    # Wir nehmen jeden Absatz als eigene Szene, bis num_segments erreicht ist
    # (oder alle Absätze verbraucht sind)
    for i, p in enumerate(paragraphs):
        if i >= num_segments: break
        words = len(p.split())
        segments.append({
            "segment_id": i + 1,
            "text": p,
            "word_count": words
        })
    
    print(f"✅ Text aufgeteilt in {len(segments)} Absatz-Segmente")
    return segments


def _load_mapping_keywords():
    """Laedt verfuegbare Pexels-Keywords aus dem Mapping."""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    mapping_path = os.path.join(base_dir, "assets", "pexels_mapping.json")
    try:
        with open(mapping_path, encoding="utf-8") as f:
            mapping = json.load(f)
        return [k for k, v in mapping.items() if len(v) > 0]
    except Exception:
        return []


def _translate_keywords_to_english(de_keywords, api_key):
    """
    Uebersetzt deutsche Video-Keywords ins Englische fuer Pexels-Suche.
    Ein einziger Gemini-Call, sehr guenstig (~100 Tokens).
    """
    # Zuerst Mapping-Keywords laden fuer bessere Treffer
    available = _load_mapping_keywords()
    available_hint = ", ".join(f'"{k}"' for k in available[:80]) if available else ""
    
    numbered = "\n".join(f"{i+1}. {kw}" for i, kw in enumerate(de_keywords))
    prompt = f"""Translate these German video search keywords to English for Pexels stock video search.
Keep it short (2-4 words each). Use simple visual terms that work on stock video sites.

{f"PREFERRED English terms (use if they match): {available_hint}" if available_hint else ""}

German keywords:
{numbered}

Reply ONLY with a JSON array of English translations in the same order:"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(max_output_tokens=1024, temperature=0.1),
        )
        raw = response.text.strip()
        if raw.startswith("```"):
            raw = re.sub(r'^```\w*\n?', '', raw)
            raw = re.sub(r'\n?```$', '', raw)
        result = json.loads(raw)
        if isinstance(result, list) and len(result) == len(de_keywords):
            print(f"✅ {len(result)} Keywords DE→EN uebersetzt")
            return result
    except Exception as e:
        print(f"⚠️ Uebersetzung fehlgeschlagen: {e}")
    
    # Fallback: einfaches Woerterbuch
    fallback = {
        "nachthimmel": "night sky", "sterne": "stars", "sturm": "storm",
        "wolken": "clouds", "explosion": "explosion", "feuer": "fire",
        "rauch": "smoke", "himmel": "sky", "kind": "child", "dunkel": "dark",
        "kirche": "church", "licht": "light", "handschlag": "handshake",
        "kriegsschiff": "warship", "ozean": "ocean", "soldat": "soldier",
        "kerze": "candle", "flamme": "flame", "jerusalem": "jerusalem",
        "moschee": "mosque", "nacht": "night", "protest": "protest",
        "stacheldraht": "barbed wire", "zaun": "fence", "klagemauer": "western wall",
        "leuchtturm": "lighthouse", "hubschrauber": "helicopter", "militär": "military",
        "friedhof": "cemetery", "grabstein": "gravestone", "nebel": "fog",
        "capitol": "capitol", "gebäude": "building", "kette": "chain",
        "mutter": "mother", "umarmung": "embrace", "sonnenaufgang": "sunrise",
        "horizont": "horizon", "kreuz": "cross", "dramatisch": "dramatic",
        "silhouette": "silhouette", "sonnenuntergang": "sunset", "nahaufnahme": "close up",
        "wütend": "angry", "altstadt": "old city", "stark": "strong",
        "verbindung": "connection",
    }
    result = []
    for kw in de_keywords:
        words = kw.lower().split()
        en_words = [fallback.get(w, w) for w in words]
        result.append(" ".join(en_words))
    print(f"⚠️ Fallback-Woerterbuch verwendet fuer {len(result)} Keywords")
    return result


def generate_storyboard(script_text, api_key, num_scenes=40, prompt_context="", overrides_path=None):
    """
    Nutzt Gemini, um ein Skript in ein strukturiertes Storyboard zu verwandeln.
    Jede Szene wird einem konkreten Textabschnitt zugeordnet fuer Synchronisation.
    prompt_context: Optionaler Projekt-spezifischer Kontext fuer den Prompt.
    """
    client = genai.Client(api_key=api_key)
    
    # Verfuegbare Keywords aus dem Mapping laden
    available_keywords = _load_mapping_keywords()
    
    # Text in Segmente aufteilen
    segments = split_text_into_segments(script_text, num_scenes)
    actual_scenes = len(segments)
    
    # Pruefen ob Override-Datei ALLE Szenen abdeckt → Gemini ueberspringen
    if overrides_path and os.path.exists(overrides_path):
        try:
            with open(overrides_path, encoding="utf-8") as f:
                overrides = json.load(f)
            override_ids = {int(k) for k in overrides.keys()}
            needed_ids = {s["segment_id"] for s in segments}
            if needed_ids.issubset(override_ids):
                print(f"✅ Alle {actual_scenes} Szenen in Overrides definiert")
                
                # Prüfen ob direkte Video-URLs (px:/pb:/yt:) vorhanden sind
                # Diese dürfen NICHT übersetzt werden
                de_keywords_to_translate = []
                is_direct = []
                for i in sorted(needed_ids):
                    raw = overrides[str(i)]
                    # Komma-getrennte Einträge: ersten Wert nehmen
                    first = raw.split(",")[0].strip() if "," in raw else raw
                    is_dir = first.startswith("px:") or first.startswith("pb:") or first.startswith("yt:")
                    is_direct.append(is_dir)
                    de_keywords_to_translate.append(None if is_dir else first)
                
                # Nur nicht-direkte Keywords übersetzen
                non_direct = [k for k in de_keywords_to_translate if k is not None]
                if non_direct:
                    en_translated = _translate_keywords_to_english(non_direct, api_key)
                else:
                    en_translated = []
                
                # Mapping: not-direct idx -> translated keyword
                en_iter = iter(en_translated)
                
                storyboard = []
                for seg in segments:
                    sid = seg["segment_id"]
                    idx = sid - 1
                    raw = overrides[str(sid)]
                    first = raw.split(",")[0].strip() if "," in raw else raw
                    is_dir = is_direct[idx]
                    
                    if is_dir:
                        # Direkte URL/ID — unverandert lassen
                        en_kw = first
                        print(f"  Szene {str(sid).rjust(2)}: {first[:60]} (direktes Video)")
                    else:
                        en_kw = next(en_iter, first)
                        print(f"  Szene {str(sid).rjust(2)}: {first} → {en_kw}")
                    
                    storyboard.append({
                        "scene_id": sid,
                        "text": seg["text"],
                        "pexels_search_query": raw,
                        "mood": "dramatic",
                        "word_count": seg["word_count"]
                    })
                total_words = sum(s["word_count"] for s in storyboard)
                print(f"Storyboard: {len(storyboard)} Szenen aus Overrides ({total_words} Woerter)")
                return storyboard
        except Exception as e:
            print(f"⚠️ Override-Datei Fehler: {e} → Gemini wird verwendet")
    
    client = genai.Client(api_key=api_key)
    segment_list = ""
    for seg in segments:
        # Max 300 Zeichen pro Segment im Prompt (mehr Kontext = bessere Zuordnung)
        preview = seg["text"][:300].replace('"', "'")
        segment_list += f'\nSegment {seg["segment_id"]} ({seg["word_count"]} words): "{preview}..."'
    # Standard-Kontext oder Projekt-spezifischer Kontext
    default_context = "about Israel defending itself against Islamic terrorism and jihad"
    context = prompt_context if prompt_context else default_context
    
    prompt = f"""Generate a JSON object for a dramatic documentary video {context}.

CRITICAL RULE: The output MUST be a valid JSON object with TWO keys: "meta" and "scenes".

1. "meta" object MUST contain:
   - "title": A thrilling YouTube title (max 70 chars, in Russian)
   - "desc": YouTube description (first sentence hook, max 500 words, in Russian)
   - "tags": Array of 15-20 English tags
   - "music_mood": ONE word for the musical style (tension, heroic, emotional, inspiring)

2. "scenes" array MUST contain exactly {actual_scenes} objects.
CRITICAL RULE: Each scene corresponds to ONE text segment below. ILLUSTRATE what the text is talking about.

VISUAL VARIETY IS THE #1 PRIORITY:
- NEVER repeat the same visual theme more than twice. Alternate between: people, landscapes, cities, close-ups, wide shots, nature, architecture, action.
- Use DIFFERENT times of day: sunrise, golden hour, daylight, sunset, blue hour, night.

MATCHING RULES:
- Rockets/missiles → "explosion fire", "smoke rising sky"
- Soldiers/military → "soldiers marching", "military convoy road"
- Families/shelters → "mother child embrace", "underground concrete corridor"

PEXELS STOCK VIDEO RULES:
NEVER USE: "flag", "rocket", "missile", "drone", "terrorist"

""" + (f"""
PREFERRED KEYWORDS (use these EXACT phrases when possible):
{', '.join(f'"{k}"' for k in available_keywords)}
""" if available_keywords else "") + """

Each scene object in the "scenes" array MUST use SHORT KEYS ONLY:
- "id": number matching the segment number
- "q": ONE dramatic English search phrase (2-5 words, use ONLY Pexels-friendly terms)
- "w": the word count shown for this segment (copy exactly)

TEXT SEGMENTS:
{segment_list}

RESPOND ONLY WITH THE JSON OBJECT:"""
    
    print(f"Sende {actual_scenes} Text-Segmente an Gemini zur Analyse...")
    gen_config = types.GenerateContentConfig(
        max_output_tokens=8192,
        temperature=0.5,
        thinking_config=types.ThinkingConfig(thinking_budget=1024),
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=gen_config,
    )
    
    raw_json = response.text.strip()
    if raw_json.startswith("```json"):
        raw_json = raw_json[7:-3].strip()
    elif raw_json.startswith("```"):
        raw_json = raw_json[3:-3].strip()
        
    # JSON-Reparatur
    raw_json = re.sub(r'"\s*,\s*"(?=[^{}\[\]]*"\s*,\s*"mood)', ' ', raw_json)
    raw_json = re.sub(r',\s*}', '}', raw_json)
    raw_json = re.sub(r',\s*]', ']', raw_json)
    
    master_json = None
    try:
        master_json = json.loads(raw_json)
    except Exception as e:
        print(f"JSON-Parse-Fehler: {e}")
        try:
            match = re.search(r'\{.*\}', raw_json, re.DOTALL)
            if match:
                master_json = json.loads(match.group())
        except:
            pass
    
    if not master_json or "scenes" not in master_json:
        print("Rohdaten von Gemini (erste 500 Zeichen):")
        print(raw_json[:500])
        return None
        
    storyboard = master_json["scenes"]
    
    # Optional: Save the master JSON somewhere so metadata and music can pick it up
    project_master_path = overrides_path.replace("storyboard_overrides.json", "project_master.json") if overrides_path else "project_master.json"
    try:
        with open(project_master_path, "w", encoding="utf-8") as f:
            json.dump(master_json, f, ensure_ascii=False, indent=2)
    except:
        pass
    
    # Restore legacy keys for compatibility with the rest of the app
    for scene in storyboard:
        if "id" in scene and "scene_id" not in scene:
            scene["scene_id"] = scene["id"]
        if "q" in scene and "pexels_search_query" not in scene:
            scene["pexels_search_query"] = scene["q"]
        if "w" in scene and "word_count" not in scene:
            scene["word_count"] = scene["w"]
            
    # word_count aus Segmenten sicherstellen (Gemini kopiert es nicht immer korrekt)
    seg_map = {s["segment_id"]: s["word_count"] for s in segments}
    for scene in storyboard:
        sid = scene.get("scene_id", 0)
        if sid in seg_map:
            scene["word_count"] = seg_map[sid]
    
    total_words = sum(s.get("word_count", 1) for s in storyboard)
    print(f"Storyboard: {len(storyboard)} Szenen generiert (synchronisiert mit Text, {total_words} Woerter)")
    
    # --- Manuelle Overrides anwenden ---
    # Datei: projects/<name>/storyboard_overrides.json
    # Format: {"1": "night sky stars milky way", "3": "capitol building washington", ...}
    # Schluessel = scene_id (als String), Wert = pexels_search_query
    if overrides_path and os.path.exists(overrides_path):
        try:
            with open(overrides_path, encoding="utf-8") as f:
                overrides = json.load(f)
            applied = 0
            for scene in storyboard:
                sid_str = str(scene.get("scene_id", ""))
                if sid_str in overrides:
                    raw = overrides[sid_str]
                    # Komma-getrennte Einträge: ersten Wert nehmen
                    first = raw.split(",")[0].strip() if "," in raw else raw
                    old_q = scene["pexels_search_query"]
                    
                    # Direkte Video-IDs/URLs (px:/pb:/yt:) unverandert übernehmen
                    if first.startswith("px:") or first.startswith("pb:") or first.startswith("yt:"):
                        scene["pexels_search_query"] = raw
                        print(f"  Override Szene {sid_str}: Multi-Asset ({raw[:50]}...)")
                    else:
                        scene["pexels_search_query"] = raw
                        print(f"  Override Szene {sid_str}: '{old_q}' -> '{raw}'")
                    applied += 1
            print(f"✅ {applied} manuelle Overrides angewendet aus {os.path.basename(overrides_path)}")
        except Exception as e:
            print(f"⚠️ Override-Datei Fehler: {e}")
    
    return storyboard


if __name__ == "__main__":
    KEY = os.environ.get("GEMINI_API_KEY", "DEIN_KEY")
    TEST_TEXT = "Hier steht dein 10-Minuten Skript..."
    res = generate_storyboard(TEST_TEXT, KEY)
    if res:
        with open("storyboard.json", "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print("Storyboard erfolgreich erstellt: storyboard.json")
