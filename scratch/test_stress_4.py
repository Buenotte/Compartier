import asyncio
import os
import edge_tts

async def main():
    voice = "ru-RU-DmitryNeural"
    rate = "+0%"
    pitch = "-10Hz"
    
    variations = {
        "30_original": "Россия лежала в грязи.",
        "31_s_krovyu": "Россия лежала в грязи с кровью.",
        "32_tam_v_gryazi": "Россия там лежала в грязи.",
        "33_gde_v_gryazi": "Россия, где лежала в грязи.",
        "34_gryaz_dash_i": "Россия лежала в гряз-и.",
        "35_v_toi_gryazi": "Россия лежала в той грязи.",
        "36_pause_comma": "Россия лежала, в грязи.",
        "37_grazdu_i": "Россия лежала в гряздИ.",
        "38_krupnymi": "Россия лежала в грязи, кровавая и растерянная.",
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
