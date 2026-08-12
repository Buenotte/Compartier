from moviepy.editor import VideoFileClip

def trim_video(input_path, output_path, sekunden_zum_abschneiden):
    try:
        # Lade das generierte Video
        video = VideoFileClip(input_path)
        
        # Berechne die neue Endzeit (Gesamtlänge minus die Sekunden, die weg sollen)
        new_duration = video.duration - sekunden_zum_abschneiden
        
        if new_duration <= 0:
            print("Fehler: Das Video ist kürzer als die Zeit, die abgeschnitten werden soll.")
            return

        print(f"Original-Länge: {video.duration} Sekunden. Neue Länge: {new_duration} Sekunden.")

        # Schneide das Video
        trimmed_video = video.subclip(0, new_duration)
        
        # Speichere das neue, gekürzte Video
        trimmed_video.write_videofile(
            output_path, 
            codec='libx264', 
            audio_codec='aac', 
            temp_audiofile='temp_audio.m4a',
            remove_temp=True
        )
        print(f"Erfolgreich gespeichert unter: {output_path}")

    except Exception as e:
        print(f"Fehler beim Schneiden: {e}")

if __name__ == "__main__":
    # ----------------------------------------------------
    # EINSTELLUNGEN: Hier die Namen und Sekunden anpassen!
    # ----------------------------------------------------
    INPUT_VIDEO = "dein_veo_video.mp4"   # <--- So wie du das fertige Video genannt hast
    OUTPUT_VIDEO = "video_gekuerzt.mp4"  # <--- So soll das neue Video heißen
    SEKUNDEN_WEG = 2.0                   # <--- Wie viele Sekunden am Ende entfernt werden sollen
    
    trim_video(INPUT_VIDEO, OUTPUT_VIDEO, SEKUNDEN_WEG)
