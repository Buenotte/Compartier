# Compartier AI - Token-Verbrauch Analyse & Optimierungs-Guide

Dieses Dokument beschreibt den aktuellen Token-Verbrauch des Systems (mit Gemini 2.5 Flash) und zeigt eine detaillierte Architektur auf, um den Verbrauch um bis zu 50% zu reduzieren, ohne Qualitätsverluste in der Videoproduktion hinnehmen zu müssen.

---

## 1. Status Quo: Wo verbrennt das System aktuell die meisten Tokens?

Aktuell durchläuft jedes Skript drei **separate, voneinander unabhängige LLM-Aufrufe**. Bei langen Dokumentationen (z.B. einem 10-Minuten-Video mit ca. 1.500 Wörtern) bedeutet das, dass das LLM denselben langen Input-Text dreimal lesen muss.

### Die drei großen "Token-Fresser" (in absteigender Reihenfolge):

1. **`generate_storyboard` (~75% des Verbrauchs)**
   * **Input:** Das komplette Skript + Ein sehr langer System-Prompt mit extrem vielen Regeln und Keyword-Vorgaben für Pexels/YouTube.
   * **Output:** Ein langes JSON-Array für bis zu 50 Szenen. Jede Szene enthält lange Schlüssel wie `"pexels_search_query"`. Da LLMs pro generiertem Output-Token oft mehr kosten als für Input-Tokens, ist das Generieren langer Schlüssel (Keys) pure Verschwendung.
2. **`generate_youtube_metadata` (~15% des Verbrauchs)**
   * **Input:** Das komplette Skript wird *erneut* an Gemini gesendet, um Titel, Beschreibung und Tags zu generieren.
3. **`get_mood_music` (~10% des Verbrauchs)**
   * **Input:** Das komplette Skript wird ein *drittes Mal* an die KI geschickt, nur um ein bis zwei Wörter (z.B. "tension") für die musikalische Stimmung zu ermitteln.

**Fazit:** Das System ist aktuell in isolierten "Silos" programmiert. Diese Redundanz kostet bei jedem generierten Video unnötig viele API-Tokens (und damit Geld/Quotas) sowie Wartezeit.

---

## 2. Die Optimierungs-Strategie (Single-Pass Architecture)

Um den Token-Verbrauch drastisch zu senken, müssen wir die redundanten Aufrufe eliminieren und das JSON komprimieren. Die Lösung ist ein **"Master-Prompt"**.

### A) Der Master-Aufruf (Single-Pass Prompting)
Anstatt Gemini dreimal aufzurufen, wird die KI nur **ein einziges Mal** ganz am Anfang der Pipeline in `compartier_orchestrator.py` aufgerufen. Die KI wird instruiert, ein kombiniertes "Master-JSON" zurückzugeben.

**Beispiel für das optimierte Master-JSON:**
```json
{
  "meta": {
    "title": "Spannender YouTube Titel",
    "desc": "Erster Satz Hook. Danach die Beschreibung...",
    "tags": ["epic", "documentary", "history"],
    "music_mood": "tension"
  },
  "scenes": [
    { "id": 1, "q": "yt:123,pb:456", "w": 29 },
    { "id": 2, "q": "px:789", "w": 25 }
  ]
}
```
* **Der Effekt:** Wir sparen uns 2 komplette Input-Durchläufe des Textes. `generate_youtube_metadata` und `get_mood_music` müssen das LLM nicht mehr anfunken. Sie lesen lediglich die bereits generierten Werte aus dem `meta`-Block des JSONs.

### B) JSON-Schlüssel (Keys) minimieren
Token-Abrechnungen erfolgen auf Zeichen-/Silbenbasis.
* **Alt:** `"pexels_search_query": "dark cinematic tension"` (Verbraucht ca. 4-5 Tokens allein für den Key).
* **Neu:** `"q": "dark cinematic tension"` (Verbraucht nur 1 Token).
* Hochgerechnet auf 50 Szenen spart diese simple "Minification" der Keys spürbar Output-Tokens.

### C) Skript-Segmentierung für Mega-Projekte (Zukunftssicher)
Bei extrem langen Skripten (z.B. >20 Minuten) wird das Kontext-Fenster voll.
* **Strategie:** Anstatt den Text am Stück zu übergeben, teilt ein Python-Skript das Dokument lokal in logische Blöcke (z.B. je 5 Minuten). Das LLM verarbeitet dann iterativ Block 1, Block 2 etc. Das verhindert Halluzinationen und hält den Prompt-Context sauber.

---

## 3. Der Action-Plan: Wie setzen wir das im Code um?

Wenn diese Architektur angewandt werden soll, empfehle ich folgende schrittweise Anpassungen im Code:

### Schritt 1: `src/core/compartier_orchestrator.py` umbauen
* Den System-Prompt anpassen: Die KI soll nicht mehr nur ein Array für das Storyboard generieren, sondern das oben gezeigte strukturierte JSON-Objekt (mit `meta` und `scenes`).
* Lange JSON-Keys im Prompt auf kurze Aliase (`id`, `q`, `mood`, `w`) ändern.
* Das Ergebnis als `project_master.json` im `data/`-Ordner des Projekts abspeichern.

### Schritt 2: `src/core/compartier_metadata.py` anpassen
* Den Gemini-API-Aufruf komplett aus der Datei löschen.
* Die Funktion so umschreiben, dass sie einfach die Datei `project_master.json` öffnet, den Block `meta` ausliest und die Daten direkt in die Datei `youtube_upload.txt` schreibt.

### Schritt 3: `src/audio/compartier_music.py` anpassen
* Die Funktion `analyze_mood_and_tags` (welche bisher Gemini aufruft) entfernen.
* Stattdessen liest das Skript den Key `"music_mood"` aus der `project_master.json` aus und startet sofort die Musik-Suche (bzw. greift auf die lokalen Hans-Zimmer Tracks zurück).

## 4. Aktueller Implementierungs-Status im Projekt (Compartier V3)

Um die Theorie direkt in die Praxis zu übersetzen, wurden folgende Architekturen bereits fest in die Compartier Code-Basis einprogrammiert:

### ✅ Bereits im Code implementiert (Aktiv & Geld sparend)

1. **Single-Pass Architecture (`compartier_orchestrator.py`)**
   * **Wo:** In der Funktion `generate_storyboard` (ab ca. Zeile 140).
   * **Wie:** Das System schickt das Video-Skript an Gemini 2.5 Flash. Im Prompt wird die KI explizit angewiesen, ein JSON mit *zwei* Hauptschlüsseln zu erzeugen: `"meta"` (Titel, Tags, Musik-Stimmung) und `"scenes"` (das eigentliche Storyboard).
   * **Wann:** Dieser einzige Aufruf passiert ganz am Anfang der Produktions-Pipeline. Das resultierende JSON wird unter `themes/[projekt]/data/project_master.json` gespeichert.
   * **Code-Beispiel (Auszug):**
     ```python
     prompt = f"""Generate a JSON object with TWO keys: "meta" and "scenes".
     1. "meta" object MUST contain: "title", "desc", "tags", "music_mood".
     2. "scenes" array MUST contain exactly {actual_scenes} objects.
     ..."""
     response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
     master_json = json.loads(response.text)
     with open("project_master.json", "w") as f:
         json.dump(master_json, f)
     ```
2. **Key-Minification (`compartier_orchestrator.py`)**
   * Statt teuren Schlüsseln wie `"pexels_search_query"` fordert der Prompt nur noch `"q"` und `"w"` an. Im Python-Code werden diese kurzen Keys danach für die Kompatibilität mit dem restlichen System wieder lokal umgewandelt (`scene["pexels_search_query"] = scene["q"]`).
3. **Semantisches Caching (`compartier_metadata.py` & `compartier_music.py`)**
   * **Wie:** Beide Module führen **keinen API-Call mehr durch**. Die Funktion `generate_youtube_metadata` öffnet lediglich die lokal gespeicherte `project_master.json`, liest den `"meta"` Block aus und übernimmt Titel und Tags. Die Funktion `analyze_mood_and_tags` holt sich analog dazu den Wert `"music_mood"`.
4. **Die Zero-Token Heuristik (`src/core/local_storyboard.py`)**
   * Ein komplett funktionsfähiges RegEx-Modul wurde geschrieben. Dieses kann für Standard-Themen aktiviert werden, um das Storyboard völlig kostenlos lokal auf der CPU zu generieren.

### ⏳ Leitfäden für die Zukunft (Aktuell nicht benötigt/implementiert)

1. **Context Caching (Kapitel 6, Punkt 8)**
   * Wurde nicht programmiert, da Google Caching erst ab einem Prompt von **>32.000 Tokens** zulässt. Der aktuelle System-Prompt hat nur ca. 2.000 Tokens. 
2. **Skript-Vorkompression per NLP (Kapitel 6, Punkt 9)**
   * Wurde ausgelassen, um das Projekt schlank zu halten. Eine Integration von Bibliotheken wie `spaCy` würde das System extrem aufblähen (Hunderte Megabyte an Sprachmodellen).
3. **Retrieval-Augmented Generation (RAG)**
   * Ist nicht implementiert, da für kurze Skripte keine aufwendige Vektordatenbank vonnöten ist.

## 5. Allgemeine Best Practices zur Token-Reduzierung in LLM-Projekten

Neben den spezifischen Anpassungen an der Architektur (wie der Single-Pass-Methode) gibt es universelle Strategien, um die API-Kosten und den Token-Verbrauch bei Large Language Models dauerhaft niedrig zu halten:

### 1. "Chatty" Output unterbinden (Strict JSON Schema)
Modelle neigen oft dazu, extrem höflich zu sein ("Hier ist das gewünschte JSON-Objekt für dich:", "Ich hoffe, das hilft dir weiter."). Jeder dieser vor- und nachgestellten Sätze kostet Output-Tokens.
* **Lösung:** Nutze strukturierte Ausgabe-Modi (z.B. den `JSON Mode` oder `Function Calling` in der Gemini/OpenAI API) oder setze im System-Prompt drastische Grenzen: `"Return ONLY JSON. No markdown formatting. No preambles, no explanations."`

### 2. Modell-Kaskadierung (Model Routing)
Nicht jede Aufgabe braucht das klügste und teuerste Modell.
* **Lösung:** Nutze kleine, schnelle Modelle (wie *Gemini 2.5 Flash*, *Claude 3 Haiku* oder *GPT-4o-mini*) für Standardaufgaben (z.B. Keywords übersetzen, Texte strukturieren, Kategorien zuweisen). Hebe dir die extrem teuren Modelle (wie *Gemini 1.5 Pro* oder *Claude 3.5 Sonnet*) nur für komplexe, kreative Denkaufgaben auf (wie z.B. das Schreiben des gesamten Dokumentarfilm-Skripts).

### 3. Input-Komprimierung & Datenbereinigung
Oft enthalten Rohtexte Dinge, die das LLM für seine Aufgabe gar nicht braucht, die aber dennoch Token verbrauchen (z.B. doppelte Zeilenumbrüche, HTML-Tags, lange unwichtige Regieanweisungen).
* **Lösung:** Bevor der Text an die API gesendet wird, sollte ein kurzes Python-Skript ihn bereinigen (z.B. überflüssige Whitespaces entfernen, `text.replace('\n\n', '\n')`). Manchmal reicht es auch, nur die ersten 30% eines Textes zu schicken, wenn es nur darum geht, die "Stimmung" für die Musik zu erkennen.

### 4. Semantisches Caching (Wiederverwendung)
Wenn Anfragen ähnlich oder exakt identisch sind, muss das LLM nicht erneut rechnen und kosten verursachen.
* **Lösung:** Speichere LLM-Antworten lokal als JSON ab (wie wir es hier mit `project_master.json` getan haben). Baue eine Logik ein, die prüft: "Habe ich diesen Text schon einmal an die KI geschickt?" Falls ja, lade einfach die gespeicherte Datei anstatt einen API-Call zu machen.

### 5. RAG (Retrieval-Augmented Generation) statt "Mega-Prompts"
Anstatt ein riesiges 100-seitiges PDF-Dokument (mit z.B. 100.000 Tokens) komplett als Input-Kontext zu übergeben, nur um eine einzige Frage beantworten zu lassen.
* **Lösung:** Teile das große Dokument in kleine Textbausteine (sog. "Chunks") auf und lege sie in eine Datenbank. Suchst du nach etwas Bestimmtem, durchsucht das System zuerst nur lokal die Datenbank und sendet dann *nur die relevantesten 3 Absätze* an das LLM. Das senkt die Input-Tokens in vielen Projekten um über 90%.

## 6. Best Practices für Nutzer: Token-optimiertes Prompting

Wenn du als Nutzer oder Entwickler direkt mit einer KI chattest (z.B. im Agenten-Terminal), hast du extremen Einfluss auf den Token-Verbrauch. Output-Tokens sind in der Regel die teuersten und langsamsten. Um diese zu sparen, formuliere deine Prompts nach folgenden Regeln:

### 1. Das Output-Format strikt begrenzen (Der wichtigste Hebel)
KIs neigen dazu, Sachverhalte sehr ausführlich zu erklären. Unterbinde dies durch harte Limitierungen am Ende deines Satzes.
* **Gut:** "Zeige mir den Fehler in `script.py`. Antworte nur mit dem korrigierten Code. Keine Erklärungen."
* **Gut:** "Fasse die Log-Datei zusammen. Maximal 3 kurze Stichpunkte."
* **Schlecht:** "Kannst du mir bitte erklären, was in dem Skript falsch läuft und wie man das repariert?" *(Resultiert in teuren Textwüsten).*

### 2. Höflichkeitsfloskeln weglassen
Wörter wie "Hallo", "Bitte" oder "Danke" verbrauchen sowohl Input- als auch Output-Tokens, da die KI in der Regel höflich zurückantwortet.
* **Gut:** "Schreibe eine Funktion für den Download in `utils.py`."
* **Schlecht:** "Hallo, könntest du mir bitte eine Funktion schreiben, die den Download übernimmt?"

### 3. Dateipfade statt Copy & Paste nutzen
Da KI-Agenten in modernen Entwicklungsumgebungen direkten Zugriff auf dein Dateisystem haben, solltest du niemals Code-Blöcke in den Chat kopieren.
* **Gut:** "In `logs/run.log` gibt es unten einen Fehler. Fixe ihn in `src/main.py`."
* **Schlecht:** *(Fügt 500 Zeilen Log-Code in den Chat ein)* "Was bedeutet dieser Fehler?"

### 4. Präzise referenzieren (Suchvorgänge vermeiden)
Je ungenauer du bist, desto öfter muss der KI-Agent "Blindflüge" durch dein Dateisystem machen (`grep`, `glob`, `read`), was im Hintergrund tausende Input-Tokens durch ständige Tool-Aufrufe verbrennt.
* **Gut:** "Ändere in `src/core/downloader.py` in der Funktion `fetch_video` das Timeout auf 60."
* **Schlecht:** "Ändere das Download-Timeout irgendwo im Code auf 60."

### 5. Den Kontext "zurücksetzen" (Neues Thema = Neuer Chat)
In Agenten-Chats wird mit jeder deiner Fragen der **komplette bisherige Chatverlauf** erneut an die KI gesendet, damit der Kontext erhalten bleibt. Je länger die Sitzung, desto gigantischer der Token-Verbrauch pro Nachricht.
* **Gut:** Sobald ein Meilenstein oder Video abgeschlossen ist, schließe den Chat und öffne für das nächste Thema eine neue Sitzung. So startet der Zähler wieder bei Null.

### 6. Direkte Tool-Aufrufe erzwingen
Wenn du möchtest, dass der Agent Aktionen im Code ausführt, formuliere die Befehle so, dass er direkt handelt, anstatt dir im Chat zu erzählen, was er tun wird.
* **Gut:** "Lies `status.json`. Ändere 'render' auf 'failed'. Keine Erklärung."
* **Ergebnis:** Die KI führt das Kommando geräuschlos im Hintergrund aus und antwortet nur mit "Erledigt". Das spart Output-Tokens.

### 7. Der ultimative "Zero-Token" Ansatz (Lokale Heuristik)
Wenn der Content deiner Videos oft ähnliche Themen behandelt (z.B. immer Krieg, Politik oder Wirtschaft), brauchst du für die reine Bildauswahl (Storyboard) überhaupt kein teures KI-Modell mehr!
* **Die Methode:** Ein lokales Python-Skript (`src/core/local_storyboard.py`) scannt deinen Text mit Regulären Ausdrücken (RegEx) nach Signalwörtern.
* **Beispiel:** Sobald das Wort "Rakete" im Text auftaucht, ordnet das Skript in 0,001 Sekunden den Pexels-Suchbegriff `"explosion fire"` zu.
* **Das Ergebnis:** Der API-Aufruf an Gemini entfällt komplett. **Du generierst dein komplettes visuelles Storyboard für exakt 0 Tokens und ohne Internetverbindung.** Die KI (Gemini) nutzt du dann *nur noch* für Dinge, die echte Intelligenz erfordern (Übersetzungen oder Metadaten).

### 8. Context Caching (Der API-Trick für große Prompts)
Wenn du KI zwingend für das Storyboard nutzen willst, aber dein System-Prompt voller Pexels-Regeln riesig ist (z.B. >32.000 Tokens), musst du diese Regeln nicht bei jedem einzelnen Video neu senden.
* **Die Methode:** Moderne APIs (wie Google Gemini) bieten **"Context Caching"**. Du nutzt einen API-Befehl (z.B. `client.caches.create`), um deinen riesigen, unveränderlichen Regel-Katalog einmalig auf den Google-Servern zwischenzuspeichern (z.B. mit einer TTL "Time To Live" von 60 Minuten). Google gibt dir dafür eine Cache-ID zurück.
* **Das Ergebnis:** Wenn du nun 10 neue Dokumentations-Skripte durch die KI jagst, sendest du nicht mehr den Regeltext mit, sondern referenzierst nur noch die Cache-ID (`cached_content="caches/123"`).
* **Der finanzielle Vorteil:** Die Input-Tokens, die aus dem Cache abgerufen werden, kosten bei Google **ca. 75% bis 90% weniger** als normale, frisch gesendete Input-Tokens. Du bezahlst den vollen Preis nur noch für das jeweilige, kurze Video-Skript.
* **Wichtiger Hinweis:** Diese Funktion wird von Google meist erst für Kontext-Größen **ab ca. 32.000 Tokens** unterstützt. Für kleinere Regelwerke (wie das aktuelle Storyboard-Prompt mit ca. 2.000 Tokens) ist der lokale **Zero-Token Ansatz (Heuristik)** die deutlich effizientere Wahl.

### 9. Skript-Vorkompression (NLP)
Ein LLM braucht keine Stop- und Füllwörter, um ein passendes visuelles Bild zu finden. Ein Satz wie: *"Und dann passierte etwas Schreckliches in der dunklen Nacht von Tel Aviv, als plötzlich die Sirenen heulten."* verbraucht viele Tokens.
* **Die Methode:** Ein lokales NLP-Skript (`spaCy` oder NLTK) filtert alle Artikel und Füllwörter heraus und reduziert den Satz auf Substantive und Verben.
* **Das Ergebnis:** An die KI geht nur noch der Input: *"Nacht Tel Aviv Sirenen"*. Das Modell ist intelligent genug, um daraus das Keyword `"tel aviv night alarm"` abzuleiten. Dein Token-Verbrauch sinkt massiv.

## 7. Status der Implementierungen im Compartier-Projekt

Um die oben genannten Konzepte nicht nur in der Theorie zu belassen, wurden die effizientesten Methoden bereits in den Python-Code integriert:

### ✅ Bereits im Code implementiert (Aktiv & Geld sparend)

1. **Single-Pass Architecture (`compartier_orchestrator.py`)**
   * **Wo:** In der Funktion `generate_storyboard` (ab ca. Zeile 140).
   * **Wie:** Das System schickt das Video-Skript an Gemini 2.5 Flash. Im Prompt wird die KI explizit angewiesen, ein JSON mit *zwei* Hauptschlüsseln zu erzeugen: `"meta"` (Titel, Tags, Musik-Stimmung) und `"scenes"` (das eigentliche Storyboard).
   * **Wann:** Dieser einzige Aufruf passiert ganz am Anfang der Produktions-Pipeline. Das resultierende JSON wird unter `themes/[projekt]/data/project_master.json` gespeichert.
   * **Code-Beispiel (Auszug aus dem Prompt):**
     ```python
     prompt = f"""Generate a JSON object with TWO keys: "meta" and "scenes".
     1. "meta" object MUST contain: "title", "desc", "tags", "music_mood".
     2. "scenes" array MUST contain exactly {actual_scenes} objects.
     ..."""
     response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
     master_json = json.loads(response.text)
     with open("project_master.json", "w") as f:
         json.dump(master_json, f)
     ```
   * **Ergebnis:** Das System generiert nur noch ein einziges, globales `project_master.json`, in dem alle Metadaten, Tags und die Szenen in einem Rutsch von Gemini abgerufen werden. **Das spart zwei komplette LLM-Aufrufe pro Projekt.**

2. **Key-Minification (`compartier_orchestrator.py`)**
   * **Wie:** Statt teuren Schlüsseln wie `"pexels_search_query"` fordert der Prompt nur noch `"q"` und `"w"` an. Im Python-Code werden diese kurzen Keys danach für die Kompatibilität mit dem restlichen System wieder lokal umgewandelt (`scene["pexels_search_query"] = scene["q"]`).
3. **Semantisches Caching (`compartier_metadata.py` & `compartier_music.py`)**
   * **Wie:** Beide Module führen **keinen API-Call mehr durch**. Die Funktion `generate_youtube_metadata` öffnet lediglich die lokal gespeicherte `project_master.json`, liest den `"meta"` Block aus und übernimmt Titel und Tags. Die Funktion `analyze_mood_and_tags` holt sich analog dazu den Wert `"music_mood"`.
4. **Die Zero-Token Heuristik (`src/core/local_storyboard.py`)**
   * **Wie:** Ein komplett funktionsfähiges RegEx-Modul wurde geschrieben. Dieses kann für Standard-Themen (Krieg, Politik) aktiviert werden, um das Storyboard anhand von hinterlegten Schlüsselwörtern völlig kostenlos lokal auf der CPU zu generieren.

### ⏳ Leitfäden für die Zukunft (Aktuell nicht benötigt/implementiert)

1. **Context Caching (Kapitel 6, Punkt 8)**
   * Wurde nicht programmiert, da Google Caching erst ab einem Prompt von **>32.000 Tokens** zulässt. Der aktuelle System-Prompt hat nur ca. 2.000 Tokens. 
2. **Skript-Vorkompression per NLP (Kapitel 6, Punkt 9)**
   * Wurde ausgelassen, um das Projekt schlank zu halten. Eine Integration von Bibliotheken wie `spaCy` würde das System extrem aufblähen (Hunderte Megabyte an Sprachmodellen).

## 8. Projekt-Konfiguration (config.json)

Die `config.json` befindet sich im jeweiligen Projektordner (z.B. `themes/[PROJEKTNAME]/config.json`) und dient dazu, globale Render-Einstellungen und Asset-Präferenzen festzulegen. Dies spart Zeit und verhindert Fehl-Renderings.

### Struktur der config.json

Hier ist ein Beispiel für eine optimal konfigurierte Datei:

```json
{
  "video": {
    "no_subs": true,
    "music_volume": 0.0,
    "voice_volume": 1.0,
    "resolution": "1080x1920"
  },
  "assets": {
    "prefer_local_broll": true,
    "max_clip_duration": 10
  }
}
```

### Was die Parameter bewirken:

1.  **`no_subs` (boolean):**
    *   `true`: Deaktiviert die Generierung von Untertiteln (spart Render-Zeit).
    *   `false`: Erstellt automatisch Untertitel basierend auf dem Voiceover.
2.  **`music_volume` (float):**
    *   `0.0`: Die Hintergrundmusik ist komplett aus.
    *   `0.1` bis `0.3`: Empfohlene Werte für leise Hintergrundmusik.
3.  **`voice_volume` (float):**
    *   Steuert die Lautstärke des Sprechers (TTS). Standard ist `1.0`.
4.  **`prefer_local_broll` (boolean):**
    *   Wenn auf `true`, sucht das System zuerst im lokalen `broll`-Ordner nach passenden Dateien (`scene_XX_X.mp4`), bevor es die KI für neue Suchen bemüht.

### Best Practice für den Token-Sparmodus:
Setze `no_subs: true` und `music_volume: 0.0` während der Testphase. So kannst du das Timing und die Videoauswahl prüfen, ohne unnötig Rechenleistung für Musik-Mixing und Untertitel-Burn-in zu verschwenden.

---
*Dokument ergänzt am 28.04.2026.*