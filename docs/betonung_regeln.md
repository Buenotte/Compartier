# Betonungs- und Ausspracheregeln für DmitryNeural (Edge-TTS)

Dieses Dokument beschreibt die funktionierenden Text-Tricks, um die Aussprache und Betonung der russischen neuronalen Stimme `ru-RU-DmitryNeural` gezielt zu steuern.

---

## 1. Der Großbuchstaben-Trick (Capital Vowel Trick)
Um einen bestimmten Vokal zu betonen, schreibt man diesen **einzelnen Vokal groß**. Das Modell setzt die Hauptbetonung dann verlässlich auf diesen Buchstaben.

*   **Beispiel**:
    *   `дОма` $\rightarrow$ Betonung liegt auf dem **о** (erste Silbe: d**O**ma - standardmäßig würde das Modell es fälschlicherweise als *домА* betonen).

> [!NOTE]
> Dieser Trick ist am besten geeignet für Silben, bei denen der vorhergehende Konsonant hart ausgesprochen werden soll (z. B. nach `д` in `дОма`).

---

## 2. Der Doppel-Vokal-Trick (Double Vowel Trick)
Bei manchen Wörtern führt der Großbuchstaben-Trick (z. B. `богатЕли`) dazu, dass das Modell den vorhergehenden Konsonanten hart ausspricht (klingt dann wie ein hartes `Э` $\rightarrow$ `богат-э-ли`). 

Um den Konsonanten **weich (palatalisiert)** zu halten und dennoch das **e** zu betonen, verdoppelt man den Vokal.

*   **Beispiel**:
    *   `богатеели` $\rightarrow$ Das erste `е` sorgt für die Erweichung des `т` (weiches `/tʲ/`), während das zweite `е` die Betonung anzieht. Klingt perfekt wie `богате́ли`.

---

## 3. Das kombinierende Betonungszeichen (Combining Acute Accent)
Alternativ kann das Unicode-Zeichen für das Betonungszeichen (`U+0301`) direkt hinter dem zu betonenden Vokal eingefügt werden.

*   **Beispiel**:
    *   `су́шки` (wobei das `́` das Zeichen `U+0301` ist) $\rightarrow$ Die Stimme betont das `у` korrekt.

---

## 4. Akronyme ausschreiben (Acronym Spell-out Trick)
Abkürzungen wie `ПВО` (Luftabwehr) werden von der Stimme oft fehlerhaft oder abgehackt gesprochen. Um die flüssige, buchstabenweise Aussprache zu erzwingen, schreibt man das Akronym phonetisch aus.

*   **Beispiel**:
    *   `ПэВэО` (statt `ПВО`) $\rightarrow$ Die Stimme liest es absolut flüssig als „Peh-Weh-Oh“.

---

## 5. Silbentrennung mit Großbuchstaben (Hyphenated Stress Trick)
Wenn ein Betonungstrick im Satzkontext ignoriert wird, kann eine Silbentrennung per Bindestrich kombiniert mit einem Großbuchstaben die Betonung auf die gewünschte Silbe zwingen.

*   **Beispiel**:
    *   `само-гО` $\rightarrow$ Erzwingt die korrekte Betonung auf der Endsilbe (самог**о́**), da normale Betonungszeichen in Satzgefügen wie `для самого себя` sonst oft fälschlicherweise auf der ersten Silbe (`са́мого`) landen.
