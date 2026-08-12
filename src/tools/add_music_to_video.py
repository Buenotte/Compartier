import numpy as np
import os
from moviepy.editor import VideoFileClip, AudioClip, CompositeAudioClip

def generate_drone_audio_clip(duration):
    """
    Erstellt einen tiefen Drone-Sound direkt mit MoviePy (AudioClip).
    """
    def make_frame(t):
        # Tiefer Bass (55Hz)
        bass = np.sin(2 * np.pi * 55.0 * t)
        
        # Mittlere Streicher (110Hz & 220Hz)
        mids = 0.6 * np.sin(2 * np.pi * 110.0 * t) + 0.4 * np.sin(2 * np.pi * 220.0 * t)
        
        # Hoher Glanz / Shimmer (440Hz & 880Hz)
        highs = 0.2 * np.sin(2 * np.pi * 440.0 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.1 * t))
        
        # Kombination
        signal = bass + mids + highs
        
        # Pulsierender Rhythmus (1.5 Hz - wie ein Herzschlag/Marsch)
        pulse = 0.7 + 0.3 * np.sin(2 * np.pi * 1.5 * t)
        
        audio_frame = (signal * pulse * 0.5).astype(np.float32) # Pegel anpassen
        return np.column_stack([audio_frame])

    return AudioClip(make_frame, duration=duration)

def add_music_to_video():
    video_path = "iran_final_video_ru.mp4"
    final_output = "iran_final_video_with_music.mp4"
    
    if not os.path.exists(video_path):
        print(f"Fehler: {video_path} nicht gefunden.")
        return
        
    print(f"Lade Video: {video_path}")
    video = VideoFileClip(video_path)
    
    # 1. Drone Musik direkt generieren
    print(f"Generiere Cinematic Drone ({video.duration:.1f}s)...")
    bg_music = generate_drone_audio_clip(video.duration).volumex(0.25)
    
    # 2. Bestehendes Audio (Voiceover) holen
    voiceover = video.audio
    
    # 3. Mischen
    combined_audio = CompositeAudioClip([voiceover, bg_music])
    
    # 4. Zusammenfügen
    final_video = video.set_audio(combined_audio)
    
    print("Rendere Video mit Hintergrundmusik (Drone)...")
    final_video.write_videofile(
        final_output, 
        codec="libx264", 
        audio_codec="aac", 
        fps=video.fps,
        temp_audiofile="temp_music_mixer.m4a",
        remove_temp=True
    )
    print(f"Erfolg! Video gespeichert: {final_output}")

if __name__ == "__main__":
    add_music_to_video()
