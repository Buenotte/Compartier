"""
compartier_master.py - VOLLAUTOMATION v3 (Production-Grade)
- Ohne Emojis für Windows Kompatibilität
"""
import os
import sys
import json
import asyncio
import logging
import argparse
import subprocess
import shutil
import signal
import re
import tempfile
from datetime import datetime

# UTF-8 Erzwingen für Windows Console
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SRC_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

import edge_tts
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = getattr(PIL.Image, 'LANCZOS', PIL.Image.BICUBIC)

from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeAudioClip, concatenate_audioclips

from core.compartier_orchestrator import generate_storyboard
from core.compartier_downloader import fetch_broll_assets
from audio.compartier_music import get_mood_music
from core.compartier_metadata import generate_youtube_metadata, save_metadata

def load_config():
    with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
        return json.load(f)

from imageio_ffmpeg import get_ffmpeg_exe
FFMPEG = get_ffmpeg_exe()
FFPROBE = FFMPEG.replace("ffmpeg", "ffprobe")
if not os.path.exists(FFPROBE):
    ff_dir = os.path.dirname(FFMPEG)
    FFPROBE = os.path.join(ff_dir, "ffprobe.exe")
    if not os.path.exists(FFPROBE): FFPROBE = None

def _run_ff(cmd, timeout=600):
    import signal
    import subprocess
    import os
    from imageio_ffmpeg import get_ffmpeg_exe
    
    # Pfad-Entdeckung direkt in der Funktion
    exe = get_ffmpeg_exe()
    if cmd[0].endswith("ffprobe") or cmd[0] == "ffprobe":
        exe = exe.replace("ffmpeg", "ffprobe")
        if not os.path.exists(exe):
            exe = os.path.join(os.path.dirname(get_ffmpeg_exe()), "ffprobe.exe")
    
    cmd[0] = exe
    
    old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        stdout, stderr = p.communicate(timeout=timeout)
        return p.returncode, stdout, stderr.decode('utf-8', errors='replace')
    except Exception as e: return -1, b'', str(e)
    finally: signal.signal(signal.SIGINT, old_handler)

def setup_project_logger(project_dir: str, project_name: str) -> logging.Logger:
    logs_dir = os.path.join(project_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    log_path = os.path.join(logs_dir, "run.log")
    logger = logging.getLogger(project_name)
    logger.setLevel(logging.INFO)
    logger.handlers = []
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger

def load_status(project_dir: str) -> dict:
    path = os.path.join(project_dir, "status.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_status(project_dir: str, step: str, done: bool = True):
    path = os.path.join(project_dir, "status.json")
    status = load_status(project_dir)
    status[step] = "done" if done else "failed"
    status["last_updated"] = datetime.now().isoformat()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)

def srt_time_to_seconds(srt_time):
    # 00:00:00,050
    h, m, s_ms = srt_time.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

def parse_srt_with_offset(srt_path, offset_seconds):
    subs = []
    if not os.path.exists(srt_path) or os.path.getsize(srt_path) < 10:
        return subs
    with open(srt_path, "r", encoding="utf-8-sig") as f:
        content = f.read().replace('\r\n', '\n')
    import re
    blocks = re.split(r'\n\n+', content.strip())
    for block in blocks:
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        if len(lines) >= 2:
            time_line = next((l for l in lines if " --> " in l), None)
            if time_line:
                time_match = re.search(r'(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)', time_line)
                if time_match:
                    start_s = srt_time_to_seconds(time_match.group(1)) + offset_seconds
                    end_s = srt_time_to_seconds(time_match.group(2)) + offset_seconds
                    idx = lines.index(time_line)
                    text = " ".join(lines[idx+1:])
                    if text:
                        subs.append({"start": start_s, "end": end_s, "text": text})
    return subs

async def generate_voiceover(text, output_path, config, log):
    """Generiert Voiceover, SRT und Wort-Timings via Edge-TTS."""
    voice = config.get("video", {}).get("voice", "ru-RU-DmitryNeural")
    rate = config.get("video", {}).get("rate", "-15%")
    pitch = config.get("video", {}).get("pitch", "+0Hz")
    srt_path = output_path.replace(".mp3", ".srt")
    words_path = output_path.replace(".mp3", ".words.json")
    sentences_path = output_path.replace(".mp3", ".sentences.json")

    # Cache Check
    if os.path.exists(output_path) and os.path.getsize(output_path) > 100 and os.path.exists(words_path) and os.path.exists(sentences_path):
        log.info(f"   [Cache] {os.path.basename(output_path)}")
        try:
            with open(sentences_path, "r", encoding="utf-8") as f:
                sentences_data = json.load(f)
            with open(words_path, "r", encoding="utf-8") as f:
                words_data = json.load(f)
            total_dur = sentences_data[-1]["start"] + sentences_data[-1]["duration"] if sentences_data else 0
            return {
                "duration": total_dur,
                "words": words_data,
                "sentences": sentences_data
            }
        except Exception as e:
            log.error(f"Cache Fehler: {e}")
        
    log.info(f"   Generiere Voiceover ({voice}) mit Wort-Timings...")
    import edge_tts
    
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    word_timings = []
    sentence_timings = []
    
    # Datei löschen falls vorhanden (für sauberes Append/Write)
    if os.path.exists(output_path): os.remove(output_path)
    
    with open(output_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "word_boundary"):
                word_timings.append({
                    "word": chunk["text"],
                    "start": chunk["offset"] / 10_000_000,
                    "duration": chunk["duration"] / 10_000_000
                })
            elif chunk["type"] == "SentenceBoundary":
                sentence_timings.append({
                    "text": chunk["text"],
                    "start": chunk["offset"] / 10_000_000,
                    "duration": chunk["duration"] / 10_000_000
                })

    # Gesamtdauer bestimmen
    total_block_duration = 0
    if word_timings:
        total_block_duration = word_timings[-1]["start"] + word_timings[-1]["duration"]
    elif sentence_timings:
        total_block_duration = sentence_timings[-1]["start"] + sentence_timings[-1]["duration"]

    if not word_timings and not sentence_timings:
        log.warning(f"   WARNUNG: Keine Timings erhalten für: {os.path.basename(output_path)}")
    else:
        log.info(f"   Timings erfasst ({len(word_timings)} W / {len(sentence_timings)} S).")

    # Wort-Timings speichern
    with open(words_path, "w", encoding="utf-8") as f:
        json.dump(word_timings, f, indent=2, ensure_ascii=False)
        
    # --- Sätze extrahieren ---
    sentences = []
    if sentence_timings:
        for s in sentence_timings:
            sentences.append({
                "text": s["text"],
                "start": round(s["start"], 3),
                "duration": round(s["duration"], 3)
            })
    elif word_timings:
        # Fallback: Falls keine Sätze erfasst wurden, nimm die gesamte Block-Dauer als einen Satz
        sentences.append({
            "text": text,
            "start": 0,
            "duration": round(total_block_duration, 3)
        })
        
    # --- BUGFIX: Wort-Timings schätzen falls leer ---
    if not word_timings and text:
        words = text.split()
        if sentences:
            # Verteile Wörter auf die Sätze
            word_idx = 0
            for s in sentences:
                s_words = s["text"].split()
                if not s_words: continue
                avg_dur = s["duration"] / len(s_words)
                for i, w in enumerate(s_words):
                    word_timings.append({
                        "word": w,
                        "start": round(s["start"] + (i * avg_dur), 3),
                        "duration": round(avg_dur, 3)
                    })
        else:
            # Ganz simpler Fallback: Gesamtdauer durch Wortanzahl
            avg_dur = total_block_duration / len(words) if words else 0
            for i, w in enumerate(words):
                word_timings.append({
                    "word": w,
                    "start": round(i * avg_dur, 3),
                    "duration": round(avg_dur, 3)
                })

    # Wort-Timings speichern
    with open(words_path, "w", encoding="utf-8") as f:
        json.dump(word_timings, f, indent=2, ensure_ascii=False)
    
    with open(sentences_path, "w", encoding="utf-8") as f:
        json.dump(sentences, f, indent=2, ensure_ascii=False)

    # SRT aus Wort-Timings generieren (ca. 6 Wörter pro Block)
    def format_ts(seconds):
        ms = int((seconds % 1) * 1000)
        s = int(seconds % 60)
        m = int((seconds // 60) % 60)
        h = int(seconds // 3600)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    srt_lines = []
    chunk_size = 6
    for i in range(0, len(word_timings), chunk_size):
        chunk = word_timings[i:i+chunk_size]
        start = chunk[0]["start"]
        end = chunk[-1]["start"] + chunk[-1]["duration"]
        sentence = " ".join([w["word"] for w in chunk])
        srt_lines.append(f"{(i//chunk_size)+1}\n{format_ts(start)} --> {format_ts(end)}\n{sentence}\n\n")
    
    with open(srt_path, "w", encoding="utf-8") as f:
        f.writelines(srt_lines)
    
    log.info(f"   Voiceover & Wort-Timings fertig: {output_path}")
    return {
        "duration": total_block_duration,
        "words": word_timings,
        "sentences": sentences
    }

def assemble_final_video(storyboard, broll_files, voiceover_path, music_path, logo_path, output_path, config, log):
    log.info("   Starte Montage (Zweistufiger Modus)...")
    height = config.get("video", {}).get("resolution_height", 720)
    width = 1280
    fps = config.get("video", {}).get("fps", 24)
    music_vol = config.get("music_volume", config.get("video", {}).get("music_volume", 0.15))
    
    # --- Intro-Logik entfernt ---
    intro_path = None

    # Voiceover-Dauer
    total_duration = 0.0
    if FFPROBE:
        rc, out, err = _run_ff([FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", voiceover_path])
        try: total_duration = float(out.decode().strip())
        except: pass
    
    if total_duration <= 0:
        # Fallback auf ffmpeg -i
        rc, out, err = _run_ff([FFMPEG, "-i", voiceover_path])
        match = re.search(r"Duration:\s(\d+):(\d+):(\d+\.\d+)", err)
        if match:
            h, m, s = match.groups()
            total_duration = int(h)*3600 + int(m)*60 + float(s)

    if total_duration <= 0: total_duration = 55.0 # Letzter Fallback
    log.info(f"   Haupt-Video Dauer: {total_duration:.1f}s")

    # Temp-Verzeichnis
    valid_path = None
    for group in broll_files:
        if isinstance(group, list) and group: valid_path = group[0]; break
        elif isinstance(group, str) and group: valid_path = group; break
    
    if not valid_path:
        p_dir = os.path.dirname(os.path.dirname(voiceover_path))
        tmp_dir = os.path.join(p_dir, "broll", "_tmp_render")
    else:
        tmp_dir = os.path.join(os.path.dirname(valid_path), "_tmp_render")
    os.makedirs(tmp_dir, exist_ok=True)
    
    # 1. B-Roll Clips vorbereiten
    prepared = []
    
    for i, file_obj in enumerate(broll_files):
        # Nutze die echte Dauer aus dem Storyboard (falls vorhanden), sonst Schätzung
        scene_total_dur = storyboard[i].get("duration") if storyboard and i < len(storyboard) and "duration" in storyboard[i] else 0
        
        if scene_total_dur <= 0:
            # Fallback: Wort-Zähl-Schätzung falls keine echte Dauer da ist
            word_counts = [ (storyboard[j].get("word_count", 1) if storyboard and j < len(storyboard) else 1) for j in range(len(broll_files)) ]
            total_words = sum(word_counts)
            scene_total_dur = (word_counts[i] / total_words) * total_duration

        sources = file_obj if isinstance(file_obj, list) else ([file_obj] if file_obj else [])
        
        if not sources:
            # Black screen fallback
            tmp_file = os.path.join(tmp_dir, f"clip_{i:02d}_none.mp4")
            _run_ff([
                "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s={width}x{height}:r={fps}", "-t", f"{scene_total_dur:.3f}",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", "-an", tmp_file
            ])
            if os.path.exists(tmp_file): prepared.append(tmp_file)
        else:
            # Alle Quellen dieser Szene verarbeiten
            # Check for duration weights in the override string (e.g. yt:ID:START:DUR or px:URL:DUR)
            weights = []
            raw_q = (storyboard[i].get("q") or "") if storyboard and i < len(storyboard) else ""
            q_parts = [q.strip() for q in raw_q.split(",")] if raw_q else []
            
            for s_idx in range(len(sources)):
                d = 0
                if s_idx < len(q_parts):
                    qp = q_parts[s_idx]
                    p = qp.split(":")
                    if qp.startswith("yt:") and len(p) >= 4:
                        try: d = float(p[3])
                        except: pass
                    elif (qp.startswith("px:") or qp.startswith("pb:")) and len(p) >= 3:
                        try: d = float(p[2])
                        except: pass
                weights.append(d if d > 0 else 1.0)
            
            total_weight = sum(weights)
            
            for s_idx, source in enumerate(sources):
                sub_dur = (weights[s_idx] / total_weight) * scene_total_dur
                tmp_file = os.path.join(tmp_dir, f"clip_{i:02d}_{s_idx:02d}.mp4")
                
                # Kinohafte Übergänge (Dip to Black)
                fade_dur = 0.40
                in_dur = fade_dur
                out_dur = fade_dur
                
                # Spezialfall: Erste Szene bekommt ein langes "Erscheinen" (1.0s)
                if i == 0 and s_idx == 0:
                    in_dur = 1.0
                
                fade_filter = ""
                if sub_dur > (in_dur + out_dur):
                    fade_filter = f",fade=t=in:st=0:d={in_dur:.2f},fade=t=out:st={sub_dur-out_dur:.3f}:d={out_dur:.2f}"
                
                _run_ff([
                    "ffmpeg", "-y", "-stream_loop", "-1", "-i", source, "-t", f"{sub_dur:.3f}",
                    "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,format=yuv420p{fade_filter}",
                    "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", "-an", tmp_file
                ])
                if os.path.exists(tmp_file): prepared.append(tmp_file)

    # 2. Main Video rendern
    concat_file = os.path.join(tmp_dir, "concat.txt")
    with open(concat_file, "w") as f:
        for p in prepared: f.write(f"file '{p.replace('\\', '/')}'\n")
    
    video_broll = os.path.join(tmp_dir, "video_broll.mp4")
    _run_ff(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c:v", "copy", "-an", video_broll])

    # Finaler Mix (B-Roll + VO + Musik + Logo)
    main_video = os.path.join(tmp_dir, "main_video_render.mp4")
    logo_path = config.get("video", {}).get("logo_path")
    
    inputs = ["ffmpeg", "-y", "-i", video_broll, "-i", voiceover_path]
    filter_parts = [
        "[1:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=1.5[vo]"
    ]
    a_inputs = ["[vo]"]
    v_out = "[0:v]"

    if music_path and os.path.exists(music_path):
        inputs.extend(["-stream_loop", "-1", "-i", music_path])
        filter_parts.append(f"[2:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume={music_vol}[mu]")
        a_inputs.append("[mu]")
    
    if logo_path and os.path.exists(logo_path):
        inputs.extend(["-loop", "1", "-i", logo_path])
        idx = inputs.count("-i") - 1
        filter_parts.append(f"[{idx}:v]scale=-1:150[logo_sc];[0:v][logo_sc]overlay=20:20:shortest=1[v_logo]")
        v_out = "[v_logo]"

    # Subtitles
    no_subs = config.get("video", {}).get("no_subs", False)
    srt_path = os.path.join(os.path.dirname(voiceover_path), "final_video.srt")
    if not no_subs and os.path.exists(srt_path):
        # FFmpeg windows path escaping for subtitles filter
        esc_srt = srt_path.replace("\\", "/").replace(":", "\\:")
        filter_parts.append(f"{v_out}subtitles='{esc_srt}':force_style='Alignment=2,FontSize=16,PrimaryColour=&H00FFFF,OutlineColour=&H000000,BorderStyle=3'[v_subs]")
        v_out = "[v_subs]"

    filter_parts.append(f"{''.join(a_inputs)}amix=inputs={len(a_inputs)}:duration=first:dropout_transition=0[aout]")
    
    _run_ff(inputs + ["-filter_complex", ";".join(filter_parts), "-map", v_out, "-map", "[aout]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-c:a", "aac", "-b:a", "192k", main_video])

    if os.path.exists(main_video):
        shutil.copy(main_video, output_path)

    return True

    return True

async def run_single_project(script_path, config, args):
    project_name = os.path.splitext(os.path.basename(script_path))[0]
    projects_base = os.path.join(BASE_DIR, config.get("paths", {}).get("projects", "projects"))
    project_dir = os.path.join(projects_base, project_name)
    p_audio = os.path.join(project_dir, "audio")
    p_broll = os.path.join(project_dir, "broll")
    p_downloads = os.path.join(project_dir, "downloads")
    p_intro = os.path.join(project_dir, "intro")
    p_data = os.path.join(project_dir, "data")
    p_music = os.path.join(project_dir, "music")
    p_output = os.path.join(project_dir, "output")
    p_logs = os.path.join(project_dir, "logs")
    p_tests = os.path.join(project_dir, "tests")
    p_scripts = os.path.join(project_dir, "scripts")
    p_logo = os.path.join(project_dir, "logo")
    for d in [p_audio, p_broll, p_downloads, p_intro, p_data, p_music, p_output, p_logs, p_tests, p_scripts, p_logo]: 
        os.makedirs(d, exist_ok=True)

    log = setup_project_logger(project_dir, project_name)
    log.info("-" * 60)
    log.info(f"PROJEKT: {project_name.upper()}")
    log.info("-" * 60)

    status = load_status(project_dir)
    if args.force: status = {}
    with open(script_path, encoding="utf-8") as f: script_text = f.read()

    # Projekt-spezifische Config laden (projects/projektname/config.json)
    project_config_path = os.path.join(project_dir, "config.json")
    # Fallback: auch in data/ suchen
    if not os.path.exists(project_config_path):
        project_config_path = os.path.splitext(script_path)[0] + ".json"
    if os.path.exists(project_config_path):
        with open(project_config_path, encoding="utf-8") as f:
            project_overrides = json.load(f)
        log.info(f"   Projekt-Config geladen: {project_config_path}")
        # Deep merge: Projekt ueberschreibt globale Config
        for key, val in project_overrides.items():
            if isinstance(val, dict) and isinstance(config.get(key), dict):
                config[key] = {**config[key], **val}
            else:
                config[key] = val

    # --- Automatisierte Logo-Suche ---
    logo_files = [f for f in os.listdir(p_logo) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    if logo_files:
        # Nimm das erste gefundene Bild
        config.setdefault("video", {})["logo_path"] = os.path.join(p_logo, logo_files[0])
        log.info(f"   Logo erkannt: {logo_files[0]}")
    else:
        log.warning(f"   [!] ACHTUNG: Kein Logo in {p_logo} gefunden. Montage erfolgt ohne Wasserzeichen.")

    # 1. Storyboard
    storyboard_path = os.path.join(p_data, "storyboard.json")
    overrides_path = os.path.join(p_data, "storyboard_overrides.json")

    # WICHTIG: Immer eine leere Overrides-Datei erstellen, falls sie fehlt (fuer manuelle Edits)
    if not os.path.exists(overrides_path):
        with open(overrides_path, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)
    
    if os.path.exists(storyboard_path) and not args.force:
        log.info("   [1/6] Storyboard (bestehende Datei wird verwendet)")
        with open(storyboard_path, encoding="utf-8") as f: storyboard = json.load(f)
    elif args.no_ai or config.get("no_ai", False):
        log.info("   [1/6] Storyboard (LOKAL - keine KI verwendet)")
        import re
        paragraphs = [p.strip() for p in re.split(r'\n+', script_text.strip()) if p.strip()]
        storyboard = []
        for i, p in enumerate(paragraphs):
            storyboard.append({
                "scene_id": i + 1,
                "t": p,
                "q": "", 
                "m": "dramatic",
                "word_count": len(p.split())
            })
        with open(storyboard_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2, ensure_ascii=False)
    else:
        log.info("   [1/6] Gemini Storyboard Analyse...")
        storyboard = generate_storyboard(
            script_text, config["gemini_api_key"],
            num_scenes=config.get("video", {}).get("num_scenes", 40),
            prompt_context=config.get("prompt_context", ""),
            overrides_path=overrides_path
        )
        if not storyboard: return False
        with open(storyboard_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2, ensure_ascii=False)
        save_status(project_dir, "storyboard")

    # WICHTIG: Overrides IMMER einmischen, damit manuelle Auswahl (z.B. YouTube Clips) Vorrang hat
    if os.path.exists(overrides_path):
        log.info("   [1/6] Mische manuelle Overrides ein...")
        with open(overrides_path, encoding="utf-8") as f: overrides = json.load(f)
        for scene in storyboard:
            sid = str(scene.get("scene_id") or scene.get("segment_id", 0))
            if sid in overrides:
                scene["q"] = overrides[sid]
    
    # 2. Voiceover
    vo_path = os.path.join(p_audio, "voiceover.mp3")
    timings_summary_path = os.path.join(p_data, "project_timings.json")
    all_timings = []

    log.info("   [2/6] Verarbeite Voiceover-Timings...")
    total_project_duration = 0
    
    if os.path.exists(vo_path) and not args.force:
        log.info("   [2/6] Voiceover (Manuell bereitgestellt: voiceover.mp3)")
    else:
        scene_paths = []
        for scene in storyboard:
            sid = scene.get("scene_id") or scene.get("segment_id", 0)
            scene_vo_path = os.path.join(p_audio, f"scene_{sid:02d}.mp3")
            scene_text = scene.get("t") or scene.get("text")
            
            # Generiere oder lade aus Cache/Lokal
            t_data = None
            if os.path.exists(scene_vo_path) and os.path.exists(scene_vo_path.replace(".mp3", ".words.json")) and not args.force:
                log.info(f"   [Cache] scene_{sid:02d}.mp3")
                try:
                    with open(scene_vo_path.replace(".mp3", ".words.json"), "r", encoding="utf-8") as f: words = json.load(f)
                    with open(scene_vo_path.replace(".mp3", ".sentences.json"), "r", encoding="utf-8") as f: sents = json.load(f)
                    dur = 0
                    if words: dur = words[-1]["start"] + words[-1]["duration"]
                    t_data = {"duration": dur, "words": words, "sentences": sents}
                except: pass
            
            if not t_data:
                t_data = await generate_voiceover(scene_text, scene_vo_path, config, log)
            
            if t_data:
                scene_paths.append(scene_vo_path)
                # Timings sammeln und Zeitstempel anpassen
                scene_words = []
                for w in t_data["words"]:
                    w_copy = w.copy()
                    w_copy["start"] += total_project_duration
                    scene_words.append(w_copy)
                
                scene["duration"] = round(t_data["duration"], 3)
                all_timings.append({
                    "id": sid,
                    "text": scene_text,
                    "duration": round(t_data["duration"], 3),
                    "start_time": round(total_project_duration, 3)
                })
                total_project_duration += t_data["duration"]
        
        # Gesamt-Voiceover erstellen falls nötig
        if scene_paths and (not os.path.exists(vo_path) or args.force):
            concat_list = os.path.join(p_audio, "concat_vo.txt")
            with open(concat_list, "w", encoding="utf-8") as f:
                for sp in scene_paths: f.write(f"file '{os.path.basename(sp)}'\n")
            _run_ff(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", vo_path])

    # --- SRT Merger ---
    final_srt_path = os.path.join(p_audio, "final_video.srt")
    if not os.path.exists(final_srt_path) or args.force:
        log.info("   [2.5/6] Kombiniere Untertitel (SRT)...")
        current_offset = 0.0
        combined_content = ""
        block_idx = 1
        
        for scene in storyboard:
            sid = scene.get("scene_id") or scene.get("segment_id", 0)
            scene_vo_path = os.path.join(p_audio, f"scene_{sid:02d}.mp3")
            scene_srt_path = scene_vo_path.replace(".mp3", ".srt")
            
            scene_dur = 0
            if os.path.exists(scene_vo_path):
                rc, out, err = _run_ff(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", scene_vo_path])
                try: scene_dur = float(out.decode().strip())
                except: pass
            
            if os.path.exists(scene_srt_path):
                with open(scene_srt_path, "r", encoding="utf-8-sig") as f:
                    content = f.read()
                
                import re
                def shift_time(match):
                    t1 = srt_time_to_seconds(match.group(1)) + current_offset
                    t2 = srt_time_to_seconds(match.group(2)) + current_offset
                    def to_srt(s):
                        h = int(s // 3600); m = int((s % 3600) // 60); sec = int(s % 60); ms = int((s % 1) * 1000)
                        return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
                    return f"{to_srt(t1)} --> {to_srt(t2)}"

                new_content = re.sub(r'(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)', shift_time, content)
                for line in new_content.strip().split('\n'):
                    if line.isdigit():
                        combined_content += f"{block_idx}\n"
                        block_idx += 1
                    else: combined_content += f"{line}\n"
                combined_content += "\n"
            current_offset += scene_dur
        
        with open(final_srt_path, "w", encoding="utf-8") as f:
            f.write(combined_content.strip())

    # Zentrale Timing-Datei speichern
    project_timings = {
        "project": project_name,
        "total_duration": round(total_project_duration, 3),
        "blocks": all_timings
    }
    with open(timings_summary_path, "w", encoding="utf-8") as f:
        json.dump(project_timings, f, indent=2, ensure_ascii=False)
    
    log.info(f"   Zentrale Timings gespeichert: {timings_summary_path}")

    # --- BUGFIX: Kombiniere Szenen-Voiceovers zu einer Hauptdatei für die Montage ---
    import subprocess
    from imageio_ffmpeg import get_ffmpeg_exe
    FFMPEG = get_ffmpeg_exe()
    
    concat_list_path = os.path.join(p_audio, "concat_list.txt")
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for scene in storyboard:
            sid = scene.get("scene_id") or scene.get("segment_id", 0)
            f.write(f"file 'scene_{sid:02d}.mp3'\n")
    
    # vo_path ist in run_single_project definiert als voiceover.mp3
    subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_list_path, "-c", "copy", vo_path], check=True, capture_output=True, cwd=p_audio)
    try: os.remove(concat_list_path)
    except: pass
    
    save_status(project_dir, "voiceover")

    # 3. Musik (STRENGER SCHUTZ: Existierende Dateien werden NIEMALS überschrieben)
    music_vol = config.get("music_volume", config.get("video", {}).get("music_volume", 0.15))
    music_path = os.path.join(p_music, "music.mp3")
    
    # Prüfe ob ÜBERHAUPT eine Datei im Musik-Ordner liegt (unabhängig vom Namen)
    existing_music = [f for f in os.listdir(p_music) if os.path.isfile(os.path.join(p_music, f))]
    
    if music_vol <= 0:
        log.info("   [3/6] Musik übersprungen (Volume: 0.0)")
        music_path = None
    elif existing_music:
        # Nimm die vorhandene Datei (bevorzuge music.mp3)
        if "music.mp3" in existing_music:
            music_path = os.path.join(p_music, "music.mp3")
        else:
            music_path = os.path.join(p_music, existing_music[0])
        log.info(f"   [3/6] Musik (Manuell bereitgestellt: {os.path.basename(music_path)})")
    else:
        log.info("   [3/6] Musik-Download...")
        get_mood_music(script_text, config["gemini_api_key"], music_path, config=config, project_dir=project_dir)
        save_status(project_dir, "music")

    # 4. B-Roll (Immer prüfen, damit Overrides übernommen werden)
    log.info("   [4/6] B-Roll Assets werden geprüft...")
    broll_files = fetch_broll_assets(storyboard, config["pexels_api_key"], pixabay_key=config.get("pixabay_api_key"), download_dir=p_broll, config=config, theme_downloads_dir=p_downloads, force=args.force, log=log)
    save_status(project_dir, "broll")

    # 5. Metadata (optional – darf Pipeline nicht blockieren)
    if status.get("metadata") == "done":
        log.info("   [5/6] YouTube-Metadaten (Cache)")
    else:
        log.info("   [5/6] YouTube-Metadaten...")
        try:
            metadata_dict = generate_youtube_metadata(script_text, config["gemini_api_key"], project_dir=project_dir)
            save_metadata(metadata_dict, project_dir)
            save_status(project_dir, "metadata")
        except BaseException as e:
            log.warning(f"   [5/6] Metadaten-Fehler (uebersprungen): {e}")
            save_status(project_dir, "metadata", done=False)

    # 6. Montage
    out_dir = os.path.join(project_dir, "output")
    os.makedirs(out_dir, exist_ok=True)
    final_out = os.path.join(out_dir, f"{project_name}.mp4")
    if status.get("render") == "done" and os.path.exists(final_out) and not args.force:
        log.info(f"   [6/6] Video bereits vorhanden")
    else:
        log.info("   [6/6] Montage...")
        # Montage in separatem Prozess (asyncio SIGINT-Problem auf Windows umgehen)
        import sys, json as _json
        storyboard_tmp = os.path.join(project_dir, "_storyboard_tmp.json")
        with open(storyboard_tmp, "w") as f:
            _json.dump({"broll": broll_files, "vo": vo_path, "music": music_path,
                        "out": final_out, "config": config, "storyboard": storyboard}, f)
        import signal
        old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
        r = subprocess.run([
            sys.executable, "-c",
            f"import json, sys; sys.path.insert(0,'src'); "
            f"from compartier_master import assemble_final_video; "
            f"import logging; log=logging.getLogger('render'); log.addHandler(logging.StreamHandler()); log.setLevel(logging.INFO); "
            f"d=json.load(open(r'{storyboard_tmp}')); "
            f"ok=assemble_final_video(storyboard=d['storyboard'], broll_files=d['broll'], voiceover_path=d['vo'], music_path=d['music'], logo_path=d['config'].get('video',dict()).get('logo_path'), output_path=d['out'], config=d['config'], log=log); "
            f"sys.exit(0 if ok else 1)"
        ], timeout=3600, cwd=BASE_DIR, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        signal.signal(signal.SIGINT, old_handler)
        try: os.remove(storyboard_tmp)
        except: pass
        if r.returncode == 0 and os.path.exists(final_out) and os.path.getsize(final_out) > 100_000:
            save_status(project_dir, "render")
        else:
            log.error(f"   Montage fehlgeschlagen (exit={r.returncode})")
            return False

    log.info(f"DONE: {final_out}\n")
    return True

def clean_project(project_name, config, log):
    projects_base = os.path.join(BASE_DIR, config.get("paths", {}).get("projects", "projects"))
    project_dir = os.path.join(projects_base, project_name)
    
    if not os.path.isdir(project_dir):
        log.error(f"Projekt '{project_name}' nicht gefunden unter {project_dir}")
        return

    log.info(f"Starte Bereinigung für Projekt: {project_name}")
    
    # 1. L\u00f6sche generierte Projekt-Artefakte (ABER config.json behalten!)
    config_file = os.path.join(project_dir, "config.json")
    config_backup = None
    if os.path.exists(config_file):
        with open(config_file, encoding="utf-8") as f:
            config_backup = f.read()
    try:
        shutil.rmtree(project_dir)
        log.info(f"   - Projektordner gel\u00f6scht: {project_dir}")
    except OSError as e:
        log.error(f"   - Fehler beim L\u00f6schen des Projektordners: {e}")
    # config.json wiederherstellen
    if config_backup:
        os.makedirs(project_dir, exist_ok=True)
        with open(config_file, "w", encoding="utf-8") as f:
            f.write(config_backup)
        log.info(f"   - config.json beibehalten")

    # 2. Lösche den Output-Unterordner des Projekts
    output_dir = os.path.join(project_dir, "output")
    if os.path.isdir(output_dir):
        try:
            shutil.rmtree(output_dir)
            log.info(f"   - Output-Ordner gelöscht: {output_dir}")
        except OSError as e:
            log.error(f"   - Fehler beim Löschen des Output-Ordners: {e}")
    else:
        log.info(f"   - Kein Output-Ordner zum Löschen gefunden.")
        
    log.info(f"Bereinigung für '{project_name}' abgeschlossen.")


async def run_batch(args):
    config = load_config()
    
    if args.clean:
        log = setup_project_logger(BASE_DIR, "cleanup")
        project_name_to_clean = os.path.splitext(os.path.basename(args.clean))[0]
        clean_project(project_name_to_clean, config, log)
        return

    data_dir = os.path.join(BASE_DIR, config.get("paths", {}).get("data", "data"))
    scripts = [args.script] if args.script else [os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith(".txt")]
    if not scripts: return
    print(f"\nCOMPARTIER AI VIDEO BOT v3 ({len(scripts)} Skripte)\n")
    for script in scripts:
        try: await run_single_project(script, config, args)
        except Exception as e: print(f"ERROR: {e}")

def parse_args():
    p = argparse.ArgumentParser(description="Compartier AI Video Bot v3")
    p.add_argument("--script", help="Einzelnes Skript (Standard: alle in data/)")
    p.add_argument("--force", action="store_true", help="Cache ignorieren und alles neu generieren")
    p.add_argument("--no-ai", action="store_true", help="KI fuer Storyboard ueberspringen und Absaetze direkt als Szenen nutzen")
    p.add_argument("--clean", help="Bereinigt alle generierten Dateien für ein bestimmtes Projekt (Skriptname angeben, z.B. 'irankreig.txt')")
    return p.parse_args()

if __name__ == "__main__":
    import signal
    # Windows asyncio SIGINT-Handler deaktivieren (unterbricht subprocess-Calls)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    loop = asyncio.new_event_loop()
    loop.run_until_complete(run_batch(parse_args()))
    loop.close()
