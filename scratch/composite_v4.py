import sys
from PIL import Image

def composite_images(bg_path, face_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    face = Image.open(face_path).convert('RGBA')
    
    # Composite Face in Center
    target_face_height = int(bg.height * 0.85) # slightly larger
    aspect_ratio = face.width / face.height
    target_face_width = int(target_face_height * aspect_ratio)
    
    print(f"Resizing face to {target_face_width}x{target_face_height}...")
    face = face.resize((target_face_width, target_face_height), Image.Resampling.LANCZOS)
    
    # Calculate position (center horizontally, align slightly towards the bottom)
    paste_x = (bg.width - face.width) // 2
    paste_y = bg.height - face.height
    
    print("Compositing face (fully opaque)...")
    # Paste using the face's ORIGINAL alpha channel as mask. 
    # NO radial fading mask is applied this time!
    bg.paste(face, (paste_x, paste_y), face)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python composite_v4.py <bg_path> <face_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3])
