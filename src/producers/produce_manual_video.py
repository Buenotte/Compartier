import os
import sys
import json
import asyncio
import logging
import argparse

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SRC_DIR))
CORE_DIR = os.path.join(BASE_DIR, "src", "core")
AUDIO_DIR = os.path.join(BASE_DIR, "src", "audio")
if os.path.join(BASE_DIR, "src") not in sys.path:
    sys.path.insert(0, os.path.join(BASE_DIR, "src"))
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)
if AUDIO_DIR not in sys.path:
    sys.path.insert(0, AUDIO_DIR)

from compartier_master import load_config, setup_project_logger, load_status, save_status, generate_voiceover, assemble_final_video
from compartier_orchestrator import split_text_into_segments
from compartier_downloader import fetch_broll_assets, fetch_pexels, fetch_pixabay, _download_youtube_clip

async def run_manual_project(script_path, config, args):
    project_name = os.path.splitext(os.path.basename(script_path))[0]
    projects_base = os.path.join(BASE_DIR, config.get("paths", {}).get("projects", "projects"))
    project_dir = os.path.join(projects_base, project_name)
    p_audio = os.path.join(project_dir, "audio")
    p_broll = os.path.join(project_dir, "broll")
    p_data = os.path.join(project_dir, "data")
    for d in [project_dir, p_audio, p_broll, p_data]: os.makedirs(d, exist_ok=True)

    log = setup_project_logger(project_dir, project_name)
    log.info("-" * 60)
    log.info(f"PROJEKT (MANUELL): {project_name.upper()}")
    log.info("-" * 60)

    status = load_status(project_dir)
    if args.force: status = {}
    with open(script_path, encoding="utf-8") as f: script_text = f.read()

    # Load project config overriding global
    project_config_path = os.path.join(project_dir, "config.json")
    if os.path.exists(project_config_path):
        with open(project_config_path, "r", encoding="utf-8") as f:
            project_overrides = json.load(f)
        for key, val in project_overrides.items():
            if isinstance(val, dict) and isinstance(config.get(key), dict):
                config[key] = {**config.get(key, {}), **val}
            else:
                config[key] = val

    # 1. Dummy Storyboard
    storyboard_path = os.path.join(project_dir, "storyboard.json")
    if os.path.exists(storyboard_path) and not args.force:
        log.info("   [1/5] Storyboard (Cache)")
        with open(storyboard_path, encoding="utf-8") as f: storyboard = json.load(f)
    else:
        log.info("   [1/5] Erstelle leeres Storyboard für manuelle Zuweisung...")
        num_scenes = config.get("video", {}).get("num_scenes", 40)
        segments = split_text_into_segments(script_text, num_scenes)
        storyboard = []
        for s in segments:
            storyboard.append({
                "segment_id": s["segment_id"],
                "text": s["text"],
                "word_count": s["word_count"],
                "keywords": []
            })
        with open(storyboard_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, indent=2, ensure_ascii=False)
        save_status(project_dir, "storyboard")

    # 2. Voiceover
    vo_path = os.path.join(p_audio, "voiceover.mp3")
    timings_summary_path = os.path.join(p_data, "project_timings.json")
    all_timings = []
    total_project_duration = 0

    if status.get("voiceover") == "done" and os.path.exists(vo_path) and not args.force:
        log.info("   [2/5] Voiceover (Cache)")
        if os.path.exists(timings_summary_path):
            try:
                with open(timings_summary_path, "r", encoding="utf-8") as f:
                    timings_data = json.load(f)
                id_to_dur = { t["id"]: t["duration"] for t in timings_data.get("blocks", []) }
                for scene in storyboard:
                    sid = scene.get("segment_id")
                    if sid in id_to_dur:
                        scene["duration"] = id_to_dur[sid]
            except Exception as e:
                log.warning(f"Konnte project_timings.json nicht laden: {e}")
    else:
        log.info("   [2/5] Generiere Voiceover pro Szene...")
        scene_paths = []
        for scene in storyboard:
            sid = scene.get("segment_id")
            scene_vo_path = os.path.join(p_audio, f"scene_{int(sid):02d}.mp3")
            scene_text = scene.get("text")
            
            t_data = await generate_voiceover(scene_text, scene_vo_path, config, log)
            
            if t_data:
                scene_paths.append(scene_vo_path)
                scene["duration"] = round(t_data["duration"], 3)
                all_timings.append({
                    "id": sid,
                    "text": scene_text,
                    "duration": round(t_data["duration"], 3),
                    "start_time": round(total_project_duration, 3)
                })
                total_project_duration += t_data["duration"]
        
        # Merge to main voiceover.mp3
        if scene_paths:
            import subprocess
            from imageio_ffmpeg import get_ffmpeg_exe
            ffmpeg_exe = get_ffmpeg_exe()
            concat_list = os.path.join(p_audio, "concat_vo.txt")
            with open(concat_list, "w", encoding="utf-8") as f:
                for sp in scene_paths:
                    f.write(f"file '{os.path.basename(sp)}'\n")
            subprocess.run([ffmpeg_exe, "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", vo_path], 
                           check=True, capture_output=True, cwd=p_audio)
            try: os.remove(concat_list)
            except: pass
            
        # Save central timings
        project_timings = {
            "project": project_name,
            "total_duration": round(total_project_duration, 3),
            "blocks": all_timings
        }
        with open(timings_summary_path, "w", encoding="utf-8") as f:
            json.dump(project_timings, f, indent=2, ensure_ascii=False)
            
        save_status(project_dir, "voiceover")

    # 3. Musik (Automatisch episches/cinematisches Lied runterladen ohne Gemini)
    music_path = config.get("music_path") or config.get("video", {}).get("music_path")
    music_downloaded = False


    # 4. B-Roll Herunterladen (für die im Browser zugewiesenen Videos)
    overrides_path = os.path.join(p_data, "storyboard_overrides.json")
    broll_files = []
    
    # We will build a "flat" storyboard where each assigned video gets its own proportional word_count
    flat_storyboard = []
    
    if os.path.exists(overrides_path):
        with open(overrides_path, "r", encoding="utf-8") as f:
            overrides = json.load(f)
        if overrides:
            assigned_count = len([k for k, v in overrides.items() if str(v).strip()])
            if assigned_count < len(storyboard):
                log.warning(f"   [4/5] ACHTUNG: Nur {assigned_count} von {len(storyboard)} Szenen wurden im Browser zugewiesen!")
                log.warning("          Das Video wird unvollstaendig sein. Bitte manuell im Browser ergaenzen.")
            else:
                log.info("   [4/5] Lade manuell zugewiesene Videos herunter...")
            
            from compartier_downloader import fetch_pexels, _download_youtube_clip
            used_ids = set()
            for scene in storyboard:
                sid = str(scene["segment_id"])
                kw_string = overrides.get(sid, "")
                if not kw_string.strip():
                    flat_storyboard.append(scene)
                    broll_files.append("")
                    continue
                
                videos_to_find = [x.strip() for x in kw_string.split(",") if x.strip()]
                if not videos_to_find:
                    continue
                
                # Split the word count equally for 'Option A'
                wc_per_video = max(1, scene["word_count"] // len(videos_to_find))
                for sub_idx, raw_query in enumerate(videos_to_find):
                    # Parse timing: query:start:duration
                    parts = raw_query.split(":")
                    # If it's a direct link px:http... or pb:http..., parts[0] is 'px'/'pb'
                    # and parts[1] is 'http'. So we need to be careful.
                    
                    query = raw_query
                    start_offset = 0
                    manual_duration = None
                    
                    if raw_query.startswith(("px:", "pb:", "yt:")):
                        # Protocol + ID/URL + optional :START:DURATION
                        # For px/pb, the URL contains colons. We split from the right?
                        # No, let's assume the syntax is Protocol:ID_OR_URL:START:DURATION
                        # and ID_OR_URL does not contain colons unless it's a URL.
                        # Actually, px: and pb: in this project often use URLs.
                        
                        prefix = raw_query[:3] # 'px:' or 'pb:' or 'yt:'
                        rest = raw_query[3:]
                        
                        # If it's a URL (contains //), we only split after the URL
                        if "//" in rest:
                            url_part, *timing_parts = rest.split("?") # Some URLs have params
                            # Wait, the browser editor might just append :START:DURATION
                            # Let's check for colons after the URL
                            # Simple heuristic: last two parts if they are digits
                            sub_parts = rest.split(":")
                            # For pb:https://...:10:5
                            # sub_parts would be ['https', '', 'cdn...', '10', '5']
                            # This is messy. Let's use a better way:
                            # Search for the LAST colons that are followed by digits
                            import re
                            match = re.search(r'^(.*?):(\d+)(?::(\d+))?$', rest)
                            if match:
                                query = prefix + match.group(1)
                                start_offset = int(match.group(2))
                                if match.group(3):
                                    manual_duration = int(match.group(3))
                            else:
                                query = raw_query
                        else:
                            # It's an ID like yt:ID:10:5 or px:ID:10:5
                            sub_parts = rest.split(":")
                            query = prefix + sub_parts[0]
                            if len(sub_parts) > 1 and sub_parts[1].isdigit():
                                start_offset = int(sub_parts[1])
                            if len(sub_parts) > 2 and sub_parts[2].isdigit():
                                manual_duration = int(sub_parts[2])
                    
                    out_path = os.path.join(p_broll, f"scene_{int(sid):02d}_{sub_idx+1}.mp4")
                    
                    if os.path.exists(out_path) and os.path.getsize(out_path) > 100_000:
                        log.info(f"  ✓ Szene {sid} ({sub_idx+1}/{len(videos_to_find)}): Cache")
                        broll_files.append(out_path)
                    else:
                        log.info(f"  🔍 Szene {sid} ({sub_idx+1}/{len(videos_to_find)}): '{query}' (Offset: {start_offset}s)")
                        found = False
                        if query.startswith("yt:"):
                            try:
                                # We pass the full raw_query to _download_youtube_clip because it now handles START:DURATION
                                _download_youtube_clip(raw_query[3:], out_path, max_duration=15)
                                if os.path.exists(out_path): found = True
                            except Exception as e:
                                log.error(f"    Fehler bei YouTube Download: {e}")
                        elif query.startswith("pb:") or query.startswith("px:"):
                            try:
                                import requests
                                pb_url = query[3:]
                                print(f"    Downloade direct MP4... ({pb_url[:60]}...)")
                                r = requests.get(pb_url, stream=True, timeout=60)
                                with open(out_path, "wb") as f:
                                    for chunk in r.iter_content(1024*1024):
                                        if chunk: f.write(chunk)
                                if os.path.exists(out_path) and os.path.getsize(out_path) > 100_000:
                                    found = True
                            except Exception as e:
                                log.error(f"    Fehler bei URL Download: {e}")
                        else:
                            # Only Pixabay as requested
                            if config.get("pixabay_api_key"):
                                found = fetch_pixabay(query, out_path, config.get("pixabay_api_key"), 3, 60, used_ids=used_ids)
                            else:
                                log.error("   Achtung: Kein Pixabay API Key gefunden!")
                        
                        if found and os.path.exists(out_path) and os.path.getsize(out_path) > 100_000:
                            broll_files.append(out_path)
                            used_ids.add(query) 
                        else:
                            log.warning(f"    Fehler: Konnte Video für '{query}' nicht laden.")
                    
                    if os.path.exists(out_path) and os.path.getsize(out_path) > 100_000:
                        flat_storyboard.append({
                            "segment_id": f"{sid}_{sub_idx+1}",
                            "text": scene["text"],
                            "word_count": wc_per_video,
                            "keywords": [query],
                            "start_offset": start_offset,
                            "manual_duration": manual_duration,
                            "duration": scene.get("duration", 0) / len(videos_to_find)
                        })
            if broll_files:
                save_status(project_dir, "broll")
        else:
            log.info("   [4/5] Bitte erst Videos im Browser zuweisen (localhost:8899). B-Roll übersprungen.")
    else:
        log.info("   [4/5] Keine overrides.json gefunden. Bitte erst im Browser zuweisen!")

    if not broll_files:
        broll_files = sorted([os.path.join(p_broll, f) for f in os.listdir(p_broll) if f.endswith(".mp4")])

    # 5. Montage
    if len(flat_storyboard) == 0 and len(broll_files) == 0:
        log.error(f"   [FEHLER] Du hast keine gueltigen Videos zugewiesen/heruntergeladen!")
        return False
        
    storyboard = flat_storyboard if flat_storyboard else storyboard

    out_dir = os.path.join(BASE_DIR, config.get("paths", {}).get("output", "output"), project_name)
    os.makedirs(out_dir, exist_ok=True)
    final_out = os.path.join(out_dir, f"{project_name}.mp4")
    
    if status.get("render") == "done" and os.path.exists(final_out) and not args.force:
        log.info(f"   [5/5] Video bereits vorhanden: {final_out}")
        return True

    log.info("   [5/5] Montage...")
    import subprocess
    storyboard_tmp = os.path.join(project_dir, "_storyboard_tmp.json")
    with open(storyboard_tmp, "w", encoding="utf-8") as f:
        json.dump({"broll": broll_files, "vo": vo_path, "music": music_path,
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
    ], timeout=900, cwd=BASE_DIR, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    signal.signal(signal.SIGINT, old_handler)
    try: os.remove(storyboard_tmp)
    except: pass
    if r.returncode == 0 and os.path.exists(final_out) and os.path.getsize(final_out) > 100_000:
        save_status(project_dir, "render")
        log.info(f"DONE: {final_out}\n")
        return True
    else:
        log.error(f"   Montage fehlgeschlagen (exit={r.returncode})")
        return False

async def main():
    parser = argparse.ArgumentParser(description="Manual Video Producer (No Gemini AI)")
    parser.add_argument("--script", required=True, help="Pfad zum Skript, z.B. data/echosoul.txt")
    parser.add_argument("--force", action="store_true", help="Cache ignorieren")
    args = parser.parse_args()

    config = load_config()
    await run_manual_project(args.script, config, args)

if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    loop = asyncio.new_event_loop()
    loop.run_until_complete(main())
    loop.close()
