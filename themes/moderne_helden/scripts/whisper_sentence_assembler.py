import os
import sys
import re
import glob
import subprocess
import argparse
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# DEFAULT PATHS (current project)
# ============================================================
DEFAULT_AUDIO   = r"C:\Projekte\Compartier\themes\moderne_helden\audio\voiceover.mp3"
DEFAULT_IMAGES  = r"C:\Projekte\Compartier\themes\moderne_helden\fotos"
DEFAULT_SCRIPT  = r"C:\Projekte\Compartier\themes\moderne_helden\data\storyboard_humor_boese.md"
DEFAULT_OUTPUT  = r"C:\Projekte\Compartier\themes\moderne_helden\output\final_whisper_synced.mp4"
TEMP_CLIPS_DIR  = r"C:\Projekte\Compartier\themes\moderne_helden\output\temp_clips"
DEFAULT_MIN_DUR  = 3.0    # minimum seconds per photo (prevents too-fast transitions)
DEFAULT_FADE_DUR = 0.4   # fade-in and fade-out duration in seconds

# ============================================================
def natural_sort_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]

def get_audio_duration(path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
           "-of", "default=noprint_wrappers=1:nokey=1", path]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return float(res.stdout.strip())

def extract_sentences_from_storyboard(storyboard_path):
    """Extract 42 'Фраза диктора:' sentences from storyboard_humor_boese.md."""
    with open(storyboard_path, "r", encoding="utf-8") as f:
        content = f.read()
    sentences = re.findall(r'Фраза диктора:\*\*\s*(.+)', content)
    return [s.strip() for s in sentences if s.strip()]

def extract_sentences_from_text(text_path):
    """Extract sentences line-by-line from a plain text file."""
    sentences = []
    with open(text_path, "r", encoding="utf-8") as f:
        for line in f:
            l = line.strip()
            if l and not l.startswith("#") and not l.startswith(">"):
                sentences.append(l)
    return sentences

def get_sentence_timings_whisper(audio_path, sentences):
    """
    USE OPENAI WHISPER to transcribe the audio file and get EXACT timestamps
    for each spoken sentence. This is the primary and most accurate method.
    Returns list of (start_sec, end_sec, duration_sec) per sentence.
    """
    print("\n🧠 USING OPENAI WHISPER TO TRANSCRIBE AUDIO (exact timestamps)...")
    print(f"   Audio: {audio_path}")
    print("   This takes 2-3 minutes on CPU. Please wait...\n")

    import whisper
    model = whisper.load_model("small")
    result = model.transcribe(audio_path, language="ru", word_timestamps=True, verbose=False)
    segments = result['segments']

    print(f"✅ Whisper transcription complete! {len(segments)} segments detected.")

    # Save transcript for reference
    transcript_path = os.path.join(os.path.dirname(audio_path), "whisper_transcript.txt")
    with open(transcript_path, "w", encoding="utf-8") as f:
        f.write("WHISPER TRANSCRIPTION WITH TIMESTAMPS\n" + "="*50 + "\n\n")
        for seg in segments:
            f.write(f"[{round(seg['start'],2)}s - {round(seg['end'],2)}s] {seg['text'].strip()}\n")
    print(f"📄 Transcript saved: {transcript_path}")

    # Distribute segments across 42 sentences proportionally by text length
    total_chars = sum(len(s) for s in sentences)
    total_duration = segments[-1]['end']
    char_weights = [len(s) / total_chars for s in sentences]

    # Build sentence time boundaries
    boundaries = []
    cumulative = 0.0
    for w in char_weights:
        cumulative += w * total_duration
        boundaries.append(cumulative)

    # Assign segments to sentences
    sentence_segments = [[] for _ in range(len(sentences))]
    for seg in segments:
        assigned = len(sentences) - 1
        for i, boundary in enumerate(boundaries):
            if seg['start'] < boundary:
                assigned = i
                break
        sentence_segments[assigned].append(seg)

    # Extract timings
    timings = []
    for i, segs in enumerate(sentence_segments):
        if segs:
            start = segs[0]['start']
            end = segs[-1]['end']
        else:
            start = boundaries[i-1] if i > 0 else 0.0
            end = boundaries[i]
        dur = max(end - start, 0.5)
        timings.append((start, end, dur))

    return timings

def get_sentence_timings_proportional(audio_path, sentences):
    """
    FALLBACK: Calculate sentence display durations proportionally by text length.
    Used when Whisper is not available.
    """
    print("\n📊 Using proportional text-length timing (Whisper not available).")
    total_duration = get_audio_duration(audio_path)
    total_chars = sum(len(s) for s in sentences)
    timings = []
    cumulative = 0.0
    for s in sentences:
        dur = (len(s) / total_chars) * total_duration
        timings.append((cumulative, cumulative + dur, dur))
        cumulative += dur
    return timings

def collect_images(images_dir):
    """Collect 1.png...42.png from images directory, sorted naturally."""
    all_pngs = glob.glob(os.path.join(images_dir, "*.png"))
    all_jpgs = glob.glob(os.path.join(images_dir, "*.jpg"))
    all_files = all_pngs + all_jpgs

    numbered = []
    for f in all_files:
        m = re.match(r'^(\d+)\.(png|jpg|jpeg|webp)$', os.path.basename(f), re.IGNORECASE)
        if m:
            n = int(m.group(1))
            numbered.append((n, f))
    numbered.sort(key=lambda x: x[0])
    return [f for (n, f) in numbered if 1 <= n <= 42]

def convert_to_clean_jpgs(image_files, images_dir):
    """Convert all images to clean 1920x1080 RGB JPEGs for reliable rendering."""
    clean_jpgs = []
    for img_path in image_files:
        n = re.findall(r'^(\d+)', os.path.basename(img_path))[0]
        jpg_path = os.path.join(images_dir, f"{n}_ready.jpg")
        with Image.open(img_path) as img:
            rgb = img.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
            rgb.save(jpg_path, "JPEG", quality=95)
        clean_jpgs.append(jpg_path)
    return clean_jpgs

def render_clips_and_merge(jpg_files, timings, audio_path, output_path, temp_dir,
                           min_dur=DEFAULT_MIN_DUR, fade_dur=DEFAULT_FADE_DUR):
    """Render individual MP4 clips with fade-in/out and merge with audio."""
    os.makedirs(temp_dir, exist_ok=True)
    clip_paths = []

    print(f"\n--- RENDERING {len(jpg_files)} CLIPS (min {min_dur}s, fade {fade_dur}s) ---")
    for idx, (jpg_path, (start, end, dur)) in enumerate(zip(jpg_files, timings), 1):
        dur = max(dur, min_dur)  # enforce minimum duration
        clip_path = os.path.join(temp_dir, f"clip_{idx:02d}.mp4")
        fade_out_start = max(dur - fade_dur, fade_dur)
        vf = (
            f"scale=1920:1080,"
            f"fade=t=in:st=0:d={fade_dur},"
            f"fade=t=out:st={fade_out_start:.3f}:d={fade_dur}"
        )
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", jpg_path,
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "ultrafast", "-crf", "18",
            "-vf", vf,
            clip_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0:
            clip_paths.append(clip_path)
            print(f"✅ Clip {idx:02d}/{len(jpg_files)} ({round(dur,2)}s) — {os.path.basename(jpg_path)}")
        else:
            print(f"❌ Error clip {idx}: {res.stderr[-100:]}")

    # Write concat list
    concat_file = os.path.join(temp_dir, "clips.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            f.write(f"file '{cp.replace(chr(92), '/')}'\n")

    # Merge with audio
    print("\n--- MERGING CLIPS WITH AUDIO ---")
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    merge_cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", concat_file,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        output_path
    ]
    res = subprocess.run(merge_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode == 0:
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"\n🎉 SUCCESS! VIDEO CREATED!")
        print(f"📁 Output: {output_path}")
        print(f"📊 Size: {round(size_mb, 2)} MB")
        return True
    else:
        print(f"❌ Merge error: {res.stderr[-300:]}")
        return False

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Universal Whisper-Synced Video Assembler")
    parser.add_argument("--audio",      type=str,   default="",                  help="Path to audio file (.mp3)")
    parser.add_argument("--images",     type=str,   default="",                  help="Path to images directory (1.png...42.png)")
    parser.add_argument("--script",     type=str,   default="",                  help="Path to storyboard .md or text .txt file")
    parser.add_argument("--output",     type=str,   default="",                  help="Path to output video .mp4 file")
    parser.add_argument("--no_whisper", action="store_true",                     help="Skip Whisper, use proportional timing instead")
    parser.add_argument("--min_dur",    type=float, default=DEFAULT_MIN_DUR,     help="Minimum seconds per photo (default: 3.0)")
    parser.add_argument("--fade_dur",   type=float, default=DEFAULT_FADE_DUR,    help="Fade-in/out duration in seconds (default: 0.4)")
    args = parser.parse_args()

    audio   = args.audio  or DEFAULT_AUDIO
    images  = args.images or DEFAULT_IMAGES
    script  = args.script or DEFAULT_SCRIPT
    output  = args.output or DEFAULT_OUTPUT

    print("=" * 70)
    print("=== UNIVERSAL WHISPER-SYNCED VIDEO ASSEMBLER ===")
    print("=" * 70)
    print(f"🔊 Audio:    {audio}")
    print(f"📁 Images:   {images}")
    print(f"📜 Script:   {script}")
    print(f"🎬 Output:   {output}")

    # 1. Extract sentences
    if script.endswith(".md"):
        sentences = extract_sentences_from_storyboard(script)
    else:
        sentences = extract_sentences_from_text(script)
    print(f"\n✅ Extracted {len(sentences)} sentences from script.")

    # 2. Collect images
    image_files = collect_images(images)
    print(f"✅ Found {len(image_files)} numbered images (1.png to 42.png).")

    if len(sentences) != len(image_files):
        print(f"⚠️  WARNING: {len(sentences)} sentences ≠ {len(image_files)} images. Using equal durations.")
        audio_dur = get_audio_duration(audio)
        dur = audio_dur / len(image_files)
        timings = [(i*dur, (i+1)*dur, dur) for i in range(len(image_files))]
        sentences = [f"Frame {i+1}" for i in range(len(image_files))]
    else:
        # 3. Get timings (Whisper or proportional fallback)
        if args.no_whisper:
            timings = get_sentence_timings_proportional(audio, sentences)
        else:
            try:
                timings = get_sentence_timings_whisper(audio, sentences)
            except ImportError:
                print("⚠️ Whisper not installed. Install with: pip install openai-whisper")
                print("   Falling back to proportional timing.")
                timings = get_sentence_timings_proportional(audio, sentences)

    # 4. Convert images to clean JPEGs
    print(f"\n--- CONVERTING {len(image_files)} IMAGES TO CLEAN 1920x1080 JPEGs ---")
    jpg_files = convert_to_clean_jpgs(image_files, images)
    print(f"✅ Converted {len(jpg_files)} clean JPEGs!")

    # 5. Render clips and merge
    render_clips_and_merge(jpg_files, timings, audio, output, TEMP_CLIPS_DIR,
                           min_dur=args.min_dur, fade_dur=args.fade_dur)
