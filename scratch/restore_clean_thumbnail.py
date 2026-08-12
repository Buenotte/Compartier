import os
import shutil

src = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_thriller_two_men_table_1780737982149.png"
dest1 = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail.png"
dest2 = r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail.png"
brain_dest = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_techno_thriller_thumbnail_no_title.png"

os.makedirs(os.path.dirname(dest1), exist_ok=True)
os.makedirs(os.path.dirname(dest2), exist_ok=True)

if os.path.exists(src):
    shutil.copy2(src, dest1)
    shutil.copy2(src, dest2)
    shutil.copy2(src, brain_dest)
    print("Clean base image copied back to assets (without title).")
else:
    print(f"Source file not found at {src}")
