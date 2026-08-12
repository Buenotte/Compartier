import os
from PIL import Image, ImageFilter

# Path to the input image (use the latest uploaded one)
input_path = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31\media__1780590805423.jpg"
output_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\fe87f7de-6d95-4389-a66a-54118ae40c31"

img = Image.open(input_path)
w, h = img.size # 1024 x 576

# Split the image down the middle (left half and right half)
left_w = w // 2 # 512
left_box = (0, 0, left_w, h)
right_box = (left_w, 0, w, h)

left_half = img.crop(left_box)   # 512x576
right_half = img.crop(right_box) # 512x576

# Target size for 16:9 is 1024 x 576
target_w, target_h = 1024, 576

# Function to create blurred borders for a vertical image
def make_blurred_borders(half_img, name):
    # Scale half image to fit height 576
    fg_h = target_h
    # Since width was 512, scaled width is 512 * (576/576) = 512
    fg_w = 512
    
    # Create blurred background from the half image
    bg_img = half_img.resize((target_w, target_w), Image.Resampling.LANCZOS)
    bg_crop = bg_img.crop((0, (target_w - target_h)//2, target_w, (target_w - target_h)//2 + target_h))
    bg_blurred = bg_crop.filter(ImageFilter.GaussianBlur(30))
    
    canvas = Image.new("RGB", (target_w, target_h))
    canvas.paste(bg_blurred, (0, 0))
    
    # Center the foreground image
    x_offset = (target_w - fg_w) // 2 # (1024 - 512) // 2 = 256
    canvas.paste(half_img, (x_offset, 0))
    canvas.save(os.path.join(output_dir, name))

# Function to crop to 1024x576 (Center crop)
def make_crop_center(half_img, name):
    # To crop 16:9, we scale the half_img so its width is 1024
    # Width is 512, so scale factor is 2.0. Height becomes 576 * 2 = 1152.
    resized = half_img.resize((1024, 1152), Image.Resampling.LANCZOS)
    # Crop central 1024x576
    y_offset = (1152 - 576) // 2 # 288
    cropped = resized.crop((0, y_offset, 1024, y_offset + 576))
    cropped.save(os.path.join(output_dir, name))

# Function to crop to 1024x576 (Top crop)
def make_crop_top(half_img, name):
    resized = half_img.resize((1024, 1152), Image.Resampling.LANCZOS)
    cropped = resized.crop((0, 0, 1024, 576))
    cropped.save(os.path.join(output_dir, name))

# Function to crop to 1024x576 (Bottom crop)
def make_crop_bottom(half_img, name):
    resized = half_img.resize((1024, 1152), Image.Resampling.LANCZOS)
    cropped = resized.crop((0, 1152 - 576, 1024, 1152))
    cropped.save(os.path.join(output_dir, name))

# Function to stretch to 1024x576
def make_stretched(half_img, name):
    stretched = half_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    stretched.save(os.path.join(output_dir, name))

# Generate options for Left Half (Wolfpack)
make_blurred_borders(left_half, "left_option1_blurred.png")
make_crop_center(left_half, "left_option2_center_crop.png")
make_crop_top(left_half, "left_option3_top_crop.png")
make_crop_bottom(left_half, "left_option4_bottom_crop.png")
make_stretched(left_half, "left_option5_stretched.png")

# Generate options for Right Half (Putin/Gulag)
make_blurred_borders(right_half, "right_option1_blurred.png")
make_crop_center(right_half, "right_option2_center_crop.png")
make_crop_top(right_half, "right_option3_top_crop.png")
make_crop_bottom(right_half, "right_option4_bottom_crop.png")
make_stretched(right_half, "right_option5_stretched.png")

print("Successfully split the image and created 16:9 options for both halves!")
