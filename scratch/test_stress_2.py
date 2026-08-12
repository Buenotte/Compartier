import asyncio
import os
import edge_tts

async def main():
    voice = "ru-RU-DmitryNeural"
    rate = "+0%"
    pitch = "-10Hz"
    
    variations = {
        "11_gryaz_space_i": "Россия лежала в грязь и, окровавленная, растерянная.",
        "12_gryazzi": "Россия лежала в гряззи, окровавленная, растерянная.",
        "13_period_instead_of_comma": "Россия лежала в грязи. Окровавленная, растерянная.",
        "14_gryaz_dash_zi": "Россия лежала в гряз-зи, окровавленная, растерянная.",
        "15_grya_zi": "Россия лежала в гря-зи, окровавленная, растерянная."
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
