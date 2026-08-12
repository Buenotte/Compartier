import os

PATHS = [
    r"C:\Projekte\Compartier\data",
    r"C:\Users\Administrador\.gemini\antigravity\brain\d7c10af3-b359-408d-b270-80e5df1885d6"
]

print("Asset Health Check...")
for p in PATHS:
    print(f"\nChecking: {p}")
    if os.path.exists(p):
        files = [f for f in os.listdir(p) if f.endswith(".png") or f.endswith(".jpg")]
        for f in sorted(files):
            print(f"  [FOUND] {f}")
    else:
        print(f"  [ERROR] Path does not exist!")
