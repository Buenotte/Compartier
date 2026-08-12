from moviepy.editor import VideoFileClip
import os

def save_gold_frame():
    input_path = r"C:\Projekte\Compartier\intro\intro_gold.mp4"
    output_frame = r"C:\Projekte\Compartier\intro\gold_debug_frame.png"
    
    if not os.path.exists(input_path):
        print("Datei nicht gefunden.")
        return
        
    clip = VideoFileClip(input_path)
    clip.save_frame(output_frame, t=3.0)
    print(f"Frame gespeichert: {output_frame}")

if __name__ == "__main__":
    save_gold_frame()
