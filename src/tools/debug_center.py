from moviepy.editor import VideoFileClip
import os

def debug_frame():
    video_path = r"C:\Projekte\Compartier\assets\intro\intro_hurricane_gold.mp4"
    output_frame = r"C:\Projekte\Compartier\assets\intro\debug_center_check.png"
    
    if not os.path.exists(video_path):
        print("Video not found.")
        return
        
    clip = VideoFileClip(video_path)
    # Save frame at 4 seconds where text should be fully visible
    clip.save_frame(output_frame, t=4.0)
    print(f"Debug frame saved at: {output_frame}")

if __name__ == "__main__":
    debug_frame()
