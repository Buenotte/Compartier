"""
produce_echosoul_5min.py
Produziert das 5-Min EchoSoul-Video mit:
- Intro (assets/intro/intro_final.mp4)
- Menschen-fokussiertem B-Roll (Pexels + Pixabay)
- Existierendem Voiceover + Whisper SRT
- 16:9 Format, wort-umbrochene Untertitel unten
"""
import os, sys, json, subprocess, re, shutil

SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = os.path.dirname(SRC_DIR)
sys.path.insert(0, SRC_DIR)

from imageio_ffmpeg import get_ffmpeg_exe
from core.compartier_downloader import fetch_pexels, fetch_pixabay

FFMPEG = get_ffmpeg_exe()
PROJECT = os.path.join(BASE_DIR, "themes", "echosoul")
BROLL_DIR = os.path.join(PROJECT, "broll")
AUDIO_DIR = os.path.join(PROJECT, "audio")
DATA_DIR = os.path.join(PROJECT, "data")
OUTPUT_DIR = os.path.join(PROJECT, "output")
INTRO_PATH = os.path.join(PROJECT, "intro", "echosoul_intro_text.mp4")

def load_config():
    with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
        return json.load(f)

def run_ff(cmd, timeout=3600):
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout)
        return p.returncode
    except subprocess.TimeoutExpired:
        print(f"\n⚠ WARNUNG: FFmpeg Timeout nach {timeout}s überschritten!")
        return 1

def get_duration(path):
    """Ermittelt die Dauer einer Mediendatei in Sekunden via MoviePy."""
    try:
        from moviepy.editor import AudioFileClip
        a = AudioFileClip(path)
        dur = a.duration
        a.close()
        return dur
    except:
        pass
    try:
        from moviepy.editor import VideoFileClip
        v = VideoFileClip(path)
        dur = v.duration
        v.close()
        return dur
    except:
        return 0

def shift_srt(srt_path, offset_seconds, output_path):
    """Verschiebt alle SRT-Zeitstempel um offset_seconds nach vorne."""
    with open(srt_path, "r", encoding="utf-8-sig") as f:
        content = f.read()
    
    def shift_ts(match):
        h, m, s, ms = int(match.group(1)), int(match.group(2)), int(match.group(3)), int(match.group(4))
        total = h * 3600 + m * 60 + s + ms / 1000 + offset_seconds
        nh = int(total // 3600)
        nm = int((total % 3600) // 60)
        ns = int(total % 60)
        nms = int((total % 1) * 1000)
        return f"{nh:02}:{nm:02}:{ns:02},{nms:03}"
    
    shifted = re.sub(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})', shift_ts, content)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(shifted)
    return output_path

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 1: Storyboard mit Such-Keywords laden
# ─────────────────────────────────────────────────────────────────────
print("=" * 60)
print("ECHOSOUL 5-MIN VIDEO PRODUKTION (v2)")
print("=" * 60)

config = load_config()
pexels_key = config["pexels_api_key"]
pixabay_key = config.get("pixabay_api_key", "")

# Overrides laden (= unsere Such-Keywords)
overrides_path = os.path.join(DATA_DIR, "storyboard_overrides.json")
with open(overrides_path, encoding="utf-8") as f:
    overrides = json.load(f)

# NEU: Separater File für Personality-Clips
pers_path = os.path.join(DATA_DIR, "personality_overrides.json")
pers_overrides = {}
if os.path.exists(pers_path):
    with open(pers_path, encoding="utf-8") as f:
        pers_overrides = json.load(f)

print(f"\n[1/6] Storyboard: {len(overrides)} Szenen mit Menschen-Keywords")

# Intro prüfen
intro_dur = 0.0
if os.path.exists(INTRO_PATH):
    intro_dur = get_duration(INTRO_PATH)
    print(f"  Intro: {INTRO_PATH} ({intro_dur:.1f}s) ✓")
else:
    print(f"  ⚠ Intro nicht gefunden: {INTRO_PATH}")

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 2: B-Roll herunterladen (Pexels → Pixabay Fallback)
# ─────────────────────────────────────────────────────────────────────
print(f"\n[2/6] B-Roll Download von Pexels + Pixabay...")

used_ids = set()
broll_files = []
for sid_str, query in sorted(overrides.items(), key=lambda x: int(x[0])):
    sid = int(sid_str)
    output_file = os.path.join(BROLL_DIR, f"scene_{sid:02d}.mp4")
    
    if os.path.exists(output_file) and os.path.getsize(output_file) > 100_000:
        print(f"  ✓ Szene {sid:02d}: Cache")
        broll_files.append(output_file)
        continue
    
    print(f"  → Szene {sid:02d}: '{query}'")
    
    # 1. AI Personality Override Check (Bervorzugt)
    pers_query = pers_overrides.get(sid_str)
    if pers_query and pers_query.startswith("ai:"):
        from core.personality_composite import create_personality_clip
        parts = pers_query.split(":")
        person = parts[1] if len(parts) > 1 else "unknown"
        bg_desc = parts[2] if len(parts) > 2 else "dramatic background"
        
        ok = create_personality_clip(person, bg_desc, output_file, duration=10, base_dir=BASE_DIR)
        if ok:
            print(f"  ✨ Szene {sid:02d}: AI-Composite erstellt ({person})")
            broll_files.append(output_file)
            continue

    # 2. Pexels
    ok = fetch_pexels(query, output_file, pexels_key, max_retries=2, timeout=30, used_ids=used_ids)
    
    # 3. Pixabay Fallback
    if not ok and pixabay_key:
        ok = fetch_pixabay(query, output_file, pixabay_key, max_retries=2, timeout=30, used_ids=used_ids)
    
    if ok:
        broll_files.append(output_file)
    else:
        print(f"  ✗ Szene {sid:02d}: NICHT GEFUNDEN")

print(f"\n  ✅ {len(broll_files)}/{len(overrides)} Clips heruntergeladen")

if len(broll_files) < 10:
    print("FEHLER: Zu wenige Clips!")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 3: Voiceover & SRT prüfen
# ─────────────────────────────────────────────────────────────────────
vo_path = os.path.join(AUDIO_DIR, "voiceover.mp3")
srt_path = os.path.join(AUDIO_DIR, "voiceover.srt")
music_path = os.path.join(AUDIO_DIR, "music.mp3")

print(f"\n[3/6] Audio prüfen...")
vo_dur = get_duration(vo_path)
print(f"  Voiceover: {vo_dur:.1f}s ({vo_dur/60:.1f} min)")
print(f"  SRT:       {'✓' if os.path.exists(srt_path) else '✗'} ({os.path.getsize(srt_path) if os.path.exists(srt_path) else 0} Bytes)")
print(f"  Musik:     {'✓' if os.path.exists(music_path) else '✗'}")

# SRT verschieben um Intro-Dauer
shifted_srt = os.path.join(AUDIO_DIR, "voiceover_shifted.srt")
if intro_dur > 0:
    shift_srt(srt_path, intro_dur, shifted_srt)
    print(f"  SRT um {intro_dur:.1f}s verschoben für Intro ✓")
else:
    shutil.copy2(srt_path, shifted_srt)

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 4: Intro vorbereiten (16:9, 1280x720)
# ─────────────────────────────────────────────────────────────────────
print(f"\n[4/6] Intro vorbereiten...")

tmp_dir = os.path.join(BROLL_DIR, "_tmp_final")
os.makedirs(tmp_dir, exist_ok=True)

intro_prepared = None
if intro_dur > 0:
    intro_prepared = os.path.join(tmp_dir, "intro.mp4")
    run_ff([
        FFMPEG, "-y", "-i", INTRO_PATH,
        "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
        "-r", "24", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "44100", "-ac", "1",
        intro_prepared
    ])
    if os.path.exists(intro_prepared):
        print(f"  Intro vorbereitet: {intro_dur:.1f}s ✓")
    else:
        intro_prepared = None
        print(f"  ⚠ Intro konnte nicht konvertiert werden")

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 5: Clips vorbereiten & zusammenfügen (FFmpeg)
# ─────────────────────────────────────────────────────────────────────
print(f"\n[5/6] Video-Montage (16:9, 1280x720)...")

# Proportionale Clip-Dauern berechnen
n_clips = len(broll_files)
clip_duration = vo_dur / n_clips  # Gleichmäßig verteilen

# Clips auf 1280x720 skalieren + trimmen
prepared = []
for i, clip_path in enumerate(broll_files):
    tmp_file = os.path.join(tmp_dir, f"clip_{i:02d}.mp4")
    if os.path.exists(tmp_file) and os.path.getsize(tmp_file) > 1000:
        prepared.append(tmp_file)
        continue
    
    rc = run_ff([
        FFMPEG, "-y", "-stream_loop", "-1", "-i", clip_path,
        "-t", f"{clip_duration:.3f}",
        "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
        "-r", "24", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-an",
        tmp_file
    ])
    if os.path.exists(tmp_file) and os.path.getsize(tmp_file) > 1000:
        prepared.append(tmp_file)
        print(f"  Clip {i+1:02d}/{n_clips}: {clip_duration:.1f}s ✓")
    else:
        print(f"  Clip {i+1:02d}/{n_clips}: FEHLER")

# Concat-Datei (Intro zuerst, dann Clips)
concat_file = os.path.join(tmp_dir, "concat.txt")
with open(concat_file, "w", encoding="utf-8") as f:
    if intro_prepared:
        f.write(f"file '{intro_prepared}'\n")
    for p in prepared:
        f.write(f"file '{p}'\n")

# Video zusammenfügen (ohne Audio für B-Roll, mit Audio für Intro)
video_only = os.path.join(tmp_dir, "video_only.mp4")
run_ff([
    FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_file,
    "-c:v", "copy", "-an", video_only
])

# Audio mixen (Intro-Audio + Voiceover nach Intro + Musik)
music_vol = config.get("video", {}).get("music_volume", 0.15)
total_duration = intro_dur + vo_dur
delay_ms = int(intro_dur * 1000)
temp_mixed = os.path.join(tmp_dir, "mixed.mp4")

if os.path.exists(music_path) and intro_prepared:
    # Intro-Audio + verzögertes VO + Musik
    run_ff([
        FFMPEG, "-y", "-i", video_only, "-i", INTRO_PATH, "-i", vo_path,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex",
        f"[1:a]aresample=44100,volume=1.0[intro_a];"
        f"[2:a]adelay={delay_ms}|{delay_ms},aresample=44100[vo];"
        f"[3:a]adelay={delay_ms}|{delay_ms},aresample=44100,volume={music_vol}[mu];"
        f"[intro_a][vo][mu]amix=inputs=3:duration=longest:dropout_transition=0[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{total_duration:.3f}",
        temp_mixed
    ])
elif os.path.exists(music_path):
    run_ff([
        FFMPEG, "-y", "-i", video_only, "-i", vo_path,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex",
        f"[1:a]aresample=44100[vo];"
        f"[2:a]aresample=44100,volume={music_vol}[mu];"
        f"[vo][mu]amix=inputs=2:duration=longest[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{vo_dur:.3f}",
        temp_mixed
    ])
else:
    run_ff([
        FFMPEG, "-y", "-i", video_only, "-i", vo_path,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac",
        "-t", f"{vo_dur:.3f}",
        temp_mixed
    ])

print(f"  Video+Audio gemischt ✓")

# ─────────────────────────────────────────────────────────────────────
# SCHRITT 6: Untertitel einbrennen (kleinere Schrift, Wortumbruch)
# ─────────────────────────────────────────────────────────────────────
print(f"\n[6/6] Untertitel einbrennen (Whisper SRT, mit Wortumbruch)...")

os.makedirs(OUTPUT_DIR, exist_ok=True)
final_output = os.path.join(OUTPUT_DIR, "echosoul_5min.mp4")

# SRT-Pfad für FFmpeg (Backslashes escapen)
srt_ffmpeg = shifted_srt.replace("\\", "/").replace(":", "\\:")

# WrapStyle=0 = Smart wrapping (automatischer Zeilenumbruch)
# MarginL/MarginR = Rand links/rechts damit Text nicht am Rand klebt
# FontSize=20 = kleiner, passt besser in 1280px
run_ff([
    FFMPEG, "-y", "-i", temp_mixed,
    "-vf", (
        f"subtitles='{srt_ffmpeg}'"
        ":force_style='FontSize=20,FontName=Arial,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,Outline=2,Shadow=1,"
        "Alignment=2,MarginV=25,MarginL=60,MarginR=60,WrapStyle=0'"
    ),
    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
    "-c:a", "copy",
    final_output
], timeout=3600)

if os.path.exists(final_output) and os.path.getsize(final_output) > 1_000_000:
    dur = get_duration(final_output)
    size_mb = os.path.getsize(final_output) / 1_000_000
    print(f"\n{'='*60}")
    print(f"✅ FERTIG: {final_output}")
    print(f"   Dauer:  {dur:.0f}s ({dur/60:.1f} min)")
    print(f"   Größe:  {size_mb:.1f} MB")
    print(f"   Intro:  {intro_dur:.1f}s")
    print(f"   Inhalt: {vo_dur:.1f}s")
    print(f"{'='*60}")
    
    # Aufräumen
    try: shutil.rmtree(tmp_dir)
    except: pass
else:
    print(f"\n❌ FEHLER: Video konnte nicht erstellt werden!")
    sys.exit(1)
