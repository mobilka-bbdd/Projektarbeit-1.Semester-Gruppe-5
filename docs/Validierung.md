# Validierung

Projekt: Interaktives Rechen- und Lerntool für Technische Mechanik  
Modul: M05 Programmieren, BD1, THWS, WS 2026/27  
Stand: 10.12.2026

## 1. Vorgehen

Für jedes der drei Themen wird nachgewiesen, dass das Tool richtig rechnet. Pflicht sind je Thema zwei Testfälle mit Soll, Ist und Abweichung:

1. eine Handrechnung mit vollständigem Rechenweg (Foto oder Scan in der Anlage),
2. ein Beispiel aus der TM-Vorlesung oder einem Lehrbuch mit Quelle.

Der **Sollwert** stammt aus der Handrechnung bzw. aus der Quelle. Der **Istwert** ist der ungerundete Wert (`wert`), den das Rechenmodul zurückgibt, nicht die gerundete Anzeige. Die Abweichung wird absolut und relativ in Prozent angegeben. Das Ziel Z2 aus dem Konzept verlangt höchstens 0,1 % relative Abweichung; ist der Sollwert null, gilt eine absolute Abweichung von höchstens 0,001.

Alle Fälle stehen zusätzlich als Code in `test_themen.py` und laufen ohne Oberfläche:

```bash
python test_themen.py
```

Die Ausgabe zeigt zu jedem Fall Soll, Ist und Abweichung. In den Tests gilt eine strengere Toleranz von 10⁻⁹ absolut als in Z2. Die Tabellen unten stammen aus dieser Ausgabe (Stand 09.12.2026).

Die Sollwerte der weiteren Fälle sind von Hand angesetzt. Werte mit π oder Winkelfunktionen wurden mit 30 Stellen Genauigkeit nachgerechnet. *Vor der Abgabe: je Thema mindestens einen Fall zusätzlich handschriftlich rechnen und als Foto in die Anlage legen.*

## 2. Thema 2: Auflagerreaktionen am Einfeldträger (Hauptthema)

### 2.1 Testfall 1: Handrechnung (H1)

Aufgabe: Einfeldträger, Länge l = 6 m, Lager A bei x = 0 m und Lager B bei x = 6 m, Einzellast F = 10 kN bei x = 2 m.

Rechenweg:

- Momentengleichgewicht um A: B · 6 m − 10 kN · 2 m = 0, also B = 20 kN·m / 6 m = 3,3333 kN
- Kräftegleichgewicht: A + B = 10 kN, also A = 10 kN − 3,3333 kN = 6,6667 kN

| Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| A | 6,6667 kN | 6,6667 kN | 8,9·10⁻¹⁶ kN | 1,3·10⁻¹⁴ % |
| B | 3,3333 kN | 3,3333 kN | 0 kN | 0 % |

**Tabelle 1:** Testfall H1, Auflagerreaktionen bei einer Einzellast.

Handrechnung als Foto: *Anlage A1 (noch einfügen)*

### 2.2 Testfall 2: Beispiel aus Vorlesung oder Lehrbuch

Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: *Technische Mechanik 1, Statik*. 14. Auflage, Springer Vieweg, Berlin 2019, Beispiel 5.3 (Superposition), S. 122, nur Lastfall 1 und 2 (ohne Moment M0, das die Rechenmodule nicht kennen). Das Buch rechnet mit Buchstaben. Die Zahlenwerte sind von uns gewählt; der Sollwert ist die mit 30 Stellen ausgewertete Formel des Buchs.

Eingaben: a = 1 m, Träger 4a = 4 m lang, Lager A bei 0 und Lager B bei 4a, Einzellast F = 10 kN bei 3a, Streckenlast q0 = 4 kN/m von 0 bis 2a. Formeln des Buchs: A = F/4 + 3·q0·a/2, B = 3F/4 + q0·a/2.

| Größe | Soll (laut Quelle) | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| A | 8,5 kN | 8,5 kN | 0 kN | 0 % |
| B | 9,5 kN | 9,5 kN | 0 kN | 0 % |

**Tabelle 2:** Beispiel aus der Quelle. Der Test `test_auflager_lehrbuchbeispiel` in `test_themen.py` führt den Fall ohne Oberfläche aus.

### 2.3 Weitere Fälle

| Fall | Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|---|
| H2 Streckenlast | A | 13,3333 kN | 13,3333 kN | 1,8·10⁻¹⁵ kN | 1,3·10⁻¹⁴ % |
| H2 Streckenlast | B | 6,6667 kN | 6,6667 kN | 0 kN | 0 % |
| H3 Kragarm rechts | A | 7,7500 kN | 7,7500 kN | 0 kN | 0 % |
| H3 Kragarm rechts | B | 14,2500 kN | 14,2500 kN | 0 kN | 0 % |
| H4 Kragarm beidseitig | A | -2,0000 kN | -2,0000 kN | 0 kN | 0 % |
| H4 Kragarm beidseitig | B | 14,0000 kN | 14,0000 kN | 0 kN | 0 % |
| H5 Last über Lager A | A | 10,0000 kN | 10,0000 kN | 0 kN | 0 % |
| H5 Last über Lager A | B | 0,0000 kN | 0,0000 kN | 0 kN | – |
| H6 Last nach oben | A | -5,0000 kN | -5,0000 kN | 0 kN | 0 % |
| H6 Last nach oben | B | -5,0000 kN | -5,0000 kN | 0 kN | 0 % |

**Tabelle 3:** Weitere Handrechnungen. H2: Streckenlast, H3 und H4: Träger mit Kragarm, H5: Last direkt über Lager A, H6: Last nach oben (negative Last). H4 liefert für A einen negativen Wert (Lager A wird nach unten gehalten); das Tool zeigt dazu einen Hinweis an.

## 3. Thema 6: Schwerpunkt zusammengesetzter Flächen

### 3.1 Testfall 1: Handrechnung (S3)

Aufgabe: Rechteck 4 m × 2 m mit der linken unteren Ecke bei (0 | 0) und darüber ein Dreieck mit den Punkten (0 | 2), (4 | 2) und (2 | 5).

Rechenweg:

- Rechteck: A₁ = 4 m · 2 m = 8 m², Schwerpunkt bei (2 m | 1 m)
- Dreieck: A₂ = ½ · 4 m · 3 m = 6 m², Schwerpunkt bei ((0 + 4 + 2) / 3 | (2 + 2 + 5) / 3) = (2 m | 3 m)
- Gesamtfläche: A = 8 m² + 6 m² = 14 m²
- x_s = (8 · 2 + 6 · 2) / 14 = 28 / 14 = 2 m
- y_s = (8 · 1 + 6 · 3) / 14 = 26 / 14 = 1,8571 m

| Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| A | 14,0000 m² | 14,0000 m² | 0 m² | 0 % |
| x_s | 2,0000 m | 2,0000 m | 0 m | 0 % |
| y_s | 1,8571 m | 1,8571 m | 0 m | 0 % |

**Tabelle 4:** Testfall S3, Rechteck mit Dreieck.

Handrechnung als Foto: für einen größeren Fall mit vier Teilflächen siehe Abschnitt 3.4 (Anlage A2).

### 3.2 Testfall 2: Beispiel aus Vorlesung oder Lehrbuch

Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: *Technische Mechanik 1, Statik*. 14. Auflage, Springer Vieweg, Berlin 2019, Beispiel 4.7 (gleichschenkliges Dreieck mit Kreisloch), S. 105 f. und Tab. 4.1. Das Buch rechnet mit Buchstaben. Die Zahlenwerte sind von uns gewählt; der Sollwert ist die mit 30 Stellen ausgewertete Formel des Buchs.

Eingaben: Dreieck mit den Punkten (0|0), (8|0), (4|6) (Grundseite a = 8 m, Höhe h = 6 m), Kreisloch r = 1 m mit Mittelpunkt (4|1,5) (h/4 über der Grundseite) als Aussparung. Formel des Buchs: y_s = (y1·A1 − y2·A2) / (A1 − A2) mit A1 = a·h/2, y1 = h/3, A2 = π·r², y2 = h/4; wegen der Symmetrie ist x_s = a/2.

| Größe | Soll (laut Quelle) | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| A | 20,8584 m² | 20,8584 m² | 0 m² | 0 % |
| x_s | 4 m | 4 m | 0 m | 0 % |
| y_s | 2,0753 m | 2,0753 m | 0 m | 0 % |

**Tabelle 5:** Beispiel aus der Quelle. Der Test `test_schwerpunkt_lehrbuchbeispiel` führt den Fall ohne Oberfläche aus.

### 3.3 Weitere Fälle

| Fall | Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|---|
| S1 Rechteck | A | 8,0000 m² | 8,0000 m² | 0 m² | 0 % |
| S1 Rechteck | x_s | 2,0000 m | 2,0000 m | 0 m | 0 % |
| S1 Rechteck | y_s | 1,0000 m | 1,0000 m | 0 m | 0 % |
| S2 L-Form | A | 20,0000 m² | 20,0000 m² | 0 m² | 0 % |
| S2 L-Form | x_s | 2,2000 m | 2,2000 m | 0 m | 0 % |
| S2 L-Form | y_s | 2,2000 m | 2,2000 m | 0 m | 0 % |
| S4 Rechteck mit Kreisloch | A | 56,8584 m² | 56,8584 m² | 7,1·10⁻¹⁵ m² | 1,2·10⁻¹⁴ % |
| S4 Rechteck mit Kreisloch | x_s | 5,1105 m | 5,1105 m | 0 m | 0 % |
| S4 Rechteck mit Kreisloch | y_s | 3,0000 m | 3,0000 m | 4,4·10⁻¹⁶ m | 1,5·10⁻¹⁴ % |
| S5 Dreieck, negative Koordinaten | A | 8,0000 m² | 8,0000 m² | 0 m² | 0 % |
| S5 Dreieck, negative Koordinaten | x_s | -1,0000 m | -1,0000 m | 0 m | 0 % |
| S5 Dreieck, negative Koordinaten | y_s | 0,3333 m | 0,3333 m | 0 m | 0 % |
| S6 Dreieck im Uhrzeigersinn | A | 6,0000 m² | 6,0000 m² | 0 m² | 0 % |
| S6 Dreieck im Uhrzeigersinn | x_s | 1,3333 m | 1,3333 m | 0 m | 0 % |
| S6 Dreieck im Uhrzeigersinn | y_s | 1,0000 m | 1,0000 m | 0 m | 0 % |
| S7 Aussparung, negative Koordinaten | A | 96,0000 m² | 96,0000 m² | 0 m² | 0 % |
| S7 Aussparung, negative Koordinaten | x_s | 0,1250 m | 0,1250 m | 0 m | 0 % |
| S7 Aussparung, negative Koordinaten | y_s | 0,1250 m | 0,1250 m | 0 m | 0 % |
| S8 Rechteck mit Kreisloch | A | 44,8584 m² | 44,8584 m² | 7,1·10⁻¹⁵ m² | 1,6·10⁻¹⁴ % |
| S8 Rechteck mit Kreisloch | x_s | 3,8599 m | 3,8599 m | 8,9·10⁻¹⁶ m | 2,3·10⁻¹⁴ % |
| S8 Rechteck mit Kreisloch | y_s | 2,9300 m | 2,9300 m | 4,4·10⁻¹⁶ m | 1,5·10⁻¹⁴ % |
| S9 Vollkreis | A | 12,5664 m² | 12,5664 m² | 0 m² | 0 % |
| S9 Vollkreis | x_s | 1,0000 m | 1,0000 m | 0 m | 0 % |
| S9 Vollkreis | y_s | -1,0000 m | -1,0000 m | 0 m | 0 % |

**Tabelle 6:** Weitere Fälle mit L-Form, Kreisloch, negativen Koordinaten, Dreieck im Uhrzeigersinn und Vollkreis. Aussparungen zählen mit negativer Fläche.

### 3.4 Handrechnung zu einem Querschnitt mit vier Teilflächen (Anlage A2)

Aufgabe: Fantasiequerschnitt aus einer Hausübung zur Technischen Mechanik. Der Querschnitt besteht aus einem Rechteck (Teilfläche 1), einem langen Streifen (Teilfläche 2), einem Dreieck (Teilfläche 3) und einem kleinen Rechteck unter dem Streifen (Teilfläche 4). Maße in m: a₁ = 1,40; a₂ = 0,77; a₃ = 0,32; a₄ = 2,8; b₁ = 1,40; b₂ = 3,1; b₃ = 0,38; b₄ = 1,7; b₅ = 4,0. Der Ursprung liegt links unten.

Teilflächen (von Hand gerechnet, Anlage A2):

| i | x_si in m | y_si in m | A_i in m² | x_si · A_i in m³ | y_si · A_i in m³ |
|---|---|---|---|---|---|
| 1 | 0,70 | 1,085 | 3,038 | 2,1266 | 3,29623 |
| 2 | 5,10 | 2,33 | 3,264 | 16,6464 | 7,60512 |
| 3 | 7,10 | 3,4233 | 8,680 | 61,628 | 29,7145 |
| 4 | 8,31 | 1,785 | 0,2926 | 2,431506 | 0,522291 |
| Σ | | | 15,2746 | 82,832506 | 41,138141 |

Gesamtschwerpunkt von Hand: x_s = 82,832506 / 15,2746 = 5,4229 m, gerundet 5,423 m; y_s = 41,138141 / 15,2746 = 2,6932 m, gerundet 2,693 m.

| Größe | Soll (Handrechnung) | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| A | 15,2746 m² | 15,2746 m² | 1,8·10⁻¹⁵ m² | 1,2·10⁻¹⁴ % |
| x_s | 5,423 m | 5,4229 m | 1,1·10⁻⁴ m | 2,0·10⁻³ % |
| y_s | 2,693 m | 2,6932 m | 2,4·10⁻⁴ m | 8,9·10⁻³ % |

**Tabelle 6a:** Handrechnung zum Querschnitt mit vier Teilflächen. Die Sollwerte von x_s und y_s stehen auf dem Blatt auf Millimeter gerundet; die Abweichung ist die Rundung. Der Test `test_schwerpunkt_handrechnung_hausuebung` führt den Fall ohne Oberfläche aus und prüft mit einer Toleranz von 0,5 mm.

Handrechnung als Foto (Skizze mit Maßen und Teilflächen, danach der Rechenweg):

![Abbildung A2.1: Skizze des Querschnitts mit Maßen und Teilflächen](abbildungen/handrechnung-schwerpunkt-1-skizze.png)

**Abbildung A2.1:** Skizze des Querschnitts (Handskizze, 1 cm ≙ 1 m).

![Abbildung A2.2: Rechenweg mit Tabelle und Formeln der Teilflächen](abbildungen/handrechnung-schwerpunkt-2-rechnung.png)

**Abbildung A2.2:** Rechenweg von Hand: Maße, Tabelle der Teilflächen, Formeln und Gesamtschwerpunkt.

Zusätzlich prüft `test_themen.py`, dass der Schwerpunkt unabhängig von Reihenfolge der Teilflächen und Umlaufsinn des Dreiecks gleich bleibt, und vergleicht die Dreiecksfläche mit einer zweiten, unabhängigen Berechnung (Gauß'sche Flächenformel).

## 4. Thema 7: Haftung und Reibung

### 4.1 Testfall 1: Handrechnung schiefe Ebene (R1)

Aufgabe: Körper mit m = 50 kg auf einer schiefen Ebene mit α = 25° und μ₀ = 0,4. Es gilt g = 9,81 m/s².

Rechenweg:

- Gewichtskraft: G = 50 kg · 9,81 m/s² = 490,50 N
- Normalkraft: F_N = G · cos 25° = 490,50 N · 0,90631 = 444,54 N
- Hangabtriebskraft: F_H = G · sin 25° = 490,50 N · 0,42262 = 207,29 N
- Größte Haftkraft: F_H,max = μ₀ · F_N = 0,4 · 444,54 N = 177,82 N
- Vergleich: F_H = 207,29 N > F_H,max = 177,82 N, der Körper gleitet
- Grenzwinkel: α_G = arctan 0,4 = 21,8° (der Körper gleitet, weil α = 25° größer als α_G ist)

| Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| F_N | 444,5440 N | 444,5440 N | 5,7·10⁻¹⁴ N | 1,3·10⁻¹⁴ % |
| F_H | 207,2943 N | 207,2943 N | 2,8·10⁻¹⁴ N | 1,4·10⁻¹⁴ % |
| F_H,max | 177,8176 N | 177,8176 N | 0 N | 0 % |
| α_G | 21,8014 ° | 21,8014 ° | 0 ° | 0 % |

**Tabelle 7:** Testfall R1, schiefe Ebene (Ergebnis: Gleiten).

Handrechnung als Foto: *Anlage A3 (noch einfügen)*

### 4.2 Testfall 1b: Handrechnung Seilreibung (R4)

Aufgabe: Seil über einer rauen Fläche mit μ = 0,5 und Umschlingungswinkel 180°. Die kleinere Kraft S₂ = 100 N ist bekannt.

Rechenweg:

- Umschlingungswinkel im Bogenmaß: α = 180° · π / 180° = π = 3,1416
- Seilreibungsfaktor: e^(μ·α) = e^(0,5 · π) = 4,8105
- S₁ = S₂ · e^(μ·α) = 100 N · 4,8105 = 481,05 N

| Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|
| S1 | 481,0477 N | 481,0477 N | 5,7·10⁻¹⁴ N | 1,2·10⁻¹⁴ % |
| S2 | 100,0000 N | 100,0000 N | 0 N | 0 % |

**Tabelle 8:** Testfall R4, Seilreibung nach Euler-Eytelwein.

Handrechnung als Foto: *Anlage A4 (noch einfügen)*

### 4.3 Testfall 2: Beispiel aus Vorlesung oder Lehrbuch

Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: *Technische Mechanik 1, Statik*. 14. Auflage, Springer Vieweg, Berlin 2019. Das Buch rechnet mit Buchstaben. Die Zahlenwerte sind von uns gewählt; der Sollwert ist die mit 30 Stellen ausgewertete Formel des Buchs.

- Schiefe Ebene: Gl. (9.5), S. 250 (Haftungswinkel): tan ρ0 = μ0. Der Grenzwinkel der Haftung ist ρ0. Gewählt: μ0 = 0,3.
- Seilreibung: Euler-Eytelweinsche Formel, Gl. (9.8) bis (9.11), S. 260 f. Im Buch heißt die größere Seilkraft S2, bei uns S1. Gewählt: μ = 0,3, Umschlingungswinkel 180° (= π), kleinere Kraft 100 N.

| Teilaufgabe | Größe | Soll (laut Quelle) | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|---|
| Schiefe Ebene | α_G | 16,6992° | 16,6992° | 0° | 0 % |
| Seilreibung | S1 | 256,6332 N | 256,6332 N | 0 N | 0 % |
| Seilreibung | S2 | 100 N | 100 N | 0 N | 0 % |

**Tabelle 9:** Beispiele aus der Quelle. Die Tests `test_reibung_ebene_lehrbuchbeispiel` und `test_reibung_seil_lehrbuchbeispiel` führen die Fälle ohne Oberfläche aus. Zusätzlich prüft der erste Test, dass der Körper bei 16° haftet und bei 17° gleitet.

### 4.4 Weitere Fälle

| Fall | Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|---|
| R2 Haften (20 kg, 15°, μ0 = 0,4) | F_N | 189,5146 N | 189,5146 N | 2,8·10⁻¹⁴ N | 1,5·10⁻¹⁴ % |
| R2 Haften (20 kg, 15°, μ0 = 0,4) | F_H | 50,7803 N | 50,7803 N | 0 N | 0 % |
| R2 Haften (20 kg, 15°, μ0 = 0,4) | F_H,max | 75,8059 N | 75,8059 N | 1,4·10⁻¹⁴ N | 1,9·10⁻¹⁴ % |
| R2 Haften (20 kg, 15°, μ0 = 0,4) | α_G | 21,8014 ° | 21,8014 ° | 0 ° | 0 % |
| R3 Gleiten (80 kg, 30°, μ0 = 0,3) | F_N | 679,6567 N | 679,6567 N | 1,1·10⁻¹³ N | 1,7·10⁻¹⁴ % |
| R3 Gleiten (80 kg, 30°, μ0 = 0,3) | F_H | 392,4000 N | 392,4000 N | 0 N | 0 % |
| R3 Gleiten (80 kg, 30°, μ0 = 0,3) | F_H,max | 203,8970 N | 203,8970 N | 2,8·10⁻¹⁴ N | 1,4·10⁻¹⁴ % |
| R3 Gleiten (80 kg, 30°, μ0 = 0,3) | α_G | 16,6992 ° | 16,6992 ° | 0 ° | 0 % |

**Tabelle 10:** Weitere Fälle der schiefen Ebene (R2: der Körper haftet, R3: er gleitet).

| Fall | Größe | Soll | Ist | Abweichung (absolut) | Abweichung (relativ) |
|---|---|---|---|---|---|
| R5 Seil, S1 bekannt (μ = 0,5; 180°; 100 N) | S1 | 100,0000 N | 100,0000 N | 0 N | 0 % |
| R5 Seil, S1 bekannt (μ = 0,5; 180°; 100 N) | S2 | 20,7880 N | 20,7880 N | 3,6·10⁻¹⁵ N | 1,7·10⁻¹⁴ % |
| R6 Seil, S2 bekannt (μ = 0,3; 180°; 100 N) | S1 | 256,6332 N | 256,6332 N | 0 N | 0 % |
| R6 Seil, S2 bekannt (μ = 0,3; 180°; 100 N) | S2 | 100,0000 N | 100,0000 N | 0 N | 0 % |
| R7 Seil, 720° (μ = 0,1; S2 = 100 N) | S1 | 351,3586 N | 351,3586 N | 0 N | 0 % |
| R7 Seil, 720° (μ = 0,1; S2 = 100 N) | S2 | 100,0000 N | 100,0000 N | 0 N | 0 % |

**Tabelle 11:** Weitere Fälle der Seilreibung (R5: S₁ bekannt, R6: anderer Reibungskoeffizient, R7: zwei volle Umschlingungen).

Zusätzlich prüft `test_themen.py` den Grenzfall der Haftung (μ₀ = tan α, Status „haftet“ mit Kennzeichnung Grenzfall), die Randwerte 0° und 90° (0° mit μ₀ = 0 ergibt den Sonderfall „keine Kraft“), den Seilfaktor 1 bei μ = 0 oder Umschlingung 0 und die Umkehrprobe (aus S₂ berechnetes S₁ liefert, als bekannt eingesetzt, wieder S₂).

## 5. Auswertung Ziel Z2

Die größte relative Abweichung aller Fälle in den Tabellen 1 bis 11 beträgt 2,3·10⁻¹⁴ %. Sie entsteht durch die Rundung von Gleitkommazahlen im Rechner und liegt weit unter der Grenze von 0,1 % aus Z2. Bei den Fällen mit Sollwert 0 (z. B. H5, B = 0 kN) ist die absolute Abweichung ebenfalls 0.

## 6. Ziel Z3: Fehlerhafte Eingaben

Die folgende Liste zeigt zehn fehlerhafte Eingaben und die Meldungen, die das Rechenmodul zurückgibt. In allen Fällen erscheint eine verständliche Meldung, und das Tool stürzt nicht ab (Stand 09.12.2026, direkt an den Modulen geprüft).

| Nr. | Thema | Eingabe | Meldung des Tools |
|---|---|---|---|
| 1 | Auflager | Trägerlänge leer | Das Feld „Trägerlänge“ ist leer. |
| 2 | Auflager | Text statt Zahl bei der Kraft | Der Wert für „Kraft der Einzellast 1“ ist keine gültige Zahl. Erlaubt sind Ziffern mit höchstens einem Komma oder Punkt, zum Beispiel 0,71. |
| 3 | Auflager | negative Trägerlänge | Die Trägerlänge muss größer als 0 sein. |
| 4 | Auflager | Last außerhalb des Trägers | Die Einzellast 1 muss auf dem Träger liegen (Position höchstens 6 m). |
| 5 | Schwerpunkt | Breite null | Die Breite der Teilfläche 1 muss größer als 0 sein. |
| 6 | Schwerpunkt | Dreieck auf einer Geraden | Die drei Punkte der Teilfläche 1 liegen auf einer Geraden oder zu nah daran. Das Dreieck hat keine Fläche. |
| 7 | Schwerpunkt | Aussparung füllt die ganze Fläche | Die Gesamtfläche muss größer als 0 sein. Die Aussparungen sind zusammen mindestens so groß wie die übrigen Teilflächen. |
| 8 | Reibung | negative Masse | Die Masse muss größer als 0 sein. |
| 9 | Reibung | Neigungswinkel über 90° | Der Neigungswinkel muss zwischen 0° und 90° liegen. |
| 10 | Reibung | Einheit im Zahlenfeld | Der Wert für „Masse“ ist keine gültige Zahl. Erlaubt sind Ziffern mit höchstens einem Komma oder Punkt, zum Beispiel 0,71. Die Einheit steht bereits neben dem Feld und muss nicht eingegeben werden. |

**Tabelle 12:** Zehn fehlerhafte Eingaben mit den Meldungen des Tools.

*Zu ergänzen: Prüfung derselben Eingaben in der Oberfläche (Anzeige der Meldung am Feld und in der Sammelmeldung).*

## 7. Zusätzliche Absicherung der Rechenmodule

Neben den Handrechnungen und den Tests in `test_themen.py` (93 Tests) wurden die Module auf weitere Arten geprüft. Die Skripte liegen im Ordner `Pruefskripte/` (`orakel.py`, `mutation.py`, `fuzz.py`, `vergleich_shapely.py`, `stil.py`; Voraussetzung `pip install -r Pruefskripte/requirements-pruef.txt`).

**Vergleich mit unabhängiger Rechnung.** `orakel.py` erzeugt je Thema 3 000 zufällige Aufgaben mit Zahlen in Punkt- und Kommaschreibung und rechnet sie unabhängig vom Modul nach: Auflager und die Rechtecke und Dreiecke des Schwerpunkts mit exakten Brüchen (`fractions`), Kreise und Reibung mit 50 Stellen Genauigkeit (`mpmath`). Zusätzlich werden 3 000 Übungsaufgaben erzeugt, mit der exakten Lösung beantwortet und geprüft. Ergebnis: keine Abweichung der Ergebnisse, Hinweise, Stati und Rechenwege; die größte relative Abweichung betrug bei Auflager 1,4·10⁻¹³, beim Schwerpunkt 9,6·10⁻¹⁴ und bei der Reibung 2,7·10⁻¹⁴ (Ziel Z2: höchstens 0,1 %).

**Mutationstest.** `mutation.py` ändert im Code je eine Stelle (Rechenzeichen, Vergleich, Zahl, Wahrheitswert) und prüft, ob die Tests den Fehler bemerken. Der Stand wurde nach den Änderungen vom 10.12.2026 neu gemessen: Von 349 gültigen Änderungen in `auflager.py` (104), `schwerpunkt.py` (104), `reibung.py` (80) und `hilfen.py` (61) bemerken die Tests 332; 17 überleben. Frühere Läufe zeigten echte Lücken, zum Beispiel nicht geprüfte Nummern in Fehlermeldungen, die Schwelle für flache Dreiecke bei schräger langer Seite, den Rand des Übungsbereichs, die Stellenzahl im Rechenweg der Seilreibung, die Suche nach der nötigen Stellenzahl beim Vergleich zweier Kräfte, die Mindestschwelle der Warnung bei negativen Auflagerkräften und die Anzeige sehr großer Zahlen. Dafür wurden Tests ergänzt. Die 17 überlebenden Änderungen betreffen Grenzfälle ohne Auswirkung (zum Beispiel `<` statt `<=` genau an einer Toleranzgrenze), Standardwerte, die nie verwendet werden (`aussparung=False` in den Klassen), die Startwerte von Summen, die nur die Größenordnung der Warnschwelle beeinflussen, und Rechengenauigkeiten, die gleich wirken (`prec=400` statt 401). Ein Lauf ist mit `MUTATION_PROZESSE=2` auch auf einem langsamen Rechner möglich; Läufe, die das Zeitlimit von 30 Sekunden überschreiten, werden getrennt als „zeitlimit“ ausgewiesen.

**Zufallseingaben (Fuzzing).** `fuzz.py` gibt den Modulen 6 × 40 000 Mal veränderte oder völlig sinnlose Eingaben (fehlende Felder, Text, `None`, Listen, `inf`, `nan`, Zahlen bis 10⁴⁰⁰, überlange Ziffernfolgen). Erwartet wird immer eine ordentliche Antwort mit `ok`, endliche Werte bei Erfolg und ein Rechenweg genau dann, wenn die Eingabe gültig ist. Das Skript fand einen echten Fehler: Das Schwerpunktmodul brach bei extrem großen Dreieckskoordinaten (10³⁰⁸) und bei einem extrem großen Kreisradius mit einem `OverflowError` ab, weil `** 2` bei Gleitkommazahlen eine Ausnahme statt `inf` liefert. Die Rechnung wurde auf Produkte umgestellt, jetzt erscheint die Meldung „zu groß“; ein Test sichert den Fall ab. Danach ergaben alle Läufe keine Probleme.

**Vergleich mit einer Geometriebibliothek.** `vergleich_shapely.py` baut je Fall 1 bis 5 getrennte Teilflächen (Rechteck, Dreieck, Kreis, teils mit Aussparung) als Polygone auf und lässt die Bibliothek `shapely` Vereinigung, Differenz, Fläche und Schwerpunkt bilden. Bei 1 451 Fällen lag die größte relative Abweichung bei 5,5·10⁻⁷ (die Kreise sind dort Vielecke mit 16 000 Ecken, daher keine exakte Übereinstimmung); es gab keine Ausreißer.

**Stilregeln.** `stil.py` prüft in den Rechenmodulen automatisch: erste Zeile `# Rechenkern M05-BD1-2627`, die Pflichtfunktionen und `EINGABEFELDER`, kein `eval()`/`exec()`, keine Oberflächenbibliothek und mindestens ein Kommentar je Funktion und je Schleife. Dabei fehlten bei 17 kurzen Methoden der Klassen und bei 43 Schleifen die Kommentare; sie wurden ergänzt.

**Eigenschaften der Ergebnisse (Invarianten).** Drei Tests prüfen ohne Vergleichswert, was für die Ergebnisse gelten muss: Schwerpunkt (Verschieben, Skalieren, Reihenfolge, Spiegeln, Teilen eines Rechtecks, zwei Dreiecke ergeben ein Rechteck), Auflager (Spiegeln vertauscht A und B, Skalieren der Lasten, Überlagerung, Streckenlast gleich Ersatzkraft, geteilte Streckenlast), Reibung (Masse ändert Status und Grenzwinkel nicht, knapp unter und über dem Grenzwinkel haftet bzw. gleitet der Körper, F_N² + F_H² = G², zweifache Umschlingung beim Seil). Dabei kam keine Abweichung zutage.

**Codeabdeckung.** Mit `coverage` (Zweigabdeckung) werden 99 % der Anweisungen und Zweige von `themen/` und `hilfen.py` ausgeführt; alle Anweisungen sind abgedeckt, offen sind drei Verzweigungen ohne eigene Wirkung. Dabei fiel auf, dass der Rechenweg der schiefen Ebene im Grenzfall noch nie getestet war; ein Test deckt ihn jetzt ab.

## 8. Offene Punkte

- Fotos der Handrechnungen als Anlage A1 bis A4
- Quelle für die Erklärung „Kragarm“ (das Lehrbuch nennt nur den Kragträger, also den einseitig eingespannten Balken); Vorlesungsskript prüfen
- Beispiele aus dem Vorlesungsskript als zusätzliche Quelle (optional)
- Prüfung der Fehlermeldungen von Tabelle 12 in der Oberfläche
