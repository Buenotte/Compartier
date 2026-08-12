import os
import glob

brain_dir = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c"
files = glob.glob(os.path.join(brain_dir, "*"))
files.sort(key=os.path.getmtime, reverse=True)

print("Recent files in brain directory:")
for f in files[:10]:
    print(f"{os.path.basename(f)} - {os.path.getmtime(f)}")
