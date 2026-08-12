import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def create_radial_mask(size, fade_radius=0.4):
    w, h = size
    Y, X = np.ogrid[:h, :w]
    center_y, center_x = h / 2, w / 2
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    max_dist = min(w, h) / 2
    fade_start = max_dist * fade_radius
    fade_length = max_dist - fade_start
    mask = np.zeros((h, w), dtype=np.float32)
    mask[dist_from_center <= fade_start] = 1.0
    fading_mask = (dist_from_center > fade_start) & (dist_from_center <= max_dist)
    mask[fading_mask] = 1.0 - (dist_from_center[fading_mask] - fade_start) / fade_length
    return Image.fromarray((mask * 255).astype(np.uint8), mode='L')

def composite_images(bg_path, face_path, putin_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    face = Image.open(face_path).convert('RGBA')
    putin = Image.open(putin_path).convert('RGBA')
    
    # 1. Composite Face in Center
    target_face_height = int(bg.height * 0.75)
    aspect_ratio = face.width / face.height
    target_face_width = int(target_face_height * aspect_ratio)
    face = face.resize((target_face_width, target_face_height), Image.Resampling.LANCZOS)
    
    mask_face = create_radial_mask(face.size, fade_radius=0.3)
    face_alpha = face.split()[3]
    blended_alpha_face = Image.composite(face_alpha, Image.new('L', face.size, 0), mask_face)
    face.putalpha(blended_alpha_face)
    
    paste_x = (bg.width - face.width) // 2
    paste_y = (bg.height - face.height) // 2 + 50
    bg.paste(face, (paste_x, paste_y), face)
    
    # 2. Composite Putin image in Top Right (Transparent)
    # Scale it to be about 40% of the height
    target_putin_height = int(bg.height * 0.5)
    aspect_putin = putin.width / putin.height
    target_putin_width = int(target_putin_height * aspect_putin)
    putin = putin.resize((target_putin_width, target_putin_height), Image.Resampling.LANCZOS)
    
    # Create a mask for Putin: radial mask + general transparency (e.g. 60% opacity)
    mask_putin = create_radial_mask(putin.size, fade_radius=0.1)
    # Reduce overall opacity to 60%
    putin_alpha = putin.split()[3]
    blended_alpha_putin = Image.composite(putin_alpha, Image.new('L', putin.size, 0), mask_putin)
    # Multiply by 0.6 for transparency
    blended_alpha_putin = blended_alpha_putin.point(lambda p: p * 0.6)
    putin.putalpha(blended_alpha_putin)
    
    # Position in top right (with a small margin)
    margin_x = 50
    margin_y = 50
    paste_putin_x = bg.width - putin.width - margin_x
    paste_putin_y = margin_y
    
    bg.paste(putin, (paste_putin_x, paste_putin_y), putin)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python composite_advanced.py <bg_path> <face_path> <putin_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
