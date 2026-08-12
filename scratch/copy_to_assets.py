import os
import shutil

src_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"
dst_dir = r"C:\Projekte\Compartier\themes\navalny\assets"
os.makedirs(dst_dir, exist_ok=True)

files_to_copy = [
    "left_option1_blurred.png", "left_option2_center_crop.png", "left_option3_top_crop.png", 
    "left_option4_bottom_crop.png", "left_option5_stretched.png",
    "right_option1_blurred.png", "right_option2_center_crop.png", "right_option3_top_crop.png", 
    "right_option4_bottom_crop.png", "right_option5_stretched.png"
]

for filename in files_to_copy:
    src_file = os.path.join(src_dir, filename)
    dst_file = os.path.join(dst_dir, filename)
    if os.path.exists(src_file):
        shutil.copy(src_file, dst_file)
        print(f"Copied {filename} to assets")
    else:
        print(f"Source file not found: {filename}")
