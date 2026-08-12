import sys
import numpy as np
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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

def apply_grunge_effect(text_img):
    # Generates a procedural grunge/distress mask on an RGBA text image
    w, h = text_img.size
    # Create a low-res noise map
    noise_w, noise_h = max(w // 8, 10), max(h // 8, 10)
    noise = Image.new('L', (noise_w, noise_h))
    pixels = noise.load()
    for x in range(noise_w):
        for y in range(noise_h):
            # High variance noise to create cracks/weathered patches
            val = random.randint(100, 255)
            if random.random() < 0.15: # occasional deep scratches
                val = random.randint(0, 50)
            pixels[x, y] = val
            
    # Resize to match text image with bilinear to smooth out, then blur slightly
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    noise = noise.filter(ImageFilter.GaussianBlur(1.2))
    
    # Split channels of original text
    r, g, b, a = text_img.split()
    
    a_np = np.array(a, dtype=np.float32)
    noise_np = np.array(noise, dtype=np.float32) / 255.0
    
    # Apply contrast to noise to make it sharper and more crack-like
    noise_np = np.clip((noise_np - 0.4) * 2.0, 0.0, 1.0)
    
    # Combine original alpha with grunge mask
    new_a_np = (a_np * noise_np).astype(np.uint8)
    new_a = Image.fromarray(new_a_np, mode='L')
    
    return Image.merge('RGBA', (r, g, b, new_a))

def composite_images(bg_path, kiriyenko_path, putin_path, nemtsov_path, gavel_path, font_path, output_path):
    print("Loading images...")
    bg = Image.open(bg_path).convert('RGBA')
    kiriyenko = Image.open(kiriyenko_path).convert('RGBA')
    putin = Image.open(putin_path).convert('RGBA')
    nemtsov = Image.open(nemtsov_path).convert('RGBA')
    gavel = Image.open(gavel_path).convert('RGBA')
    
    # 1. Nemtsov (Top Left, Transparent 60%)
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

    # 2. Putin Cutout (Top Right, Semi-transparent 75%)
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

    # 3. Gavel & Handcuffs Image (Bottom Left, Semi-transparent 65%)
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

    # 5. Render Title and Subtitle
    print("Rendering titles...")
    title_text = "ПРОДАННАЯ ДУША"
    subtitle_text = "Сергей Кириенко и цена кремлевского пайка"
    
    # Load fonts
    try:
        font_title = ImageFont.truetype(font_path, 160) # Much larger (160px)
        font_sub = ImageFont.truetype(font_path, 55) # Larger/impressive (55px)
    except Exception as e:
        print(f"Error loading font: {e}")
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Calculate text sizes via dummy draw
    dummy_draw = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox_title = dummy_draw.textbbox((0, 0), title_text, font=font_title)
    w_title = bbox_title[2] - bbox_title[0]
    h_title = bbox_title[3] - bbox_title[1]
    
    bbox_sub = dummy_draw.textbbox((0, 0), subtitle_text, font=font_sub)
    w_sub = bbox_sub[2] - bbox_sub[0]
    h_sub = bbox_sub[3] - bbox_sub[1]

    # --- Draw Distressed Title (Top) ---
    # Create temporary transparent canvas for title
    # We add extra margins to prevent clipping the font glyph borders
    pad = 40
    title_canvas = Image.new('RGBA', (w_title + pad*2, h_title + pad*2), (0, 0, 0, 0))
    t_draw = ImageDraw.Draw(title_canvas)
    
    # Draw solid red text on temporary canvas
    # Dark blood red color: #B71C1C
    t_draw.text((pad, pad), title_text, fill=(183, 28, 28, 255), font=font_title)
    
    # Apply distress grunge mask
    title_canvas_grunge = apply_grunge_effect(title_canvas)
    
    # Create shadow canvas
    shadow_canvas = Image.new('RGBA', (w_title + pad*2, h_title + pad*2), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_canvas)
    s_draw.text((pad, pad), title_text, fill=(0, 0, 0, 200), font=font_title)
    
    # Position for Title (Ganz oben, centered)
    x_title = (bg.width - title_canvas_grunge.width) // 2
    y_title = 30 # very close to the top
    
    # Paste title shadow, then title text
    shadow_offset = 4
    bg.paste(shadow_canvas, (x_title + shadow_offset, y_title + shadow_offset), shadow_canvas)
    bg.paste(title_canvas_grunge, (x_title, y_title), title_canvas_grunge)

    # --- Draw Subtitle (Bottom) ---
    # Create temporary transparent canvas for subtitle
    sub_canvas = Image.new('RGBA', (w_sub + pad*2, h_sub + pad*2), (0, 0, 0, 0))
    sub_draw = ImageDraw.Draw(sub_canvas)
    # Off-white color: #F5F5F5
    sub_draw.text((pad, pad), subtitle_text, fill=(245, 245, 245, 255), font=font_sub)
    
    # Create subtitle shadow
    sub_shadow = Image.new('RGBA', (w_sub + pad*2, h_sub + pad*2), (0, 0, 0, 0))
    ss_draw = ImageDraw.Draw(sub_shadow)
    ss_draw.text((pad, pad), subtitle_text, fill=(0, 0, 0, 230), font=font_sub)
    
    # Position for Subtitle (Bottom center)
    x_sub = (bg.width - sub_canvas.width) // 2
    y_sub = bg.height - sub_canvas.height - 30
    
    # Paste subtitle shadow, then subtitle text
    sub_shadow_offset = 3
    bg.paste(sub_shadow, (x_sub + sub_shadow_offset, y_sub + sub_shadow_offset), sub_shadow)
    bg.paste(sub_canvas, (x_sub, y_sub), sub_canvas)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 8:
        print("Usage: python composite_v20.py <bg_path> <kiriyenko_path> <putin_path> <nemtsov_path> <gavel_path> <font_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7])
