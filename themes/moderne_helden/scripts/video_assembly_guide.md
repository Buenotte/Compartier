# 📖 ПОЛНОЕ МАСТЕР-РУКОВОДСТВО ПО СБОРКЕ ВИДЕО

> **Главный скрипт:** [`whisper_sentence_assembler.py`](file:///C:/Projekte/Compartier/themes/moderne_helden/scripts/whisper_sentence_assembler.py)  
> **Данное руководство:** [`video_assembly_guide.md`](file:///C:/Projekte/Compartier/themes/moderne_helden/scripts/video_assembly_guide.md)

---

## 🎙️ 1. Источник Аудиофайла

* 🔊 **Путь:** `C:\Projekte\Compartier\themes\moderne_helden\audio\voiceover.mp3`
* 📝 **Откуда:** Сгенерирован из сатирической статьи через Text-to-Speech ИИ.
* ⏱️ **Длительность:** 249.42 секунды (42 предложения).

---

## 🖼️ 2. Картинки и Правила Именования

* 📁 **Папка:** `C:\Projekte\Compartier\themes\moderne_helden\fotos`
* 🔢 **42 файла** с именами: `1.png`, `2.png`, ... `42.png`
* Скрипт **автоматически** сопоставляет: `1.png` → Предложение №1, `2.png` → Предложение №2, ..., `42.png` → Предложение №42.

---

## 📜 3. Источник 42 Предложений

Скрипт читает **42 предложения диктора** из раскадровки:  
`C:\Projekte\Compartier\themes\moderne_helden\data\storyboard_humor_boese.md`

Он ищет строки с `🎙️ **Фраза диктора:**` и использует их для синхронизации.  
Поддерживаются также обычные текстовые файлы `.txt` (по одному предложению на строку).

---

## 🧠 4. Синхронизация: Как Скрипт Измеряет Секунды

### 🔹 Метод А — OpenAI Whisper (ОСНОВНОЙ, ТОЧНЫЙ):
Нейросеть **реально прослушивает** `voiceover.mp3` и находит точные секунды начала и конца каждой произнесённой фразы.  
Результат транскрипции сохраняется в:  
`C:\Projekte\Compartier\themes\moderne_helden\audio\whisper_transcript.txt`

> **Установка (выполняется один раз):**  
> ```powershell
> pip install openai-whisper
> ```
> ✅ **Уже установлен** на данном компьютере!

### 🔹 Метод Б — Пропорциональный расчёт (РЕЗЕРВНЫЙ):
Если Whisper недоступен, скрипт рассчитывает время каждого кадра пропорционально количеству символов в предложении:
$$\text{Секунды кадра} = \frac{\text{Символов в предложении}}{\text{Всего символов}} \times \text{Длительность аудио}$$

Чтобы принудительно использовать этот метод:
```powershell
python whisper_sentence_assembler.py --no_whisper
```

---

## ⚙️ 5. Как Собирается Видео (2-шаговый процесс)

1. **Конвертация:** Все `1.png`...`42.png` конвертируются в чистые `1920x1080 RGB JPEG` файлы (устраняет проблему чёрного экрана из-за PNG альфа-каналов).
2. **Рендеринг 42 клипов:** Каждое фото рендерится в отдельный MP4-клип ровно на нужное количество секунд.
3. **Склейка:** 42 клипа склеиваются и объединяются с `voiceover.mp3` в финальный 1080p Full HD видеоролик.

---

## 💻 6. Команды Запуска

### 🚀 Стандартный запуск (текущий проект с Whisper):
```powershell
python C:\Projekte\Compartier\themes\moderne_helden\scripts\whisper_sentence_assembler.py
```

### 🎛️ Запуск с ЛЮБЫМИ СВОИМИ ПУТЯМИ для нового проекта:
```powershell
python C:\Projekte\Compartier\themes\moderne_helden\scripts\whisper_sentence_assembler.py ^
  --audio  "ПУТЬ_К_НОВОМУ_АУДИО.mp3" ^
  --images "ПУТЬ_К_НОВОЙ_ПАПКЕ_С_ФОТО" ^
  --script "ПУТЬ_К_НОВОМУ_STORYBOARD.md" ^
  --output "ПУТЬ_К_НОВОМУ_ВИДЕО.mp4"
```

### 🎚️ Настройка минимальной длительности и переходов:
```powershell
# Минимум 3 сек на кадр (по умолчанию), Fade 0.4 сек (по умолчанию):
python whisper_sentence_assembler.py

# Минимум 5 сек на кадр, Fade 0.8 сек:
python whisper_sentence_assembler.py --min_dur 5.0 --fade_dur 0.8

# Без минимума и без fade:
python whisper_sentence_assembler.py --min_dur 0 --fade_dur 0
```

### ⚡ Без Whisper (быстрее, менее точно):
```powershell
python C:\Projekte\Compartier\themes\moderne_helden\scripts\whisper_sentence_assembler.py --no_whisper
```

---

## 📂 7. Полная Карта Файлов Проекта

```text
C:\Projekte\Compartier\themes\moderne_helden\
│
├── audio\
│   ├── voiceover.mp3               ← Аудиофайл озвучки (249 сек)
│   └── whisper_transcript.txt      ← Транскрипция Whisper с таймингами
│
├── data\
│   ├── storyboard_humor_boese.md   ← 42 предложения + фото-промпты
│   ├── helden_humor_boese.md       ← Исходный текст (абзацами)
│   └── prompts_for_hailuoai.txt    ← 42 промпта для Hailuo AI / Kling AI
│
├── fotos\
│   ├── 1.png ... 42.png            ← 42 фотографии (1 на предложение)
│   └── 1_ready.jpg ... 42_ready.jpg ← Конвертированные 1920x1080 JPEGs
│
├── output\
│   ├── final_whisper_synced.mp4    ← Финальное синхронизированное видео
│   └── temp_clips\
│       └── clip_01.mp4...clip_42.mp4 ← Временные клипы
│
└── scripts\
    ├── whisper_sentence_assembler.py  ← Главный исполняемый скрипт
    └── video_assembly_guide.md        ← Данное полное руководство
```

---

## 🎉 8. Ссылка на Финальное Видео

👉 **[final_whisper_synced.mp4](file:///C:/Projekte/Compartier/themes/moderne_helden/output/final_whisper_synced.mp4)**
