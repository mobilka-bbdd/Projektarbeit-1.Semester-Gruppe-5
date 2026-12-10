# Usability-Test

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 10.12.2026 (Entwurf des Testplans, Abgabe am 21.12.2026)

## 1. Ziel des Tests

Der Test prüft, ob Studierende ohne Vorkenntnisse des Tools das Hauptthema (Auflagerreaktionen am Einfeldträger) ohne Hilfe bedienen können. Er misst das Ziel **Z1** aus `Konzept.md`:

> Mindestens 2 von 3 Testpersonen lösen die erste Übungsaufgabe im Hauptthema in unter 5 Minuten ohne Hilfe.

Daneben sammelt der Test Befunde zur Bedienung (Stolperstellen, unklare Begriffe, fehlende Hinweise). Das Ziel **Z3** (verständliche Fehlermeldungen) wird getrennt mit der Testliste aus zehn fehlerhaften Eingaben gemessen (siehe `Validierung.md`, Tabelle 12) und nicht in diesem Test.

## 2. Testpersonen

Gefordert sind drei Personen, die nicht am Projekt beteiligt sind. Die Zielgruppe des Tools (siehe `Konzept.md`) sind Studierende im ersten oder zweiten Semester. Wünschenswert sind deshalb Grundkenntnisse der Technischen Mechanik (Auflagerreaktionen, Schwerpunkt) und keine Programmiererfahrung; das Semester ist nicht entscheidend. Verschiedene Vorkenntnisse sind von Vorteil, weil sie unterschiedliche Befunde liefern.

| Person | Rolle / Hintergrund | Termin | Stand |
|---|---|---|---|
| P1 | TODO | TODO | offen |
| P2 | TODO | TODO | offen |
| P3 | TODO | TODO | offen |

Im Protokoll und in der Dokumentation erscheinen nur „P1“ bis „P3“ und der Hintergrund in Stichworten, keine Namen. Die Personen werden vor dem Test informiert, dass nicht sie, sondern das Tool getestet wird, und willigen in die Aufzeichnung der Beobachtungen ein.

## 3. Aufgaben

Jede Person bearbeitet drei Aufgaben am Hauptthema, ohne Hilfe. Die Aufgaben bauen aufeinander auf und decken die Bereiche Berechnen, Rechenweg lesen und Üben ab. Jede Aufgabe steht auf einer eigenen Karte; die Sollwerte kennt nur die Beobachterin oder der Beobachter.

| Nr. | Aufgabe für die Testperson | Bereich | Sollwert |
|---|---|---|---|
| A1 | „Ein 6 m langer Träger liegt bei 0 m (Lager A) und bei 6 m (Lager B). Bei 2 m wirkt eine Kraft von 12 kN. Wie groß sind die Auflagerkräfte A und B?“ | Berechnen mit Einzellast, Ergebnis ablesen | A = 8 kN, B = 4 kN |
| A2 | „Derselbe Träger trägt jetzt von 0 m bis 4 m eine Last von 5 kN/m. Wie groß ist die Ersatzkraft dieser Last und wo greift sie an? Schauen Sie dazu in den Rechenweg.“ | Streckenlast eingeben, Rechenweg lesen | Q = 20 kN bei x = 2 m (zusätzlich A = 13,33 kN, B = 6,67 kN) |
| A3 | „Lösen Sie die erste Übungsaufgabe im Übungsmodus und lesen Sie die Rückmeldung.“ | Übungsmodus (Messung von Z1) | Rückmeldung „Richtig“ oder Lösungsweg angesehen |

Hinweise zur Durchführung der Aufgaben:
- Die Zeit für A3 läuft ab dem Öffnen des Übungsmodus bis zur Rückmeldung des Tools.
- „Ohne Hilfe“ heißt: Die Beobachterin oder der Beobachter gibt keine Hinweise zur Bedienung. Nachfragen werden freundlich zurückgegeben („Was würden Sie jetzt tun?“). Eine Hilfe, die doch nötig wird, wird als solche notiert.
- Nach 5 Minuten ohne Erfolg wird die Aufgabe abgebrochen und als „nicht gelöst“ gewertet.

## 4. Durchführung

Ort und Gerät: Das Tool läuft lokal auf einem der Rechner des Teams im Browser. Der Startzustand ist bei allen Personen gleich (Startseite, keine Eingaben).

Ablauf pro Person (etwa 20 Minuten):

1. Begrüßung und Erklärung (2 Minuten): Zweck des Tests, „Wir testen das Tool, nicht Sie“, die Bitte, laut zu denken.
2. Aufgaben A1 bis A3 nacheinander, jeweils mit Karte.
3. Kurzes Gespräch (3 Fragen, siehe unten).
4. Dank und Rückfrage, ob Notizen anonym verwendet werden dürfen.

Fragen zum Schluss:
- Was war am unklarsten?
- Was hat Ihnen am besten geholfen?
- Würden Sie das Tool zum Üben nutzen? Was fehlt?

Rollen: Eine Person des Teams führt durch den Test, die andere schreibt das Protokoll. Der Test wird bis zum **10.01.2027** durchgeführt.

## 5. Messgrößen

| Größe | Erhebung | Bezug |
|---|---|---|
| Zeit bis zum Ergebnis bei A1, A2 und A3 | Stoppuhr | Z1 (nur A3) |
| Lösung ohne Hilfe (ja/nein) | Beobachtung | Z1 |
| Anzahl Fehlversuche (Fehlermeldungen, falsche Antworten) | Beobachtung | Befund |
| Stolperstellen und Aussagen beim lauten Denken | Notiz | Befund |
| Zufriedenheit insgesamt (1 = schlecht bis 5 = sehr gut) | Frage am Ende | Befund |

**Auswertung von Z1:** Z1 ist erreicht, wenn mindestens zwei von drei Personen A3 in unter 5 Minuten ohne Hilfe lösen.

## 6. Protokollvorlage

Pro Person wird eine Tabelle ausgefüllt.

**Person P_ (Hintergrund: _, Datum: _, Beobachter/in: _)**

| Aufgabe | Zeit | Ohne Hilfe | Fehlversuche | Beobachtungen / Zitate |
|---|---|---|---|---|
| A1 | | | | |
| A2 | | | | |
| A3 | | | | |

Zufriedenheit (1 bis 5): _ · Antworten auf die drei Schlussfragen: _

## 7. Befunde und Änderungen

Diese Tabelle wird nach dem Test ausgefüllt. Jeder Befund wird einem Usability-Grundsatz aus der Vorlesung zugeordnet; die Änderung wird mit einem Bild vor und nach der Umsetzung belegt.

| Nr. | Befund (wer, wo, was) | Usability-Grundsatz (Vorlesung) | Änderung | Bild vorher / nachher |
|---|---|---|---|---|
| B1 | TODO | TODO | TODO | TODO |

Die Änderungen werden bis zur Betreuung 03 am 13.01.2027 umgesetzt.

## 8. Zeitplan

| Termin | Inhalt |
|---|---|
| 21.12.2026 | Testplan (dieses Dokument: Personen, Aufgaben, Messgrößen) |
| bis 10.01.2027 | Durchführung des Tests mit drei Personen |
| 13.01.2027 | Betreuung 03: Befunde sind umgesetzt |
| 17.01.2027 | Abgabe der Dokumentation (Kapitel Usability-Test und Ergebnis) |

## 9. Voraussetzungen und offene Punkte

- Die Oberfläche des Hauptthemas läuft lokal (Berechnen, Rechenweg, Theorie, Übungsmodus).
- Drei geeignete Testpersonen sind gefunden und haben Termine.
- Die Aufgabenkarten für A1 bis A3 sind ausgedruckt, die Sollwerte liegen bei der Beobachterin oder dem Beobachter.
- Das Protokoll wird auf Papier oder in einer Datei geführt; im Repository stehen nur anonymisierte Daten.
- Die Usability-Grundsätze aus der Vorlesung für die Zuordnung der Befunde liegen vor.
