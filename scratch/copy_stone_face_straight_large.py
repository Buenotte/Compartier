import os
import shutil

src_file = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\stone_face_compartier_gold_straight_large_1780595687840.png"
dst_dir1 = r"C:\Projekte\Compartier\themes\navalny\assets"
dst_dir2 = r"C:\Projekte\Compartier\assets"

os.makedirs(dst_dir1, exist_ok=True)
os.makedirs(dst_dir2, exist_ok=True)

# Copy to themes/navalny/assets
shutil.copy(src_file, os.path.join(dst_dir1, "stone_face_compartier_gold_straight_large.png"))
print("Copied to themes/navalny/assets")

# Copy to main assets folder
shutil.copy(src_file, os.path.join(dst_dir2, "stone_face_compartier_gold_straight_large.png"))
print("Copied to main assets")
