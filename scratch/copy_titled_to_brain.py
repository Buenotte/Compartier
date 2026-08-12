import os
import shutil

src = r"C:\Projekte\Compartier\themes\google\assets\google_techno_thriller_thumbnail_titled.png"
dest = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\google_techno_thriller_thumbnail_titled.png"

if os.path.exists(src):
    shutil.copy2(src, dest)
    print("Titled image copied to brain folder.")
else:
    print("Source titled image not found.")
