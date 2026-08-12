import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

overview_path = r"C:\Users\Administrador\.gemini\antigravity\brain\4f574b52-d13c-4276-9b93-f27d205f9247\.system_generated\logs\overview.txt"
if os.path.exists(overview_path):
    with open(overview_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    import re
    # Find all occurrences of generate_image tool calls with their arguments
    matches = [m.start() for m in re.finditer("generate_image", content, re.IGNORECASE)]
    if len(matches) > 13:
        m = matches[13]
        print(content[m:m+1500].encode('utf-8', errors='replace').decode('utf-8'))
else:
    print("Overview file not found")
