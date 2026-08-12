import yt_dlp
import os

def test():
    outtmpl = os.path.join("scratch", "test_video.%(ext)s")
    ydl_opts = {
        'format': 'bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best[height<=360]/worst',
        'outtmpl': outtmpl,
        'default_search': 'ytsearch1',
        'noplaylist': True,
        'download_ranges': lambda info_dict, ydl: [{'start_time': 0, 'end_time': 15}],
        'force_keyframes_at_cuts': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download(["ytsearch1:Arctic wilderness drone footage"])

if __name__ == "__main__":
    test()
