import json
import os
from google import genai
from google.genai import types

# Config laden für API Key
with open('config.json', encoding='utf-8') as f:
    config = json.load(f)

client = genai.Client(api_key=config['gemini_api_key'])

# Script einlesen
script_path = 'data/trump_gorki.txt'
with open(script_path, encoding='utf-8') as f:
    script_text = f.read()

prompt = f"""Generate a YouTube Title, Description, and Tags (in Russian) for a cinematic documentary based on this script about Donald Trump.
The style should be poetic, dark, and analytical (Gorki style).
Return ONLY a JSON object with keys: title, description, tags.

Script:
{script_text[:3000]}
"""

print("Sende Metadaten-Anfrage an Gemini...")
resp = client.models.generate_content(
    model='gemini-2.0-flash', 
    contents=prompt,
    config=types.GenerateContentConfig(temperature=0.7)
)

meta = json.loads(resp.text.strip('` \n').replace('json', ''))

out = f"TITEL:\n{meta['title']}\n\nBESCHREIBUNG:\n{meta['description']}\n\nTAGS:\n{', '.join(meta['tags'])}"

output_path = 'themes/trump_gorki/youtube_upload.txt'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(out)

print(f"Erfolgreich gespeichert in {output_path}")
