import asyncio
import os
import edge_tts

async def main():
    voice = "ru-RU-DmitryNeural"
    rate = "+0%"
    pitch = "-10Hz"
    
    # Capital letter approach - forces TTS to emphasize the capitalized vowel
    variations = {
        "40_grya_ZI": "Россия лежала в грязИ.",
        "41_grya_ZI_context": "Россия лежала в грязИ, окровавленная, растерянная.",
        "42_GRYaZI": "Россия лежала в ГРЯЗИ.",
        "43_vo_gryazi": "Россия лежала во грязи.",
        "44_vo_grazi_context": "Россия лежала во грязи, окровавленная, растерянная.",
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
        print(f"  -> Saved.")

if __name__ == "__main__":
    asyncio.run(main())
