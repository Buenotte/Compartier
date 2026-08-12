import asyncio
import os
import edge_tts

async def main():
    voice = "ru-RU-DmitryNeural"
    rate = "+0%"
    pitch = "-10Hz"
    
    variations = {
        "01_original": "Россия лежала в грязи, окровавленная, растерянная.",
        "02_accent_unicode": "Россия лежала в грязи\u0301, окровавленная, растерянная.",
        "03_double_i": "Россия лежала в грязии, окровавленная, растерянная.",
        "04_dash_i": "Россия лежала в грязи-и, окровавленная, растерянная.",
        "05_space_i": "Россия лежала в гряз и, окровавленная, растерянная.",
        "06_ssml_phoneme": '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU"><voice name="ru-RU-DmitryNeural">Россия лежала в <phoneme alphabet="ipa" ph="ɡrʲɪˈzʲi">грязи</phoneme>, окровавленная, растерянная.</voice></speak>'
    }
    
    output_dir = "C:\\Projekte\\Compartier\\scratch\\stress_tests"
    os.makedirs(output_dir, exist_ok=True)
    
    for name, text in variations.items():
        output_path = os.path.join(output_dir, f"{name}.mp3")
        print(f"Generating {name}...")
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=rate,
            pitch=pitch
        )
        await communicate.save(output_path)
        print(f"Saved to {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
