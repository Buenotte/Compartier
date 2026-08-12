import asyncio
import edge_tts

async def main():
    voice = 'ru-RU-DmitryNeural'
    
    # 1. Plain
    await edge_tts.Communicate('живую плоть и кровь', voice).save('krov_plain.mp3')
    
    # 2. With accent on o (кро́вь)
    await edge_tts.Communicate('живую плоть и кро́вь', voice).save('krov_accent.mp3')
    
    # 3. Capitalized O (крОвь)
    await edge_tts.Communicate('живую плоть и крОвь', voice).save('krov_cap.mp3')

if __name__ == "__main__":
    asyncio.run(main())
