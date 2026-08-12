def assemble_final_video(broll_files, voiceover_path, music_path, output_path, config, log, storyboard=None):
    """FFmpeg-basierte Montage - Zweistufig: 1. Main Render, 2. Intro Prepend."""
    log.info("   Starte Montage (Zweistufiger Modus)...")
    import subprocess, tempfile, shutil, signal, os
    from imageio_ffmpeg import get_ffmpeg_exe
    FFMPEG = get_ffmpeg_exe()
    FFPROBE = FFMPEG.replace("ffmpeg-", "ffprobe-") if "ffprobe" not in FFMPEG else FFMPEG
    if not os.path.exists(FFPROBE): FFPROBE = None

    def _run_ff(cmd, timeout=600):
        old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            stdout, stderr = p.communicate(timeout=timeout)
            return p.returncode, stdout, stderr.decode('utf-8', errors='replace')
        except Exception as e: return -1, b'', str(e)
        finally: signal.signal(signal.SIGINT, old_handler)

    height = config.get("video", {}).get("resolution_height", 720)
    width = 1280
    fps = config.get("video", {}).get("fps", 24)
    music_vol = config.get("music_volume", config.get("video", {}).get("music_volume", 0.15))
    
    # Intro-Pfad ermitteln
    project_dir = os.path.dirname(os.path.dirname(output_path))
    p_intro = os.path.join(project_dir, "intro")
    intro_path = None
    if os.path.exists(p_intro):
        intro_files = [f for f in os.listdir(p_intro) if f.lower().endswith(('.mp4', '.mov', '.mkv'))]
        if intro_files:
            intro_path = os.path.join(p_intro, intro_files[0])
            log.info(f"   Intro-Video vorgemerkt: {intro_files[0]}")

    # Voiceover-Dauer
    total_duration = 0.0
    if FFPROBE:
        rc, out, err = _run_ff([FFPROBE, "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", voiceover_path])
        try: total_duration = float(out.decode().strip())
        except: total_duration = 60.0
    log.info(f"   Haupt-Video Dauer: {total_duration:.1f}s")

    # Temp-Verzeichnis
    first_file = broll_files[0][0] if isinstance(broll_files[0], list) else broll_files[0]
    tmp_dir = os.path.join(os.path.dirname(first_file), "_tmp_render")
    os.makedirs(tmp_dir, exist_ok=True)
    
    # 1. B-Roll Clips vorbereiten
    prepared = []
    word_counts = [ (storyboard[i].get("word_count", 1) if storyboard and i < len(storyboard) else 1) for i in range(len(broll_files)) ]
    total_words = sum(word_counts)
    clip_durations = [(wc / total_words) * total_duration for wc in word_counts]

    for i, file_obj in enumerate(broll_files):
        cd = clip_durations[i]
        tmp_file = os.path.join(tmp_dir, f"clip_{i:02d}.mp4")
        source = file_obj[0] if isinstance(file_obj, list) else file_obj
        _run_ff([
            FFMPEG, "-y", "-stream_loop", "-1", "-i", source, "-t", f"{cd:.3f}",
            "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,format=yuv420p",
            "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", "-an", tmp_file
        ])
        if os.path.exists(tmp_file): prepared.append(tmp_file)

    # 2. Main Video ohne Intro rendern (Time 0)
    concat_file = os.path.join(tmp_dir, "concat.txt")
    with open(concat_file, "w") as f:
        for p in prepared: f.write(f"file '{p.replace('\\', '/')}'\n")
    
    video_broll = os.path.join(tmp_dir, "video_broll.mp4")
    _run_ff([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c:v", "copy", "-an", video_broll])

    # Finaler Mix (B-Roll + VO + Musik + Logo)
    main_video = os.path.join(tmp_dir, "main_video_render.mp4")
    logo_path = config.get("video", {}).get("logo_path")
    
    inputs = [FFMPEG, "-y", "-i", video_broll, "-i", voiceover_path]
    filter_parts = [
        "[1:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=1.5[vo]"
    ]
    a_inputs = ["[vo]"]
    v_out = "0:v"

    if music_path and os.path.exists(music_path):
        inputs.extend(["-stream_loop", "-1", "-i", music_path])
        filter_parts.append("[2:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=0.15[mu]")
        a_inputs.append("[mu]")
    
    if logo_path and os.path.exists(logo_path):
        inputs.extend(["-i", logo_path])
        idx = inputs.count("-i") - 1
        filter_parts.append(f"[{idx}:v]scale=-1:150[logo_sc];[0:v][logo_sc]overlay=20:20[v_logo]")
        v_out = "[v_logo]"

    filter_parts.append(f"{''.join(a_inputs)}amix=inputs={len(a_inputs)}:duration=first:dropout_transition=0[aout]")
    
    _run_ff(inputs + ["-filter_complex", ";".join(filter_parts), "-map", v_out, "-map", "[aout]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-c:a", "aac", "-b:a", "192k", main_video])

    # 3. ZWEITE STUFE: Intro davorhängen
    if intro_path and os.path.exists(main_video):
        log.info("   Stufe 2: Intro voranstellen...")
        final_file = os.path.join(tmp_dir, "final_complete.mp4")
        _run_ff([
            FFMPEG, "-y", "-i", intro_path, "-i", main_video,
            "-filter_complex", 
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,format=yuv420p[v0];" +
            f"[1:v]setsar=1,format=yuv420p[v1];" +
            "[0:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[a0];" +
            "[1:a]aresample=44100,aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo[a1];" +
            "[v0][a0][v1][a1]concat=n=2:v=1:a=1[vout][aout]",
            "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-c:a", "aac", "-b:a", "192k", final_file
        ])
        if os.path.exists(final_file):
            shutil.copy(final_file, output_path)
            log.info("   Intro erfolgreich vorangestellt.")
        else:
            shutil.copy(main_video, output_path)
            log.warning("   Intro-Zusammenführung fehlgeschlagen, nutze Haupt-Video.")
    else:
        shutil.copy(main_video, output_path)

    return True
