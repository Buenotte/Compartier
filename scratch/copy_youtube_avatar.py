import os
import shutil

src_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"
dst_dir1 = r"C:\Projekte\Compartier\themes\navalny\assets"
dst_dir2 = r"C:\Projekte\Compartier\assets"

os.makedirs(dst_dir1, exist_ok=True)
os.makedirs(dst_dir2, exist_ok=True)

shutil.copy(os.path.join(src_dir, "youtube_avatar_padded.png"), os.path.join(dst_dir1, "youtube_avatar_padded.png"))
shutil.copy(os.path.join(src_dir, "youtube_avatar_padded.png"), os.path.join(dst_dir2, "youtube_avatar_padded.png"))

# Also copy preview version
shutil.copy(os.path.join(src_dir, "youtube_avatar_with_circle_preview.png"), os.path.join(dst_dir1, "youtube_avatar_with_circle_preview.png"))
shutil.copy(os.path.join(src_dir, "youtube_avatar_with_circle_preview.png"), os.path.join(dst_dir2, "youtube_avatar_with_circle_preview.png"))

print("YouTube avatars copied to assets!")
