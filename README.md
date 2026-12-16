# Interaktives Rechen- und Lerntool für Technische Mechanik

Projektarbeit im Modul M05 „Programmieren“  
Studiengang: Bauingenieurwesen digital (BD1)  
Hochschule: Technische Hochschule Würzburg-Schweinfurt  
Semester: Wintersemester 2026/27

> Entwicklungsstand: Das Projekt befindet sich im Aufbau.
> Die Rechenmodule aller drei Themen mit Erklärungen, Mini-Test und Tests sind
> umgesetzt, die Oberfläche wird noch abgestimmt und geprüft. Abschnitt 5 zeigt den aktuellen Stand.

## 1. Kurzbeschreibung

Im Rahmen dieser Projektarbeit entwickeln wir eine lokale
Webanwendung in Python für Studierende im ersten und zweiten Semester.

Das Tool soll Aufgaben aus drei Themenbereichen der Technischen
Mechanik berechnen und den Rechenweg Schritt für Schritt darstellen.
Für ein Hauptthema sind zusätzlich eine grafische Darstellung,
Erklärungen und ein interaktiver Übungsmodus vorgesehen.

Die Anwendung ist modular aufgebaut, sodass später weitere Themen
ergänzt werden können.

## 2. Team

| Teammitglied  | GitHub-Account |
| ------------- | -------------- |
| Maksym Afonin | mobilka-bbdd   |
| Mykyta Hurin  | ggyyrrkkaa     |

## 3. Themen

| Nr. der Aufgabenstellung | Thema                                 | Rolle im Projekt |
| ------------------------ | ------------------------------------- | ---------------- |
| 2                        | Auflagerreaktionen am Einfeldträger   | Hauptthema       |
| 6                        | Schwerpunkt zusammengesetzter Flächen | Weiteres Thema   |
| 7                        | Haftung und Reibung                   | Weiteres Thema   |

Hauptthema: Auflagerreaktionen am Einfeldträger.

### Auflagerreaktionen am Einfeldträger

Berechnet werden die Auflagerreaktionen für Einzellasten
und Gleichstreckenlasten in beliebiger Lage. Es werden Träger
mit und ohne Kragarm berücksichtigt. Zum Hauptthema gehören außerdem
eine Systemskizze, Erklärungen mit Quellen, ein Mini-Test und ein Übungsmodus.

Erweiterung (Datenformat Version 0.4.0): Einzellasten dürfen schräg wirken
(Winkel zur Trägerachse, ohne Angabe 90°), außerdem gibt es Einzelmomente. Bei
schrägen Lasten kommt die waagerechte Reaktion A_H im Festlager A als
zusätzliches Ergebnis hinzu.

### Schwerpunkt zusammengesetzter Flächen

Berechnet wird der Flächenschwerpunkt für Flächen aus Rechtecken,
Dreiecken und Kreisen, einschließlich Aussparungen. Aussparungen zählen
mit negativer Fläche. Die Teilflächen werden tabellarisch dargestellt.
Eine Skizze zeigt die Teilflächen, ihre Schwerpunkte und den Gesamtschwerpunkt.

### Haftung und Reibung

Untersucht wird ein Körper auf einer schiefen Ebene. Das Tool bestimmt,
ob der Körper haftet oder gleitet, und berechnet den Grenzwinkel
(Erdbeschleunigung g = 9,81 m/s²).

Zusätzlich wird die Seilreibung nach Euler-Eytelwein behandelt:
aus einer bekannten Seilkraft (S1 oder S2) wird die andere berechnet.

Erweiterung (Datenformat Version 0.4.0): Zur schiefen Ebene kann eine äußere
Kraft F angegeben werden (parallel zur Ebene oder waagerecht gegen den Hang).
Das Tool berechnet dann den Bereich von F, in dem der Körper in Ruhe bleibt.

### Weiterführende Notizen

- [Themenübersicht](Notizen/Themenübersicht.md)
- [Auflagerreaktionen am Einfeldträger](Notizen/Auflagerreaktionen%20am%20Einfeldträger.md)
- [Schwerpunkt zusammengesetzter Flächen](Notizen/Schwerpunkt%20zusammengesetzter%20Flächen.md)
- [Haftung und Reibung](Notizen/Haftung%20und%20Reibung.md)
- [Dokumentation](docs/Dokumentation.md)
- [Datenformat](Notizen/Datenformat.md)
- [Materialien und Aufgabenstellung](Ressourcen/Ressourcen.md)

## 4. Funktionsumfang

### Alle drei Themen

- Eingabe der erforderlichen Größen mit Einheiten
- Unterstützung von Dezimalzahlen mit Punkt und Komma
- Prüfung der Eingaben und verständliche Fehlermeldungen
- Ergebnisse mit Einheiten und sinnvoller Rundung
- Schrittweiser Rechenweg mit Formeln, eingesetzten Zahlen und Zwischenergebnissen
- Einheitliche Bedienung und Navigation
- Kurze Erklärungen der Begriffe und Formeln mit Quellen (Buch und Seite)
- Mini-Test zur Theorie: drei Fragen je Thema mit drei Antworten, genau eine ist richtig, zu jeder Antwort eine Begründung
- Skizze zu den Eingaben (Träger mit Lasten, Teilflächen mit Schwerpunkt, schiefe Ebene oder Seil)

### Zusätzlich für das Hauptthema

- Skizze, die sich an die Eingaben anpasst
- Übungsaufgaben mit zufälligen, sinnvollen Werten
- Prüfung der Nutzerantwort mit Toleranz
- Rückmeldung und Lösungsweg auf Wunsch

## 5. Entwicklungsstand

- [x] Zwei Themen ausgewählt
- [x] Grundstruktur des Repositorys angelegt
- [x] Drittes Thema ausgewählt
- [x] Hauptthema festgelegt
- [x] Konzept und messbare Ziele formuliert
- [x] Use Case und User Flow erstellt
- [ ] Zwei Oberflächenvarianten entworfen und bewertet
- [x] Datenformat mit den Erweiterungen (schräge Lasten, Momente, Kraft F, Mini-Test) vereinbart (Version 0.4.0)
- [x] Erklärungen mit Quellen und Mini-Test in allen drei Themenmodulen
- [x] Webframework festgelegt (Flask)
- [x] Rechenmodule aller drei Themen implementiert
- [x] Automatisierte Tests umgesetzt (`test_themen.py`)
- [ ] Landingpage und Themenübersicht umgesetzt
- [ ] Übungsmodus für das Hauptthema umgesetzt
- [ ] Usability-Test durchgeführt und ausgewertet
- [ ] Dokumentation fertiggestellt

## 6. Technische Voraussetzungen

- Python 3.11 oder neuer
- Ein aktueller Webbrowser
- pip zur Installation der Abhängigkeiten
- Optional: Git zum Klonen des Repositorys

Webframework: Flask.

## 7. Installation

> Die folgende Anleitung wird nach Umsetzung der Anwendung
> auf einem zweiten Rechner überprüft und bei Bedarf angepasst.

### 7.1 Projekt herunterladen

Das Repository über „Code → Download ZIP“ herunterladen
und entpacken oder mit Git klonen.

Anschließend ein Terminal im Projektordner öffnen.

### 7.2 Virtuelle Umgebung erstellen

```bash
python -m venv .venv
```

Falls Python auf dem System über `python3` aufgerufen wird:

```bash
python3 -m venv .venv
```

### 7.3 Virtuelle Umgebung aktivieren

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 7.4 Abhängigkeiten installieren

```bash
python -m pip install -r requirements.txt
```

Die Datei requirements.txt enthält die tatsächlich verwendeten Bibliotheken
(Flask und matplotlib).

## 8. Anwendung starten

Bei aktivierter virtueller Umgebung im Projektordner:

```bash
python app.py
```

Falls Python über `python3` aufgerufen wird:

```bash
python3 app.py
```

Anschließend im Browser die Adresse http://127.0.0.1:5000 öffnen.
Die Adresse steht auch im Terminal. Zum Beenden im Terminal `Strg + C`
drücken.

TODO: Startbefehl und Adresse nach dem Test auf einem zweiten Rechner bestätigen.

## 9. Bedienung

> Ablauf; nach Fertigstellung mit der tatsächlichen
> Benutzeroberfläche abgleichen.

1. Anwendung starten und die lokale Adresse im Browser öffnen.
2. Auf der Landingpage zur Themenübersicht wechseln.
3. Ein Thema auswählen.
4. Die erforderlichen Werte eingeben.
5. Die Berechnung ausführen.
6. Ergebnisse und Rechenweg ansehen.
7. Über die Navigation zur Themenübersicht zurückkehren.

Alle Themen haben die Bereiche „Rechnen“ und „Theorie“ (Erklärungen mit
Quellen und Mini-Test; Entscheidung vom 15.12.2026). Beim Hauptthema gibt es
zusätzlich den Übungsmodus mit zufälligen Aufgaben. Bei den anderen Themen
gibt es keinen Übungsmodus.

### Bildschirmfoto

TODO: Mindestens ein Bildschirmfoto der fertigen Anwendung
einfügen und die dargestellte Bedienung kurz erläutern.

## 10. Verwendete Bibliotheken

| Bibliothek | Zweck |
|---|---|
| Flask | Webanwendung, die lokal im Browser läuft |
| matplotlib | Systemskizze beim Hauptthema (Klasse `Figure`) |

Aus der Python-Standardbibliothek werden unter anderem `math`, `random`,
`decimal` und `re` verwendet. Die Paketversionen stehen in requirements.txt.

## 11. Projektstruktur

| Pfad             | Inhalt                                                                         |
| ---------------- | ------------------------------------------------------------------------------ |
| app.py           | Start der Webanwendung, Seiten und zentrale Themenliste `THEMEN`               |
| themen/          | Rechenlogik der einzelnen Themen ohne Oberflächencode (auflager, schwerpunkt, reibung) |
| grafik.py        | Systemskizze des Hauptthemas (matplotlib)                                      |
| templates/       | HTML-Vorlagen der Oberfläche                                                   |
| static/          | Stylesheet und kleines Skript der Oberfläche                                   |
| test_themen.py   | Automatisierte Tests ohne Benutzeroberfläche                                   |
| Pruefskripte/    | Zusätzliche Prüfungen der Rechenmodule (Orakel, Mutationstest, Fuzzing, Stil); eigene Pakete in `requirements-pruef.txt`, für den Betrieb nicht nötig |
| requirements.txt | Benötigte Python-Pakete                                                        |
| README.md        | Projektübersicht und Anleitung                                                 |
| docs/            | Projektdokumentation und zugehörige Abbildungen                                |
| Notizen/         | Fachliche Notizen und Planung                                                  |
| Ressourcen/      | Aufgabenstellung und weitere Materialien                                       |
| hilfen.py        | Gemeinsame Hilfsfunktionen für alle Themen (Zahleneingabe, Einheiten, Rundung) |

Die Themen sind an einer Stelle eingetragen: im Dictionary `THEMEN` in
app.py. Themenübersicht, Navigation und Eingabeformular entstehen aus diesem
Eintrag und aus der Konstanten `EINGABEFELDER` des jeweiligen Moduls.
Die Rechenlogik in themen/ enthält keinen Oberflächencode.

## 12. Tests und Validierung

Für jedes Thema werden mindestens zwei Testfälle dokumentiert:

1. Eine vollständige Handrechnung.
2. Ein Beispiel aus der TM-Vorlesung oder einem Lehrbuch mit Quelle.

Sollwert, Istwert und Abweichung werden tabellarisch verglichen.
Die Testfälle werden zusätzlich in test_themen.py implementiert
und ohne Benutzeroberfläche ausgeführt.

Testbefehl (bei aktivierter virtueller Umgebung, ohne Oberfläche):

```bash
python test_themen.py
```

Die Ausgabe zeigt für die Validierungsfälle Soll, Ist und Abweichung.
Am Ende werden offene Punkte aufgelistet (z. B. noch fehlende Quellen).

Getestet werden auch die Erweiterungen (schräge Einzellast, Einzelmoment,
Kraft F auf der schiefen Ebene) sowie Erklärungen und Mini-Test (Format,
Quellenangaben, richtige Antwort, Begründungen).

Zusätzliche Prüfungen der Rechenmodule liegen in `Pruefskripte/` (Beschreibung
in docs/Validierung.md, Abschnitt 7). Ihre Pakete stehen in
`Pruefskripte/requirements-pruef.txt` und werden nur dafür gebraucht.

Validierungsnachweise: Die Tabellen mit Soll, Ist und Abweichung stehen in
[docs/Validierung.md](docs/Validierung.md).

TODO: Handrechnungen als Foto in einer Anlage ergänzen und hier verlinken (für Schwerpunkt liegt eine Handrechnung als Bild in `docs/abbildungen/`, siehe `docs/Validierung.md` Abschnitt 3.4).

## 13. Weiteres Thema ergänzen

Die Schnittstelle zwischen Oberfläche und Rechenmodulen ist in
[Notizen/Datenformat.md](Notizen/Datenformat.md) beschrieben.
Die vorhandenen Themenmodule bleiben unverändert.

1. Ein neues Python-Modul im Ordner themen anlegen, z. B. `themen/knicken.py`.
   Als erste Zeile eintragen:

   ```python
   # Rechenkern M05-BD1-2627
   ```

2. Im Modul die Konstante `EINGABEFELDER` anlegen. Sie beschreibt die
   Eingabefelder (Name, Beschriftung, Art, Einheit). Aus ihr baut die
   Oberfläche das Formular. Beispiel: `themen/reibung.py`.

3. Die Konstanten `ERKLAERUNGEN` (Begriffe mit Quelle) und `MINI_TEST`
   (drei Fragen mit je drei Antworten, Aufbau in `Notizen/Datenformat.md`,
   Abschnitt 7.4) ergänzen. Die Quellen stehen zentral in `hilfen.py`
   (`QUELLE_BUCH`, `QUELLE_AUFGABEN`). Der Übungsmodus (`erstelle_uebung_bd1`,
   `pruefe_antwort_bd1`) ist nur beim Hauptthema nötig.

4. Drei Funktionen mit demselben Namen wie in den vorhandenen Modulen
   implementieren. Jede erhält ein Dictionary `daten`:

   - `pruefe_eingabe_bd1(daten)` wandelt Texte in Zahlen um und prüft sie.
     Bei Fehlern kommt `{"ok": False, "fehler": [{"feld": ..., "text": ...}]}`
     zurück.
   - `ermittle_ergebnis_bd1(daten)` ruft die Prüfung auf und berechnet die
     Ergebnisse. Rückgabe: `{"ok": True, "daten": ..., "ergebnisse": [...],
     "extra": ..., "hinweise": [...]}`.
   - `ermittle_rechenweg_bd1(daten)` liefert die Schritte als Liste von
     Dictionaries mit `titel`, `formel`, `einsetzen` und `ergebnis`.

   Zahlen aus Eingabefeldern, Fehlermeldungen und Rundung übernehmen die
   Hilfsfunktionen aus `hilfen.py` (`text_zu_zahl`, `fehler_eintrag`,
   `ergebnis_eintrag`, `formatiere_wert`).

5. In app.py im Dictionary `THEMEN` einen Eintrag ergänzen. Er enthält
   die Nummer als Schlüssel sowie `nr`, `name`, `kurz`, `haupt` und `modul`
   (Name der Moduldatei ohne `.py`):

   ```python
   10: {
       "nr": "10",
       "name": "Knicken nach Euler",
       "kurz": "Kritische Last für die vier Eulerfälle.",
       "haupt": False,
       "modul": "knicken",
   },
   ```

6. Ein Symbol `templates/icons/<modul>.svg` für die Themenkarte ergänzen,
   hier `templates/icons/knicken.svg` (Muster: die vorhandenen Dateien
   in diesem Ordner).

7. Mindestens zwei validierte Testfälle in test_themen.py ergänzen
   (eine Handrechnung und ein Beispiel mit Quelle) und die Tests ausführen.

8. Anwendung starten und Themenübersicht, Berechnung und Rechenweg prüfen.
   Die Dokumentation aktualisieren.

TODO: Schritte 5 und 6 mit einem echten Beispielthema auf einem zweiten
Rechner nachvollziehen.

## 14. Dokumentation und Quellen

- [Dokumentationsordner](docs/)
- [Entwurf der Oberfläche](docs/Entwurf.md)
- [Validierung](docs/Validierung.md)
- [Datenformat, Version 0.4.0](Notizen/Datenformat.md)
- [Ressourcenübersicht](Ressourcen/Ressourcen.md)

TODO: Link zur fertigen Projektdokumentation ergänzen.

### Fachliteratur

- Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: *Technische Mechanik 1,
  Statik*. 14. Auflage, Springer Vieweg, Berlin 2019.
  DOI: [10.1007/978-3-662-59157-4](https://doi.org/10.1007/978-3-662-59157-4)
  (Beispiele und Formeln für die Validierung, Seitenangaben in
  `docs/Validierung.md` und in den Erklärungen der Themenmodule)
- Gross, D.; Ehlers, W.; Wriggers, P.; Schröder, J.; Müller, R.: *Formeln und
  Aufgaben zur Technischen Mechanik 1, Statik*. 13. Auflage, Springer Vieweg,
  Berlin 2021 (zum Nachschlagen von Aufgabenstellungen)

Die Bücher wurden über die Bibliothek der THWS genutzt. Sie liegen nicht im
Repository; Seiten, Abbildungen und Texte daraus werden nicht übernommen.
Aus den Beispielen verwenden wir nur die Formeln und selbst gewählte Zahlen.

TODO: Weitere fachliche Quellen (Vorlesungsskript) mit nachvollziehbaren
Angaben ergänzen.

## 15. Einsatz von KI

Eingesetzt werden Claude (Rechenmodule, Tests, Oberfläche) und Perplexity (Texte,
Gegenprüfung). TODO: Aufgaben und Anteile beider Teammitglieder prüfen und anpassen.

Der KI-Einsatz wird in der Projektdokumentation beschrieben.
Dort werden auch ein hilfreiches und ein fehlerhaftes KI-Ergebnis
sowie die eigenen Überarbeitungen erläutert.
