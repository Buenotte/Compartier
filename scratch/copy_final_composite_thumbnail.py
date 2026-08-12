import os
import shutil

src = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_thriller_final_composite_1780738751295.png"
dest1 = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail.png"
dest2 = r"C:\Projekte\Compartier\assets\google_techno_thriller_thumbnail.png"
brain_dest = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_techno_thriller_thumbnail_final.png"

os.makedirs(os.path.dirname(dest1), exist_ok=True)
os.makedirs(os.path.dirname(dest2), exist_ok=True)

if os.path.exists(src):
    shutil.copy2(src, dest1)
    shutil.copy2(src, dest2)
    shutil.copy2(src, brain_dest)
    print("Final composite thumbnail copied successfully.")
else:
    print(f"Source file not found at {src}")
