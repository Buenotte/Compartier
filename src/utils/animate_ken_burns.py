import os
from moviepy.editor import ImageClip

def apply_ken_burns(image_path, output_path, duration=5, fps=24):
    """
    Applies a slow Ken Burns zoom-in effect to an image and saves as MP4.
    """
    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    # Load image as a clip
    clip = ImageClip(image_path).set_duration(duration)

    # Apply zoom-in effect
    # The zoom function scales the clip linearly over duration
    # Initial scale is 1.0, final scale is 1.2 (20% zoom)
    def zoom(t):
        return 1.0 + 0.05 * t  # 1.0 -> 1.25 over 5s

    # Use resize(zoom) to create the movement
    animated_clip = clip.resize(zoom)
    
    # Set background color to black and ensure central position
    # (MoviePy's resize can shift the center if not handled, 
    # but for simple scaling it usually stays centered relative to its origin)
    
    # Write to file
    animated_clip.write_videofile(output_path, fps=fps, codec="libx264", audio=False)
    print(f"Animation saved to: {output_path}")

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # Paths
    img = os.path.join(BASE_DIR, "data", "trump_large.jpg")
    out = os.path.join(BASE_DIR, "data", "trump_ken_burns.mp4")
    
    # Run
    apply_ken_burns(img, out)
