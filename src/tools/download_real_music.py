import requests

def download_music():
    print("Suche nach echtem epischen Musikstück...")
    # Ein heroisches, spannungsgeladenes Stück von einer offenen Quelle
    url = "https://www.chosic.com/wp-content/uploads/2021/07/The-Epic-Hero-chosic.com_.mp3"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, stream=True)
        if response.status_code == 200:
            with open("epic_war_music.mp3", "wb") as f:
                for chunk in response.iter_content(chunk_size=1024):
                    f.write(chunk)
            print("Erfolg! 'epic_war_music.mp3' wurde heruntergeladen.")
            return True
        else:
            print(f"Download fehlgeschlagen. Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"Fehler: {e}")
        return False

if __name__ == "__main__":
    download_music()
