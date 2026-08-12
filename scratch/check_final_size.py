from PIL import Image
img_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\navalny_final_background_composite_png_1780266853717.png"
try:
    img = Image.open(img_path)
    print(f"Final Image Size: {img.size}")
except Exception as e:
    print("Error:", e)
