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
    w, h = text_img.size
    noise_w, noise_h = max(w // 8, 10), max(h // 8, 10)
    noise = Image.new('L', (noise_w, noise_h))
    pixels = noise.load()
    for x in range(noise_w):
        for y in range(noise_h):
            val = random.randint(100, 255)
            if random.random() < 0.15:
                val = random.randint(0, 50)
            pixels[x, y] = val
            
    noise = noise.resize((w, h), Image.Resampling.BILINEAR)
    noise = noise.filter(ImageFilter.GaussianBlur(1.2))
    
    r, g, b, a = text_img.split()
    a_np = np.array(a, dtype=np.float32)
    noise_np = np.array(noise, dtype=np.float32) / 255.0
    noise_np = np.clip((noise_np - 0.4) * 2.0, 0.0, 1.0)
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
    # Splitting subtitle into two lines so it can be rendered MUCH larger without going off-screen
    sub_line1 = "Сергей Кириенко"
    sub_line2 = "и цена кремлевского пайка"
    
    # Load fonts
    try:
        font_title = ImageFont.truetype(font_path, 160)
        font_sub = ImageFont.truetype(font_path, 80) # Increased to size 80 (was 55)
    except Exception as e:
        print(f"Error loading font: {e}")
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Calculate title sizes
    dummy_draw = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox_title = dummy_draw.textbbox((0, 0), title_text, font=font_title)
    w_title = bbox_title[2] - bbox_title[0]
    h_title = bbox_title[3] - bbox_title[1]
    
    # Calculate subtitle line sizes
    bbox_s1 = dummy_draw.textbbox((0, 0), sub_line1, font=font_sub)
    w_s1, h_s1 = bbox_s1[2] - bbox_s1[0], bbox_s1[3] - bbox_s1[1]
    
    bbox_s2 = dummy_draw.textbbox((0, 0), sub_line2, font=font_sub)
    w_s2, h_s2 = bbox_s2[2] - bbox_s2[0], bbox_s2[3] - bbox_s2[1]

    # --- Draw Distressed Title (Top) ---
    pad = 40
    title_canvas = Image.new('RGBA', (w_title + pad*2, h_title + pad*2), (0, 0, 0, 0))
    t_draw = ImageDraw.Draw(title_canvas)
    t_draw.text((pad, pad), title_text, fill=(183, 28, 28, 255), font=font_title)
    title_canvas_grunge = apply_grunge_effect(title_canvas)
    
    shadow_canvas = Image.new('RGBA', (w_title + pad*2, h_title + pad*2), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_canvas)
    s_draw.text((pad, pad), title_text, fill=(0, 0, 0, 200), font=font_title)
    
    x_title = (bg.width - title_canvas_grunge.width) // 2
    y_title = 30
    
    shadow_offset = 4
    bg.paste(shadow_canvas, (x_title + shadow_offset, y_title + shadow_offset), shadow_canvas)
    bg.paste(title_canvas_grunge, (x_title, y_title), title_canvas_grunge)

    # --- Draw Subtitle (Bottom, 2 lines) ---
    # Line 1
    sub_canvas1 = Image.new('RGBA', (w_s1 + pad*2, h_s1 + pad*2), (0, 0, 0, 0))
    sub_draw1 = ImageDraw.Draw(sub_canvas1)
    sub_draw1.text((pad, pad), sub_line1, fill=(245, 245, 245, 255), font=font_sub)
    
    sub_shadow1 = Image.new('RGBA', (w_s1 + pad*2, h_s1 + pad*2), (0, 0, 0, 0))
    ss_draw1 = ImageDraw.Draw(sub_shadow1)
    ss_draw1.text((pad, pad), sub_line1, fill=(0, 0, 0, 230), font=font_sub)
    
    # Line 2
    sub_canvas2 = Image.new('RGBA', (w_s2 + pad*2, h_s2 + pad*2), (0, 0, 0, 0))
    sub_draw2 = ImageDraw.Draw(sub_canvas2)
    sub_draw2.text((pad, pad), sub_line2, fill=(245, 245, 245, 255), font=font_sub)
    
    sub_shadow2 = Image.new('RGBA', (w_s2 + pad*2, h_s2 + pad*2), (0, 0, 0, 0))
    ss_draw2 = ImageDraw.Draw(sub_shadow2)
    ss_draw2.text((pad, pad), sub_line2, fill=(0, 0, 0, 230), font=font_sub)

    # Y spacing calculations
    sub_offset_from_bottom = 20
    y_s2 = bg.height - sub_canvas2.height - sub_offset_from_bottom
    y_s1 = y_s2 - sub_canvas1.height + 25 # slight overlap to keep it tight

    x_s1 = (bg.width - sub_canvas1.width) // 2
    x_s2 = (bg.width - sub_canvas2.width) // 2

    # Paste shadows
    sub_shadow_offset = 3
    bg.paste(sub_shadow1, (x_s1 + sub_shadow_offset, y_s1 + sub_shadow_offset), sub_shadow1)
    bg.paste(sub_shadow2, (x_s2 + sub_shadow_offset, y_s2 + sub_shadow_offset), sub_shadow2)
    
    # Paste text
    bg.paste(sub_canvas1, (x_s1, y_s1), sub_canvas1)
    bg.paste(sub_canvas2, (x_s2, y_s2), sub_canvas2)
    
    print(f"Saving final result to {output_path}...")
    final_img = bg.convert('RGB')
    final_img.save(output_path, 'PNG')
    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 8:
        print("Usage: python composite_v21.py <bg_path> <kiriyenko_path> <putin_path> <nemtsov_path> <gavel_path> <font_path> <output_path>")
    else:
        composite_images(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7])
