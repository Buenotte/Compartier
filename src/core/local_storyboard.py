import re
import json
import random

# Ein lokales Wörterbuch, das Signalwörter in fertige Pexels/YouTube Suchanfragen übersetzt.
# Erweitere diese Liste einfach für zukünftige Themen!
KEYWORD_RULES = {
    # Krieg & Konflikt
    r"(raket|missile|bomb|angriff|attack|feuer|fire|explos)": ["explosion fire", "smoke rising sky", "military action dark"],
    r"(soldat|militär|armee|military|soldier)": ["soldiers marching", "military convoy road", "army boots walking"],
    r"(schiff|marine|navy|meer|ozean)": ["warship ocean", "aircraft carrier sea", "navy ship sunset"],
    r"(drohn|drone|uav)": ["military aircraft", "surveillance night sky"],
    
    # Orte & Politik
    r"(israel|tel aviv|jerusalem)": ["jerusalem old city", "tel aviv skyline", "western wall prayer"],
    r"(iran|teheran|pers)": ["mosque golden dome", "persian architecture", "bazaar market"],
    r"(usa|amerika|washington|trump|biden)": ["capitol building washington", "american eagle", "new york skyline"],
    
    # Gesellschaft & Emotionen
    r"(familie|mutter|kind|baby|family)": ["mother child embrace", "child sleeping peaceful", "family silhouette sunset"],
    r"(schutz|bunker|tunnel|keller)": ["underground concrete corridor", "people shelter"],
    r"(protest|demonstration|wut|angry)": ["protest crowd street", "fist raised sky", "woman portrait serious"],
    r"(trauer|tod|tot|grab|friedhof)": ["cemetery flowers", "candle flame close up", "rain window reflection"],
    r"(hoffnung|zukunft|frieden|peace|hope)": ["sunrise ocean horizon", "golden light forest", "dove flying sky", "calm lake reflection"],
    
    # Metaphern
    r"(sturm|dunkel|nacht|gefahr)": ["storm clouds timelapse", "lightning dramatic sky", "dark night forest"],
    r"(allianz|vertrag|freund)": ["handshake close up", "bridge connecting", "chain links strong"]
}

# Fallback-Bilder, wenn kein Signalwort im Text gefunden wurde
FALLBACK_VISUALS = [
    "dramatic cinematic landscape", "dark abstract background", "cinematic time lapse clouds", 
    "urban city street night", "slow motion people walking"
]

def generate_local_storyboard(segments):
    """
    Generiert das Storyboard komplett lokal (0 Tokens, 0 API-Kosten).
    Analysiert die Segmente auf Signalwörter und weist passende Pexels-Keywords zu.
    """
    print(f"Generiere Zero-Token Storyboard für {len(segments)} Segmente...")
    storyboard = []
    
    # Wir merken uns, welche Visuals wir schon hatten, um Wiederholungen zu vermeiden
    used_visuals = set()

    for seg in segments:
        text_lower = seg["text"].lower()
        matched_query = None
        
        # 1. Text nach Signalwörtern scannen
        for pattern, visual_options in KEYWORD_RULES.items():
            if re.search(pattern, text_lower):
                # Ein passendes Visual aus den Optionen auswählen, das noch nicht so oft genutzt wurde
                available = [v for v in visual_options if v not in used_visuals]
                if not available:
                    available = visual_options # Wenn alle schon mal da waren, alle wieder freigeben
                
                matched_query = random.choice(available)
                used_visuals.add(matched_query)
                break # Sobald ein Match gefunden wurde, abbrechen
        
        # 2. Fallback, falls kein Signalwort im Satz war
        if not matched_query:
            available = [v for v in FALLBACK_VISUALS if v not in used_visuals]
            if not available:
                available = FALLBACK_VISUALS
            matched_query = random.choice(available)
            used_visuals.add(matched_query)

        # 3. Szene zum Storyboard hinzufügen
        storyboard.append({
            "id": seg["segment_id"],
            "q": matched_query,
            "w": seg["word_count"]
        })
        
    return {"meta": {"title": "", "desc": "", "tags": [], "music_mood": "tension"}, "scenes": storyboard}

if __name__ == "__main__":
    # Kurzer Test
    test_segments = [
        {"segment_id": 1, "text": "Die Sirenen heulten, als die Raketen über Tel Aviv einschlugen.", "word_count": 10},
        {"segment_id": 2, "text": "Mütter suchten mit ihren Kindern Schutz im kalten Bunker.", "word_count": 9},
        {"segment_id": 3, "text": "Ein Sturm zieht auf.", "word_count": 4}
    ]
    res = generate_local_storyboard(test_segments)
    print(json.dumps(res, indent=2, ensure_ascii=False))
