## Interaktives Rechen- und Lerntool für Technische Mechanik

Projektarbeit im Modul M05 „Programmieren“  
Studiengang: Bauingenieurwesen digital (BD1)  
Hochschule: Technische Hochschule Würzburg-Schweinfurt  
Semester: Wintersemester 2026/27

> Entwicklungsstand: Das Projekt befindet sich im Aufbau.
> Die beschriebenen Funktionen sind geplant und noch nicht vollständig umgesetzt.

***1 Kurzbeschreibung:***\
Im Rahmen dieser Projektarbeit entwickeln wir eine lokale
Webanwendung in Python für Studierende im ersten und zweiten Semester.

Das Tool soll Aufgaben aus drei Themenbereichen der Technischen
Mechanik berechnen und den Rechenweg Schritt für Schritt darstellen.
Für ein Hauptthema sind zusätzlich eine grafische Darstellung,
Erklärungen und ein interaktiver Übungsmodus vorgesehen.

Die Anwendung wird modular aufgebaut, sodass später weitere Themen
ergänzt werden können.

***2 Team:***

| Teammitglied  | GitHub-Account |
| ------------- | -------------- |
| Maksym Afonin | mobilka-bbdd   |
| Mykyta Hurin  | ggyyrrkkaa     |

***3 Themen:***

| Nr. der Aufgabenstellung | Thema                                 | Rolle im Projekt |
| ------------------------ | ------------------------------------- | ---------------- |
| 2                        | Auflagerreaktionen am Einfeldträger   | Hauptthema       |
| 6                        | Schwerpunkt zusammengesetzter Flächen | Weiteres Thema   |
| 7                        | Haftung und Reibung                   | Weiteres Thema   |

Hauptthema: Auflagerreaktionen am Einfeldträger.

**Auflagerreaktionen am Einfeldträger:**\
Geplant ist die Berechnung der Auflagerreaktionen für Einzellasten
und Gleichstreckenlasten in beliebiger Lage. Es werden Träger
mit und ohne Kragarm berücksichtigt.

**Schwerpunkt zusammengesetzter Flächen:**\
Geplant ist die Berechnung des Flächenschwerpunktes für Flächen
aus Rechtecken, Dreiecken und Kreisen, einschließlich Aussparungen.
Die Teilflächen werden tabellarisch dargestellt.

**Haftung und Reibung:**\
Geplant ist die Untersuchung eines Körpers auf einer schiefen
Ebene. Das Tool soll bestimmen, ob der Körper haftet oder gleitet,
und den Grenzwinkel berechnen.

Zusätzlich wird die Seilreibung nach Euler-Eytelwein behandelt.

**Weiterführende Notizen:**

- [Themenübersicht](Notizen/Themenübersicht.md)
- [Auflagerreaktionen am Einfeldträger](Notizen/Auflagerreaktionen%20am%20Einfeldträger.md)
- [Schwerpunkt zusammengesetzter Flächen](Notizen/Schwerpunkt%20zusammengesetzter%20Flächen.md)
- [Haftung und Reibung](Notizen/Haftung%20und%20Reibung.md)
- [Materialien und Aufgabenstellung](Ressourcen/Ressourcen.md)
- [Konzept, Use Case und User Flow](docs/Konzept,%20Use%20Case%20und%20User%20Flow.md)
- [Datenformat](Notizen/Datenformat.md)

***4 Geplanter Funktionsumfang:***\
**Alle drei Themen:**
- Eingabe der erforderlichen Größen mit Einheiten
- Unterstützung von Dezimalzahlen mit Punkt und Komma
- Prüfung der Eingaben und verständliche Fehlermeldungen
- Ergebnisse mit Einheiten und sinnvoller Rundung
- Schrittweiser Rechenweg mit Formeln, eingesetzten Zahlen und Zwischenergebnissen
- Einheitliche Bedienung und Navigation

**Zusätzlich für das Hauptthema:**
- Grafik, die sich an die Eingaben anpasst
- Kurze Erklärungen der Begriffe und Formeln mit Quellen
- Übungsaufgaben mit zufälligen, sinnvollen Werten
- Prüfung der Nutzerantwort mit Toleranz
- Rückmeldung und Lösungsweg auf Wunsch





