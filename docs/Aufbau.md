# Aufbau

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 10.12.2026

## 1. Gliederung des Programms

Das Programm ist in drei Teile getrennt, damit die Rechenlogik unabhängig von der Oberfläche entwickelt und getestet werden kann:

| Teil | Aufgabe | Dateien |
|---|---|---|
| Oberfläche | Seiten, Formulare, Navigation, Grafik (Systemskizze) | `app.py`, `grafik.py`, Vorlagen (`templates/`), `static/` |
| Rechenlogik | Prüfen der Eingaben, Berechnung, Rechenweg, Übungsaufgaben | Ordner `themen/`, `hilfen.py` |
| Daten | Austausch zwischen Oberfläche und Rechenlogik (Dictionaries und Listen), feste Einheiten, Rückgabeformate | festgelegt in `Notizen/Datenformat.md` (Version 0.3.12); es gibt keine Datenbank und keine Benutzerkonten |

Die Rechenmodule enthalten keinen Oberflächencode (kein Flask, kein HTML, keine Grafikbibliothek). Die Oberfläche enthält keine Rechen- und Prüflogik. Benutzereingaben werden nicht mit `eval()` verarbeitet.

```mermaid
flowchart LR
    N["Nutzer im Browser"] --> A["app.py (Flask)"]
    A -->|"daten (Dictionary)"| M["themen/*.py"]
    M --> H["hilfen.py"]
    M -->|"Ergebnis, Rechenweg, Fehler"| A
    A --> V["Vorlagen und Skizze (grafik.py, matplotlib)"]
    V --> N
```

**Abbildung 1:** Zusammenspiel von Oberfläche, Themenmodulen und Hilfsfunktionen.

## 2. Dateien und ihre Aufgaben

| Datei oder Ordner | Inhalt | Zuständig |
|---|---|---|
| `app.py` | Startet die Flask-Anwendung; enthält an einer Stelle die Liste der Themen (`THEMEN`); baut `daten` aus den Formularen anhand von `EINGABEFELDER`; ruft die Themenmodule auf | Mykyta Hurin |
| `grafik.py` | Systemskizze des Trägers mit matplotlib (`Figure`, nicht `pyplot`), Ausgabe als SVG | Mykyta Hurin |
| `templates/`, `static/` | Landingpage, Themenübersicht, Themenseiten (Rechnen, Theorie & Formeln, Übungsmodus), Rechenweg, Fehler- und Hinweisanzeige, Symbole je Thema (`templates/icons/<modul>.svg`), Stylesheet und JavaScript | Mykyta Hurin |
| `themen/auflager.py` | Hauptthema Auflagerreaktionen: Prüfung, Berechnung, Rechenweg, Erklärungen, Übungsaufgabe und Antwortprüfung | Maksym Afonin |
| `themen/schwerpunkt.py` | Schwerpunkt zusammengesetzter Flächen: Prüfung, Berechnung, Rechenweg | Maksym Afonin |
| `themen/reibung.py` | Haftung und Reibung (schiefe Ebene, Seilreibung): Prüfung, Berechnung, Rechenweg | Maksym Afonin |
| `hilfen.py` | Gemeinsame Funktionen: Zahlen einlesen, `seed` prüfen, Zahlen anzeigen, Bausteine für Fehler- und Ergebnisformate | Maksym Afonin |
| `test_themen.py` | Automatische Tests der Rechenmodule und von `hilfen.py`; läuft ohne Oberfläche | Maksym Afonin |
| `Pruefskripte/` | Zusätzliche Prüfungen der Rechenmodule (Orakel, Mutationstest, Fuzzing, Vergleich mit shapely, Stilprüfung); eigene Pakete in `requirements-pruef.txt` | Maksym Afonin |
| `requirements.txt` | Benötigte Bibliotheken (Flask, matplotlib) | beide |
| `README.md` | Themen, Installation, Start, Bedienung, Anleitung zum Ergänzen eines Themas | beide |
| `docs/`, `Notizen/` | Dokumentation (u. a. Konzept, Aufbau, Umsetzung, Validierung) und Notizen zu den Themen; `Notizen/Datenformat.md` | beide |

Jedes Themenmodul beginnt mit der Zeile `# Rechenkern M05-BD1-2627` und enthält die Funktionen `pruefe_eingabe_bd1`, `ermittle_ergebnis_bd1` und `ermittle_rechenweg_bd1` sowie die Konstante `EINGABEFELDER`. Jede Größe wird von einer eigenen Funktion mit Parametern und Rückgabewert berechnet; Ergebnis und Rechenweg nutzen dieselben Funktionen. Das Modul des Hauptthemas hat zusätzlich `erstelle_uebung_bd1`, `pruefe_antwort_bd1` und `ERKLAERUNGEN`.

## 3. Ablauf einer Berechnung

1. Die Nutzerin oder der Nutzer füllt das Formular aus. Die Oberfläche baut das Dictionary `daten` anhand von `EINGABEFELDER` des Moduls.
2. `ermittle_ergebnis_bd1(daten)` prüft die Eingaben mit den Funktionen aus `hilfen.py` und berechnet die Ergebnisse. Bei Fehlern liefert das Modul eine Liste von Fehlern mit Feldname und Text.
3. Bei gültigen Eingaben liefert das Modul Ergebnisse, optional eine Hauptaussage (`fazit`), Warnungen (`hinweise`) und Zusatzdaten (`extra`). `ermittle_rechenweg_bd1(daten)` liefert die Schritte des Rechenwegs.
4. Die Oberfläche zeigt Fehler oder Ergebnis, Rechenweg und im Hauptthema die Systemskizze (aus `grafik.py`) an.

Beim Übungsmodus ruft die Oberfläche `erstelle_uebung_bd1()` auf und merkt sich nur den `seed` der Aufgabe. Zur Prüfung erzeugt `pruefe_antwort_bd1(seed, antwort)` die Aufgabe neu, berechnet die Lösung und vergleicht sie mit einer Toleranz. Die Lösung wird nicht im Browser gespeichert.

## 4. Wie ein weiteres Thema ergänzt wird

Ein neues Thema braucht ein neues Modul und einen Eintrag in der Themenliste. Die vorhandenen Themenmodule bleiben unverändert.

1. In `themen/` ein neues Modul anlegen, zum Beispiel `knicken.py`. Die erste Zeile lautet `# Rechenkern M05-BD1-2627`.
2. `EINGABEFELDER` mit den Eingabefeldern des Themas schreiben (Feldarten `zahl`, `auswahl`, `bool`, `liste`, jeweils mit Einheit).
3. Die drei Funktionen `pruefe_eingabe_bd1`, `ermittle_ergebnis_bd1` und `ermittle_rechenweg_bd1` nach `Datenformat.md` schreiben. Für Zahlen und Anzeige die Funktionen aus `hilfen.py` verwenden.
4. Testfälle in `test_themen.py` ergänzen (Handrechnung und Beispiel aus einer Quelle).
5. Das Modul in `app.py` in die Themenliste `THEMEN` eintragen (Name, Modul, Kennzeichen Hauptthema). Themenübersicht und Navigation entstehen aus diesem Eintrag.
6. Ein Symbol `templates/icons/<modul>.svg` anlegen. Die Themenkarte bindet diese Datei ein; fehlt sie, erscheint ein Fehler.
7. Das Thema in `README.md` ergänzen.

Wenn ein Thema nur die vorhandenen Feldarten und Rückgabeformate verwendet, ist keine Änderung an den übrigen Vorlagen nötig. Eine eigene Skizze, Tabelle oder Grafik muss in der Oberfläche zusätzlich umgesetzt werden.

## 5. Stand der Umsetzung

| Teil | Stand (09.12.2026) |
|---|---|
| `Notizen/Datenformat.md` (Version 0.3.12) | vereinbart |
| `hilfen.py`, `themen/auflager.py`, `schwerpunkt.py`, `reibung.py` | umgesetzt und automatisch getestet (`test_themen.py`, 93 Tests) |
| Prüfung gegen Handrechnungen | siehe `docs/Validierung.md`; Lehrbuchbeispiele mit Quelle sind eingetragen (Gross u. a., Technische Mechanik 1) |
| `app.py`, `grafik.py`, Vorlagen | Oberfläche für alle drei Themen läuft; Funktionsprüfung im Browser (Datenformat 11.2) noch offen |
| `README.md`, `requirements.txt` | Entwurf vorhanden, einzelne Angaben noch zu ergänzen |

*Stand vor der Abgabe aktualisieren.*
