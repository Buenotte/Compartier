import os
import re
from PIL import Image
# Fix für Pillow 10+: Image.ANTIALIAS wurde entfernt. MoviePy 1.0.3 benutzt es noch.
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS

from gtts import gTTS
from moviepy.editor import (
    VideoFileClip, AudioFileClip, CompositeAudioClip,
    concatenate_videoclips, CompositeVideoClip, TextClip
)


# ============================================================
#  KONFIGURATION
# ============================================================

BROLL_DIR = "broll_videos"
OUTPUT_AUDIO = "voiceover.mp3"
OUTPUT_VIDEO = "final_video.mp4"

# Text-Abschnitte: (Text, Video-Datei, Emotionaler-Ton)
# Ton-Werte: "quiet", "intense", "warm", "hopeful"
SCENES = [
    # --- INTRO: Паузa ---
    ("Если бы я попросил вас сейчас закрыть глаза и прислушаться к миру... что бы вы услышали?",
     "crowded_noisy_city_street.mp4", "quiet"),

    ("Наверное, вы бы услышали шум. Оглушительный, непрекращающийся гул. "
     "Стук собственного сердца, которое бьется слишком быстро от тревоги. "
     "Мы с вами живем в удивительное, но невероятно страшное время. "
     "Время, когда история пишется прямо на наших глазах.",
     "crowded_noisy_city_street.mp4", "quiet"),

    ("Но мы открываем глаза. Мы берем в руки телефоны. И реальность обрушивается на нас.",
     "people_looking_at_smartphones.mp4", "quiet"),

    ("Посмотрите на нас сегодняшних. Мы — самое технологически развитое поколение за всю историю "
     "человечества. В наших карманах лежат устройства, способные за долю секунды связать нас "
     "с человеком на другом конце планеты.",
     "scrolling_social_media.mp4", "quiet"),

    # --- КОНФЛИКТ: Нарастающая горечь ---
    ("Но ответьте мне на один вопрос. Почему мы никогда еще не чувствовали себя такими одинокими?",
     "lonely_person_in_crowd.mp4", "intense"),

    ("Парадокс нашего времени заключается в том, что мы связаны бесконечной сетью проводов "
     "и Wi-Fi сигналов, но абсолютно оторваны друг от друга душевно. "
     "Мы разучились смотреть друг другу в глаза. "
     "Мы ставим лайки чужим фотографиям, но не знаем, как зовут нашего соседа.",
     "scrolling_social_media.mp4", "intense"),

    ("Каждый день новостные ленты выливают на нас мегатонны трагедий. "
     "Где-то рушатся города. Где-то люди теряют дома. "
     "Где-то мать обнимает своего ребенка в темном подвале, не зная, наступит ли для них завтра. "
     "И это не голливудский фильм. Это наша реальность.",
     "war_ruins_destroyed_building.mp4", "intense"),

    ("Мир раскололся. Мы возводим стены — из бетона, из колючей проволоки, "
     "но что еще страшнее — мы строим стены в собственных сердцах. "
     "Ненависть стала нормой.",
     "war_ruins_destroyed_building.mp4", "intense"),

    ("А наша планета? Земля, которая дала нам жизнь, устала от нас. "
     "Она дышит дымом лесных пожаров, она плачет катастрофическими наводнениями.",
     "forest_fire_smoke.mp4", "intense"),

    # --- ПОВОРОТ: Надежда ---
    ("Иногда, глядя на всё это, опускаются руки. Кажется, что мы стоим на краю бездны. "
     "Но... подождите. Пожалуйста, послушайте меня сейчас.",
     "lonely_person_in_crowd.mp4", "warm"),

    ("Я не хочу, чтобы эти минуты стали реквиемом по человечеству. "
     "Потому что это не вся правда. Тьма действительно сгустилась, "
     "но именно в самые темные времена звезды светят ярче всего.",
     "beautiful_sunrise_hope.mp4", "warm"),

    # --- СВЕТ: Тепло и надежда ---
    ("Прямо сейчас уставший врач скорой помощи, не спавший третьи сутки, "
     "держит за руку пациента, возвращая его к жизни.",
     "tired_doctor_hospital.mp4", "warm"),

    ("Прямо сейчас волонтеры везут еду и теплые вещи тем, кто потерял всё. "
     "Рискуя собой, ничего не требуя взамен.",
     "volunteers_giving_food.mp4", "warm"),

    ("Прямо сейчас кто-то переводит бабушку через дорогу. "
     "Кто-то просто обнимает плачущего друга и говорит: «Я рядом. Мы справимся».",
     "helping_elderly_cross_street.mp4", "warm"),

    ("Любовь никуда не исчезла! Она здесь. Просто она тихая. "
     "Ненависть и страх всегда кричат. А любовь... любовь работает в тишине. "
     "Она в улыбке незнакомца в переполненном метро.",
     "smiling_person_subway.mp4", "warm"),

    # --- ФИНАЛ: Жизнеутверждающий ---
    ("Мир сейчас похож на разбитую вазу. В японском искусстве есть техника — кинцуги. "
     "Когда разбитую керамику склеивают золотом. "
     "И вещь становится еще более красивой именно благодаря своим шрамам.",
     "beautiful_sunrise_hope.mp4", "hopeful"),

    ("Давайте станем этим золотом для нашего мира. "
     "Будем теми, кто исцеляет, а не теми, кто разрушает. "
     "Будем теми, кто строит мосты, а не стены.",
     "beautiful_sunrise_hope.mp4", "hopeful"),

    ("Потому что в самом конце значение будет иметь только одно. "
     "То, как сильно мы любили. И скольким людям мы помогли не сдаться. "
     "Берегите друг друга. Пожалуйста.",
     "beautiful_sunrise_hope.mp4", "hopeful"),
]

# ============================================================
#  SCHRITT 1: Audio (TTS) erzeugen
# ============================================================

def generate_audio():
    print("\n[1/3] Generiere russische Sprache (TTS) mit Google...")
    
    # Alle Texte zu einem zusammensetzen
    full_text = " ".join([scene[0] for scene in SCENES])
    
    tts = gTTS(text=full_text, lang="ru", slow=False)
    tts.save(OUTPUT_AUDIO)
    
    audio_duration = AudioFileClip(OUTPUT_AUDIO).duration
    print(f"Audio generiert: {OUTPUT_AUDIO} ({audio_duration:.1f} Sekunden, {audio_duration/60:.1f} Minuten)")
    return audio_duration

# ============================================================
#  SCHRITT 2: Video-Clips synchronisieren
# ============================================================

def assemble_video(total_audio_duration):
    print("\n[2/3] Synchronisiere B-Roll-Videos mit Audio...")

    # Berechne die Dauer pro Szene basierend auf Wortanzahl
    word_counts = [len(scene[0].split()) for scene in SCENES]
    total_words = sum(word_counts)
    
    video_clips = []
    
    for i, (text, video_file, mood) in enumerate(SCENES):
        # Proportionale Dauer: Wörter dieser Szene / Gesamtwörter * Gesamtdauer
        scene_duration = (word_counts[i] / total_words) * total_audio_duration
        
        video_path = os.path.join(BROLL_DIR, video_file)
        
        if not os.path.exists(video_path):
            print(f"  [!] Fehler: Video nicht gefunden: {video_path}")
            continue
        
        print(f"  Szene {i+1}/{len(SCENES)}: '{text[:40]}...' -> {scene_duration:.1f}s [{mood}]")
        
        clip = VideoFileClip(video_path)
        
        # Clip auf die benötigte Dauer zuschneiden oder loopen
        if clip.duration < scene_duration:
            # Video ist zu kurz -> loopen
            times_needed = int(scene_duration / clip.duration) + 1
            from moviepy.editor import concatenate_videoclips
            clip_list = [clip] * times_needed
            clip = concatenate_videoclips(clip_list)
        
        # Auf die genau benötigte Dauer kürzen
        clip = clip.subclip(0, scene_duration)
        
        # Auf einheitliche Auflösung skalieren (1920x1080)
        clip = clip.resize((1920, 1080))
        
        video_clips.append(clip)
    
    if not video_clips:
        print("Fehler: Keine Video-Clips gesammelt!")
        return None

    print("\n  Verbinde alle Clips...")
    final = concatenate_videoclips(video_clips, method="compose")
    return final

# ============================================================
#  SCHRITT 3: Audio auf Video legen & exportieren
# ============================================================

def export_final(video, audio_duration):
    print("\n[3/3] Exportiere fertiges Video...")
    
    audio = AudioFileClip(OUTPUT_AUDIO)
    
    # Falls Video länger als Audio: Video kürzen
    if video.duration > audio_duration:
        video = video.subclip(0, audio_duration)
    
    # Audio auf Video legen
    final = video.set_audio(audio)
    
    final.write_videofile(
        OUTPUT_VIDEO,
        fps=25,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile="temp_audio.m4a",
        remove_temp=True,
        preset="ultrafast"  # Schnellster Export-Modus
    )
    
    print(f"\n Fertig! Dein Video: {OUTPUT_VIDEO}")
    print(f"Dauer: {final.duration/60:.1f} Minuten")

# ============================================================
#  MAIN
# ============================================================

if __name__ == "__main__":
    print("=" * 50)
    print(" Compartier YouTube Video Generator")
    print("=" * 50)
    
    audio_dur = generate_audio()
    video = assemble_video(audio_dur)
    
    if video:
        export_final(video, audio_dur)
