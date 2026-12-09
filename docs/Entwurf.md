# Entwurf

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik\
Modul: M05 Programmieren, BD1, THWS, WS 2026/27\
Stand: 07.12.2026

## 1 Ausgangslage

Der Entwurf legt fest, wie die Oberfläche aufgebaut ist, bevor sie programmiert wird. Grundlage sind die Ziele aus dem Konzept (Z1 einfache Bedienung, Z2 richtige Ergebnisse, Z3 verständliche Fehlermeldungen) und der Ablauf aus `Ablauf.md`. Z2 hängt von der Rechenlogik ab und wird vom Oberflächenentwurf nicht beeinflusst. Für die Bewertung der Varianten sind daher Z1 und Z3 maßgeblich.

Bei beiden Varianten gelten dieselben Vorgaben:
- Die Startseite ist eine Landingpage. Sie erklärt in wenigen Sätzen Zweck und Zielgruppe, nennt die drei Themen, zeigt mindestens einen Screenshot und das Team und führt mit einer Schaltfläche zur Themenübersicht.
- Die Themenübersicht zeigt alle Themen. Von jedem Thema führt ein Weg zurück.
- Alle Themenseiten sind gleich aufgebaut. Skizze, Erklärungen und Übungsmodus gibt es nur im Hauptthema Auflagerreaktionen.
- Jedes Eingabefeld zeigt seine Einheit. Fehlermeldungen erscheinen am Feld und gesammelt an einer festen Stelle.
- Das Ergebnis zeigt eine optionale Hauptaussage (`fazit`) und Warnungen (`hinweise`) an derselben Stelle in allen Themen.

Technische Rahmenbedingungen aus dem Datenformat, die beide Varianten betreffen:
- Das Rechenmodul prüft immer alle Eingaben gemeinsam. Eine Prüfung einzelner Felder oder Schritte in der Oberfläche ist nicht vorgesehen, weil die Oberfläche keine Rechen- und Prüflogik enthalten soll.
- Die echte Systemskizze entsteht aus den Ergebnisdaten des Moduls und ist damit erst nach „Berechnen“ verfügbar. Vorher zeigt die Oberfläche eine feste Schemaskizze mit den Symbolen der Eingaben (Länge L, Kraft F, Abstand a, Lager A und B).

## 2 Ausgangsvorlagen

Als Ausgangspunkt dienen vier Layoutvorlagen:

| Vorlage | Idee | Stärke | Risiko |
|---|---|---|---|
| A Alles auf einer Seite | Felder, Skizze, Ergebnis und Rechenweg gleichzeitig | Alles auf einen Blick | Seite wird lang; Anfänger wissen nicht, wo sie beginnen |
| B Schritt für Schritt | Stepper mit Schritt-Erklärung, „Zurück“ und „Weiter“ | Führt Anfänger; je Ansicht eine Aufgabe und eine Erklärung | Mehr Klicks; Geübte können keine Schritte überspringen |
| C Reiter | Reiter „Berechnung“, „Rechenweg“, „Übung“ | Kurze Ansichten; Rechnen und Üben klar getrennt | Rechenweg nicht neben dem Ergebnis; Inhalte hinter Reitern werden übersehen |
| D Skizze im Mittelpunkt | Große Skizze, Werte als Zahlenfelder, Rechenweg ausklappbar | Zusammenhänge werden durch Ausprobieren sichtbar | Hoher Umsetzungsaufwand; genaue Werte brauchen zusätzliche Zahlenfelder |

**Abbildung 1:** Vorlagen A bis D – *Bild einfügen*.

Beide Varianten sind Mischungen. Variante 1 geht von Vorlage B aus, Variante 2 von Vorlage C. Aus den übrigen Vorlagen wird jeweils übernommen, was die Schwächen der Ausgangsvorlage ausgleicht.

## 3 Gemeinsame Seiten beider Varianten

| Seite | Inhalt |
|---|---|
| Landingpage | Titel des Tools, wenige Sätze zu Zweck und Zielgruppe, Liste der drei Themen mit Kennzeichnung des Hauptthemas, Screenshot, Teamnamen, Schaltfläche „Zur Themenübersicht“ |
| Themenübersicht | Drei Karten mit Namen und einer Zeile Beschreibung; das Hauptthema ist gekennzeichnet („Rechnen und Üben“); Link zur Startseite |
| Übungsmodus (nur Hauptthema) | Aufgabentext mit Skizze, Felder für A und B mit Einheit kN, Schaltfläche „Prüfen“, Rückmeldung je Wert („stimmt“ / „weicht ab“); danach „Nochmal versuchen“, „Neue Aufgabe“, „Lösungsweg anzeigen“ und „Zurück“ |

**Abbildung 2:** Wireframe von Landingpage, Themenübersicht und Übungsmodus – *Bild einfügen*.

## 4 Variante 1: Geführte Eingabe (Basis Vorlage B)

Die Themenseite führt in drei Schritten durch die Aufgabe.

**Aufbau**
- Kopfzeile mit Rückweg zur Themenübersicht, Titel des Themas und einem Umschalter „Rechnen | Üben“ (aus Vorlage C).
- Stepper mit drei Schritten: 1 Träger und Lager, 2 Lasten, 3 Ergebnis. Die Schritte lassen sich anklicken, damit Geübte direkt springen können (Ausgleich für das Risiko von Vorlage B).
- Je Schritt: eine Aufgabe („Schritt 2: Lasten eingeben“), eine kurze Erklärung zum Schritt, Eingabefelder mit Einheit, daneben die Schemaskizze mit den Symbolen L, F, a (aus Vorlage D); die Felder tragen dieselben Symbole wie die Skizze. Schaltflächen „Zurück“ und „Weiter“.
- Schritt 3 „Ergebnis“ ist eine Gesamtansicht nach Vorlage A: links eine Zusammenfassung der Eingaben mit Link „Ändern“, rechts die echte Systemskizze, darunter Hauptaussage, Warnungen und Ergebnisse; „Rechenweg ▸“ und „Erklärungen ▸“ sind ausklappbar (aus Vorlage D).

**Fehler:** Die Eingaben werden erst bei „Berechnen“ im dritten Schritt gemeinsam geprüft. Der Stepper markiert Schritte mit fehlerhaften Feldern rot, und die Meldung führt mit einem Link zum betroffenen Schritt.

**Andere Themen:** Schwerpunkt und Reibung verwenden dieselbe Struktur mit weniger Schritten (Eingabe, Ergebnis). Die Tabelle der Teilflächen bzw. das Ergebnis ersetzt die Skizze.

```text
[← Themenübersicht]   Auflagerreaktionen        [Rechnen | Üben]
 (1 Träger) — (2 Lasten) — (3 Ergebnis)
 Schritt 2: Lasten eingeben
 Erklärung: Eine Einzellast wird durch Kraft F und Abstand a beschrieben.
 F [__] kN     a [__] m           | Schemaskizze mit L, F, a, A, B
 Streckenlasten [+ hinzufügen]    |
 [Zurück]                [Weiter] |
```

**Abbildung 3:** Wireframe Variante 1 (Schritt 2 und Schritt 3) – *Bild einfügen*.

## 5 Variante 2: Reiter mit Übersicht (Basis Vorlage C)

Die Themenseite hat drei Reiter. Die Berechnung bleibt auf einer Seite.

**Aufbau**
- Kopfzeile mit Rückweg zur Themenübersicht und Titel des Themas.
- Reiter „Berechnung“, „Rechenweg“ und „Übung“. Eine einzeilige Hilfe unter den Reitern nennt den nächsten Schritt („Werte eingeben, dann Berechnen“), damit Neulinge wissen, wo sie beginnen (aus Vorlage B).
- Reiter „Berechnung“: links Eingabefelder mit Einheit, deren Symbole (L, F, a) auch in der Skizze stehen; rechts die Skizze (vor „Berechnen“ als Schemaskizze, danach als echte Systemskizze), darunter Hauptaussage, Warnungen und Ergebnisse. Unter dem Ergebnis steht ein ausklappbarer Block „Rechenweg ▸“ mit den ersten Schritten, damit der Rechenweg neben dem Ergebnis sichtbar bleibt (aus Vorlagen A und D). „Erklärungen ▸“ ist ebenfalls ausklappbar.
- Reiter „Rechenweg“: der vollständige Rechenweg mit allen Schritten.
- Reiter „Übung“: der Übungsmodus aus Abschnitt 3.

**Fehler:** Die Eingaben werden bei „Berechnen“ gemeinsam geprüft. Eine Sammelmeldung steht oberhalb des Formulars, die Felder werden einzeln markiert.

**Andere Themen:** Schwerpunkt und Reibung haben nur die Reiter „Berechnung“ und „Rechenweg“. Die Tabelle der Teilflächen bzw. das Ergebnis ersetzt die Skizze.

```text
[← Themenübersicht]   Auflagerreaktionen
[Berechnung] [Rechenweg] [Übung]
 Werte eingeben, dann „Berechnen“.
 L [__] m          F [__] kN        | Skizze mit L, F, a, A, B
 a [__] m                           |
 Streckenlasten [+ hinzufügen]      | Fazit / Hinweise
 [Berechnen]                        | A = ... kN   B = ... kN
                                    | ▸ Rechenweg   ▸ Erklärungen
```

**Abbildung 4:** Wireframe Variante 2 (Reiter „Berechnung“ und „Übung“) – *Bild einfügen*.

## 6 Bewertung gegen die Ziele

Die Bewertung ist eine Einschätzung vor der Umsetzung. Sie wird im Usability-Test (Z1) und mit der Liste fehlerhafter Eingaben (Z3) überprüft. Skala: 3 = sehr gut, 2 = gut, 1 = ausreichend.

| Kriterium | Bezug | Variante 1 | Variante 2 |
|---|---|---|---|
| Erste Übungsaufgabe schnell lösbar | Z1 | 2: Übung über den Umschalter erreichbar | 3: Reiter „Übung“ ist sofort sichtbar |
| Wenige Schritte bis zum Ergebnis | Z1 | 2: drei Schritte, mit Springen im Stepper verkürzbar | 3: Eingabe und Ergebnis auf einer Seite |
| Orientierung für Neulinge | Z1 | 3: jeder Schritt hat eine Aufgabe und eine Erklärung | 2: Hilfezeile unter den Reitern, aber mehr Elemente gleichzeitig |
| Fehlermeldungen verständlich und beim Feld | Z3 | 2: Fehler werden erst im letzten Schritt gemeinsam gemeldet; Rücksprung per Link nötig | 3: Meldung am Feld und Sammelmeldung auf derselben Seite |
| Skizze ändert sich mit den Eingaben | Aufgabe 2.1 | 2: Schemaskizze in den Schritten, echte Skizze erst im Ergebnis | 3: Skizze steht neben dem Formular und ändert sich nach „Berechnen“ an derselben Stelle |
| Gleiche Bedienung aller Themen | Aufgabe 2.3 | 2: Stepper ist bei Themen mit wenigen Feldern überdimensioniert | 3: gleiche Reiter bei allen Themen |
| Umsetzungsaufwand mit Flask | Projektplan | 1: Zustand zwischen Schritten, Teilformulare, Fehlerrücksprung | 2: Reiter und ausklappbare Blöcke, ein Formular |
| **Summe** | | **14** | **19** |

## 7 Entscheidung

Das Team entscheidet sich für **Variante 2** *(Vorschlag – vor Abgabe vom Team bestätigen)*.

Begründung:
- Variante 2 erreicht bei Z1 und Z3 die höhere Bewertung, weil Eingabe, Skizze und Ergebnis auf einer Seite stehen und Fehler direkt am Formular erscheinen.
- Das Rechenmodul prüft alle Eingaben gemeinsam. Variante 1 müsste Fehler aus früheren Schritten erst am Ende melden und mit Rücksprung lösen.
- Der Umsetzungsaufwand ist geringer, und alle Themen lassen sich gleich bedienen.

Aus Variante 1 werden die Erklärung zum Abschnitt, die Hilfezeile für den nächsten Schritt und die Schemaskizze mit Symbolen übernommen. Ob Neulinge sich auf der Seite ausreichend orientieren (Schwäche von Vorlage C), wird im Usability-Test beobachtet. Änderungen werden in der Dokumentation (Schritt 7) festgehalten.
