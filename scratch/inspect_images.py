from PIL import Image

img1_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\media__1780257810395.jpg"
img2_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\media__1780257834911.png"

try:
    img1 = Image.open(img1_path)
    print(f"Image 1: Format={img1.format}, Size={img1.size}, Mode={img1.mode}")
except Exception as e:
    print("Error loading image 1:", e)

try:
    img2 = Image.open(img2_path)
    print(f"Image 2: Format={img2.format}, Size={img2.size}, Mode={img2.mode}")
except Exception as e:
    print("Error loading image 2:", e)
