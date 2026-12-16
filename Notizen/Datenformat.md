# Datenformat zwischen Oberfläche und Rechenmodulen

Stand: 16.12.2026 · Version: 0.4.0 · Status: Vereinbart.
Das Dokument beschreibt geplante Schnittstellen, nicht den aktuellen Stand der Umsetzung.

## 1. Zweck und Grundsätze

Oberfläche (Flask) und Rechenmodule (`themen/`) werden von verschiedenen Personen geschrieben. Dieses Dokument legt fest, was die Oberfläche an ein Modul übergibt und was das Modul zurückgibt.

- Themen: Auflagerreaktionen (Hauptthema), Schwerpunkt, Haftung und Reibung.
- Alle Themenmodule haben dieselben Funktionsnamen und dieselben Rückgabeformate.
- Themenmodule enthalten keinen Oberflächencode (kein Flask, kein HTML, keine Grafikbibliothek).
- Die Oberfläche enthält keine Rechenlogik.
- Kein `eval()` für Benutzereingaben.
- Jede Größe wird in einer eigenen Funktion mit Parametern und Rückgabewert berechnet. Ergebnis und Rechenweg verwenden dieselben Funktionen; Formeln stehen nicht doppelt im Code.
- Erwartete Eingabefehler ergeben `ok: False` mit verständlicher Meldung, keinen Absturz.
- Die erste Zeile jedes Themenmoduls lautet `# Rechenkern M05-BD1-2627`.
- Gemeinsame Hilfsfunktionen (Text in Zahl, Anzeige runden) stehen in `hilfen.py` im Hauptordner.
- Feste Einheiten, Feldnamen, Toleranzen und Modellgrenzen sind Teamentscheidungen und keine Vorgabe der Aufgabenstellung.

## 2. Zuständigkeiten

| Bereich | Zuständig |
|---|---|
| Themenmodule in `themen/` und `hilfen.py` | Maksym Afonin (mobilka-bbdd) |
| Oberfläche: `app.py`, Vorlagen, Formulare, Landingpage, Grafik | Mykyta Hurin (ggyyrrkkaa) |
| `EINGABEFELDER` | Das Modul beschreibt seine Felder, die Oberfläche rendert sie. Änderungen werden vorher abgesprochen. |
| `test_themen.py` | Maksym Afonin |

Beide Teammitglieder committen mit eigenem GitHub-Account.

Die Oberfläche zeigt `fazit` an derselben Stelle oberhalb der Ergebnisse aller Themen und stellt alle Einträge aus `hinweise` als Warnungen dar. `hinweis` (Singular) in `EINGABEFELDER` ist dagegen ein optionaler Hilfetext direkt am Formularfeld. Die Oberfläche rendert `extra["tabelle"]` als Teilflächentabelle mit den Spalten „A·x_s“ und „A·y_s“ und nutzt `extra["traeger"]` und `extra["ersatzkraefte"]` für die Systemskizze.

## 3. Funktionen jedes Themenmoduls

| Funktion | Aufgabe |
|---|---|
| `pruefe_eingabe_bd1(daten)` | Text in Zahlen umwandeln (Punkt und Komma), alle Werte prüfen |
| `ermittle_ergebnis_bd1(daten)` | Prüfung aufrufen und alle Ergebnisse berechnen |
| `ermittle_rechenweg_bd1(daten)` | Gleiche Berechnung als Liste von Schritten |

Jedes Modul besitzt außerdem die Konstante `EINGABEFELDER` (Abschnitt 8).
Alle Themenmodule haben außerdem `ERKLAERUNGEN` (Begriffe mit Quelle) und `MINI_TEST` (Abschnitt 7.4).
Nur das Hauptthema hat zusätzlich `erstelle_uebung_bd1` und `pruefe_antwort_bd1`.

### 3.1 Gemeinsame Funktionen in `hilfen.py`

`hilfen.py` enthält keine Themenlogik und keinen Oberflächencode. Beide Teammitglieder verwenden diese Funktionen, damit Regeln nicht doppelt im Code stehen.

| Funktion | Aufgabe |
|---|---|
| `text_zu_zahl(wert, feld, name=None)` | Liest eine Zahl nach Abschnitt 6.1 und gibt `(zahl, fehler)` zurück. Es wird keine Ausnahme ausgelöst. `fehler` ist `None` oder ein Eintrag nach 4.1. |
| `pruefe_seed(wert, text_erlaubt=False)` | Prüft einen `seed` nach Abschnitt 7.1 und gibt `(seed, fehler)` zurück. Mit `text_erlaubt=True` darf der Wert ein Text aus den Ziffern 0 bis 9 sein (Formular). |
| `formatiere_zahl(wert, stellen=2)` | Rundet nach Abschnitt 6.3 und schreibt mit Dezimalkomma. |
| `formatiere_kurz(wert, max_stellen=4)` | Kurze Schreibweise ohne überflüssige Nullen für `einsetzen` im Rechenweg. |
| `formatiere_wert(wert, einheit="", stellen=None)` | Zahl mit Einheit für `anzeige`. |
| `pruefe_mini_test_antwort(mini_test, frage_nr, option_nr)` | Prüft die gewählte Antwort eines Mini-Tests nach Abschnitt 7.4. |
| `QUELLE_BUCH`, `QUELLE_AUFGABEN` | Quellenangaben der Lehrbücher (Abschnitt 7.4). |
| `fehler_eintrag`, `fehler_antwort`, `ergebnis_eintrag` | Bausteine für die Rückgabeformate aus Abschnitt 4. |

Der Vergleich einer Antwort mit dem Sollwert (Toleranz) bleibt in Version 1 im Modul des Hauptthemas, weil nur dieses Modul ihn braucht.

## 4. Rückgabeformate

### 4.1 Fehler

Bei fehlerhaften Eingaben liefern `pruefe_eingabe_bd1` und `ermittle_ergebnis_bd1`:

```python
{
    "ok": False,
    "fehler": [
        {"feld": "einzellasten[0].kraft",
         "text": "Die Kraft der ersten Einzellast fehlt."}
    ]
}
```

- `feld` nennt den Pfad der Eingabe; `"daten"` steht für einen allgemeinen Fehler.
- `text` ist ein ganzer, verständlicher deutscher Satz.
- Unabhängige Fehler werden gesammelt. Die Oberfläche zeigt alle Meldungen und ordnet sie, wenn möglich, den Feldern zu.

### 4.2 Erfolgreiche Prüfung und Berechnung

```python
# pruefe_eingabe_bd1
{"ok": True, "daten": {...}}

# ermittle_ergebnis_bd1
{
    "ok": True,
    "daten": {...},        # geprüfte Eingaben (Zahlen statt Text)
    "fazit": "Kurze Hauptaussage.",  # optional
    "ergebnisse": [
        {"name": "B", "text": "Auflagerkraft B",
         "wert": 10.0, "einheit": "kN", "anzeige": "10,00 kN"}
    ],
    "extra": {...},        # themenspezifische Zusatzdaten (Abschnitt 7)
    "hinweise": []         # Liste von Texten, leer wenn nichts anzumerken ist
}
```

- `wert` ist ungerundet. Tests vergleichen immer mit `wert`.
- `anzeige` ist gerundet und mit Dezimalkomma geschrieben (zentral in `hilfen.py`).
- `name` ist in einer Berechnung eindeutig und bleibt stabil.
- Bei fehlerhaften Eingaben gibt es nur das Fehlerformat, keine Teilergebnisse.
- `fazit` ist ein optionaler Text mit der Hauptaussage. Fehlt der Schlüssel oder ist er `None`, wird kein Fazit angezeigt.
- `hinweise` enthält Warnungen, die die Berechnung nicht verhindern. Die Oberfläche zeigt alle Einträge an; bei einer leeren Liste entfällt der Warnungsblock.

## 5. Rechenweg

```python
[
    {
        "titel": "Momentengleichgewicht um A",
        "text": "Die Summe aller Momente um A ist null.",   # optional
        "formel": "B = (F · a) / l",
        "einsetzen": "B = (10 kN · 2 m) / 6 m",
        "ergebnis": "B = 3,33 kN"
    }
]
```

- Pflicht sind `titel`, `formel`, `einsetzen`, `ergebnis`.
- Alle nötigen Zwischenschritte stehen im Rechenweg.
- Bei fehlerhaften Eingaben ist die Liste leer. Die Oberfläche zeigt dann die Fehler aus `ermittle_ergebnis_bd1`.
- Alle Themen werden gleich dargestellt.
- Die Zahl der Schritte hängt von den Eingaben ab (z. B. bei schrägen Lasten, Momenten und den beiden Kraftrichtungen der schiefen Ebene). Die Oberfläche zeigt die Liste unverändert an.

## 6. Zahlen, Einheiten, Rundung

### 6.1 Zahlen

Akzeptiert werden `int`, `float` (kein `bool`) und Text wie `"0,71"`, `"0.71"`, `" 5 "`, `"-2"`.

- Leerzeichen am Rand werden entfernt. Eingabetexte enthalten ein optionales Vorzeichen (`+` oder `-`) und Ziffern mit höchstens einem Dezimaltrennzeichen (`.` oder `,`). Vor und nach einem verwendeten Trennzeichen steht mindestens eine Ziffer. Als Ziffern gelten nur `0` bis `9`.
- Fehlt eine Ziffer neben dem Trennzeichen (z. B. `.5`, `,5`, `5.` oder `5,`), erklärt die Feldmeldung die Korrektur: „Vor und nach dem Dezimaltrennzeichen muss eine Ziffer stehen (z. B. 0,5 statt ,5 und 5 statt 5,). Ein Punkt ist ebenfalls erlaubt.“
- `"1,234"` und `"1.234"` bedeuten beide 1,234. Mehrere Trennzeichen (z. B. `"1.234,5"`, `"1,234.56"`, `"1,2,3"`) sind ungültig. Es gibt keine Tausendertrennzeichen.
- Wissenschaftliche Schreibweise (`"1e3"`, `"1e-3"`), Unterstriche (`"1_000"`), innere Leerzeichen und Einheiten sind in Eingabetexten nicht erlaubt. Das Textformat wird vor der Umwandlung mit `float()` geprüft.
- Als Minuszeichen gilt nur das gewöhnliche `-`. Das typografische Minus „−“ (U+2212) ist ungültig und erhält eine eigene Meldung, die das gewöhnliche Minuszeichen nennt.
- Sieht der Text wie eine Zahl mit angehängter Einheit aus (z. B. „5 kN“, „2,5m“, „3 kN/m“, „25°“, „5 %“), weist die Meldung darauf hin, dass die Einheit bereits neben dem Feld steht. Dafür muss der Text mit einer Ziffer beginnen, danach Buchstaben, `°` oder `%` enthalten und nach dem ersten solchen Zeichen keine Ziffer mehr. Alle anderen ungültigen Texte (z. B. „abc“, „1 000“, „1e3“) erhalten nur die allgemeine Meldung „keine gültige Zahl“ mit Beispiel.
- Leere Werte, `None`, `bool`, `NaN` und Unendlich sind ungültig. Auch nach der Umwandlung muss das Ergebnis endlich sein.
- Pflichtfelder dürfen nicht fehlen; unbekannte Schlüssel, Aufgabentypen und Auswahlwerte ergeben einen Fehler.

### 6.2 Feste Einheiten

In Version 1 gibt es keine Einheitenumrechnung. Die Oberfläche beschriftet jedes Feld mit seiner Einheit.

| Größe | Einheit |
|---|---|
| Längen, Koordinaten, Radien | m |
| Fläche | m² |
| Winkel | ° (Grad) |
| Masse | kg |
| Kräfte im Thema Auflager | kN |
| Streckenlast | kN/m |
| Kräfte im Thema Reibung | N |
| Reibungskoeffizienten | ohne Einheit |

Die Einheiten stehen als `einheit` in `EINGABEFELDER` und in `ergebnisse`. Einheitenwahl ist eine mögliche spätere Erweiterung.

### 6.3 Rundung

- Standard: zwei Nachkommastellen, Winkel eine Nachkommastelle, Dezimalkomma.
- Es wird kaufmännisch gerundet (Halbwerte nach oben, bei negativen Zahlen vom Betrag weg): 0,125 wird zu „0,13“, 2,675 zu „2,68“. Grundlage ist die kürzeste Dezimaldarstellung des Wertes.
- Einheitenschreibweise: Winkel ohne Leerzeichen („25,0°“), alle anderen Einheiten mit Leerzeichen („3,33 kN“).
- Nicht endliche Werte (`NaN`, Unendlich) werden als „–“ angezeigt. Das darf in Ergebnissen nicht vorkommen; Module melden nicht darstellbare Ergebnisse als Fehler.
- Die Rundung gilt nur für `anzeige`. Berechnungen und Tests verwenden `wert`.
- Ein gerundetes „-0,00“ wird als „0,00“ angezeigt.

## 7. Themen

### 7.1 Auflagerreaktionen (`themen/auflager.py`, Hauptthema)

Modell: gerader statisch bestimmter Träger, Festlager A links von Loslager B. Die Lasten wirken senkrecht oder (freiwillig) unter einem Winkel; dazu kommen Einzelmomente. Die x-Achse beginnt am linken Trägerende. Lasten nach unten und Auflagerkräfte nach oben sind positiv.

```python
daten = {
    "laenge": "6,0",
    "lager_a": 0,
    "lager_b": 6,
    "einzellasten": [{"kraft": 10, "position": 2}],
    "streckenlasten": [{"q": 5, "von": 0, "bis": 4}],
    "momente": [{"moment": 5, "position": 6}]
}
```

Pflicht sind `laenge`, `lager_a` und `lager_b`. Die Listen `einzellasten`, `streckenlasten` und `momente` dürfen fehlen oder leer sein (Standard `[]`). Liegt ein Lager nicht am Trägerende, entsteht ein Kragarm.

Schräge Einzellast und Einzelmoment (neu in Version 0.4.0, beide freiwillig; Eingaben ohne sie liefern dieselben Ergebnisse wie vorher):

- `winkel` (in °, im Listenelement von `einzellasten`, Standard 90): Winkel der Kraft gegen die Trägerachse. 90° ist senkrecht nach unten, 0° zeigt nach rechts, 180° nach links. Erlaubt ist `0 <= winkel <= 180`. Fehlt das Feld oder ist es leer (`None`, `""`), gilt 90°. Eine negative `kraft` kehrt die Richtung um.
- `momente`: Liste von Einzelmomenten. `moment` in kNm, im Uhrzeigersinn positiv. `position` in m mit `0 <= position <= laenge`. Die Position beeinflusst die Reaktionen nicht, sie wird für die Skizze gebraucht.
- Zerlegung: `F_y = F · sin(winkel)` (senkrecht, positiv nach unten) und `F_x = F · cos(winkel)` (waagerecht, positiv nach rechts). Bei 0°, 90° und 180° werden die Anteile exakt gesetzt.
- `daten` in der Antwort enthält `winkel` nur, wenn er angegeben war, und `momente` nur, wenn die Liste angegeben war.

Prüfungen:

- `laenge > 0` und `0 <= lager_a < lager_b <= laenge`.
- Mindestabstand der Lager: `lager_b - lager_a >= 0,005 · laenge` (0,5 % der Trägerlänge, relative Rundungstoleranz `1e-9`). Sonst entsteht ein Fehler mit `feld: "lager_b"` und dem Text „Die Lager A und B liegen zu nah beieinander (Mindestabstand bei 6 m Trägerlänge: 0,03 m, das sind 0,5 % der Länge).“ (Zahlen aus der Eingabe). Ist `laenge` ungültig, entfällt diese Prüfung. Ohne diese Grenze würde durch eine sehr kleine Zahl geteilt und die Auflagerkräfte würden unsinnig groß (z. B. etwa 10¹² kN bei 10⁻¹⁰ m Abstand). Ist `lager_a >= lager_b`, gilt weiterhin die Meldung „Lager A muss links von Lager B liegen“.
- Einzellasten: `kraft` und `position` vorhanden, `0 <= position <= laenge`.
- Streckenlasten: `q`, `von`, `bis` vorhanden, `0 <= von < bis <= laenge`.
- Negative Lasten sind erlaubt (Last nach oben), Null ebenfalls.

Rechenmodell:

```text
Q_i = q_i · (bis_i - von_i)         Ersatzkraft einer Streckenlast
x_i = (von_i + bis_i) / 2           Lage der Ersatzkraft
B = [Σ F_y,i · (x_i - lager_a) + Σ Q_j · (x_j - lager_a) + Σ M_k] / (lager_b - lager_a)
A = Σ F_y,i + Σ Q_j - B
A_H = - Σ F_x,i
```

Ergebnisse in dieser Reihenfolge: `A`, `B` (kN), danach `A_H` (kN, positiv nach rechts). `A_H` ist nur vorhanden, wenn mindestens eine Last einen waagerechten Anteil hat; sonst ist die horizontale Reaktion null und es gibt keinen Eintrag.

Eine negative Reaktion von `A` oder `B` wird ausgegeben und erzeugt einen Eintrag in `hinweise`: Bei einem nicht zugfesten Lager wäre Abheben möglich; das Modell prüft das nicht. Für die Schwelle zählt ein Moment als Kraft `|M| / (lager_b - lager_a)`. `A_H` löst keine Warnung aus.

```python
extra = {
    "traeger": {"laenge": 6.0, "lager_a": 0.0, "lager_b": 6.0},
    "ersatzkraefte": [{"q": 5.0, "von": 0.0, "bis": 4.0,
                       "kraft": 20.0, "position": 2.0}]
}
```

Die Oberfläche zeichnet die Systemskizze mit matplotlib aus `daten`, `ergebnisse` und `extra`. Die Figur wird mit `Figure` erstellt, nicht mit `pyplot`. Pfeile berücksichtigen das Vorzeichen und den `winkel`; Momente werden als Kreisbogenpfeil an `position` gezeichnet, `A_H` am Lager A. Die Zeichenfunktion gehört zur Oberfläche, nicht zu `themen/`.

#### Übungsmodus (nur Hauptthema)

Jede Übung wird durch eine ganze Zahl `seed` bestimmt. Derselbe `seed` erzeugt mit derselben Programmversion dieselbe Aufgabe. Die Lösung wird nicht an den Browser geschickt, sondern bei der Prüfung neu berechnet. Eine Sitzungs- oder ID-Verwaltung ist nicht nötig.

```python
erstelle_uebung_bd1(seed=None)
# seed=None: zufälligen seed wählen (ganze Zahl von 0 bis 999999)
# Rückgabe:
{
    "seed": 4711,
    "daten": {...},        # Eingaben der Aufgabe, gleiches Format wie oben
    "aufgabe": "Berechne die Auflagerkräfte A und B.",
    "gesucht": [{"name": "A", "einheit": "kN"},
                {"name": "B", "einheit": "kN"}]
}
```

- Intern wird `random.Random(seed)` verwendet; das globale `random` bleibt unberührt.
- Der Generator liefert nur gültige Aufgaben. Die Lösung steht nicht im Rückgabewert.
- Version 1 erzeugt nur Aufgaben der einfachen Art: Träger ohne Kragarm mit Lagern an den Enden (`lager_a = 0`, `lager_b = laenge`), ganzzahlige Länge von 4 bis 10 m und genau eine Einzellast mit ganzzahliger Kraft von 1 bis 20 kN. Die Position liegt im 0,5-m-Raster strikt zwischen den Lagern (`0 < position < laenge`). Das gilt nur für den Generator und beschränkt den normalen Rechner nicht. Weitere Aufgabenarten (Streckenlast, Kragarm) sind eine spätere Erweiterung.
- Der Lösungsweg kommt auf Wunsch aus `ermittle_rechenweg_bd1(uebung["daten"])`.
- Die Oberfläche merkt sich den `seed` zum Beispiel in einem versteckten Formularfeld. Der Browser bekommt dadurch keine Lösung, es gibt aber keinen Schutz gegen absichtliche Manipulation. Das ist für ein lokales Lerntool ausreichend.

```python
pruefe_antwort_bd1(seed, antwort, rel_tol=0.01, abs_tol=0.01)
# seed: Zahl aus erstelle_uebung_bd1
# antwort: {"A": "12,5", "B": "7,4"}   Angaben immer in kN
# Bei gültigen Zahlen:
{
    "ok": True,
    "richtig": False,
    "einzeln": {
        "A": {"richtig": True},
        "B": {"richtig": False}
    },
    "rueckmeldung": "A stimmt. B weicht zu stark ab."
}
```

Ablauf in `pruefe_antwort_bd1`: `seed` prüfen, Aufgabe aus `seed` neu erzeugen, mit `ermittle_ergebnis_bd1` die Soll-Werte berechnen, Antworten in Zahlen umwandeln und vergleichen.

Ein Wert gilt als richtig, wenn:

```text
abs(ist - soll) <= max(abs_tol, rel_tol * abs(soll))
```

Vereinbart: `rel_tol = 0.01` (1 %), `abs_tol = 0.01` (0,01 kN). Der absolute Anteil deckt Sollwerte nahe null ab.

- Ein gültiger `seed` ist eine ganze Zahl von `0` bis `999999` (einschließlich), kein `bool`. Die Prüfung steht zentral in `pruefe_seed` (Abschnitt 3.1). Das Formular übermittelt `seed` als Text; die Oberfläche ruft `pruefe_seed(text, text_erlaubt=True)` auf und übergibt den erhaltenen `int` an das Modul. Das Modul ruft `pruefe_seed(seed)` ohne Text auf.
- Ist der `seed` ungültig (fehlt, leer, `None`, Text mit anderen Zeichen als `0` bis `9`, Kommazahl, `bool` oder außerhalb des Bereichs), entsteht der Fehler aus Abschnitt 4.1 mit `feld: "seed"` und `text: "Die Aufgabe ist ungültig. Bitte eine neue Aufgabe erzeugen."`. Die Oberfläche zeigt diesen Fehler an; `pruefe_antwort_bd1` liefert ihn bei einem direkten Aufruf.
- Fehlende oder nicht numerische Antworten liefern das Fehlerformat aus 4.1, zum Beispiel mit `feld: "antwort.A"`.
- Eine falsche, aber gültige Zahl ergibt `ok: True` und `richtig: False`.
- Soll-Werte stehen nicht in der Rückgabe. Die Oberfläche zeigt sie nur auf Wunsch über den Lösungsweg.

```python
ERKLAERUNGEN = [
    {"begriff": "Auflagerreaktion", "text": "...", "quelle": "..."}
]
```

Die Erklärungen behandeln Begriffe, Vorzeichen, Gleichgewichtsbedingungen und Formeln, jeweils mit Quelle (Buch und Seite; zentral in `hilfen.py`, `QUELLE_BUCH` und `QUELLE_AUFGABEN`). Für „Kragarm“ gibt es noch keine Seitenangabe, weil das Lehrbuch den Begriff nicht definiert. `ERKLAERUNGEN` und `MINI_TEST` gibt es in allen drei Themenmodulen (Abschnitt 7.4).

### 7.2 Schwerpunkt (`themen/schwerpunkt.py`)

```python
daten = {"teilflaechen": [
    {"typ": "rechteck", "x": 0, "y": 0, "breite": 4, "hoehe": 2,
     "aussparung": False},
    {"typ": "dreieck", "x1": 0, "y1": 2, "x2": 4, "y2": 2,
     "x3": 2, "y3": 5, "aussparung": False},
    {"typ": "kreis", "x": 2, "y": 1, "radius": 0.5,
     "aussparung": True}
]}
```

- `teilflaechen` ist Pflicht und enthält mindestens ein Element.
- `typ` ist `rechteck`, `dreieck` oder `kreis`.
- `aussparung` ist `True` oder `False` (Standard `False`). Die Oberfläche übergibt einen echten booleschen Wert.
- Rechteck: `x`, `y` (linke untere Ecke), `breite > 0`, `hoehe > 0`.
- Kreis: `x`, `y` (Mittelpunkt), `radius > 0`.
- Dreieck: `x1`, `y1`, `x2`, `y2`, `x3`, `y3`. Das Modul baut daraus intern die drei Punkte. Der Umlaufsinn ist beliebig.
- Koordinaten dürfen negativ sein.
- Die Gesamtfläche muss größer als `1e-9 · Σ|A_i|` sein. Dabei ist `Σ|A_i|` die Summe der Beträge aller Teilflächen. So gilt auch ein Rechenrest (z. B. `1e-16`, wenn eine Aussparung genauso groß ist wie die übrige Fläche) als null. Der Wert `1e-9` begrenzt außerdem den Genauigkeitsverlust, wenn sich fast gleich große Flächen auslöschen: Der Fehler der Schwerpunktkoordinate wächst mit dem Kehrwert des Verhältnisses von Gesamtfläche zu `Σ|A_i|` (bei `1e-12` etwa `1e-4` mal Koordinate, bei `1e-9` etwa `1e-7` mal Koordinate). Der Wert ist ein Startwert, der mit Tests überprüft wird. Die Meldung nennt, dass die Gesamtfläche null oder zu klein für eine zuverlässige Berechnung ist.

Prüfung des Dreiecks mit relativem Schwellenwert:

```text
L2 = Quadrat der längsten Seitenlänge
D  = |(x2 - x1) · (y3 - y1) - (x3 - x1) · (y2 - y1)|     (das Doppelte der Fläche)
ungültig, wenn L2 = 0 oder D <= 1e-12 · L2
```

Der Wert `1e-12` ist ein Startwert, der mit Tests überprüft wird. Die Meldung lautet sinngemäß: Die drei Punkte liegen auf einer Geraden oder zu nah daran.

Modellgrenzen: Die Teilflächen werden mit Vorzeichen addiert (Aussparung = negativ). Positive Teilflächen dürfen sich nicht überlappen, Aussparungen müssen in der Fläche liegen. Das prüft Version 1 nicht; die Oberfläche weist darauf hin.

Ergebnisse: `A` (m²), `x_s` (m), `y_s` (m).

```python
extra = {"tabelle": [
    {"nr": 1, "typ": "rechteck", "aussparung": False,
     "flaeche": 8.0, "x_s": 2.0, "y_s": 1.0,
     "a_mal_x": 16.0, "a_mal_y": 8.0}
]}
```

`a_mal_x` ist `flaeche · x_s`, `a_mal_y` ist `flaeche · y_s` (jeweils m³). Die Spalten der Tabelle heißen „A·x_s“ und „A·y_s“. Bei Aussparungen ist `flaeche` negativ. Das Vorzeichen von `a_mal_x` und `a_mal_y` hängt zusätzlich von der jeweiligen Koordinate ab. Beispiel: Bei `flaeche = -2 m²` und `x_s = -3 m` ist `a_mal_x = +6 m³`.

```text
A   = Σ A_i
x_s = Σ (A_i · x_i) / A
y_s = Σ (A_i · y_i) / A
```

Für dieses Thema sind keine Skizze und kein Übungsmodus vorgesehen.

### 7.3 Haftung und Reibung (`themen/reibung.py`)

`aufgabe` ist Pflicht und wählt die Teilaufgabe: `schiefe_ebene`, `schiefe_ebene_kraft` oder `seilreibung`. Es gilt `g = 9,81 m/s²`.

#### Schiefe Ebene

```python
{"aufgabe": "schiefe_ebene", "masse": 50, "winkel": 25, "mu0": 0.4}
```

Alle Felder sind Pflicht. `masse > 0`, `0 <= winkel <= 90`, `mu0 >= 0`.

Modell: Körper auf einer Ebene, nur Gewicht, Normalkraft und Reibung wirken.

```text
normalkraft       = masse · g · cos(winkel)
hangabtriebskraft = masse · g · sin(winkel)
haftkraft_max     = mu0 · normalkraft
grenzwinkel       = atan(mu0)   (Ausgabe in Grad)
```

Bei genau 90° wird die Normalkraft als 0 gesetzt (kein Rundungsrest von cos 90°).

| name | Einheit | Bedeutung |
|---|---|---|
| `normalkraft` | N | Normalkraft |
| `hangabtriebskraft` | N | Kraft entlang der Ebene |
| `haftkraft_max` | N | größtmögliche Haftkraft |
| `grenzwinkel` | ° | Grenzwinkel der Haftung |

```python
extra = {"status": "haftet", "grenzfall": False}
```

- Zuerst wird der Sonderfall geprüft: Sind `hangabtriebskraft` und `haftkraft_max` beide höchstens `1e-9` N groß (z. B. bei 0° und `mu0 = 0`), gilt `status = "keine_kraft"` und `grenzfall = False`. Es wirkt dann keine Kraft parallel zur Ebene, Haften oder Gleiten ist nicht sinnvoll.
- Danach wird der Grenzfall geprüft: Sind `hangabtriebskraft` und `haftkraft_max` nach `math.isclose` (`rel_tol=1e-9`, `abs_tol=1e-9`) gleich, gilt `status = "haftet"` und `grenzfall = True`.
- Andernfalls gilt `grenzfall = False` und bei `hangabtriebskraft < haftkraft_max` der Status `"haftet"`, sonst `"gleitet"`.
- `fazit` lautet je nach Fall „Der Körper haftet.“, „Der Körper gleitet.“ oder „Der Körper befindet sich im Grenzfall der Haftung.“ oder (Sonderfall) „Es wirken keine Kräfte parallel zur Ebene.“ Der Grenzfall und der Sonderfall erzeugen keinen zusätzlichen Eintrag in `hinweise`.
- Gleitreibung und Beschleunigung werden nicht berechnet.

#### Schiefe Ebene mit Kraft F (neu in Version 0.4.0)

Zusätzlich zum Gewicht greift eine äußere Kraft F am Körper an. Gesucht ist der Bereich von F, in dem der Körper in Ruhe bleibt.

```python
{"aufgabe": "schiefe_ebene_kraft", "masse": 10, "winkel": 30, "mu0": 0.4,
 "kraftrichtung": "parallel"}
```

Alle Felder sind Pflicht. `masse > 0`, `0 <= winkel <= 90`, `mu0 >= 0`, `kraftrichtung` ist `parallel` oder `waagerecht`. Mit `G = masse · g` gilt:

```text
parallel:    F_max = G · (sin α + mu0 · cos α)
             F_min = G · (sin α - mu0 · cos α)
waagerecht:  F_max = G · (sin α + mu0 · cos α) / (cos α - mu0 · sin α)
             F_min = G · (sin α - mu0 · cos α) / (cos α + mu0 · sin α)
```

- `parallel`: F wirkt parallel zur Ebene nach oben. `waagerecht`: F wirkt waagerecht gegen den Hang und erhöht die Normalkraft um `F · sin α`.
- Ist die rohe untere Grenze `F_min` nicht positiv, haftet der Körper schon ohne Kraft. Dann gilt `kraft_min = 0`.
- Bei `waagerecht` gibt es keine obere Grenze, wenn `cos α - mu0 · sin α <= 1e-9` ist. Dann fehlt der Eintrag `kraft_max` in `ergebnisse`.
- Bei 90° wird `cos α` als 0 gesetzt (wie bei der Normalkraft).
- Fehler: `waagerecht` mit `winkel = 90` und `mu0 = 0` (Feld `mu0`): Die Kraft kann den Körper nicht halten.

| name | Einheit | Bedeutung |
|---|---|---|
| `kraft_min` | N | kleinste Kraft F, bei der der Körper noch haftet (mindestens 0) |
| `kraft_max` | N | größte Kraft F, bei der der Körper noch haftet (fehlt ohne obere Grenze) |

```python
extra = {"kraftrichtung": "parallel", "begrenzt": True, "haftet_ohne_kraft": False}
```

`fazit` nennt den Bereich, z. B. „Der Körper haftet, wenn F zwischen 15,07 N und 83,03 N liegt.“ Die Fälle „ohne Kraft“ und „keine obere Grenze“ stehen im `fazit`, nicht in `hinweise`. Die Oberfläche zeigt nur die Ergebnisse, die in der Liste stehen (`kraft_max` kann fehlen).

#### Seilreibung nach Euler-Eytelwein

```python
{"aufgabe": "seilreibung", "mu": 0.3, "umschlingung": 180,
 "bekannt": "S2", "kraft": 100}
```

Alle Felder sind Pflicht. `mu >= 0`, `umschlingung >= 0`, `kraft > 0`, `bekannt` ist `S1` oder `S2`.

- `S1` ist die größere (Zug-)Seite, `S2` die kleinere. `bekannt` nennt die gegebene Kraft, die andere wird berechnet.
- `mu` ist der Haftreibungskoeffizient im Grenzfall des beginnenden Gleitens.

```text
alpha_rad = Umschlingung in Radiant (Eingabe in Grad)
faktor    = exp(mu · alpha_rad)
S1 = S2 · faktor
S2 = S1 / faktor
```

Ergebnisse: `S1` und `S2` in N, auch die bekannte Kraft. `extra = {"faktor": ..., "alpha_rad": ...}`. Bei `mu = 0` oder `umschlingung = 0` ist der Faktor 1. Ist das Ergebnis nicht darstellbar (Überlauf), gibt es eine Fehlermeldung.

### 7.4 Erklärungen und Mini-Test (alle Themen, neu in Version 0.4.0)

Alle drei Themenmodule haben `ERKLAERUNGEN` (Format wie in 7.1) und `MINI_TEST`. Jede Erklärung nennt ihre Quelle mit Seite. Die Quellen stehen zentral in `hilfen.py`: `QUELLE_BUCH` (Gross, Hauger, Schröder, Wall: Technische Mechanik 1, Statik, 14. Aufl., 2019) und `QUELLE_AUFGABEN` (Formeln und Aufgaben zur Technischen Mechanik 1, 13. Aufl., 2021).

`MINI_TEST` enthält je Thema drei Fragen. Eine Frage hat drei Antworten, genau eine ist richtig, zu jeder Antwort gibt es eine Begründung.

```python
MINI_TEST = [
    {"frage": "...",
     "optionen": ["...", "...", "..."],      # genau 3 verschiedene Antworten
     "richtig": 1,                            # Nummer der richtigen Antwort (ab 0)
     "begruendungen": ["Falsch. ...", "Richtig. ...", "Falsch. ..."],  # je Antwort
     "begriff": "Symmetrie und Schwerachsen"}  # Eintrag in ERKLAERUNGEN zum Nachlesen
]
```

- Jede Begründung beginnt mit „Richtig.“ oder „Falsch.“ und steht an der gleichen Stelle wie ihre Antwort in `optionen`.
- Die Quelle steht nicht in der Frage. `begriff` verweist auf die Erklärung, dort steht sie.
- Die Oberfläche darf die Antworten mischen. Sie fragt dann mit den Nummern der Daten.

```python
pruefe_mini_test_antwort(modul.MINI_TEST, frage_nr, option_nr)
# frage_nr und option_nr zählen ab 1 (wie angezeigt). Rückgabe bei gültigen Nummern:
{"ok": True, "richtig": False, "richtige_option": 2,
 "begruendung": "Falsch. ...",               # zur gewählten Antwort
 "begruendung_richtig": "Richtig. ..."}      # zur richtigen Antwort
```

Bei einer Nummer außerhalb des Bereichs oder einem Wert, der keine ganze Zahl ist, kommt die Fehlerantwort aus 4.1 (`"ok": False`, Feld `frage_nr` oder `option_nr`). Die Oberfläche braucht eine Route, die beide Nummern entgegennimmt und das Ergebnis anzeigt. Der Theorie-Bereich gilt für alle Themen; nur der Übungsmodus bleibt auf das Hauptthema beschränkt.

## 8. Eingabefelder für die Oberfläche

Jedes Modul beschreibt seine Eingabefelder selbst in `EINGABEFELDER`. Die Oberfläche baut daraus das Formular. Ein weiteres Thema, das nur diese Feldarten nutzt, braucht keine Änderung der Oberfläche.

Feldarten:

| Feldart | Bedeutung |
|---|---|
| `zahl` | Eingabefeld für eine Zahl, Text bis zur Prüfung |
| `auswahl` | Auswahl aus festen Optionen |
| `bool` | Kontrollkästchen, ergibt `True` oder `False` |
| `liste` | wiederholbare Gruppe von Feldern |

Schlüssel jedes Feldes:

| Schlüssel | Bedeutung |
|---|---|
| `name`, `label`, `art` | Pflicht |
| `einheit` | Einheit, wird neben dem Feld angezeigt |
| `hinweis` | optionaler Hilfetext |
| `pflicht` | Standard `True` |
| `optionen` | bei `auswahl`: Liste aus `wert` und `text` |
| `felder` | bei `liste`: Felder eines Listenelements |
| `min_anzahl` | bei `liste`: kleinste Anzahl, Standard 0 |
| `gilt_fuer` | Feld nur zeigen, wenn die genannten Werte gewählt sind |

Bei `gilt_fuer` bedeutet ein einzelner Wert Gleichheit, eine Liste „einer von“. Die Bedingung bezieht sich auf dasselbe Dictionary (Wurzel oder Listenelement). Die Oberfläche baut `daten` serverseitig anhand von `EINGABEFELDER` und `gilt_fuer` als verschachtelte Dictionaries und Listen auf. Sie reicht nicht den gesamten Formularinhalt weiter. Nicht zutreffende Felder werden ausgelassen, auch wenn sie mitgesendet wurden. Bei einem zutreffenden Kontrollkästchen bedeutet ein fehlender Formularwert `False`; die Oberfläche übergibt einen echten booleschen Wert. Zahlenfelder (`zahl`) bleiben bis zur Modulprüfung Text. Das Modul weist unbekannte Schlüssel weiterhin zurück.

### 8.1 Auflager

```python
EINGABEFELDER = [
    {"name": "laenge", "label": "Trägerlänge", "art": "zahl", "einheit": "m"},
    {"name": "lager_a", "label": "Position Lager A", "art": "zahl", "einheit": "m"},
    {"name": "lager_b", "label": "Position Lager B", "art": "zahl", "einheit": "m"},
    {"name": "einzellasten", "label": "Einzellasten", "art": "liste", "pflicht": False,
     "felder": [
        {"name": "kraft", "label": "Kraft", "art": "zahl", "einheit": "kN"},
        {"name": "position", "label": "Position", "art": "zahl", "einheit": "m"},
        {"name": "winkel", "label": "Winkel zur Trägerachse (leer: 90°)",
         "art": "zahl", "einheit": "°", "pflicht": False}]},
    {"name": "streckenlasten", "label": "Gleichstreckenlasten", "art": "liste",
     "pflicht": False,
     "felder": [
        {"name": "q", "label": "Last q", "art": "zahl", "einheit": "kN/m"},
        {"name": "von", "label": "Anfang", "art": "zahl", "einheit": "m"},
        {"name": "bis", "label": "Ende", "art": "zahl", "einheit": "m"}]},
    {"name": "momente", "label": "Einzelmomente", "art": "liste", "pflicht": False,
     "felder": [
        {"name": "moment", "label": "Moment (im Uhrzeigersinn positiv)",
         "art": "zahl", "einheit": "kNm"},
        {"name": "position", "label": "Position", "art": "zahl", "einheit": "m"}]}
]
```

`pflicht: False` im Unterfeld bedeutet: Das Feld darf leer bleiben. Die Oberfläche reicht den leeren Text weiter. Die Klammer „(leer: 90°)“ im `label` nennt den Standardwert; die Oberfläche darf ihn als blassen Platzhalter im Feld anzeigen.

### 8.2 Schwerpunkt

```python
EINGABEFELDER = [
    {"name": "teilflaechen", "label": "Teilflächen", "art": "liste", "min_anzahl": 1,
     "felder": [
        {"name": "typ", "label": "Form", "art": "auswahl", "optionen": [
            {"wert": "rechteck", "text": "Rechteck"},
            {"wert": "dreieck", "text": "Dreieck"},
            {"wert": "kreis", "text": "Kreis"}]},
        {"name": "aussparung", "label": "Aussparung", "art": "bool", "pflicht": False},
        {"name": "x", "label": "x", "art": "zahl", "einheit": "m",
         "hinweis": "Rechteck: linke untere Ecke, Kreis: Mittelpunkt",
         "gilt_fuer": {"typ": ["rechteck", "kreis"]}},
        {"name": "y", "label": "y", "art": "zahl", "einheit": "m",
         "gilt_fuer": {"typ": ["rechteck", "kreis"]}},
        {"name": "breite", "label": "Breite", "art": "zahl", "einheit": "m",
         "gilt_fuer": {"typ": "rechteck"}},
        {"name": "hoehe", "label": "Höhe", "art": "zahl", "einheit": "m",
         "gilt_fuer": {"typ": "rechteck"}},
        {"name": "radius", "label": "Radius", "art": "zahl", "einheit": "m",
         "gilt_fuer": {"typ": "kreis"}},
        {"name": "x1", "label": "x1", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}},
        {"name": "y1", "label": "y1", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}},
        {"name": "x2", "label": "x2", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}},
        {"name": "y2", "label": "y2", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}},
        {"name": "x3", "label": "x3", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}},
        {"name": "y3", "label": "y3", "art": "zahl", "einheit": "m", "gilt_fuer": {"typ": "dreieck"}}]}
]
```

### 8.3 Reibung

```python
EINGABEFELDER = [
    {"name": "aufgabe", "label": "Aufgabe", "art": "auswahl", "optionen": [
        {"wert": "schiefe_ebene", "text": "Schiefe Ebene"},
        {"wert": "schiefe_ebene_kraft", "text": "Schiefe Ebene mit Kraft F"},
        {"wert": "seilreibung", "text": "Seilreibung"}]},
    {"name": "masse", "label": "Masse", "art": "zahl", "einheit": "kg",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "winkel", "label": "Neigungswinkel", "art": "zahl", "einheit": "°",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "mu0", "label": "Haftreibungskoeffizient", "art": "zahl",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "kraftrichtung", "label": "Richtung der Kraft F", "art": "auswahl",
     "gilt_fuer": {"aufgabe": "schiefe_ebene_kraft"}, "optionen": [
        {"wert": "parallel", "text": "parallel zur Ebene (nach oben)"},
        {"wert": "waagerecht", "text": "waagerecht (gegen den Hang)"}]},
    {"name": "mu", "label": "Haftreibungskoeffizient", "art": "zahl",
     "gilt_fuer": {"aufgabe": "seilreibung"}},
    {"name": "umschlingung", "label": "Umschlingungswinkel", "art": "zahl", "einheit": "°",
     "gilt_fuer": {"aufgabe": "seilreibung"}},
    {"name": "bekannt", "label": "Bekannte Seilkraft", "art": "auswahl",
     "gilt_fuer": {"aufgabe": "seilreibung"}, "optionen": [
        {"wert": "S1", "text": "S1 (größere Kraft)"},
        {"wert": "S2", "text": "S2 (kleinere Kraft)"}]},
    {"name": "kraft", "label": "Bekannte Kraft", "art": "zahl", "einheit": "N",
     "gilt_fuer": {"aufgabe": "seilreibung"}}
]
```

## 9. Registrierung der Themen

```python
THEMEN = {
    "auflager": {"name": "Auflagerreaktionen am Einfeldträger", "modul": auflager, "haupt": True},
    "schwerpunkt": {"name": "Schwerpunkt zusammengesetzter Flächen", "modul": schwerpunkt, "haupt": False},
    "reibung": {"name": "Haftung und Reibung", "modul": reibung, "haupt": False},
}
```

- Die Themen stehen nur an dieser Stelle in `app.py`. Themenübersicht und Navigation entstehen daraus.
- Der Übungsmodus erscheint nur, wenn das Modul `erstelle_uebung_bd1` und `pruefe_antwort_bd1` hat. Theorie und Mini-Test erscheinen bei jedem Thema, dessen Modul `ERKLAERUNGEN` und `MINI_TEST` hat.
- Ein weiteres Thema wird ergänzt, indem ein Modul nach diesem Dokument hinzukommt und eingetragen wird. Die vorhandenen Module bleiben unverändert.

## 10. Entscheidungen und offene Punkte

### 10.1 Vereinbart am 01.12.2026, 07.12.2026 und 09.12.2026

| Punkt                             | Entscheidung                                                                                                                                                  |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Zustimmung                        | Beide Teammitglieder stimmen Version 0.3 zu (01.12.2026), den Änderungen bis Version 0.3.6 (07.12.2026) sowie den Versionen 0.3.7 bis 0.3.12 (09.12.2026) und Version 0.4.0 (16.12.2026) zu. |
| Aufgabenteilung                   | Die Themenmodule in `themen/` und `hilfen.py` schreibt Maksym Afonin. Die Oberfläche (`app.py`, Vorlagen, Grafik) schreibt das zweite Teammitglied.           |
| Zuständigkeit für `EINGABEFELDER` | Das Modul beschreibt seine Felder, die Oberfläche rendert sie. Änderungen werden vorher abgesprochen.                                                         |
| Framework                         | Flask                                                                                                                                                         |
| Fehlerformat                      | Liste von Objekten mit `feld` und `text`                                                                                                                      |
| Grafik                            | matplotlib. Die Figur wird mit `Figure` erstellt, nicht mit `pyplot`. Die Zeichenfunktion gehört zur Oberfläche, nicht zu `themen/`.                          |
| Übungsgenerator                   | Version 1 erzeugt nur die einfache Aufgabenart (eine Einzellast, kein Kragarm). Weitere Aufgabenarten folgen später.                                          |
| Antworttoleranz                   | 1 % relativ (`rel_tol = 0.01`), 0,01 kN absolut (`abs_tol = 0.01`)                                                                                            |

### 10.2 Noch offen

- Handrechnungen mit Foto für die Validierung (Auflager A1 bis A4, Schwerpunkt S2 bis S4, Reibung H1 bis H3 und R1 bis R3). Die Lehrbuchbeispiele mit Quelle stehen in `test_themen.py` und in `docs/Validierung.md`.
- Seitenangabe für die Erklärung „Kragarm“ (das Lehrbuch definiert den Begriff nicht) und eine Erklärung zum Einzelmoment.
- Einträge für `requirements.txt` (Flask, matplotlib und deren Versionen) mit der Oberfläche abgleichen.

Nicht Teil dieses Dokuments: Konzept, Wireframes, Landingpage, README, Usability-Test und die übrige Dokumentation. Mögliche spätere Erweiterungen: Einheitenwahl, zweite Übungsstufe, Speichern des Lernstands, PDF-Export, Veröffentlichung.

## 11. Tests

### 11.1 Automatisierte Tests der Rechenmodule und von `hilfen.py`

- `test_themen.py` ruft die Module direkt auf. Es wird keine Oberfläche gestartet.
- Verglichen wird `wert` mit dem Sollwert. Ausgegeben werden Soll, Ist und Abweichung.
- Je Thema mindestens zwei Fälle: eine Handrechnung und ein Beispiel aus Vorlesung oder Lehrbuch mit Quelle.
- Zusätzlich: beide Teilaufgaben der Reibung, Träger mit und ohne Kragarm, jede Figurart mit Aussparung, Zahlen mit Punkt und Komma, fehlerhafte Eingaben (leer, Text, negativ, fehlende Felder), Dreieck auf einer Geraden, Grenzfall der Haftung, Sonderfall „keine Kraft“ (0° und `mu0 = 0`), Mindestabstand der Lager (genau 0,5 % der Länge erlaubt, knapp darunter Fehler; Grenze wächst mit der Länge), Seilfaktor 1.
- Erweiterungen (Version 0.4.0): schräge Einzellast (Beispiel 5.1 im Lehrbuch, 0°, 90° und 180°), Einzelmoment, Superposition, `A_H` nur bei waagerechtem Anteil; Reibung mit Kraft F in beiden Richtungen (Beispiel 9.1 und Aufgabe 8.1, ohne obere Grenze, haftet ohne Kraft, Fehlerfall 90° ohne Reibung).
- Erklärungen und Mini-Test: Format, Seitenangaben der Quellen, genau eine richtige Antwort, Begründung beginnt mit „Richtig.“ oder „Falsch.“, Zahlenfragen gegen die Rechnung des Moduls, `pruefe_mini_test_antwort` mit gültigen und ungültigen Nummern.
- Zahlenformat: `"1,234"` und `"1.234"` ergeben 1,234. `"0,5"`, `"0.5"` und `"5"` sind gültig. `".5"`, `",5"`, `"5."`, `"5,"`, `"1.234,5"`, `"1,234.56"`, `"1,2,3"`, `"1_000"`, `"1e3"`, `"1e-3"`, `"5 kN"`, `"25°"`, `"5 %"` und `"−5"` (U+2212) ergeben einen Eingabefehler. Der Wortlaut der Meldung wird nur dort getestet, wo er eine Korrekturhilfe enthält: `.5` („0,5 statt ,5“), `−5` („Minuszeichen“) und der Hinweis „neben dem Feld“ bei `5 kN`, `2,5m`, `-5 kN`, `3 kN/m`, `25°` und `5 %`. `"1 000"`, `"abc"`, `"1e3"`, `"- 5"` und `"5 ,5"` erhalten nur die allgemeine Meldung ohne Hinweis auf die Einheit.
- Anzeige: Halbwerte werden aufgerundet (`0,125` → „0,13“, `2,675` → „2,68“, `-0,125` → „-0,13“); `-0,001` ergibt „0,00“; Winkel „25,0°“ ohne Leerzeichen, andere Einheiten mit Leerzeichen; `inf` und `nan` ergeben „–“; sehr große Werte (z. B. `1e200`) lösen keine Ausnahme aus.
- Schwerpunkt: Bei einer Aussparung mit `flaeche = -2 m²` und `x_s = -3 m` steht `a_mal_x = +6 m³` in `extra["tabelle"]`. Ist die Aussparung genauso groß wie die übrige Fläche, entsteht ein Fehler (Gesamtfläche nicht größer als `1e-9 · Σ|A_i|`). Ein dünner Streifen mit einem Flächenverhältnis von `1e-8` bleibt gültig und liefert den Schwerpunkt auf besser als `1e-6` m genau, bei `1e-10` entsteht ein Fehler.
- Reibung: `fazit` bei Haftung, Gleiten, Grenzfall und „keine Kraft“; kein doppelter Hinweis beim Grenzfall.
- Übung: gleicher `seed` ergibt gleiche Aufgabe; Länge und Kraft sind ganzzahlig und in den festgelegten Bereichen; die Kraftposition liegt im 0,5-m-Raster strikt zwischen den Lagern. Richtige, falsche und ungültige Antworten sowie die Grenzen der Toleranz prüfen.
- `pruefe_seed`: gültig sind `0`, `999999`, `4711` und (nur mit `text_erlaubt=True`) `"4711"`, `"0004711"`. Ungültig sind `None`, `""`, `"abc"`, `1.5`, `True`, `-1`, `1000000`, `"4711"` ohne `text_erlaubt`, Text mit Leerzeichen oder Vorzeichen sowie sehr lange Ziffernfolgen. `pruefe_antwort_bd1` liefert bei ungültigem `seed` einen Fehler mit `feld: "seed"`.
- Testtoleranzen für Zahlenvergleiche werden festgelegt und von der Antworttoleranz der Übung getrennt.

### 11.2 Manuelle Funktionsprüfung im Browser

Die für die Oberfläche zuständige Person prüft diese Fälle manuell. Dafür sind keine automatisierten Webtests vorgesehen. Diese interne Prüfung ersetzt nicht den Usability-Test mit externen Personen nach Abschnitt 3.2 der Aufgabenstellung.

- [ ] Bei einer Teilfläche zuerst Felder ausfüllen und dann die Form wechseln: Werte aus inaktiven Feldern verhindern die Berechnung nicht.
- [ ] `Aussparung` nicht ankreuzen: Die Teilfläche wird als positive Fläche berücksichtigt.
- [ ] Eine Übung regulär prüfen und danach einen fehlenden, leeren oder ungültigen `seed` prüfen: Bei ungültiger Aufgabe erscheint die Aufforderung, eine neue Aufgabe zu erzeugen.
- [ ] Eine negative Auflagerreaktion berechnen: Die Warnung erscheint im Ergebnis, getrennt von Hilfetexten an Eingabefeldern.
- [ ] Den Grenzfall der Haftung berechnen: Die Meldung erscheint genau einmal, in `fazit`.

## 12. Änderungen

### Version 0.4.0 gegenüber 0.3.12

- Abschnitt 7.1 und 8.1: Einzellasten haben das freiwillige Feld `winkel` (Standard 90°). Neue freiwillige Liste `momente`. Neues Ergebnis `A_H`, nur bei waagerechtem Lastanteil. Die Warnung bei negativer Reaktion gilt nur für `A` und `B`. Quelle: Gross et al., Beispiel 5.1 (S. 119 f.).
- Abschnitt 7.3 und 8.3: neue Teilaufgabe `schiefe_ebene_kraft` mit Feld `kraftrichtung`; `gilt_fuer` von `masse`, `winkel` und `mu0` als Liste; neue Ergebnisse `kraft_min` und `kraft_max`. Quellen: Gross et al., Beispiel 9.1 (S. 252 bis 254) und Formeln und Aufgaben, Aufgabe 8.1 (S. 208).
- Abschnitt 3, 3.1, 7.4 und 9: `ERKLAERUNGEN` und neu `MINI_TEST` in allen drei Themenmodulen, neue Funktion `hilfen.pruefe_mini_test_antwort`. Der Übungsmodus bleibt auf das Hauptthema beschränkt.
- Abschnitt 5, 10.1, 10.2, 11.1: Rechenweg mit variabler Schrittzahl, Zustimmung, offene Punkte und Tests angepasst.
- Der Übungsmodus (`erstelle_uebung_bd1`, `pruefe_antwort_bd1`) bleibt unverändert: eine senkrechte Einzellast.

### Version 0.3.12 gegenüber 0.3.11

- Abschnitt 7.2: Schwelle der Gesamtfläche von `1e-12` auf `1e-9` mal `Σ|A_i|` erhöht. Grund: Bei fast gleich großen Flächen verliert die Rechnung Genauigkeit; bei `1e-12` lag der Fehler der Koordinate im Bereich `1e-4` mal Koordinate, bei einer Nachprüfung mit einem 10-m-Quadrat (Verhältnis `1e-8`) bereits bei etwa 30 % der Streifendicke. Die Meldung wurde angepasst.
- Abschnitt 11.1: Testfälle für Verhältnis `1e-10` (Fehler) und `1e-8` (gültig, genau) ergänzt.

### Version 0.3.11 gegenüber 0.3.10

- Abschnitt 7.1: Der Mindestabstand der Lager ist nicht mehr fest 0,1 m, sondern 0,5 % der Trägerlänge. Die Meldung nennt den berechneten Wert. Grund: Die Grenze skaliert mit der Aufgabe (der Fehler entsteht aus dem Verhältnis von Hebelarm zu Lagerabstand).
- Abschnitt 11.1: Testfälle angepasst (6 m und 100 m).

### Version 0.3.10 gegenüber 0.3.9

- Abschnitt 7.1: Neuer Mindestabstand der Lager von 0,1 m (`lager_b - lager_a >= 0,1`, Toleranz `1e-9` m). Bisher genügte `lager_a < lager_b`, bei fast übereinanderliegenden Lagern entstanden unsinnig große Auflagerkräfte.
- Abschnitt 11.1: Testfälle für den Mindestabstand ergänzt.

### Version 0.3.9 gegenüber 0.3.8

- Abschnitt 7.3: Neuer Sonderfall `status = "keine_kraft"` (mit `grenzfall = False`), wenn `hangabtriebskraft` und `haftkraft_max` beide höchstens `1e-9` N betragen, z. B. bei 0° und `mu0 = 0`. `fazit`: „Es wirken keine Kräfte parallel zur Ebene.“ Bisher galt dieser Fall als Grenzfall der Haftung.
- Abschnitt 11.1: Testfall für den Sonderfall ergänzt.

### Version 0.3.8 gegenüber 0.3.7

- Abschnitt 7.2: Die Gesamtfläche muss größer als `1e-12 · Σ|A_i|` sein statt nur größer als null. Das entspricht der Prüfung in `themen/schwerpunkt.py`. Rechenreste wie `1e-16` gelten damit als null.
- Abschnitt 11.1: Testfälle für die Gesamtfläche (Aussparung gleich groß wie die übrige Fläche, sehr dünner Streifen) ergänzt.

### Version 0.3.7 gegenüber 0.3.6

- Beispiele für den Hinweis auf die Einheit neben dem Feld um „25°“ und „5 %“ ergänzt (Regel in Abschnitt 6.1 präzisiert); Testfälle in Abschnitt 11.1 entsprechend ergänzt. Das Verhalten entspricht dem vorhandenen Code in `hilfen.py`.
- Zustimmung beider Teammitglieder zu Version 0.3.7 in Abschnitt 10.1 festgehalten.

### Version 0.3.6 gegenüber 0.3.5

- Hinweis auf die Einheit neben dem Feld nur bei Texten, die wie „Zahl mit Einheit“ aussehen (z. B. „5 kN“, „2,5m“); „abc“, „1 000“ und „1e3“ erhalten die allgemeine Meldung. Dies behebt den Widerspruch zwischen Abschnitt 6.1 und 11.1.
- Status auf „Vereinbart“ gesetzt, Zustimmung beider Teammitglieder in Abschnitt 10.1 festgehalten.

### Version 0.3.5 gegenüber 0.3.4

- Regel zur Anzeige nicht endlicher Werte („–“) in Abschnitt 6.3.
- Eigene Regel für das typografische Minus in Abschnitt 6.1; Tests und Beschreibung von `pruefe_seed` an den vorhandenen Code angepasst.

### Version 0.3.4 gegenüber 0.3.3

- Neuer Abschnitt 3.1 beschreibt die gemeinsamen Funktionen in `hilfen.py`.
- Zentrale Prüfung `pruefe_seed` für Oberfläche und Modul; Regeln für Text und `int` getrennt festgelegt.
- Kaufmännische Rundung für `anzeige` (0,125 → „0,13“) und Schreibweise der Einheiten (Winkel ohne Leerzeichen) in Abschnitt 6.3.
- Tests für diese Punkte ergänzt.

### Version 0.3.3 gegenüber der zuerst geteilten Version 0.3.2

- Fehlermeldung für fehlende Ziffern am Dezimaltrennzeichen lesbarer formuliert; Beispiele und Testfälle ergänzt.
- Automatisierte Modultests und manuellen Browser-Check getrennt dokumentiert. Der Browser-Check ersetzt nicht den Usability-Test.

### Version 0.3.2 gegenüber 0.3.1

- Kopfzeile unterscheidet den bestätigten Stand von den Änderungen zur Absprache.
- `hinweise` werden vollständig angezeigt und von `hinweis` am Formularfeld unterschieden. Im Grenzfall der Haftung steht die Meldung ausschließlich in `fazit`.
- Wissenschaftliche Schreibweise und Unterstriche sind ausgeschlossen; das Textformat wird vor `float()` geprüft.
- Vorzeichen der Flächenprodukte bei Aussparungen korrigiert und durch einen Testfall abgesichert.

### Version 0.3.1 gegenüber 0.3

- Übungsgenerator mit ganzzahliger Länge und Kraft und einem 0,5-m-Raster strikt zwischen den Lagern.
- Optionales `fazit` und Darstellung der themenspezifischen Zusatzdaten festgelegt.
- Formularaufbau nach `EINGABEFELDER` und `gilt_fuer`; nicht angekreuzte aktive Kontrollkästchen ergeben `False`.
- Einheitliches Fehlerformat für ungültige `seed`-Werte.
- Dezimaltrennzeichen eindeutig geregelt und Beispiele für gültige und ungültige Eingabetexte ergänzt.

### Version 0.3 gegenüber 0.2

- Feste Einheiten, keine Umrechnung und kein Schlüssel `einheiten`.
- Vier Feldarten (`zahl`, `auswahl`, `bool`, `liste`); Dreieck mit sechs Zahlenfeldern statt `punkte3`.
- Übungen über `seed`; keine gespeicherte Lösung, keine Aufgaben-ID.
- `a_mal_x` und `a_mal_y` statt `moment_x` und `moment_y`.
- Dreiecksprüfung mit relativem Schwellenwert.
- Übungsgenerator in Version 1 bewusst auf eine einfache Aufgabenart beschränkt.
- Entscheidungen zu Aufgabenteilung, Framework, Fehlerformat, Grafik und Toleranz festgehalten.
- Zustimmung beider Teammitglieder dokumentiert.
- Text gekürzt und vereinfacht.
