# Konzept

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 07.12.2026

## 1. Problem

Studierende der ersten Semester lösen Aufgaben der Technischen Mechanik meist von Hand. Fehler im Rechenweg bleiben dabei oft unbemerkt. Es fehlt eine einfache Möglichkeit, eigene Ergebnisse schnell zu prüfen, den Rechenweg nachzuvollziehen und Aufgaben gezielt zu üben.

## 2. Nutzer

Zielgruppe sind Studierende im ersten und zweiten Semester, die Grundaufgaben der Technischen Mechanik lösen und üben möchten. Sie kennen die Grundlagen der Technischen Mechanik, haben aber keine Programmiererfahrung und möchten das Tool ohne Einarbeitung bedienen.

## 3. Lösungsidee

Das Tool ist eine Webanwendung in Python, die lokal im Browser läuft. Es behandelt drei Themen:
- Auflagerreaktionen am Einfeldträger (Hauptthema)
- Schwerpunkt zusammengesetzter Flächen
- Haftung und Reibung

Es berechnet Aufgaben, zeigt den Rechenweg Schritt für Schritt und bietet für das Hauptthema Erklärungen, eine Systemskizze und einen Übungsmodus mit Rückmeldung. Die Rechenlogik wird von der Oberfläche getrennt, damit später weitere Themen ergänzt werden können.

## 4. Ziele mit Kennwert

| Nr. | Ziel | Kennwert | Messung |
|---|---|---|---|
| Z1 | Einfache Bedienung | Mindestens 2 von 3 Testpersonen lösen die erste Übungsaufgabe im Hauptthema in unter 5 Minuten ohne Hilfe. | Usability-Test mit drei Personen |
| Z2 | Richtige Ergebnisse | Alle Testfälle der drei Themen weichen höchstens 0,1 % vom Sollwert ab. Ist der Sollwert null oder sehr klein, gilt stattdessen eine absolute Abweichung von höchstens 0,001 in der Einheit der Größe. | test_themen.py und Validierungstabellen |
| Z3 | Verständliche Fehlermeldungen | Bei 10 vorbereiteten fehlerhaften Eingaben (leeres Feld, Text statt Zahl, negative Länge u. a.) erscheint jedes Mal eine verständliche Meldung und das Tool stürzt nicht ab. | Testliste mit 10 Eingaben |

Die Kennwerte werden am Ende des Projekts gemessen und in der Dokumentation (Schritt Ergebnis) ausgewertet. Die Toleranz in Z2 gilt für die Testfälle der Validierung. Sie ist von der Toleranz zu trennen, mit der der Übungsmodus Antworten von Nutzerinnen und Nutzern prüft (1 % relativ, 0,01 kN absolut).

## 5. Abgrenzung

Nicht Teil der ersten Version sind Nutzerkonten, dauerhaftes Speichern des Lernstands und die Veröffentlichung im Internet. Diese Punkte können später als freiwillige Erweiterungen geprüft werden.

## 6. Weitere Unterlagen

Use Cases und User Flow stehen in `Ablauf.md`. Die Schnittstelle zwischen Oberfläche und Rechenmodulen steht im `Datenformat.md`.
