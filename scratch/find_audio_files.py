import os

start_dir = r"C:\Projekte"
audio_extensions = (".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac")

found_files = []
for root, dirs, files in os.walk(start_dir):
    for f in files:
        if f.lower().endswith(audio_extensions):
            full_path = os.path.join(root, f)
            found_files.append(full_path)

print(f"Found {len(found_files)} audio files:")
for path in found_files:
    print(path)
