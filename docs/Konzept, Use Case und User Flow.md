***Konzept, Use Case und User Flow***\
Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik
Modul: M05 Programmieren, BD1, THWS, WS 2026/27
Stand: 01.12.2026

**1 Konzept**:\
***1.1 Problem***\
Studierende der ersten Semester lösen Aufgaben der Technischen Mechanik meist von Hand. Fehler im Rechenweg bleiben dabei oft unbemerkt. Es fehlt eine einfache Möglichkeit, eigene Ergebnisse schnell zu prüfen, den Rechenweg nachzuvollziehen und Aufgaben gezielt zu üben.

***1.2 Nutzer***\
Zielgruppe sind Studierende im ersten und zweiten Semester, die Grundaufgaben der Technischen Mechanik lösen und üben möchten. Sie kennen die Grundlagen der Technischen Mechanik, haben aber keine Programmiererfahrung und möchten das Tool ohne Einarbeitung bedienen.

***1.3 Lösungsidee***\
Das Tool ist eine Webanwendung in Python, die lokal im Browser läuft. Es behandelt drei Themen:
- Auflagerreaktionen am Einfeldträger (Hauptthema)
- Schwerpunkt zusammengesetzter Flächen
- Haftung und Reibung

Es soll Aufgaben berechnen, den Rechenweg Schritt für Schritt zeigen und für das Hauptthema einen Übungsmodus mit Rückmeldung anbieten. Die Rechenlogik wird von der Oberfläche getrennt, damit später weitere Themen ergänzt werden können.

***1.4 Ziele mit Kennwert***\

| Nr. | Ziel | Kennwert | Messung |
|---|---|---|---|
| Z1 | Einfache Bedienung | Mindestens 2 von 3 Testpersonen lösen die erste Übungsaufgabe im Hauptthema in unter 5 Minuten ohne Hilfe. | Usability-Test mit drei Personen |
| Z2 | Richtige Ergebnisse | Alle Testfälle der drei Themen weichen höchstens 0,1 % vom Sollwert ab. | test_themen.py und Validierungstabellen |
| Z3 | Verständliche Fehlermeldungen | Bei 10 vorbereiteten fehlerhaften Eingaben (leeres Feld, Text statt Zahl, negative Länge u. a.) erscheint jedes Mal eine verständliche Meldung und das Tool stürzt nicht ab. | Testliste mit 10 Eingaben |

Die Kennwerte werden am Ende des Projekts gemessen und in der Dokumentation (Schritt Ergebnis) ausgewertet.

***1.5 Abgrenzung***\
Nicht Teil der ersten Version sind Nutzerkonten, dauerhaftes Speichern des Lernstands und die Veröffentlichung im Internet. Diese Punkte können später als freiwillige Erweiterungen geprüft werden.

**2 Use Cases**:\
***UC1 Auflagerreaktionen berechnen***

| Punkt | Beschreibung |
|---|---|
| Akteur | Studierende/r |
| Ziel | Auflagerkräfte eines Einfeldträgers berechnen und den Rechenweg nachvollziehen |
| Vorbedingung | Das Tool läuft lokal und ist im Browser geöffnet |
| Auslöser | Die Nutzerin oder der Nutzer möchte eine eigene Aufgabe berechnen oder prüfen |

Standardablauf:
1. Die Landingpage wird geöffnet und über die Schaltfläche die Themenübersicht aufgerufen.
2. Das Thema Auflagerreaktionen am Einfeldträger wird gewählt.
3. Trägerlänge, Lagerpositionen, Einzellasten und Streckenlasten werden mit Einheiten eingegeben.
4. Die Berechnung wird gestartet.
5. Das Tool zeigt die Auflagerkräfte, die Systemskizze und den Rechenweg.
6. Die Nutzerin oder der Nutzer kehrt zur Themenübersicht zurück.

Alternativablauf: Bei einer fehlerhaften Eingabe (leeres Feld, Text statt Zahl, unzulässiger Wert) zeigt das Tool eine verständliche Meldung. Die Eingabe wird korrigiert und die Berechnung erneut gestartet.

Nachbedingung: Ergebnis mit Einheit, Skizze und Rechenweg sind sichtbar.

***UC2 Übungsaufgabe lösen***

| Punkt | Beschreibung |
|---|---|
| Akteur | Studierende/r |
| Ziel | Das eigene Verständnis mit einer Zufallsaufgabe prüfen |
| Vorbedingung | Das Hauptthema Auflagerreaktionen ist geöffnet |
| Auslöser | Die Nutzerin oder der Nutzer möchte üben |

Standardablauf:
1. Der Übungsmodus wird gewählt.
2. Das Tool stellt eine Aufgabe mit zufälligen, sinnvollen Werten.
3. Die gesuchten Auflagerkräfte werden berechnet und eingegeben.
4. Das Tool prüft die Antwort mit einer Toleranz.
5. Die Rückmeldung zeigt, welche Werte stimmen.
6. Auf Wunsch wird der vollständige Lösungsweg angezeigt.

Alternativablauf: Bei falscher Antwort kann die Aufgabe erneut versucht oder eine neue Aufgabe angefordert werden. Bei ungültiger Eingabe (zum Beispiel Text statt Zahl) erscheint eine verständliche Meldung.

Nachbedingung: Die Nutzerin oder der Nutzer kennt das Ergebnis und kann den Lösungsweg nachvollziehen.

***UC3 Weiteres Thema berechnen***\
Der Ablauf entspricht UC1 für die Themen Schwerpunkt zusammengesetzter Flächen und Haftung und Reibung. Eingabe mit Prüfung, Ergebnis und Rechenweg sind vorgesehen. Skizze und Übungsmodus gehören nur zum Hauptthema.

**3 User Flow**:

```mermaid
flowchart TD
    A["Landingpage"] --> B["Themenübersicht"]
    B --> C{"Thema wählen"}
    C -->|Auflagerreaktionen| D{"Rechnen oder Üben?"}
    C -->|Schwerpunkt| H["Werte eingeben"]
    C -->|Haftung und Reibung| H
    D -->|Rechnen| H
    D -->|Üben| L["Aufgabe anzeigen"]
    H --> I{"Eingabe gültig?"}
    I -->|Nein| J["Fehlermeldung anzeigen"]
    J --> H
    I -->|Ja| K["Ergebnis und Rechenweg anzeigen"]
    K --> B
    L --> M["Eigenes Ergebnis eingeben"]
    M --> N{"Eingabe gültig?"}
    N -->|Nein| O["Fehlermeldung anzeigen"]
    O --> M
    N -->|Ja| P{"Antwort richtig?"}
    P -->|Ja| Q["Rückmeldung: richtig"]
    P -->|Nein| R["Rückmeldung: Abweichung"]
    Q --> S["Lösungsweg auf Wunsch"]
    R --> S
    S --> B
```

**Erläuterung**:
- Die Systemskizze erscheint nur im Hauptthema. Der Übungsmodus steht nur im Hauptthema zur Verfügung.
- Bei jeder Eingabe wird zuerst geprüft, ob alle Werte gültig sind. Fehlerhafte Eingaben führen zu einer verständlichen Meldung und zurück zur Eingabe.
- Von jeder Ergebnisseite führt ein Weg zurück zur Themenübersicht.
