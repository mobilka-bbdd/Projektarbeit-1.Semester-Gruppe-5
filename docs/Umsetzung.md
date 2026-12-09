# Umsetzung

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 09.12.2026

## 1. Eingesetzte Werkzeuge

| Werkzeug | Verwendung |
|---|---|
| Python (3.11 oder neuer) mit venv | Programmiersprache und virtuelle Umgebung, Bibliotheken in `requirements.txt` |
| Visual Studio Code | Entwicklungsumgebung |
| Flask | Webanwendung (Oberfläche) |
| matplotlib | Systemskizze und Diagramme (`Figure`) |
| Git und GitHub | Versionsverwaltung; beide Teammitglieder arbeiten mit eigenem Account (Pull vor der Arbeit, Commit und Push danach) |
| Obsidian | Notizen und Entwürfe der Dokumentation (Markdown) |
| Mermaid | Diagramme in Markdown (User Flow, Aufbau) |
| KI-Assistenten (Perplexity, Claude) | Entwurf, Prüfung von Texten, Hilfe beim Rechencode; siehe Abschnitt 2 |

## 2. Einsatz von KI

KI wurde für Entwurf, Dokumentation und Rechencode eingesetzt. Die Verantwortung für die Richtigkeit tragen die Teammitglieder; sie wird durch die Validierung (Schritt 6) und die automatischen Tests in `test_themen.py` überprüft.

| Bereich | Beitrag der KI | Eigene Arbeit |
|---|---|---|
| Datenformat (`Datenformat.md`) | Entwurf der Schnittstelle zwischen Oberfläche und Rechenmodulen, mehrere Prüfrunden mit Änderungsvorschlägen | Entscheidungen zu Framework, Fehlerformat, Toleranzen und Aufgabenteilung; Abstimmung mit dem Teammitglied |
| Zahlen und Anzeige (`hilfen.py`) | Vorschläge zu Prüfung, Rundung und `seed` | Eigene Umsetzung, Auswahl der übernommenen Vorschläge, Tests |
| Konzept, Ablauf, Entwurf, Aufbau | Textentwürfe und Strukturvorschläge | Inhalt, Ziele, Auswahl der Varianten, Anpassung an das Projekt |
| Rechenmodule (`themen/`), Tests | Gegenseitige Prüfung zweier KI-Assistenten (Perplexity, Claude): unabhängige Zufallstests, Hinweise auf Lücken, Formulierungsvorschläge; Claude schrieb die Module `auflager.py`, `schwerpunkt.py` und `reibung.py` mit | Vorgaben, Fachlogik, Entscheidungen, Handrechnungen, Tests, Abnahme |
| Oberfläche (`app.py`, `grafik.py`, Vorlagen) | Ein Entwurf der Oberfläche (Layoutvariante A aus dem Entwurf) wurde mit Perplexity zu einer lauffähigen Flask-Anwendung für das Hauptthema ausgebaut und anschließend mit Claude für alle drei Themen erweitert (Auswahlfelder, Ja/Nein-Felder, Bedingungen `gilt_fuer`, Teilflächen-Tabelle) | *Beitrag des zweiten Teammitglieds ergänzen* |

## 3. Beispiel: Wo die KI geholfen hat

Bei der Prüfung der Version 0.3 des Datenformats fand eine KI mehrere Lücken, die wir allein nicht gesehen hatten:
- Der Generator für Übungsaufgaben war nicht eindeutig: Es fehlte, dass Länge und Kraft ganzzahlig sind und die Kraft nicht auf einem Lager steht, weil sonst eine Reaktion null und die Aufgabe trivial wäre.
- Ausgeblendete Formularfelder werden vom Browser mitgesendet, und nicht angekreuzte Kontrollkästchen fehlen im Formular. Die Oberfläche muss die Daten deshalb anhand der Feldbeschreibung aufbauen.
- Ein ungültiger `seed` war nicht behandelt.
- Für „1,234“ und „1.234“ war nicht festgelegt, was gilt.

Wir haben alle vier Punkte im Datenformat (Version 0.3.1) festgelegt und Tests dafür geschrieben. Das Ergebnis ist eine eindeutige Schnittstelle, bevor Code entstand.

## 4. Beispiel: Wo die KI falsch lag

In Version 0.3 des Datenformats stand, dass bei Aussparungen im Thema Schwerpunkt die Werte `flaeche`, `a_mal_x` und `a_mal_y` immer negativ sind. Das ist falsch: Nur die Fläche ist negativ, das Vorzeichen von `a_mal_x` und `a_mal_y` hängt zusätzlich von der Koordinate ab. Bei `flaeche = -2 m²` und `x_s = -3 m` ergibt sich `a_mal_x = +6 m³`. Der Fehler fiel bei einer erneuten Prüfung auf, nicht beim Schreiben.

Wir haben die Aussage korrigiert (Version 0.3.2) und den Fall als Test aufgenommen. Das zeigt, dass KI-Texte zur Fachlogik überprüft werden müssen; deshalb sind Handrechnungen und Tests Pflicht.

Weitere Beispiele:
- Ein Vorschlag für `requirements.txt` nannte Bibliotheksversionen, ohne dass die Datei oder die Installation geprüft wurde. Die Versionen müssen in einer sauberen virtuellen Umgebung verifiziert werden.
- Die Beschreibung der Hinweise zu Einheiten in Zahlenfeldern widersprach der Testliste (Hinweis bei allen Texten mit Buchstaben, aber kein Hinweis bei „abc“). Der Widerspruch wurde beim Vergleich von Dokument und Code gefunden und in Version 0.3.6 behoben.

## 5. Was wir selbst entschieden und geändert haben

- **Abweichung von KI-Vorschlägen:** Das typografische Minus „−“ wird nicht automatisch ersetzt, sondern als Eingabefehler gemeldet, damit das Verhalten eindeutig bleibt. Ein Vorschlag, bei bestimmten ungültigen Werten Fehler zu verdecken, wurde bewusst nicht übernommen: Fehler in den Modulen sollen sofort sichtbar werden.
- **Eigene Gestaltung der Schnittstelle:** `text_zu_zahl` und `pruefe_seed` geben ein Paar `(Wert, Fehler)` zurück statt eine Ausnahme auszulösen. Dadurch brauchen die Module kein `try/except`, und das Fehlerformat bleibt einheitlich.
- **Kaufmännische Rundung:** Wir haben die Rundung mit `decimal` selbst umgesetzt, weil das einfache Formatieren von Halbwerten anders rundet als ein Taschenrechner.
- **Umfang begrenzt:** Der Übungsgenerator erzeugt in Version 1 nur eine einfache Aufgabenart (eine Einzellast, kein Kragarm); weitere Aufgabenarten bleiben Erweiterung.
- **Entwurf:** Die Layoutvarianten wurden aus Vorlagen zusammengestellt und gegen die Ziele bewertet (Schritt 3).

## 6. Weitere Beispiele aus dem Verlauf der Zusammenarbeit

Die folgenden Punkte stammen aus den Gesprächsverläufen mit den KI-Assistenten. Zahlen sind die Ergebnisse der jeweiligen Prüfläufe.

**Wo die KI geholfen hat**

- **Prüfung des Hauptthemas.** Eine Zufallsprüfung mit 20 000 Trägern (Gleichgewicht von Kräften und Momenten) bestätigte die Rechnung mit einer Abweichung von etwa 2·10⁻¹². Dabei fielen zwei Punkte auf:
  - Rundet jemand sein Ergebnis auf eine Nachkommastelle, wird die richtige Antwort bei 7 465 von 20 000 Seeds (etwa 37 %) als falsch bewertet, weil die Toleranz (1 % und 0,01 kN) auf zwei Nachkommastellen ausgelegt ist. Der Aufgabentext sagt jetzt „auf zwei Nachkommastellen gerundet“; ein Test prüft 2 000 Seeds.
  - Bei sehr großen Lasten (um 10⁹ kN) erschien eine falsche Warnung „negative Reaktion“, weil die feste Schwelle von −10⁻⁹ kN auf Rundungsrauschen anspricht. Die Schwelle ist jetzt relativ zur Summe der Lastbeträge, ein Test prüft 2 000 Zufallsfälle.
- **Platzhalter sichtbar machen.** Ein leerer Lehrbuch-Test (`pass`) war immer grün. Seitdem gibt `test_themen.py` am Ende die Liste „Offene Punkte“ aus (fehlende Lehrbuchbeispiele und Quellen).
- **Rundung in `hilfen.py`.** `formatiere_zahl(0.125)` ergab „0,12“ (Python rundet Halbwerte zur geraden Zahl), ein Taschenrechner „0,13“. Die Rundung läuft jetzt über `decimal` (kaufmännisch).
- **Kontrast der Farben.** Eine Prüfung der Entwurfspalette ergab für `#10B981` nur 2,54:1 und für `#0EA5E9` nur 2,77:1 auf Weiß (nötig sind 4,5:1 für Text). Die Palette wurde mit dunkleren Tönen neu festgelegt; helle Töne gelten nur für Flächen und Linien.
- **Einheitliche Themenseiten.** Der Entwurf gab Thema 2 drei Reiter, den Themen 6 und 7 nur „Rechnen“. Die Aufgabenstellung verlangt gleich aufgebaute Seiten; jetzt haben alle Themen dieselben Reiter, bei den Nebenthemen sind „Theorie & Formeln“ und „Übungsmodus“ deaktiviert.
- **Grammatik und Sonderfall bei der Reibung.** Die Prüfung von `reibung.py` fand die Meldung „passt nicht zu die schiefe Ebene“ (jetzt „zu der schiefen Ebene“) und den Fall 0° mit μ₀ = 0, der als „Grenzfall der Haftung“ erschien. Wir haben dafür einen eigenen Fall „keine Kraft“ eingeführt (Datenformat 0.3.9).

**Wo die KI falsch lag oder Grenzen hatte**

- **Stille Entscheidung zur Grafik.** Der Assistent zeichnete die Systemskizze zunächst als handgeschriebenes SVG und entfernte matplotlib stillschweigend aus den Abhängigkeiten, obwohl matplotlib gewünscht war. Auf Nachfrage räumte er ein, dass er das ohne Rückfrage entschieden hatte. Wir sind bei matplotlib (`Figure`, Ausgabe als SVG) geblieben. Die erste matplotlib-Fassung zeichnete den Kreis am Lager B als Ellipse (ungleiche Maßstäbe); behoben mit gleichem Maßstab beider Achsen.
- **Oberfläche nicht für alle Themen geeignet.** Der erste Entwurf der Oberfläche kannte nur Zahlenfelder in Listen. Die Themen 6 und 7 brauchen Auswahlfelder, Ja/Nein-Felder und Bedingungen (`gilt_fuer`). Das stellte der Assistent selbst bei der Prüfung von `schwerpunkt.py` fest (Verträglichkeit mit der Oberfläche 4 von 10); die Erweiterung wurde danach ergänzt.
- **Grenzen der Prüfung.** Der Assistent testete die Anwendung nur gegen einen Ersatz für Flask, weil Flask in seiner Umgebung fehlte. Wir haben die Oberfläche später mit dem echten Flask-Testclient geprüft. Bildschirmfotos konnte er in mehreren Fällen nicht öffnen; Aussagen zu Bildern wurden deshalb nicht übernommen, sondern nachgeprüft. Das JavaScript zum Ausblenden von Feldern ist bisher nicht im echten Browser getestet.
- **Zusammenfassungen mit falschen Angaben.** Eine KI-Zusammenfassung (Projektbriefing) behauptete, bestimmte Dateien lägen schon vor und ein Fehler sei noch offen. Der Abgleich mit dem Ordner zeigte, dass beides nicht stimmte; die Angaben wurden korrigiert.
- **Lücke, die eine KI fand.** Eine Prüfung mit Lager A bei 5,9999999999 m und Lager B bei 6 m lieferte Reaktionen von etwa ±10¹² kN, weil es keinen Mindestabstand der Lager gibt. Daraufhin wurde ein Mindestabstand eingeführt, zuerst fest 0,1 m, dann relativ zur Trägerlänge (0,5 %), weil die Grenze mit der Aufgabe skalieren soll (Datenformat 0.3.11, `auflager.py`, Test). Die gleiche Art von Fehler (Verlust an Genauigkeit durch Division durch eine sehr kleine Zahl) trat bei näherer Prüfung auch im Schwerpunktmodul auf, wenn sich fast gleich große Flächen auslöschen: Bei einem 10-m-Quadrat mit fast gleich großer Aussparung (Flächenverhältnis 10⁻⁸) wich der Schwerpunkt um etwa 30 % der Streifendicke ab. Die Schwelle für die Gesamtfläche wurde deshalb von 10⁻¹² auf 10⁻⁹ angehoben (Datenformat 0.3.12). Das Reibungsmodul teilt nirgends durch eine kleine Größe. Ein Zufallstest mit sinnlosen Eingaben (Fuzzing) fand außerdem, dass das Schwerpunktmodul bei extrem großen Zahlen mit einem `OverflowError` abstürzte; das ist behoben und durch einen Test abgesichert.

**Arbeitsweise.** Beide Assistenten prüften gegenseitig ihre Texte und Dateien (Datenformat von Version 0.1 bis 0.3.9). Beide haben dabei eigene Fehler benannt, zum Beispiel die unklare Formulierung „Tausendertrennzeichen“ in Version 0.3 und den Widerspruch zwischen Abschnitt 6.1 und 11.1. Entschieden und abgenommen haben die Teammitglieder.

*Dieser Abschnitt wird bis zur Abgabe um Beispiele aus der Oberflächenentwicklung und dem Testplan ergänzt.*
