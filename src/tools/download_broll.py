import os
import requests

def download_videos():
    # 1. Trage hier deinen kostenlosen Pexels API Key ein!
    # Du bekommst ihn in 1 Minute kostenlos auf: https://www.pexels.com/api/
    PEXELS_API_KEY = "PTu3C5D5tIoBAhmTj377BMseLih73X7Xy1jbbORK9hR50c5iYBcVPnkA"
    
    if PEXELS_API_KEY == "DEIN_PEXELS_API_KEY_HIER":
        print("\n[!] WICHTIG: Du musst deinen Pexels API Key im Skript eintragen!")
        print("Gehe zu https://www.pexels.com/api/ , logge dich ein und kopiere deinen Schlüssel.\n")
        return

    # Schlüsselwörter basierend exakt auf deinem Text (Pexels liefert auf Englisch die besten Ergebnisse)
    search_queries = [
        "crowded noisy city street",      # Für "Оглушительный гул" / Menschenmassen
        "people looking at smartphones",  # "Мы берем в руки телефоны"
        "lonely person in crowd",         # "чувствовали себя такими одинокими"
        "scrolling social media",         # "ставим лайки чужим фотографиям"
        "war ruins destroyed building",   # "Где-то рушатся города"
        "forest fire smoke",              # "Она дышит дымом лесных пожаров"
        "tired doctor hospital",          # "уставший врач скорой помощи"
        "volunteers giving food",         # "волонтеры везут еду"
        "helping elderly cross street",   # "кто-то переводит бабушку"
        "smiling person subway",          # "улыбке незнакомца в переполненном метро"
        "beautiful sunrise hope"          # "Берегите друг друга / Свет"
    ]

    output_dir = "broll_videos"
    os.makedirs(output_dir, exist_ok=True)
    
    headers = {
        "Authorization": PEXELS_API_KEY
    }
    
    print(f"Starte Video-Download für deinen Text. Videos werden gespeichert in: {output_dir}\n")
    
    for query in search_queries:
        print(f"-> Suche nach Szene: '{query}'")
        # Wir suchen nach Videos im Querformat (16:9), Groß (HD/4K)
        url = f"https://api.pexels.com/videos/search?query={query}&per_page=1&orientation=landscape&size=large"
        
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data["videos"]:
                video = data["videos"][0]
                video_files = video["video_files"]
                
                # Sortiere Dateien nach Auflösung, um die höchste Qualität zu bekommen
                video_files.sort(key=lambda x: (x.get('width', 0) * x.get('height', 0)), reverse=True)
                download_url = video_files[0]["link"]
                
                # Datei herunterladen (zB. "tired_doctor_hospital.mp4")
                file_name = query.replace(" ", "_") + ".mp4"
                file_path = os.path.join(output_dir, file_name)
                
                print(f"   Lade '{file_name}' herunter...")
                vid_data = requests.get(download_url, stream=True)
                with open(file_path, "wb") as f:
                    for chunk in vid_data.iter_content(chunk_size=1024*1024):
                        f.write(chunk)
                print(f"   Fertig!\n")
            else:
                print(f"   [!] Kein passendes Video für '{query}' gefunden.\n")
        else:
            print(f"   [X] Fehler API: {response.status_code}. Hast du den API-Key oben eingetragen?\n")
            
    print("Alle Downloads beendet!")

if __name__ == "__main__":
    download_videos()
