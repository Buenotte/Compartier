import sys
import numpy as np
from PIL import Image

def create_radial_mask(size, fade_radius=0.1):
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

def composite_images(bg_path, kiriyenko_path, putin_path, nemtsov_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    kiriyenko = Image.open(kiriyenko_path).convert('RGBA')
    putin = Image.open(putin_path).convert('RGBA')
    nemtsov = Image.open(nemtsov_path).convert('RGBA')
    
    # 1. Nemtsov (Top Left, Transparent 60%) - SAME AS V8
    target_n_height = int(bg.height * 0.5)
    aspect_n = nemtsov.width / nemtsov.height
    target_n_width = int(target_n_height * aspect_n)
    nemtsov = nemtsov.resize((target_n_width, target_n_height), Image.Resampling.LANCZOS)
    
    mask_n = create_radial_mask(nemtsov.size, fade_radius=0.1)
    nemtsov_alpha = nemtsov.split()[3]
    blended_alpha_n = Image.composite(nemtsov_alpha, Image.new('L', nemtsov.size, 0), mask_n)
    blended_alpha_n = blended_alpha_n.point(lambda p: p * 0.6) # 60% opacity
    nemtsov.putalpha(blended_alpha_n)
    bg.paste(nemtsov, (50, 50), nemtsov)

    # 2. Putin (Bottom Right, Massive, Opaque)
    target_p_height = int(bg.height * 0.75) # Much larger (massive)
    aspect_p = putin.width / putin.height
    target_p_width = int(target_p_height * aspect_p)
    putin = putin.resize((target_p_width, target_p_height), Image.Resampling.LANCZOS)
    
    # We apply a mask just to fade his left edge slightly into the darkness, but keep him solid otherwise
    mask_p = create_radial_mask(putin.size, fade_radius=0.6) 
    putin_alpha = putin.split()[3]
    blended_alpha_p = Image.composite(putin_alpha, Image.new('L', putin.size, 0), mask_p)
    # 100% opacity, no reduction!
    putin.putalpha(blended_alpha_p)
    
    # Position: Bottom Right, pushed slightly off-screen to the right
    paste_p_x = bg.width - putin.width + 100
    paste_p_y = bg.height - putin.height # BOTTOM right
    bg.paste(putin, (paste_p_x, paste_p_y), putin)

    # 3. Kiriyenko (Center, Opaque) - SAME AS V8
    target_k_height = int(bg.height * 0.85)
    aspect_k = kiriyenko.width / kiriyenko.height
    target_k_width = int(target_k_height * aspect_k)
    kiriyenko = kiriyenko.resize((target_k_width, target_k_height), Image.Resampling.LANCZOS)
    
    paste_k_x = (bg.width - kiriyenko.width) // 2
    paste_k_y = bg.height - kiriyenko.height
    bg.paste(kiriyenko, (paste_k_x, paste_k_y), kiriyenko)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Usage: python composite_v10.py <bg_path> <kiriyenko_path> <putin_path> <nemtsov_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
