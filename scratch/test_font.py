from PIL import Image, ImageDraw, ImageFont

font_path = r"C:\Projekte\Compartier\assets\fonts\house_of_terror\House of  Terror SHA.otf"
text = "Проданная Душа"

# Create a test image
img = Image.new('RGB', (800, 200), color=(0, 0, 0))
draw = ImageDraw.Draw(img)

try:
    font = ImageFont.truetype(font_path, 60)
    draw.text((50, 50), text, fill=(255, 255, 255), font=font)
    print("Rendered successfully with custom font.")
except Exception as e:
    print(f"Error rendering: {e}")

img.save(r"C:\Projekte\Compartier\scratch\font_test.png")
print("Saved test image.")
