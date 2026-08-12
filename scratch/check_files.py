import os, hashlib

def get_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

files = ["scene_02_2.mp4", "scene_02_4.mp4"]
dir_path = r"c:\Projekte\Compartier\themes\trump_gorky\broll"

for fn in files:
    p = os.path.join(dir_path, fn)
    if os.path.exists(p):
        print(f"{fn}: {os.path.getsize(p)} bytes, hash: {get_hash(p)}")
    else:
        print(f"{fn}: NOT FOUND")
