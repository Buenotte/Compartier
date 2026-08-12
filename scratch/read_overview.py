import os

overview_path = r"C:\Users\Administrador\.gemini\antigravity\brain\ccb85ebf-21cc-42c8-ab03-7c0777fa6d1c\.system_generated\logs\overview.txt"
if os.path.exists(overview_path):
    with open(overview_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    print(f"Total length: {len(content)}")
    # Find all occurrences of generate_image or Prompt
    import re
    matches = [m.start() for m in re.finditer("generate_image", content, re.IGNORECASE)]
    print(f"Found {len(matches)} matches for 'generate_image'")
    
    for idx, m in enumerate(matches[:15]):
        start = max(0, m - 100)
        end = min(len(content), m + 1000)
        print(f"--- MATCH {idx} ---")
        print(content[start:end])
        print("-" * 20)
else:
    print("Overview file not found")
