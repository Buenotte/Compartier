import os
import subprocess
from imageio_ffmpeg import get_ffmpeg_exe

def manual_mix_test():
    FFMPEG = get_ffmpeg_exe()
    FFPROBE = FFMPEG.replace("ffmpeg-", "ffprobe-")
    
    video_only = r"C:\Projekte\Compartier\themes\trump\broll\_tmp\video_only.mp4"
    intro_path = r"C:\Projekte\Compartier\assets\intro\intro_hurricane_V4.mp4"
    voiceover_path = r"C:\Projekte\Compartier\themes\trump\audio\voiceover.mp3"
    music_path = r"C:\Projekte\Compartier\themes\trump\music\music.mp3"
    output_path = r"C:\Projekte\Compartier\themes\trump\broll\_tmp\test_mix.mp4"
    
    # Get Intro Duration
    try:
        res = subprocess.check_output([FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", intro_path])
        intro_duration = float(res.decode().strip())
    except Exception as e:
        print(f"Error getting intro duration: {e}")
        intro_duration = 8.0
        
    # Get VO duration
    try:
        res = subprocess.check_output([FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", voiceover_path])
        vo_duration = float(res.decode().strip())
    except:
        vo_duration = 0
        
    full_duration = intro_duration + vo_duration
    delay_ms = int(intro_duration * 1000)
    music_vol = 0.15
    
    print(f"Intro: {intro_duration}s, VO: {vo_duration}s, Full: {full_duration}s, Delay: {delay_ms}ms")
    
    cmd = [
        FFMPEG, "-y", "-i", video_only, "-i", intro_path, "-i", voiceover_path,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex",
        f"[1:a]aresample=44100,volume=1.0[intro_a];"
        f"[2:a]adelay={delay_ms}|{delay_ms},aresample=44100[vo];"
        f"[3:a]adelay={delay_ms}|{delay_ms},aresample=44100,volume={music_vol}[mu];"
        f"[intro_a][vo][mu]amix=inputs=3:duration=first:dropout_transition=0[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{full_duration:.3f}",
        output_path
    ]
    
    print("Running command:")
    print(" ".join(cmd))
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    print("\nReturn Code:", result.returncode)
    print("\nSTDOUT:", result.stdout)
    print("\nSTDERR:", result.stderr)

if __name__ == "__main__":
    manual_mix_test()
