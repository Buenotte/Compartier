import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def create_radial_mask(size, fade_radius=0.5):
    """Creates a radial gradient mask to softly blend edges."""
    w, h = size
    Y, X = np.ogrid[:h, :w]
    center_y, center_x = h / 2, w / 2
    
    # Distance from center
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    
    # Max distance to the edge (we use the smaller dimension)
    max_dist = min(w, h) / 2
    
    # Start fading at fade_radius percentage of max_dist
    fade_start = max_dist * fade_radius
    fade_length = max_dist - fade_start
    
    mask = np.zeros((h, w), dtype=np.float32)
    
    # Inner solid area
    mask[dist_from_center <= fade_start] = 1.0
    
    # Fading area
    fading_mask = (dist_from_center > fade_start) & (dist_from_center <= max_dist)
    mask[fading_mask] = 1.0 - (dist_from_center[fading_mask] - fade_start) / fade_length
    
    # Convert to 8-bit image
    mask_img = Image.fromarray((mask * 255).astype(np.uint8), mode='L')
    return mask_img

def composite_images(bg_path, face_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    face = Image.open(face_path).convert('RGBA')
    
    # Desired face height: ~75% of the background height
    target_face_height = int(bg.height * 0.75)
    aspect_ratio = face.width / face.height
    target_face_width = int(target_face_height * aspect_ratio)
    
    print(f"Resizing face to {target_face_width}x{target_face_height}...")
    face = face.resize((target_face_width, target_face_height), Image.Resampling.LANCZOS)
    
    print("Creating soft radial mask...")
    # Adjust fade radius: 0.3 means a very soft, long fade starting near the center
    mask = create_radial_mask(face.size, fade_radius=0.3)
    
    # Apply mask to the alpha channel of the face
    # We multiply the existing alpha by our radial mask
    face_alpha = face.split()[3]
    blended_alpha = Image.composite(face_alpha, Image.new('L', face.size, 0), mask)
    face.putalpha(blended_alpha)
    
    # Calculate position (center horizontally and vertically)
    # We might want to lower the face slightly so it sits nicely in the composition
    paste_x = (bg.width - face.width) // 2
    paste_y = (bg.height - face.height) // 2 + 50 # shifted slightly down
    
    print("Compositing...")
    # Paste using the face's alpha channel as mask
    bg.paste(face, (paste_x, paste_y), face)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB') # drop alpha for saving as PNG/JPG safely
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python composite_face.py <bg_path> <face_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3])
