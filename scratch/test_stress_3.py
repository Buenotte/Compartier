import asyncio
import os
import edge_tts

async def main():
    voice = "ru-RU-DmitryNeural"
    rate = "+0%"
    pitch = "-10Hz"
    
    variations = {
        "21_v_etoy_gryazi": "Россия лежала в этой грязи, окровавленная, растерянная.",
        "22_v_glubokoy_gryazi": "Россия лежала в глубокой грязи, окровавленная, растерянная.",
        "23_v_samoy_gryazi": "Россия лежала в самой грязи, окровавленная, растерянная.",
        "24_v_vekovoy_gryazi": "Россия лежала в вековой грязи, окровавленная, растерянная."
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
