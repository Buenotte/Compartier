import sys
from PIL import Image

def crop_image(input_path, output_path):
    img = Image.open(input_path)
    width, height = img.size
    print(f"Original size: {width}x{height}")
    
    # We want a 16:9 aspect ratio.
    # For a width of 1024, the height should be 1024 * 9 / 16 = 576.
    target_width = width
    target_height = int(width * 9 / 16)
    
    # Let's check for black bars to crop them precisely.
    # We look at the top and bottom rows to find the first non-black row.
    # A pixel is considered black if its RGB values are all below a threshold.
    threshold = 15
    top_border = 0
    bottom_border = height
    
    # Convert image to RGB to scan pixels
    rgb_img = img.convert('RGB')
    
    # Scan from top down
    for y in range(height):
        row_pixels = [rgb_img.getpixel((x, y)) for x in range(0, width, 10)] # sample every 10th pixel for speed
        avg_brightness = sum(sum(p)/3 for p in row_pixels) / len(row_pixels)
        if avg_brightness > threshold:
            top_border = y
            break
            
    # Scan from bottom up
    for y in range(height - 1, -1, -1):
        row_pixels = [rgb_img.getpixel((x, y)) for x in range(0, width, 10)]
        avg_brightness = sum(sum(p)/3 for p in row_pixels) / len(row_pixels)
        if avg_brightness > threshold:
            bottom_border = y
            break
            
    detected_height = bottom_border - top_border
    print(f"Detected content area: y={top_border} to y={bottom_border} (height={detected_height})")
    
    # If the detected area is close to 16:9, we crop there. Otherwise, we do a clean center crop.
    current_aspect = width / (detected_height if detected_height > 0 else 1)
    
    if 1.7 < current_aspect < 1.85:
        # Use detected borders
        left = 0
        top = top_border
        right = width
        bottom = bottom_border
        print("Using detected black bar borders.")
    else:
        # Fall back to center crop
        left = 0
        top = (height - target_height) // 2
        right = width
        bottom = top + target_height
        print(f"Fallback to center crop: y={top} to y={bottom}")
        
    cropped_img = img.crop((left, top, right, bottom))
    # Resize to a standard high-quality resolution (e.g. 1920x1080) for better results
    resized_img = cropped_img.resize((1920, 1080), Image.Resampling.LANCZOS)
    resized_img.save(output_path, "PNG")
    print(f"Saved cropped and resized 16:9 image to {output_path} (1920x1080)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python crop_image.py <input_path> <output_path>")
    else:
        crop_image(sys.argv[1], sys.argv[2])
