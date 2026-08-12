"""
compartier_metadata.py
Generiert YouTube-Metadaten (Titel, Beschreibung, Tags) mit Gemini.
Speichert das Ergebnis in projects/NAME/metadata.json.
"""
import os
import json
import sys

SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = os.path.dirname(SRC_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

def generate_youtube_metadata(script_text: str, api_key: str, language: str = "ru", project_dir: str = None) -> dict:
    """
    Erstellt Metadaten basierend auf einer professionellen Vorlage (Ohne KI).
    """
    project_name = os.path.basename(project_dir) if project_dir else "Dokumentation"
    clean_name = project_name.replace("_", " ").title()
    
    # Hochwertige Vorlage
    metadata = {
        "title": f"{clean_name} | Dokumentarfilm",
        "description": f"Philosophische Untersuchung: {clean_name}\n\n" + 
                       "Auszug aus dem Skript:\n" + 
                       (script_text[:500] + "..." if script_text else "Kein Text gefunden."),
        "tags": ["Dokumentation", "Philosophie", "Geschichte", "Compartier"],
        "category": "Education",
        "language": language
    }

    # Falls wir DOCH eine project_master.json haben, die schon bessere Daten hat:
    if project_dir:
        master_path = os.path.join(project_dir, "data", "project_master.json")
        if os.path.exists(master_path):
            try:
                with open(master_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    meta = data.get("meta") or data.get("metadata")
                    if meta and meta.get("title") and meta.get("title") != "Kein Titel gefunden":
                        metadata["title"] = meta.get("title")
                        metadata["description"] = meta.get("desc") or meta.get("description")
                        metadata["tags"] = meta.get("tags", metadata["tags"])
            except: pass
            
    return metadata

def save_metadata(metadata: dict, project_dir: str):
    """Speichert Metadaten als JSON und als lesbare TXT-Datei."""
    # JSON für Automatisierung
    json_path = os.path.join(project_dir, "metadata.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    # Lesbare TXT für den User
    txt_path = os.path.join(project_dir, "youtube_upload.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"TITEL:\n{metadata.get('title', '')}\n\n")
        f.write(f"BESCHREIBUNG:\n{metadata.get('description', '')}\n\n")
        f.write(f"TAGS:\n{', '.join(metadata.get('tags', []))}\n")

    print(f"Metadaten gespeichert:")
    print(f"  → {json_path}")
    print(f"  → {txt_path}")
    return txt_path
