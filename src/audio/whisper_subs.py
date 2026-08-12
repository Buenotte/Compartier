"""
whisper_subs.py - Whisper-basierte SRT-Untertitel-Generierung
Verwendet faster-whisper (CTranslate2) für schnelle CPU-Transkription.

Beispiele:
  python src/whisper_subs.py projects/echosoul/audio/voiceover.mp3
  python src/whisper_subs.py mein_video.mp4 --lang de --model medium
  python src/whisper_subs.py audio.mp3 --output untertitel.srt
"""
import os
import sys
import argparse
import subprocess
import tempfile

def get_ffmpeg():
    """Liefert den Pfad zum bundled FFmpeg (via imageio-ffmpeg)."""
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def convert_to_wav(input_path: str, ffmpeg: str) -> str:
    """Konvertiert Audio/Video zu WAV (16kHz mono) für Whisper."""
    wav_path = tempfile.mktemp(suffix=".wav")
    cmd = [ffmpeg, "-y", "-i", input_path, "-ar", "16000", "-ac", "1", "-vn", wav_path]
    subprocess.run(cmd, check=True, capture_output=True)
    return wav_path

def fmt_srt_time(seconds: float) -> str:
    """Formatiert Sekunden als SRT-Zeitstempel (HH:MM:SS,mmm)."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def transcribe_to_srt(input_path: str, output_path: str, lang: str = "ru",
                       model_size: str = "small", beam_size: int = 5):
    """
    Transkribiert eine Audio-/Videodatei und erzeugt eine SRT-Datei.

    Args:
        input_path: Pfad zur Audio-/Videodatei (MP3, WAV, MP4, etc.)
        output_path: Pfad für die SRT-Ausgabe
        lang: Sprache (ISO 639-1, z.B. 'ru', 'de', 'en')
        model_size: Whisper-Modell ('tiny', 'base', 'small', 'medium', 'large-v3')
        beam_size: Beam-Search-Breite (höher = genauer, langsamer)
    """
    from faster_whisper import WhisperModel

    print(f"[whisper] Eingabe:  {input_path}")
    print(f"[whisper] Modell:   {model_size} | Sprache: {lang}")

    # WAV-Konvertierung falls nötig
    wav_path = None
    ext = os.path.splitext(input_path)[1].lower()
    if ext != ".wav":
        print(f"[whisper] Konvertiere zu WAV (16kHz mono)...")
        ffmpeg = get_ffmpeg()
        wav_path = convert_to_wav(input_path, ffmpeg)
        audio_path = wav_path
    else:
        audio_path = input_path

    # Transkription
    print(f"[whisper] Transkribiere...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, language=lang, beam_size=beam_size)
    segments_list = list(segments)
    print(f"[whisper] {len(segments_list)} Segmente erkannt (Dauer: {info.duration:.1f}s)")

    # SRT erzeugen
    srt_lines = []
    for i, seg in enumerate(segments_list, 1):
        srt_lines.append(str(i))
        srt_lines.append(f"{fmt_srt_time(seg.start)} --> {fmt_srt_time(seg.end)}")
        srt_lines.append(seg.text.strip())
        srt_lines.append("")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    print(f"[whisper] SRT gespeichert: {output_path} ({os.path.getsize(output_path)} Bytes)")

    # Vorschau
    for seg in segments_list[:5]:
        print(f"  {seg.start:6.1f}s - {seg.end:6.1f}s: {seg.text.strip()}")

    # Aufräumen
    if wav_path and os.path.exists(wav_path):
        os.remove(wav_path)

    return output_path

def main():
    parser = argparse.ArgumentParser(
        description="Whisper SRT-Untertitel-Generator (faster-whisper)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Beispiele:
  python src/whisper_subs.py projects/echosoul/audio/voiceover.mp3
  python src/whisper_subs.py video.mp4 --lang de --model medium
  python src/whisper_subs.py audio.mp3 --output subs.srt"""
    )
    parser.add_argument("input", help="Audio-/Videodatei (MP3, WAV, MP4, ...)")
    parser.add_argument("--output", "-o", help="SRT-Ausgabepfad (Default: neben Eingabe)")
    parser.add_argument("--lang", "-l", default="ru", help="Sprache (Default: ru)")
    parser.add_argument("--model", "-m", default="small",
                        choices=["tiny", "base", "small", "medium", "large-v3"],
                        help="Modellgröße (Default: small)")
    parser.add_argument("--beam", type=int, default=5, help="Beam-Size (Default: 5)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"FEHLER: Datei nicht gefunden: {args.input}")
        sys.exit(1)

    output = args.output or os.path.splitext(args.input)[0] + ".srt"
    transcribe_to_srt(args.input, output, lang=args.lang,
                       model_size=args.model, beam_size=args.beam)

if __name__ == "__main__":
    main()
