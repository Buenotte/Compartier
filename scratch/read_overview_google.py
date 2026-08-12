import os
import sys

# Set stdout to UTF-8
sys.stdout.reconfigure(encoding='utf-8')

overview_path = r"C:\Users\Administrador\.gemini\antigravity\brain\4f574b52-d13c-4276-9b93-f27d205f9247\.system_generated\logs\overview.txt"
if os.path.exists(overview_path):
    with open(overview_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    print(f"Total length: {len(content)}")
    import re
    matches = [m.start() for m in re.finditer("generate_image", content, re.IGNORECASE)]
    print(f"Found {len(matches)} matches for 'generate_image'")
    
    for idx, m in enumerate(matches):
        start = max(0, m - 100)
        end = min(len(content), m + 1000)
        print(f"--- MATCH {idx} ---")
        print(content[start:end].encode('utf-8', errors='replace').decode('utf-8'))
        print("-" * 20)
else:
    print("Overview file not found")
