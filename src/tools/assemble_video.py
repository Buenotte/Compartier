import os
from moviepy.editor import VideoFileClip, concatenate_videoclips

def assemble_full_video(intro_path, broll_folder, output_path):
    clips = []
    
    # 1. Intro hinzufügen (falls vorhanden)
    if intro_path and os.path.exists(intro_path):
        print(f"Füge Intro hinzu: {intro_path}")
        clips.append(VideoFileClip(intro_path))
    else:
        print("Hinweis: Kein Intro-Video gefunden oder Pfad falsch. Überspringe Intro.")

    # 2. B-Roll Videos hinzufügen (in der Reihenfolge des Skripts)
    # Die Dateinamen im Ordner entsprechen den Suchbegriffen
    broll_files = [
        "crowded_noisy_city_street.mp4",
        "people_looking_at_smartphones.mp4",
        "lonely_person_in_crowd.mp4",
        "scrolling_social_media.mp4",
        "war_ruins_destroyed_building.mp4",
        "forest_fire_smoke.mp4",
        "tired_doctor_hospital.mp4",
        "volunteers_giving_food.mp4",
        "helping_elderly_cross_street.mp4",
        "smiling_person_subway.mp4",
        "beautiful_sunrise_hope.mp4"
    ]

    print("Füge B-Roll Clips hinzu...")
    for file_name in broll_files:
        path = os.path.join(broll_folder, file_name)
        if os.path.exists(path):
            print(f"  + {file_name}")
            clips.append(VideoFileClip(path))
        else:
            print(f"  [!] Datei fehlt: {file_name}")

    if not clips:
        print("Fehler: Keine Videoclips zum Zusammenfügen gefunden!")
        return

    # 3. Zusammenfügen
    print("\nVerbinde Videos... (Das kann einen Moment dauern)")
    final_video = concatenate_videoclips(clips, method="compose")

    # 4. Exportieren
    print(f"Speichere fertiges Video unter: {output_path}")
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")
    
    # Clips schließen um Speicher freizugeben
    for clip in clips:
        clip.close()
    print("\nFertig! Dein Video ist bereit.")

if __name__ == "__main__":
    # EINSTELLUNGEN
    INTRO_VIDEO = "dein_veo_intro.mp4" # <--- Hier Pfad zu deinem Veo-Video eintragen!
    BROLL_DIR = "broll_videos"
    OUTPUT_NAME = "mein_youtube_video_rohfassung.mp4"
    
    assemble_full_video(INTRO_VIDEO, BROLL_DIR, OUTPUT_NAME)
