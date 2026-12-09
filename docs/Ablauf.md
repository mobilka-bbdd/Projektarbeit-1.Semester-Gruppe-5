# Use Case und User Flow

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 07.12.2026

## 1. Use Cases

### UC1 Auflagerreaktionen berechnen

| Punkt | Beschreibung |
|---|---|
| Akteur | Studierende/r |
| Ziel | Auflagerkräfte eines Einfeldträgers berechnen und den Rechenweg nachvollziehen |
| Vorbedingung | Das Tool läuft lokal und ist im Browser geöffnet |
| Auslöser | Die Nutzerin oder der Nutzer möchte eine eigene Aufgabe berechnen oder prüfen |

Standardablauf:
1. Die Landingpage wird geöffnet und über die Schaltfläche die Themenübersicht aufgerufen.
2. Das Thema Auflagerreaktionen am Einfeldträger wird gewählt.
3. Trägerlänge, Lagerpositionen, Einzellasten und Streckenlasten werden eingegeben. Die Einheit steht jeweils neben dem Feld.
4. Die Berechnung wird gestartet.
5. Das Tool zeigt die Auflagerkräfte, die Systemskizze, den Rechenweg und kurze Erklärungen zu den verwendeten Begriffen und Formeln.
6. Die Nutzerin oder der Nutzer kehrt zur Themenübersicht zurück.

Alternativablauf:
- Bei einer fehlerhaften Eingabe (leeres Feld, Text statt Zahl, unzulässiger Wert) zeigt das Tool eine verständliche Meldung. Die Eingabe wird korrigiert und die Berechnung erneut gestartet.
- Nach dem Ergebnis können die Werte geändert und neu berechnet werden.

Nachbedingung: Ergebnis mit Einheit, Skizze, Rechenweg und Erklärungen sind sichtbar.

### UC2 Übungsaufgabe lösen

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

Alternativablauf:
- Nach der Rückmeldung kann die Aufgabe erneut versucht oder eine neue Aufgabe angefordert werden. Der Lösungsweg kann auch nach einer richtigen Antwort angezeigt werden.
- Bei ungültiger Eingabe (zum Beispiel Text statt Zahl) erscheint eine verständliche Meldung. Die Eingabe wird korrigiert.
- Ist die Aufgabe ungültig (zum Beispiel nach einer veränderten Aufgabenkennung), erscheint die Meldung „Die Aufgabe ist ungültig. Bitte eine neue Aufgabe erzeugen.“ und eine neue Aufgabe wird angezeigt.

Nachbedingung: Die Nutzerin oder der Nutzer kennt das Ergebnis und kann den Lösungsweg nachvollziehen.

### UC3 Weiteres Thema berechnen

Der Ablauf entspricht UC1 für die Themen Schwerpunkt zusammengesetzter Flächen und Haftung und Reibung. Eingabe mit Prüfung, Ergebnis und Rechenweg sind vorgesehen. Skizze, Erklärungen und Übungsmodus gehören nur zum Hauptthema.

## 2. User Flow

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
    K -->|Werte ändern| H
    K -->|Zurück| B
    L --> M["Eigenes Ergebnis eingeben"]
    M --> N{"Eingabe gültig?"}
    N -->|Nein| O["Fehlermeldung anzeigen"]
    O -->|Eingabe korrigieren| M
    O -->|Aufgabe ungültig| L
    N -->|Ja| P{"Antwort richtig?"}
    P -->|Ja| Q["Rückmeldung: richtig"]
    P -->|Nein| R["Rückmeldung: Abweichung"]
    Q --> W{"Wie weiter?"}
    R --> W
    W -->|Nochmal versuchen| M
    W -->|Neue Aufgabe| L
    W -->|Lösungsweg anzeigen| S["Lösungsweg anzeigen"]
    W -->|Zurück| B
    S --> W

```

## 3. Erläuterung

- Die Systemskizze und die Erklärungen erscheinen nur im Hauptthema. Der Übungsmodus steht nur im Hauptthema zur Verfügung.
- Bei jeder Eingabe wird zuerst geprüft, ob alle Werte gültig sind. Fehlerhafte Eingaben führen zu einer verständlichen Meldung und zurück zur Eingabe.
- Nach einer Antwort im Übungsmodus kann die Nutzerin oder der Nutzer erneut versuchen, eine neue Aufgabe wählen, den Lösungsweg ansehen oder zur Themenübersicht zurückkehren.
- Von jeder Ergebnisseite führt ein Weg zurück zur Themenübersicht.
