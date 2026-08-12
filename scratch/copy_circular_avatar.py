import os
import shutil

src_file = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\youtube_avatar_circular.png"
dst_dir1 = r"C:\Projekte\Compartier\themes\navalny\assets"
dst_dir2 = r"C:\Projekte\Compartier\assets"

os.makedirs(dst_dir1, exist_ok=True)
os.makedirs(dst_dir2, exist_ok=True)

shutil.copy(src_file, os.path.join(dst_dir1, "youtube_avatar_circular.png"))
shutil.copy(src_file, os.path.join(dst_dir2, "youtube_avatar_circular.png"))

print("Circular avatars copied to assets!")
