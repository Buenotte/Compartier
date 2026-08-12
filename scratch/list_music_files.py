import os

music_dir = r"C:\Projekte\Compartier\themes\navalny\music"
if os.path.exists(music_dir):
    files = [f for f in os.listdir(music_dir) if f.lower().endswith(('.mp3', '.wav', '.m4a'))]
    print(f"Total music files found: {len(files)}")
    for f in sorted(files)[:50]:
        # Print with safe ASCII/UTF-8 representation
        print(f.encode('utf-8', errors='ignore').decode('utf-8'))
else:
    print("Music directory not found.")
