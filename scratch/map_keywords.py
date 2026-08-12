import json
import re
import os

sb_path = 'themes/trump_gorki/data/storyboard.json'
kw_path = 'themes/trump_gorki/data/gorki_keywords.txt'

if not os.path.exists(sb_path):
    print(f"Error: {sb_path} not found")
    exit(1)

with open(sb_path, encoding='utf-8') as f:
    storyboard = json.load(f)

with open(kw_path, encoding='utf-8') as f:
    content = f.read()

# Suche alle Zeilen, die mit "Keywords: " beginnen
keywords = re.findall(r'Keywords:\s*(.*)', content)

# Szene 1 (Titel) bekommt allgemeine Keywords
storyboard[0]['q'] = 'Golden Calf idol, religious greed, dark cinematic'

# Szenen 2 bis 25 (Index 1 bis 24) bekommen die Keywords aus der Datei
for i in range(len(keywords)):
    if i + 1 < len(storyboard):
        storyboard[i+1]['q'] = keywords[i].strip()

with open(sb_path, 'w', encoding='utf-8') as f:
    json.dump(storyboard, f, indent=2, ensure_ascii=False)

print(f"Successfully updated {len(keywords)} scenes in {sb_path}")
