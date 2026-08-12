import os
import json
import urllib.request

# OpenRouter API Key (loads from environment variable)
API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = "deepseek/deepseek-chat"

MASTER_PROMPT = """You are a world-class Hollywood screenwriter and cinematic video essayist. 
Create a powerful, epic, dramatic cinematic voiceover monologue in RUSSIAN for a 7-minute YouTube video.

TOPIC: {topic}

REQUIREMENTS:
1. Output PURE NARRATION VOICE-OVER TEXT ONLY. Do NOT include any stage directions, scene titles, or bracketed music notes like [Музыка...] or [Кадр...].
2. Style: Cinematic, deep, emotional, and intense (like Interstellar, Oppenheimer, Fight Club narration).
3. Pacing: Short punchy sentences, high contrast imagery (neon lights, dark rooms, silence, fire, space).
4. Structure:
   - Strong opener that stops scrolling immediately.
   - Contrast between false modern trends vs real deep human impact.
   - Concrete inspiring examples (scientists, firefighters, doctors, real creators) vs false idols.
   - Dramatic climax and an unforgettable final question.
5. Length: ~900-1000 words in Russian (~7 minutes reading speed).
"""

def generate_cinematic_script(topic, output_filename):
    prompt = MASTER_PROMPT.format(topic=topic)
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }
    
    print(f"🎬 Генерация чистого кинематографичного текста на тему: '{topic}'...")
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            content = result["choices"][0]["message"]["content"]
            
            os.makedirs(os.path.dirname(output_filename), exist_ok=True)
            with open(output_filename, "w", encoding="utf-8") as f:
                f.write(content)
            
            print(f"✅ Успешно сохранено в файл: {output_filename}")
            return content
    except Exception as e:
        print(f"❌ Ошибка генерации: {e}")
        return None

if __name__ == "__main__":
    topic = "Кто такой настоящий герой сегодня?"
    output_file = os.path.join(os.path.dirname(__file__), "..", "data", "helden_cinematic.txt")
    generate_cinematic_script(topic, output_file)
