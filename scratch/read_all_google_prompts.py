import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

overview_path = r"C:\Users\Administrador\.gemini\antigravity\brain\4f574b52-d13c-4276-9b93-f27d205f9247\.system_generated\logs\overview.txt"
if os.path.exists(overview_path):
    with open(overview_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    import re
    # Find all occurrences of generate_image tool calls with their arguments
    matches = re.findall(r'"name":"generate_image","args":({.*?})', content)
    for idx, m in enumerate(matches):
        print(f"--- PROMPT {idx} ---")
        print(m.encode('utf-8', errors='replace').decode('utf-8'))
        print("-" * 20)
else:
    print("Overview file not found")
