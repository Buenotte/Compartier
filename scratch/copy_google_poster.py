import os
import shutil

src_file = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\silicon_valley_gold_rush_golden_grunge_1780594240768.png"
dst_dir1 = r"C:\Projekte\Compartier\themes\google\assets"
dst_dir2 = r"C:\Projekte\Compartier\assets"

os.makedirs(dst_dir1, exist_ok=True)
os.makedirs(dst_dir2, exist_ok=True)

# Copy to themes/google/assets
shutil.copy(src_file, os.path.join(dst_dir1, "silicon_valley_gold_rush_poster_golden_grunge.png"))
print("Copied to themes/google/assets")

# Copy to main assets folder
shutil.copy(src_file, os.path.join(dst_dir2, "silicon_valley_gold_rush_poster_golden_grunge.png"))
print("Copied to main assets")
