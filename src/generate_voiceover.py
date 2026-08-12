import asyncio
import os
import sys
import subprocess
import json
import logging
from typing import Dict, Any
import edge_tts

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger("SubsGenerator")

async def generate_voiceover_and_srt(text: str, output_path: str, voice: str, rate: str, pitch: str = "+0Hz", no_subs: bool = False):
    """Generiert Voiceover und optional SRT via nativem edge_tts in Python."""
    srt_path = output_path.replace(".mp3", ".srt")
    
    log.info(f"Starte native Voiceover-Generierung für {len(text)} Zeichen...")
    try:
        boundary = "WordBoundary" if not no_subs else "SentenceBoundary"
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=rate,
            pitch=pitch,
            boundary=boundary
        )
        
        submaker = edge_tts.SubMaker()
        
        with open(output_path, "wb") as fp:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    fp.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    submaker.feed(chunk)
        
        if not no_subs:
            srt_content = submaker.get_srt()
            with open(srt_path, "w", encoding="utf-8") as f:
                f.write(srt_content)
                
            log.info(f"✓ Voiceover & SRT erfolgreich erstellt.")
            log.info(f"  MP3: {output_path} ({os.path.getsize(output_path)} Bytes)")
            log.info(f"  SRT: {srt_path} ({os.path.getsize(srt_path)} Bytes)")
        else:
            log.info(f"✓ Voiceover erfolgreich erstellt.")
            log.info(f"  MP3: {output_path} ({os.path.getsize(output_path)} Bytes)")
            
        return True
    except Exception as e:
        log.error(f"✗ Exception während der Generierung: {e}")
    
    return False

def verify_srt(srt_path: str):
    """Prüft ob die SRT-Datei gültig und lesbar ist."""
    if not os.path.exists(srt_path):
        return False
    try:
        with open(srt_path, "r", encoding="utf-8-sig") as f:
            content = f.read()
            # Prüfen auf typische SRT-Struktur (Index, Zeitstempel, Text)
            if " --> " in content and len(content.split("\n\n")) > 0:
                log.info(f"✓ SRT Verifikation bestanden: {len(content.split('\n\n'))} Blöcke gefunden.")
                return True
    except Exception as e:
        log.error(f"Fehler bei der SRT-Prüfung: {e}")
    return False

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Standalone Voiceover Generator using Edge-TTS")
    parser.add_argument("--script", required=True, help="Pfad zur Skript-Textdatei")
    parser.add_argument("--output", required=True, help="Pfad zur Ausgabe-MP3-Datei")
    parser.add_argument("--voice", default="ru-RU-DmitryNeural", help="Die Edge-TTS-Stimme (z.B. ru-RU-DmitryNeural)")
    parser.add_argument("--rate", default="-15%", help="Sprechgeschwindigkeit (z.B. -15%% oder +0%%)")
    parser.add_argument("--pitch", default="+0Hz", help="Tonhöhe der Stimme (z.B. -30Hz für tiefere Stimme)")
    parser.add_argument("--no-subs", action="store_true", help="Keine Untertitel (SRT) generieren (nur MP3 erstellen)")
    args = parser.parse_args()

    if not os.path.exists(args.script):
        log.error(f"Skriptdatei nicht gefunden: {args.script}")
        sys.exit(1)

    with open(args.script, "r", encoding="utf-8") as f:
        text = f.read()

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    
    success = asyncio.run(generate_voiceover_and_srt(text, args.output, args.voice, args.rate, args.pitch, args.no_subs))
    if success:
        if args.no_subs or verify_srt(args.output.replace(".mp3", ".srt")):
            log.info("ALLES BEREIT.")
            sys.exit(0)
    
    log.error("GENERIERUNG FEHLGESCHLAGEN.")
    sys.exit(1)
