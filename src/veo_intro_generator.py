import os
import time
from google import genai
from google.genai import types

def generate_veo_intro():
    # Dein Google Cloud Project ID hier eintragen oder als Umgebungsvariable setzen
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "DEIN_PROJECT_ID_HIER")
    location = "us-central1" # Veo 3.1 ist typischerweise in us-central1 verfügbar
    
    print(f"Starte Vertex AI Client für Projekt: {project_id} in {location}")
    
    try:
        # Initialisierung des Clients für Vertex AI
        client = genai.Client(vertexai=True, project=project_id, location=location)
    except Exception as e:
        print("Fehler bei der Initialisierung. Hast du 'gcloud auth application-default login' ausgeführt?")
        print(f"Details: {e}")
        return

    # Der Prompt, basierend auf dem Terra X Intro (Wirtschaftskrisen, dynamische Schnitte, dramatische Musik).
    prompt = (
        "High-end historical documentary style cinematic intro. A dynamic, dramatic visual sequence "
        "starting with glowing stock market tickers plummeting, transitioning into a highly detailed "
        "global map illuminating with red crisis zones, and finishing with a realistic portrait of a "
        "worried, everyday person looking into a dystopian, glowing horizon. Fast-paced camera movements, "
        "high-contrast lighting with deep shadows and cinematic color grading. 4k broadcast quality. "
        "The audio features a sweeping, dramatic orchestral soundtrack with intense, driving cellos, "
        "deep cinematic drum impacts, and subtle technological glitch sounds conveying global unrest."
    )
    
    print("Sende Video-Generierungs-Anfrage an Veo 3.1...")
    print(f"Prompt: {prompt}")
    
    try:
        operation = client.models.generate_videos(
            model="veo-3.1-generate-001",
            prompt=prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio="16:9",
                person_generation="ALLOW_ADULT"
            )
        )
        
        print("Warte auf die Fertigstellung der Video-Generierung. Dies kann einige Minuten dauern...")
        while not operation.done:
            print(".", end="", flush=True)
            time.sleep(10)
            
        print("\nGenerierung abgeschlossen!")
        result = operation.result()
        
        # Details des generierten Videos ausgeben
        print("Ergebnis-Details:")
        print(result)
        print("\nDas Video wurde erfolgreich in deinem Google Cloud Projekt generiert (siehe Cloud Storage oder Vertex UI).")
        
    except Exception as e:
        print(f"Ein Fehler ist bei der Video-Generierung aufgetreten: {e}")

if __name__ == "__main__":
    generate_veo_intro()
