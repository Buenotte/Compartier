import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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

def composite_images(bg_path, kiriyenko_path, putin_path, nemtsov_path, gavel_path, font_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    kiriyenko = Image.open(kiriyenko_path).convert('RGBA')
    putin = Image.open(putin_path).convert('RGBA')
    nemtsov = Image.open(nemtsov_path).convert('RGBA')
    gavel = Image.open(gavel_path).convert('RGBA')
    
    # 1. Nemtsov (Top Left, Transparent 60%, height 65% of bg)
    target_n_height = int(bg.height * 0.65)
    aspect_n = nemtsov.width / nemtsov.height
    target_n_width = int(target_n_height * aspect_n)
    nemtsov = nemtsov.resize((target_n_width, target_n_height), Image.Resampling.LANCZOS)
    
    mask_n = create_radial_mask(nemtsov.size, fade_radius=0.1)
    nemtsov_alpha = nemtsov.split()[3]
    blended_alpha_n = Image.composite(nemtsov_alpha, Image.new('L', nemtsov.size, 0), mask_n)
    blended_alpha_n = blended_alpha_n.point(lambda p: p * 0.6)
    nemtsov.putalpha(blended_alpha_n)
    bg.paste(nemtsov, (30, 30), nemtsov)

    # 2. Putin Cutout (Top Right, Semi-transparent 75%, shifted right)
    target_p_height = int(bg.height * 0.6) 
    aspect_p = putin.width / putin.height
    target_p_width = int(target_p_height * aspect_p)
    putin = putin.resize((target_p_width, target_p_height), Image.Resampling.LANCZOS)
    
    mask_p = create_radial_mask(putin.size, fade_radius=0.3)
    putin_alpha = putin.split()[3]
    blended_alpha_p = Image.composite(putin_alpha, Image.new('L', putin.size, 0), mask_p)
    blended_alpha_p = blended_alpha_p.point(lambda p: p * 0.75)
    putin.putalpha(blended_alpha_p)
    
    paste_p_x = bg.width - putin.width + 200
    paste_p_y = 30
    bg.paste(putin, (paste_p_x, paste_p_y), putin)

    # 3. Gavel & Handcuffs Image (Bottom Left, Semi-transparent 65%, height 60% of bg)
    target_g_height = int(bg.height * 0.60)
    aspect_g = gavel.width / gavel.height
    target_g_width = int(target_g_height * aspect_g)
    gavel = gavel.resize((target_g_width, target_g_height), Image.Resampling.LANCZOS)
    
    mask_g = create_radial_mask(gavel.size, fade_radius=0.2)
    if len(gavel.split()) == 4:
        gavel_alpha = gavel.split()[3]
    else:
        gavel_alpha = Image.new('L', gavel.size, 255)
        
    blended_alpha_g = Image.composite(gavel_alpha, Image.new('L', gavel.size, 0), mask_g)
    blended_alpha_g = blended_alpha_g.point(lambda p: p * 0.65)
    gavel.putalpha(blended_alpha_g)
    
    paste_g_x = 30
    paste_g_y = bg.height - gavel.height - 30
    bg.paste(gavel, (paste_g_x, paste_g_y), gavel)

    # 4. Kiriyenko (Center, Opaque)
    target_k_height = int(bg.height * 0.85)
    aspect_k = kiriyenko.width / kiriyenko.height
    target_k_width = int(target_k_height * aspect_k)
    kiriyenko = kiriyenko.resize((target_k_width, target_k_height), Image.Resampling.LANCZOS)
    
    paste_k_x = (bg.width - kiriyenko.width) // 2
    paste_k_y = bg.height - kiriyenko.height
    bg.paste(kiriyenko, (paste_k_x, paste_k_y), kiriyenko)

    # 5. Title Text Drawing
    print("Drawing title text...")
    draw = ImageDraw.Draw(bg)
    
    # Define text strings
    title_text = "ПРОДАННАЯ ДУША"
    subtitle_text = "Сергей Кириенко и цена кремлевского пайка"
    
    # Load fonts
    try:
        font_title = ImageFont.truetype(font_path, 90)
        font_sub = ImageFont.truetype(font_path, 34)
    except Exception as e:
        print(f"Error loading font: {e}. Falling back to default.")
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        
    # Get bounding boxes for text centering
    bbox_title = draw.textbbox((0, 0), title_text, font=font_title)
    w_title = bbox_title[2] - bbox_title[0]
    h_title = bbox_title[3] - bbox_title[1]
    
    bbox_sub = draw.textbbox((0, 0), subtitle_text, font=font_sub)
    w_sub = bbox_sub[2] - bbox_sub[0]
    h_sub = bbox_sub[3] - bbox_sub[1]
    
    # Coordinates (Centered horizontally, placed at the bottom area over Kiriyenko's suit)
    x_title = (bg.width - w_title) // 2
    y_title = bg.height - 180
    
    x_sub = (bg.width - w_sub) // 2
    y_sub = y_title + h_title + 20
    
    # Draw drop shadows first (for readability)
    shadow_color = (0, 0, 0, 220)
    shadow_offset = 3
    draw.text((x_title + shadow_offset, y_title + shadow_offset), title_text, fill=shadow_color, font=font_title)
    draw.text((x_sub + shadow_offset, y_sub + shadow_offset), subtitle_text, fill=shadow_color, font=font_sub)
    
    # Draw text in white
    text_color = (245, 245, 245, 255)
    draw.text((x_title, y_title), title_text, fill=text_color, font=font_title)
    draw.text((x_sub, y_sub), subtitle_text, fill=text_color, font=font_sub)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 8:
        print("Usage: python composite_v19.py <bg_path> <kiriyenko_path> <putin_path> <nemtsov_path> <gavel_path> <font_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7])
