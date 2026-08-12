import numpy as np
from PIL import Image

def load_images():
    img1_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\media__1780257810395.jpg"
    img2_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\media__1780257834911.png"
    
    img1 = Image.open(img1_path).convert("RGB")
    img2 = Image.open(img2_path) # RGBA
    return img1, img2

def blend_screen(a, b):
    # a, b in [0, 1]
    return a + b - a * b

def blend_overlay(a, b):
    # a, b in [0, 1]
    mask = a < 0.5
    res = np.zeros_like(a)
    res[mask] = 2 * a[mask] * b[mask]
    res[~mask] = 1 - 2 * (1 - a[~mask]) * (1 - b[~mask])
    return res

def blend_soft_light(a, b):
    # a, b in [0, 1]
    return (1 - 2 * b) * (a ** 2) + 2 * b * a

def main():
    img1, img2 = load_images()
    
    # We will generate two versions:
    # Version A: Portrait (614x1024) - resizing Image 1 to crop-match Image 2
    # Version B: Landscape (1024x576) - resizing Image 2 to crop-match Image 1
    
    # ------------------ PORTRAIT VERSION ------------------
    w2, h2 = img2.size # 614, 1024
    # Resize img1 to cover (614, 1024)
    # img1 is (1024, 576). We need height 1024.
    aspect1 = 1024 / 576
    new_h1 = 1024
    new_w1 = int(new_h1 * aspect1) # 1820
    img1_resized_p = img1.resize((new_w1, new_h1), Image.Resampling.LANCZOS)
    # Crop to (614, 1024) centered
    left = (new_w1 - w2) // 2
    img1_cropped_p = img1_resized_p.crop((left, 0, left + w2, h2))
    
    # Convert to numpy arrays normalized to [0, 1]
    a_p = np.array(img1_cropped_p).astype(float) / 255.0
    b_p = np.array(img2.convert("RGB")).astype(float) / 255.0
    alpha_p = np.array(img2.split()[-1]).astype(float) / 255.0
    # Add dimension for broadcasting
    alpha_p = np.expand_dims(alpha_p, axis=-1)
    
    # Let's perform blends
    screen_blend_p = blend_screen(a_p, b_p)
    overlay_blend_p = blend_overlay(a_p, b_p)
    soft_blend_p = blend_soft_light(a_p, b_p)
    
    # Apply alpha mask: where alpha is 0, show img1. Where alpha is 1, show blended.
    # We can also do a simple transparency blend (alpha-blend)
    alpha_blend_p = a_p * (1.0 - alpha_p) + b_p * alpha_p
    
    # Screen blend with alpha mask
    final_screen_p = a_p * (1.0 - alpha_p) + screen_blend_p * alpha_p
    final_overlay_p = a_p * (1.0 - alpha_p) + overlay_blend_p * alpha_p
    final_soft_p = a_p * (1.0 - alpha_p) + soft_blend_p * alpha_p
    
    # Save portrait results
    Image.fromarray((final_screen_p * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\portrait_screen.png"
    )
    Image.fromarray((final_overlay_p * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\portrait_overlay.png"
    )
    Image.fromarray((final_soft_p * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\portrait_softlight.png"
    )
    Image.fromarray((alpha_blend_p * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\portrait_alphablend.png"
    )
    
    # ------------------ LANDSCAPE VERSION ------------------
    w1, h1 = img1.size # 1024, 576
    # Resize img2 to cover (1024, 576)
    # img2 is (614, 1024). We need width 1024.
    aspect2 = 614 / 1024
    new_w2 = 1024
    new_h2 = int(new_w2 / aspect2) # 1706
    img2_resized_l = img2.resize((new_w2, new_h2), Image.Resampling.LANCZOS)
    # Crop to (1024, 576) centered (or maybe top-heavy to see the face?)
    # The face is in the top-middle/top-right of img2. So let's crop from the top (y=0 to 576) or slightly shifted down
    # Let's crop from top, maybe y=50 to 50+576 to keep the face and Kremlin tower
    top = 100
    img2_cropped_l = img2_resized_l.crop((0, top, w1, top + h1))
    
    a_l = np.array(img1).astype(float) / 255.0
    b_l = np.array(img2_cropped_l.convert("RGB")).astype(float) / 255.0
    alpha_l = np.array(img2_cropped_l.split()[-1]).astype(float) / 255.0
    alpha_l = np.expand_dims(alpha_l, axis=-1)
    
    screen_blend_l = blend_screen(a_l, b_l)
    overlay_blend_l = blend_overlay(a_l, b_l)
    soft_blend_l = blend_soft_light(a_l, b_l)
    alpha_blend_l = a_l * (1.0 - alpha_l) + b_l * alpha_l
    
    final_screen_l = a_l * (1.0 - alpha_l) + screen_blend_l * alpha_l
    final_overlay_l = a_l * (1.0 - alpha_l) + overlay_blend_l * alpha_l
    final_soft_l = a_l * (1.0 - alpha_l) + soft_blend_l * alpha_l
    
    Image.fromarray((final_screen_l * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\landscape_screen.png"
    )
    Image.fromarray((final_overlay_l * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\landscape_overlay.png"
    )
    Image.fromarray((final_soft_l * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\landscape_softlight.png"
    )
    Image.fromarray((alpha_blend_l * 255.0).clip(0, 255).astype(np.uint8)).save(
        r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\landscape_alphablend.png"
    )
    
    print("All blends generated successfully!")

if __name__ == "__main__":
    main()
