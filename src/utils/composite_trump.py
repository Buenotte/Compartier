import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps

def process_foreground(path, tolerance=30):
    """Loads an image and removes its connected background via floodfill."""
    if not os.path.exists(path):
        return None
    
    img = Image.open(path).convert("RGBA")
    mask = Image.new("L", img.size, 0)
    
    # Target color from pixel 0,0
    target_color = img.getpixel((0, 0))
    # Flood fill from all 4 corners
    ImageDraw.floodfill(mask, (0, 0), 255, thresh=tolerance)
    ImageDraw.floodfill(mask, (img.width-1, 0), 255, thresh=tolerance)
    ImageDraw.floodfill(mask, (0, img.height-1), 255, thresh=tolerance)
    ImageDraw.floodfill(mask, (img.width-1, img.height-1), 255, thresh=tolerance)

    data = img.getdata()
    mask_data = mask.getdata()
    
    new_data = []
    # Simple leak detection: if >95% is white, it leaked
    white_pixels = sum(1 for p in mask_data if p == 255)
    if white_pixels > (img.width * img.height * 0.95):
        # Fallback to simple color threshold
        for item in data:
            if abs(item[0]-target_color[0]) < 10 and abs(item[1]-target_color[1]) < 10 and abs(item[2]-target_color[2]) < 10:
                new_data.append((0, 0, 0, 0))
            else:
                new_data.append(item)
    else:
        for i in range(len(data)):
            if mask_data[i] == 255:
                new_data.append((0, 0, 0, 0))
            else:
                new_data.append(data[i])
    
    processed = Image.new("RGBA", img.size)
    processed.putdata(new_data)
    return processed

def create_contour_composite(foreground_path, background_path, output_path, scale_val=0.95):
    if not os.path.exists(background_path):
        print(f"Error: BG not found {background_path}")
        return

    background = Image.open(background_path).convert("RGBA")
    bg_w, bg_h = background.size
    
    proc = process_foreground(foreground_path)
    if not proc: return

    # Scale
    scale = (bg_h * scale_val) / proc.height
    new_size = (int(proc.width * scale), int(proc.height * scale))
    proc = proc.resize(new_size, Image.Resampling.LANCZOS)

    # Create Contour (Outline)
    # 1. Get alpha channel
    alpha = proc.getchannel("A")
    # 2. Blur it and threshold to expand (dilation)
    stroke_width = 11 # Must be odd for MaxFilter
    mask_expanded = alpha.filter(ImageFilter.MaxFilter(stroke_width))
    
    # 3. Create a solid color image for the contour (e.g., white or cyan)
    contour_color = (255, 255, 255, 255) # White
    contour_img = Image.new("RGBA", proc.size, contour_color)
    
    # 4. Use expanded mask to put the "glow/contour" on background
    pos_x = (bg_w - proc.width) // 2
    pos_y = bg_h - proc.height
    
    # Paste the contour onto background first
    background.paste(contour_img, (pos_x, pos_y), mask_expanded)
    
    # 5. Optionally paste original subject on top, or just keep the "silhouette"?
    # User said "nur kontur", so maybe just the outline. 
    # Let's try "Silhouette" (fill original subject with black/dark)
    silhouette = Image.new("RGBA", proc.size, (0, 0, 0, 255))
    background.paste(silhouette, (pos_x, pos_y), alpha)
        
    background.convert("RGB").save(output_path, "JPEG", quality=95)
    print(f"Created contour composite: {output_path}")

if __name__ == "__main__":
    BASE_DIR = r"c:\Projekte\Compartier"
    ARTIFACT_DIR = r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
    
    fg = os.path.join(BASE_DIR, "data", "trump_foto.png")
    bg = os.path.join(ARTIFACT_DIR, "world_crisis_background_1777196786303.png")
    out_contour = os.path.join(BASE_DIR, "data", "trump_contour.jpg")
    out_large = os.path.join(BASE_DIR, "data", "trump_large.jpg")
    
    create_contour_composite(fg, bg, out_contour, scale_val=0.95)
    
    # We can use the same function for 'large' but with a different logic if needed,
    # or just add another function. Let's add a simple composite_single function.
    img = process_foreground(fg)
    if img:
        background = Image.open(bg).convert("RGBA")
        scale = (background.height * 0.95) / img.height
        new_size = (int(img.width * scale), int(img.height * scale))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        background.paste(img, ((background.width - img.width)//2, background.height - img.height), img)
        background.convert("RGB").save(out_large, "JPEG", quality=95)
        print(f"Created large composite: {out_large}")
