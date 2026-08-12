import os
from PIL import Image
# Fix für Pillow 10+
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS

from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
from moviepy.config import change_settings

# MoviePy auf Windows braucht den Pfad zu ImageMagick
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

def process_intro():
    input_path = r"C:\Projekte\Compartier\intro\intro.mp4"
    output_path = r"C:\Projekte\Compartier\intro\intro_processed.mp4"
    
    # Video laden
    clip = VideoFileClip(input_path)
    print(f"Video Dauer: {clip.duration}s")
    
    # Schriftart suchen
    font_name = 'Arial' 
    
    # Haupttext: Compartir
    txt_main = TextClip("Compartir", fontsize=120, color='white', font=font_name, 
                        kerning=-2).set_opacity(0.9).set_duration(clip.duration - 1.5)
    
    # Slogan: Разделяя перспективы
    txt_slogan = TextClip("Разделяя перспективы", fontsize=50, color='white', font=font_name).set_opacity(0.9).set_duration(clip.duration - 1.8)
    
    # Positionierung & Animation
    txt_main = txt_main.set_position(('center', 'center')).set_start(1.5).crossfadein(1.0)
    txt_slogan = txt_slogan.set_position(('center', clip.h/2 + 80)).set_start(1.8).crossfadein(1.0)
    
    # Video zusammenfügen
    video = CompositeVideoClip([clip, txt_main, txt_slogan]).set_duration(clip.duration)
    
    # Am Ende 1 Sekunde ausblenden (Black-Fade)
    video = video.fadeout(1.0)

    
    # Exportieren
    video.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=clip.fps)
    
    print(f"Intro erfolgreich verarbeitet: {output_path}")

if __name__ == "__main__":
    try:
        process_intro()
    except Exception as e:
        print(f"Fehler bei der Verarbeitung: {e}")
        print("\nHinweis für Windows: Falls 'ImageMagick binary not found' erscheint,")
        print("muss der Pfad zu magick.exe in MoviePy konfiguriert werden.")
