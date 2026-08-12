import ssl
import torch
import os
import re
import numpy as np
import soundfile as sf
import subprocess

ssl._create_default_https_context = ssl._create_unverified_context

print("Lade Silero TTS Modell...")
device = torch.device('cpu')
model, _ = torch.hub.load(
    repo_or_dir='snakers4/silero-models',
    model='silero_tts',
    language='ru',
    speaker='v4_ru',
    trust_repo=True
)
model.to(device)
print("Modell geladen.")

SPEAKER = 'eugene'
SAMPLE_RATE = 48000
SCRIPT_PATH = "C:\\Projekte\\Compartier\\themes\\kirienko\\data\\kirienko.txt"
WAV_OUT = "C:\\Projekte\\Compartier\\themes\\kirienko\\audio\\voiceover_silero_eugene.wav"
MP3_OUT = "C:\\Projekte\\Compartier\\themes\\kirienko\\audio\\voiceover_silero_eugene.mp3"

# Text einlesen und in Absätze aufteilen
with open(SCRIPT_PATH, 'r', encoding='utf-8') as f:
    raw = f.read()

paragraphs = [p.strip() for p in re.split(r'[\r\n]+', raw) if p.strip()]
print(f"{len(paragraphs)} Absätze gefunden.")

def split_sentences(text, max_len=250):
    """Lange Texte in Sätze aufteilen falls nötig."""
    if len(text) <= max_len:
        return [text]
    parts = re.split(r'(?<=[.!?…])\s+', text)
    chunks, current = [], ""
    for part in parts:
        if len(current) + len(part) + 1 <= max_len:
            current = (current + " " + part).strip()
        else:
            if current:
                chunks.append(current)
            current = part
    if current:
        chunks.append(current)
    return chunks if chunks else [text]

# Audio für jeden Absatz generieren
audio_chunks = []
silence_short = np.zeros(int(0.35 * SAMPLE_RATE))  # Pause zwischen Sätzen
silence_para  = np.zeros(int(0.7 * SAMPLE_RATE))   # Pause zwischen Absätzen

total = len(paragraphs)
for i, para in enumerate(paragraphs):
    sentences = split_sentences(para)
    print(f"Absatz {i+1}/{total} ({len(sentences)} Satz/Sätze)...")
    para_audio = []
    for sent in sentences:
        try:
            audio = model.apply_tts(
                text=sent,
                speaker=SPEAKER,
                sample_rate=SAMPLE_RATE,
                put_accent=True,
                put_yo=True
            )
            para_audio.append(audio.numpy())
            if len(sentences) > 1:
                para_audio.append(silence_short)
        except Exception as e:
            print(f"  ! Fehler bei Satz: {e}")
    if para_audio:
        audio_chunks.append(np.concatenate(para_audio))
        audio_chunks.append(silence_para)

if not audio_chunks:
    print("Keine Audio-Daten generiert.")
    exit(1)

final_audio = np.concatenate(audio_chunks)

print(f"\nSpeichere WAV ({len(final_audio)/SAMPLE_RATE:.1f} Sekunden)...")
os.makedirs(os.path.dirname(WAV_OUT), exist_ok=True)
sf.write(WAV_OUT, final_audio, SAMPLE_RATE)

print("Konvertiere zu MP3 via ffmpeg...")
result = subprocess.run(
    ['ffmpeg', '-y', '-i', WAV_OUT, '-codec:a', 'libmp3lame', '-qscale:a', '2', MP3_OUT],
    capture_output=True, text=True
)
if result.returncode == 0:
    os.remove(WAV_OUT)
    print(f"✓ MP3 gespeichert: {MP3_OUT}")
    print(f"  Größe: {os.path.getsize(MP3_OUT):,} Bytes")
else:
    print(f"ffmpeg Fehler — WAV bleibt: {WAV_OUT}")
    print(result.stderr[-500:])
