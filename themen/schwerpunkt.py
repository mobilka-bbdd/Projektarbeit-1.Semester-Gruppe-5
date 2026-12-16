# Rechenkern M05-BD1-2627
#
# Thema 6: Schwerpunkt zusammengesetzter Flächen
#
# Modell (Datenformat, Abschnitt 7.2): Die Gesamtfläche besteht aus
# Rechtecken, Dreiecken und Kreisen. Jede Teilfläche kann eine Aussparung
# sein; sie zählt dann mit negativer Fläche. Alle Längen und Koordinaten
# sind in m, Flächen in m².
#
# Aufbau dieser Datei:
#   1. Konstanten
#   2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
#   3. Klassen für die Teilflächen (Rechteck, Dreieck, Kreis)
#   4. Eingabeprüfung: pruefe_eingabe_bd1
#   5. Berechnung:     ermittle_ergebnis_bd1
#   6. Rechenweg:      ermittle_rechenweg_bd1
#
# Für dieses Thema gibt es keine Skizze im Modul und keinen Übungsmodus,
# aber Erklärungen und Mini-Test für den Theorie-Bereich (ERKLAERUNGEN,
# MINI_TEST, Entwurf).
# Hilfsfunktionen für Zahlen und Rückgabeformate stehen in hilfen.py.

import math

from hilfen import (
    QUELLE_BUCH,
    ergebnis_eintrag,
    fehler_antwort,
    fehler_eintrag,
    formatiere_kurz,
    formatiere_wert,
    text_zu_zahl,
)


# ---------------------------------------------------------------------------
# 1. Konstanten
# ---------------------------------------------------------------------------

# Beschreibung der Eingabefelder (Datenformat, Abschnitt 8.2).
# Die Oberfläche baut daraus das Formular.
EINGABEFELDER = [
    {"name": "teilflaechen", "label": "Teilflächen", "art": "liste",
     "min_anzahl": 1,
     "felder": [
         {"name": "typ", "label": "Form", "art": "auswahl", "optionen": [
             {"wert": "rechteck", "text": "Rechteck"},
             {"wert": "dreieck", "text": "Dreieck"},
             {"wert": "kreis", "text": "Kreis"}]},
         {"name": "aussparung", "label": "Aussparung", "art": "bool",
          "pflicht": False},
         {"name": "x", "label": "x", "art": "zahl", "einheit": "m",
          "hinweis": "Rechteck: linke untere Ecke, Kreis: Mittelpunkt",
          "gilt_fuer": {"typ": ["rechteck", "kreis"]}},
         {"name": "y", "label": "y", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": ["rechteck", "kreis"]}},
         {"name": "breite", "label": "Breite", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "rechteck"}},
         {"name": "hoehe", "label": "Höhe", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "rechteck"}},
         {"name": "radius", "label": "Radius", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "kreis"}},
         {"name": "x1", "label": "x1", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
         {"name": "y1", "label": "y1", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
         {"name": "x2", "label": "x2", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
         {"name": "y2", "label": "y2", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
         {"name": "x3", "label": "x3", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
         {"name": "y3", "label": "y3", "art": "zahl", "einheit": "m",
          "gilt_fuer": {"typ": "dreieck"}},
     ]},
]

# Anzeigenamen der Formen (für Meldungen und den Rechenweg)
TYP_NAMEN = {"rechteck": "Rechteck", "dreieck": "Dreieck", "kreis": "Kreis"}

# Zahlenfelder je Form: (Feldname, Bezeichnung für die Fehlermeldung)
ZAHLENFELDER = {
    "rechteck": [("x", "x-Koordinate"), ("y", "y-Koordinate"),
                 ("breite", "Breite"), ("hoehe", "Höhe")],
    "kreis": [("x", "x-Koordinate"), ("y", "y-Koordinate"),
              ("radius", "Radius")],
    "dreieck": [("x1", "x1"), ("y1", "y1"), ("x2", "x2"),
                ("y2", "y2"), ("x3", "x3"), ("y3", "y3")],
}

# Schwellenwert für ein zu flaches Dreieck (Datenformat, Abschnitt 7.2).
# Ungültig ist ein Dreieck, wenn D <= DREIECK_SCHWELLE · L2 gilt.
DREIECK_SCHWELLE = 1e-12

# Die Gesamtfläche gilt als null, wenn sie nicht größer ist als
# FLAECHE_SCHWELLE mal die Summe der Beträge aller Teilflächen. Damit
# zählt auch ein Rechenrest wie 1e-16 (zwei gleich große Flächen, eine
# davon Aussparung) als null. Der Wert 1e-9 begrenzt zugleich den
# Genauigkeitsverlust: Fast gleich große Flächen löschen sich aus, und der
# Rechenfehler wächst mit 1 / Verhältnis (bei 1e-9 etwa 1e-7 mal Koordinate;
# bei 1e-12 wäre es etwa 1e-4 mal Koordinate und damit sichtbar).
FLAECHE_SCHWELLE = 1e-9


# Erklärungen für den Theorie-Bereich (gleiches Format wie im Auflager-Modul).
# Die Seitenangaben beziehen sich auf QUELLE_BUCH (Kapitel 4, Schwerpunkt).
ERKLAERUNGEN = [
    {"begriff": "Flächenschwerpunkt",
     "text": ("Der Flächenschwerpunkt S ist der Punkt einer ebenen Fläche, in "
              "dem man sich die ganze Fläche vereint denken kann, ohne dass "
              "sich die statische Wirkung ändert. Er wird durch die "
              "Koordinaten x_s und y_s angegeben. Man erhält sie, indem man "
              "die Lage aller Flächenelemente über die Fläche mittelt."),
     "quelle": QUELLE_BUCH + ", S. 97 (Abschn. 4.3, Gl. 4.11) und S. 109 "
               "(Zusammenfassung)"},
    {"begriff": "Symmetrie und Schwerachsen",
     "text": ("Eine Achse durch den Schwerpunkt heißt Schwerachse. "
              "Symmetrieachsen sind Schwerachsen, der Schwerpunkt liegt also "
              "auf jeder Symmetrieachse. Deshalb liegt er bei einem Rechteck "
              "in der Mitte und bei einem Kreis im Mittelpunkt."),
     "quelle": QUELLE_BUCH + ", S. 98 f. (Abschn. 4.3)"},
    {"begriff": "Zusammengesetzte Flächen",
     "text": ("Besteht eine Fläche aus Teilflächen A_i mit bekannten "
              "Schwerpunkten (x_i, y_i), braucht man keine Integrale: "
              "x_s = Σ(x_i · A_i) / ΣA_i und y_s = Σ(y_i · A_i) / ΣA_i. Die "
              "Summen laufen über alle Teilflächen."),
     "quelle": QUELLE_BUCH + ", S. 99 (Abschn. 4.3, Gl. 4.13)"},
    {"begriff": "Aussparung (negative Fläche)",
     "text": ("Ein Ausschnitt in einer Fläche wird als „negative“ Fläche "
              "behandelt: Die Teilfläche geht mit −A_i in die Summen ein, "
              "ihr Schwerpunkt ist der der ausgesparten Form. Die Gesamtfläche "
              "ΣA_i muss positiv bleiben, sonst bleibt keine Fläche übrig."),
     "quelle": QUELLE_BUCH + ", S. 99 (Abschn. 4.3) und Beispiel 4.7, "
               "S. 105 f."},
    {"begriff": "Schwerpunkt eines Dreiecks",
     "text": ("Der Schwerpunkt eines Dreiecks mit den Eckpunkten (x_1, y_1), "
              "(x_2, y_2), (x_3, y_3) ist der Mittelwert der Eckpunkte: "
              "x_s = (x_1 + x_2 + x_3) / 3 und y_s = (y_1 + y_2 + y_3) / 3. "
              "Die Fläche folgt aus den Koordinaten: "
              "A = ½ · |(x_2 − x_1) · (y_3 − y_1) − (x_3 − x_1) · "
              "(y_2 − y_1)|."),
     "quelle": QUELLE_BUCH + ", S. 106 (Tab. 4.1, beliebiges Dreieck)"},
]


# Mini-Test für den Theorie-Bereich: drei Fragen mit je drei Antworten, genau
# eine ist richtig. "richtig" ist die Nummer der richtigen Antwort in
# "optionen" (ab 0). "begruendungen" erklärt zu jeder Antwort, warum sie
# stimmt oder nicht. "begriff" nennt die Erklärung in ERKLAERUNGEN, in der
# die Antwort nachzulesen ist (dort steht auch die Quelle).
MINI_TEST = [
    {"frage": ("Ein Rechteck hat zwei Symmetrieachsen. Wo liegt sein "
               "Flächenschwerpunkt?"),
     "optionen": ["In einer Ecke des Rechtecks.",
                  "Im Schnittpunkt der beiden Symmetrieachsen.",
                  "In der Mitte der längeren Seite."],
     "richtig": 1,
     "begruendungen": [
         ("Falsch. Eine Ecke liegt auf keiner Symmetrieachse. Der "
          "Schwerpunkt muss aber auf jeder Symmetrieachse liegen."),
         ("Richtig. Symmetrieachsen sind Schwerachsen. Der Schwerpunkt "
          "liegt deshalb auf beiden Achsen, also in ihrem Schnittpunkt, der "
          "Mitte des Rechtecks."),
         ("Falsch. Dieser Punkt liegt nur auf einer der beiden "
          "Symmetrieachsen. Der Schwerpunkt liegt auf beiden.")],
     "begriff": "Symmetrie und Schwerachsen"},
    {"frage": ("Eine Fläche hat eine Aussparung. Wie geht die Aussparung in "
               "die Summen für x_s und y_s ein?"),
     "optionen": ["Mit +A_i, wie jede andere Teilfläche.",
                  "Gar nicht, die Aussparung wird weggelassen.",
                  "Mit −A_i, als negative Fläche."],
     "richtig": 2,
     "begruendungen": [
         ("Falsch. Mit +A_i würde die Aussparung die Fläche vergrößern, "
          "statt Material wegzunehmen."),
         ("Falsch. Ohne die Aussparung würde man den Schwerpunkt der vollen "
          "Fläche berechnen. Die fehlende Fläche verschiebt ihn aber."),
         ("Richtig. Die ausgesparte Form geht mit −A_i und ihrem eigenen "
          "Schwerpunkt in die Summen ein. Sie nimmt so Fläche weg.")],
     "begriff": "Aussparung (negative Fläche)"},
    {"frage": ("Ein Dreieck hat die Eckpunkte (0 | 0), (6 | 0) und (0 | 3) in "
               "Metern. Wo liegt sein Schwerpunkt?"),
     "optionen": ["(2 m | 1 m)",
                  "(3 m | 1,5 m)",
                  "(6 m | 3 m)"],
     "richtig": 0,
     "begruendungen": [
         ("Richtig. Der Schwerpunkt ist der Mittelwert der Eckpunkte: "
          "x_s = (0 + 6 + 0) / 3 = 2 m und y_s = (0 + 0 + 3) / 3 = 1 m."),
         ("Falsch. Das ist die Mitte der längsten Seite, nicht der "
          "Schwerpunkt. Es wurde durch 2 statt durch 3 geteilt."),
         ("Falsch. Das ist die Summe der Koordinaten (0 + 6 + 0 und "
          "0 + 0 + 3). Man muss noch durch 3 teilen.")],
     "begriff": "Schwerpunkt eines Dreiecks"},
]


# ---------------------------------------------------------------------------
# 2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
# ---------------------------------------------------------------------------

def berechne_flaeche_rechteck(breite, hoehe):
    # Fläche eines Rechtecks: A = b · h
    return breite * hoehe


def berechne_schwerpunkt_rechteck(x, y, breite, hoehe):
    # Schwerpunkt eines Rechtecks: Mitte, ausgehend von der linken unteren
    # Ecke. Rückgabe: (x_s, y_s)
    return x + breite / 2, y + hoehe / 2


def berechne_doppelte_flaeche_dreieck(x1, y1, x2, y2, x3, y3):
    # Doppelte Fläche eines Dreiecks (Betrag des Kreuzprodukts).
    # Sie ist unabhängig vom Umlaufsinn der Punkte.
    return abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1))


def berechne_flaeche_dreieck(x1, y1, x2, y2, x3, y3):
    # Fläche eines Dreiecks: A = D / 2
    return berechne_doppelte_flaeche_dreieck(x1, y1, x2, y2, x3, y3) / 2


def berechne_laengste_seite_quadrat(x1, y1, x2, y2, x3, y3):
    # Quadrat der längsten Seite eines Dreiecks (L2 aus Abschnitt 7.2).
    # Das Quadrat genügt, die Wurzel wird nicht gebraucht. Es wird als
    # Produkt berechnet: "** 2" löst bei riesigen Zahlen einen OverflowError
    # aus, ein Produkt ergibt dagegen "inf" und wird später abgefangen.
    seite_12 = (x2 - x1) * (x2 - x1) + (y2 - y1) * (y2 - y1)
    seite_23 = (x3 - x2) * (x3 - x2) + (y3 - y2) * (y3 - y2)
    seite_31 = (x1 - x3) * (x1 - x3) + (y1 - y3) * (y1 - y3)
    return max(seite_12, seite_23, seite_31)


def berechne_schwerpunkt_dreieck(x1, y1, x2, y2, x3, y3):
    # Schwerpunkt eines Dreiecks: Mittelwert der drei Eckpunkte.
    # Rückgabe: (x_s, y_s)
    return (x1 + x2 + x3) / 3, (y1 + y2 + y3) / 3


def berechne_flaeche_kreis(radius):
    # Fläche eines Kreises: A = π · r²
    # Produkt statt "** 2": bei riesigem Radius ergibt es "inf" statt eines
    # OverflowError (die Prüfung der Gesamtfläche fängt "inf" ab)
    return math.pi * radius * radius


def berechne_signierte_flaeche(teil):
    # Fläche mit Vorzeichen: Eine Aussparung zählt negativ.
    if teil.aussparung:
        return -teil.flaeche()
    return teil.flaeche()


def berechne_gesamtflaeche(teile):
    # Gesamtfläche: A = Σ A_i (Aussparungen mit negativem Vorzeichen)
    summe = 0.0
    # Vorzeichenbehaftete Flächen addieren
    for teil in teile:
        summe += berechne_signierte_flaeche(teil)
    return summe


def berechne_summe_betraege(teile):
    # Summe der Beträge aller Teilflächen (Größenordnung der Rechnung,
    # für den Schwellenwert der Gesamtfläche)
    summe = 0.0
    # Beträge der Flächen addieren
    for teil in teile:
        summe += teil.flaeche()
    return summe


def berechne_summe_a_mal_x(teile):
    # Summe der Produkte aus Fläche und x-Schwerpunkt: Σ (A_i · x_i)
    summe = 0.0
    # Summe aus Fläche · x_s bilden
    for teil in teile:
        x_s, y_s = teil.schwerpunkt()
        summe += berechne_signierte_flaeche(teil) * x_s
    return summe


def berechne_summe_a_mal_y(teile):
    # Summe der Produkte aus Fläche und y-Schwerpunkt: Σ (A_i · y_i)
    summe = 0.0
    # Summe aus Fläche · y_s bilden
    for teil in teile:
        x_s, y_s = teil.schwerpunkt()
        summe += berechne_signierte_flaeche(teil) * y_s
    return summe


def berechne_gesamtschwerpunkt(summe_a_mal_koordinate, gesamtflaeche):
    # Gesamtschwerpunkt in einer Richtung: x_s = Σ (A_i · x_i) / A
    # (für y entsprechend)
    return summe_a_mal_koordinate / gesamtflaeche


# ---------------------------------------------------------------------------
# 3. Klassen für die Teilflächen
# ---------------------------------------------------------------------------
# Alle drei Klassen haben dieselben Methoden flaeche() und schwerpunkt()
# und dieselben Attribute typ und aussparung. Dadurch können alle
# Teilflächen in einer Schleife gleich behandelt werden.

class Rechteck:
    # Rechteck mit linker unterer Ecke (x, y), Breite und Höhe
    def __init__(self, x, y, breite, hoehe, aussparung=False):
        # Werte des Rechtecks speichern
        self.typ = "rechteck"
        self.x = x
        self.y = y
        self.breite = breite
        self.hoehe = hoehe
        self.aussparung = aussparung

    def flaeche(self):
        # Fläche ohne Vorzeichen
        return berechne_flaeche_rechteck(self.breite, self.hoehe)

    def schwerpunkt(self):
        # Schwerpunkt des Rechtecks (Mitte)
        return berechne_schwerpunkt_rechteck(
            self.x, self.y, self.breite, self.hoehe)


class Dreieck:
    # Dreieck aus drei Eckpunkten (Umlaufsinn beliebig)
    def __init__(self, x1, y1, x2, y2, x3, y3, aussparung=False):
        # Werte des Dreiecks speichern
        self.typ = "dreieck"
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.x3 = x3
        self.y3 = y3
        self.aussparung = aussparung

    def flaeche(self):
        # Fläche des Dreiecks ohne Vorzeichen
        return berechne_flaeche_dreieck(
            self.x1, self.y1, self.x2, self.y2, self.x3, self.y3)

    def schwerpunkt(self):
        # Schwerpunkt des Dreiecks (Mittelwert der Eckpunkte)
        return berechne_schwerpunkt_dreieck(
            self.x1, self.y1, self.x2, self.y2, self.x3, self.y3)


class Kreis:
    # Kreis mit Mittelpunkt (x, y) und Radius
    def __init__(self, x, y, radius, aussparung=False):
        # Werte des Kreises speichern
        self.typ = "kreis"
        self.x = x
        self.y = y
        self.radius = radius
        self.aussparung = aussparung

    def flaeche(self):
        # Fläche des Kreises ohne Vorzeichen
        return berechne_flaeche_kreis(self.radius)

    def schwerpunkt(self):
        # Der Schwerpunkt eines Kreises ist sein Mittelpunkt
        return self.x, self.y


def _baue_objekt(werte):
    # Macht aus einem geprüften Dictionary (mit "typ" und Zahlen)
    # das passende Objekt: Rechteck, Dreieck oder Kreis.
    aussparung = werte["aussparung"]
    if werte["typ"] == "rechteck":
        return Rechteck(werte["x"], werte["y"], werte["breite"],
                        werte["hoehe"], aussparung)
    if werte["typ"] == "dreieck":
        return Dreieck(werte["x1"], werte["y1"], werte["x2"], werte["y2"],
                       werte["x3"], werte["y3"], aussparung)
    return Kreis(werte["x"], werte["y"], werte["radius"], aussparung)


# ---------------------------------------------------------------------------
# 4. Eingabeprüfung
# ---------------------------------------------------------------------------

def pruefe_eingabe_bd1(daten):
    # Wandelt die Eingaben in Zahlen um und prüft alle Werte.
    # Rückgabe bei Erfolg:  {"ok": True, "daten": geprüfte Eingaben}
    # Rückgabe bei Fehlern: {"ok": False, "fehler": [...]}
    # Unabhängige Fehler werden gesammelt, damit alle auf einmal erscheinen.
    if not isinstance(daten, dict):
        return fehler_antwort([fehler_eintrag(
            "daten", "Die Eingaben fehlen oder haben ein falsches Format.")])

    fehlerliste = []

    # Unbekannte Schlüssel ablehnen
    for schluessel in daten:
        if schluessel != "teilflaechen":
            fehlerliste.append(fehler_eintrag(
                str(schluessel), f"Die Angabe „{schluessel}“ ist nicht bekannt."))

    # Liste der Teilflächen: Pflicht, mindestens ein Element
    rohe_liste = daten.get("teilflaechen")
    if rohe_liste is None:
        fehlerliste.append(fehler_eintrag(
            "teilflaechen", "Es fehlen die Teilflächen."))
        return fehler_antwort(fehlerliste)
    if not isinstance(rohe_liste, list):
        fehlerliste.append(fehler_eintrag(
            "teilflaechen", "Die Teilflächen müssen als Liste angegeben werden."))
        return fehler_antwort(fehlerliste)
    if len(rohe_liste) == 0:
        fehlerliste.append(fehler_eintrag(
            "teilflaechen", "Es muss mindestens eine Teilfläche angegeben werden."))
        return fehler_antwort(fehlerliste)

    # Jede Teilfläche einzeln prüfen
    teilflaechen = []
    # Jede Teilfläche prüfen und gültige sammeln
    for index, eintrag in enumerate(rohe_liste):
        werte = _pruefe_teilflaeche(eintrag, index, fehlerliste)
        if werte is not None:
            teilflaechen.append(werte)

    # Die Gesamtfläche kann nur geprüft werden, wenn alle Teilflächen gültig sind
    if len(fehlerliste) == 0:
        _pruefe_gesamtflaeche(teilflaechen, fehlerliste)

    # Bei Fehlern gibt es nur die Fehlermeldungen, keine Teilergebnisse
    if len(fehlerliste) > 0:
        return fehler_antwort(fehlerliste)

    return {"ok": True, "daten": {"teilflaechen": teilflaechen}}


def _pruefe_teilflaeche(eintrag, index, fehlerliste):
    # Prüft eine Teilfläche. Fehler kommen in fehlerliste.
    # Rückgabe: Dictionary mit geprüften Werten, oder None bei Fehlern.
    pfad = f"teilflaechen[{index}]"
    nummer = index + 1                  # Zählung für Menschen: ab 1
    anzahl_vorher = len(fehlerliste)

    if not isinstance(eintrag, dict):
        fehlerliste.append(fehler_eintrag(
            pfad, f"Die Angaben zur Teilfläche {nummer} haben ein "
                  "falsches Format."))
        return None

    # Form prüfen
    typ = eintrag.get("typ")
    if typ is None:
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.typ", f"Bei der Teilfläche {nummer} fehlt die Form."))
        return None
    if not isinstance(typ, str) or typ not in TYP_NAMEN:
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.typ", f"Die Form der Teilfläche {nummer} ist unbekannt. "
                           "Erlaubt sind Rechteck, Dreieck und Kreis."))
        return None

    # Unbekannte Schlüssel ablehnen (auch Felder, die zu einer anderen
    # Form gehören)
    erlaubt = ["typ", "aussparung"]
    # Erlaubte Feldnamen dieser Form sammeln
    for feldname, bezeichnung in ZAHLENFELDER[typ]:
        erlaubt.append(feldname)
    # Unbekannte Angaben melden
    for name in eintrag:
        if name not in erlaubt:
            fehlerliste.append(fehler_eintrag(
                f"{pfad}.{name}",
                f"Die Angabe „{name}“ passt nicht zur Form "
                f"{TYP_NAMEN[typ]} (Teilfläche {nummer})."))

    # Aussparung: fehlt der Schlüssel, gilt False. Sonst muss es ein echter
    # Wahrheitswert sein.
    aussparung = eintrag.get("aussparung", False)
    if not isinstance(aussparung, bool):
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.aussparung",
            f"Die Angabe zur Aussparung bei der Teilfläche {nummer} muss "
            "ja oder nein sein."))

    # Zahlen einlesen
    werte = {"typ": typ, "aussparung": aussparung}
    # Jede Zahl der Form einlesen und prüfen
    for feldname, bezeichnung in ZAHLENFELDER[typ]:
        zahl, fehler = text_zu_zahl(
            eintrag.get(feldname), f"{pfad}.{feldname}",
            f"{bezeichnung} der Teilfläche {nummer}")
        if fehler is not None:
            fehlerliste.append(fehler)
        else:
            werte[feldname] = zahl

    # Abmessungen müssen größer als 0 sein
    for feldname, bezeichnung in [("breite", "Breite"), ("hoehe", "Höhe"),
                                  ("radius", "Radius")]:
        if feldname in werte and werte[feldname] <= 0:
            fehlerliste.append(fehler_eintrag(
                f"{pfad}.{feldname}",
                f"Die {bezeichnung} der Teilfläche {nummer} muss größer "
                "als 0 sein."))

    # Dreieck: die drei Punkte dürfen nicht (fast) auf einer Geraden liegen
    if typ == "dreieck" and len(fehlerliste) == anzahl_vorher:
        _pruefe_dreieck(werte, pfad, nummer, fehlerliste)

    if len(fehlerliste) > anzahl_vorher:
        return None
    return werte


def _pruefe_dreieck(werte, pfad, nummer, fehlerliste):
    # Prüfung mit relativem Schwellenwert (Datenformat, Abschnitt 7.2):
    # ungültig, wenn L2 = 0 oder D <= 1e-12 · L2
    punkte = [werte["x1"], werte["y1"], werte["x2"], werte["y2"],
              werte["x3"], werte["y3"]]
    laenge_quadrat = berechne_laengste_seite_quadrat(*punkte)
    doppelte_flaeche = berechne_doppelte_flaeche_dreieck(*punkte)
    if laenge_quadrat == 0 or doppelte_flaeche <= DREIECK_SCHWELLE * laenge_quadrat:
        fehlerliste.append(fehler_eintrag(
            pfad, f"Die drei Punkte der Teilfläche {nummer} liegen auf einer "
                  "Geraden oder zu nah daran. Das Dreieck hat keine Fläche."))


def _pruefe_gesamtflaeche(teilflaechen, fehlerliste):
    # Prüft die Gesamtfläche der (einzeln gültigen) Teilflächen.
    teile = []
    # Teilflächen als Objekte anlegen
    for werte in teilflaechen:
        teile.append(_baue_objekt(werte))

    # Überlauf bei einzelnen Flächen (z. B. 1e200 · 1e200)
    for teil in teile:
        if not math.isfinite(teil.flaeche()):
            fehlerliste.append(fehler_eintrag(
                "daten", "Eine Teilfläche ist zu groß, um sie darzustellen. "
                         "Bitte kleinere Werte eingeben."))
            return

    gesamt = berechne_gesamtflaeche(teile)
    schwelle = FLAECHE_SCHWELLE * berechne_summe_betraege(teile)
    if not math.isfinite(gesamt) or not math.isfinite(schwelle):
        fehlerliste.append(fehler_eintrag(
            "daten", "Die Gesamtfläche ist zu groß, um sie darzustellen. "
                     "Bitte kleinere Werte eingeben."))
    elif gesamt <= schwelle:
        fehlerliste.append(fehler_eintrag(
            "teilflaechen",
            "Die Gesamtfläche ist null oder so klein, dass der Schwerpunkt "
            "nicht zuverlässig berechnet werden kann. Die Aussparungen sind "
            "zusammen (fast) so groß wie die übrigen Teilflächen."))


# ---------------------------------------------------------------------------
# 5. Berechnung
# ---------------------------------------------------------------------------

def _baue_tabelle(teile):
    # Tabelle der Teilflächen (extra["tabelle"], Datenformat Abschnitt 7.2).
    # Bei Aussparungen ist "flaeche" negativ.
    tabelle = []
    # Eine Tabellenzeile je Teilfläche
    for i, teil in enumerate(teile):
        x_s, y_s = teil.schwerpunkt()
        flaeche = berechne_signierte_flaeche(teil)
        tabelle.append({
            "nr": i + 1,
            "typ": teil.typ,
            "aussparung": teil.aussparung,
            "flaeche": flaeche,
            "x_s": x_s,
            "y_s": y_s,
            "a_mal_x": flaeche * x_s,
            "a_mal_y": flaeche * y_s,
        })
    return tabelle


def _berechne(daten):
    # Führt die ganze Rechnung mit geprüften Daten aus. Ergebnis und
    # Rechenweg verwenden beide diese Funktion, damit die Formeln nur
    # einmal im Code stehen.
    teile = []
    # Teilflächen als Objekte anlegen
    for werte in daten["teilflaechen"]:
        teile.append(_baue_objekt(werte))

    gesamtflaeche = berechne_gesamtflaeche(teile)
    summe_ax = berechne_summe_a_mal_x(teile)
    summe_ay = berechne_summe_a_mal_y(teile)
    x_s = berechne_gesamtschwerpunkt(summe_ax, gesamtflaeche)
    y_s = berechne_gesamtschwerpunkt(summe_ay, gesamtflaeche)

    return {
        "daten": daten,
        "teile": teile,
        "tabelle": _baue_tabelle(teile),
        "A": gesamtflaeche,
        "summe_ax": summe_ax,
        "summe_ay": summe_ay,
        "x_s": x_s,
        "y_s": y_s,
    }


def _rechne(daten):
    # Prüft die Eingaben und berechnet alles.
    # Rückgabe: (rechnung, None) bei Erfolg, (None, fehlerantwort) bei Fehlern.
    pruefung = pruefe_eingabe_bd1(daten)
    if not pruefung["ok"]:
        return None, pruefung

    rechnung = _berechne(pruefung["daten"])

    # Alle Zwischen- und Endwerte müssen endliche Zahlen sein. Bei extrem
    # großen Eingaben kann ein Produkt zu groß werden (Überlauf).
    zu_pruefen = [rechnung["A"], rechnung["summe_ax"], rechnung["summe_ay"],
                  rechnung["x_s"], rechnung["y_s"]]
    # Produkte der Tabelle ebenfalls auf Überlauf prüfen
    for zeile in rechnung["tabelle"]:
        zu_pruefen.append(zeile["a_mal_x"])
        zu_pruefen.append(zeile["a_mal_y"])
    # Jeder berechnete Wert muss endlich sein
    for wert in zu_pruefen:
        if not math.isfinite(wert):
            return None, fehler_antwort([fehler_eintrag(
                "daten", "Das Ergebnis ist zu groß, um es darzustellen. "
                         "Bitte kleinere Werte eingeben.")])
    return rechnung, None


def ermittle_ergebnis_bd1(daten):
    # Prüft die Eingaben und berechnet Gesamtfläche und Schwerpunkt.
    # Rückgabeformat: siehe Datenformat, Abschnitt 4.2 und 7.2.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return fehler

    ergebnisse = [
        ergebnis_eintrag("A", "Gesamtfläche A", rechnung["A"], "m²"),
        ergebnis_eintrag("x_s", "Schwerpunkt x_s", rechnung["x_s"], "m"),
        ergebnis_eintrag("y_s", "Schwerpunkt y_s", rechnung["y_s"], "m"),
    ]
    return {
        "ok": True,
        "daten": rechnung["daten"],
        "ergebnisse": ergebnisse,
        "extra": {"tabelle": rechnung["tabelle"]},
        "hinweise": [],
    }


# ---------------------------------------------------------------------------
# 6. Rechenweg
# ---------------------------------------------------------------------------

def _schritt(titel, formel, einsetzen, ergebnis, text=None):
    # Ein Schritt des Rechenwegs (Datenformat, Abschnitt 5)
    schritt = {"titel": titel, "formel": formel,
               "einsetzen": einsetzen, "ergebnis": ergebnis}
    if text is not None:
        schritt["text"] = text
    return schritt


def _wert_text(wert, einheit):
    # Zahl mit Einheit für "einsetzen", z. B. 2.5 -> "2,5 m"
    return formatiere_kurz(wert) + " " + einheit


def _klammer(text):
    # Negative Zahlen stehen in Klammern: "(-5 m)"
    if text.startswith("-"):
        return "(" + text + ")"
    return text


def _meter(wert):
    # Länge in m, negative Werte in Klammern
    return _klammer(_wert_text(wert, "m"))


def _schritte_teilflaeche(nummer, teil):
    # Zwei Schritte für eine Teilfläche: Fläche und Eigenschwerpunkt.
    # Gibt eine Liste mit zwei Schritten zurück.
    name = TYP_NAMEN[teil.typ]
    x_s, y_s = teil.schwerpunkt()
    flaeche = berechne_signierte_flaeche(teil)

    # Formeln und eingesetzte Zahlen je Form
    if teil.typ == "rechteck":
        flaeche_formel = "b · h"
        flaeche_einsetzen = (f"{_wert_text(teil.breite, 'm')} · "
                             f"{_wert_text(teil.hoehe, 'm')}")
        schwerpunkt_formel = "x_i = x + b / 2;  y_i = y + h / 2"
        schwerpunkt_einsetzen = (
            f"x_i = {_meter(teil.x)} + {_wert_text(teil.breite, 'm')} / 2;  "
            f"y_i = {_meter(teil.y)} + {_wert_text(teil.hoehe, 'm')} / 2")
    elif teil.typ == "dreieck":
        flaeche_formel = ("|(x2 - x1) · (y3 - y1) - (x3 - x1) · (y2 - y1)| / 2")
        flaeche_einsetzen = (
            f"|({_meter(teil.x2)} - {_meter(teil.x1)}) · "
            f"({_meter(teil.y3)} - {_meter(teil.y1)}) - "
            f"({_meter(teil.x3)} - {_meter(teil.x1)}) · "
            f"({_meter(teil.y2)} - {_meter(teil.y1)})| / 2")
        schwerpunkt_formel = ("x_i = (x1 + x2 + x3) / 3;  "
                              "y_i = (y1 + y2 + y3) / 3")
        schwerpunkt_einsetzen = (
            f"x_i = ({_meter(teil.x1)} + {_meter(teil.x2)} + "
            f"{_meter(teil.x3)}) / 3;  "
            f"y_i = ({_meter(teil.y1)} + {_meter(teil.y2)} + "
            f"{_meter(teil.y3)}) / 3")
    else:
        flaeche_formel = "π · r²"
        flaeche_einsetzen = f"π · ({_wert_text(teil.radius, 'm')})²"
        schwerpunkt_formel = "x_i = x_M;  y_i = y_M"
        schwerpunkt_einsetzen = (f"x_i = {_meter(teil.x)};  "
                                 f"y_i = {_meter(teil.y)}")

    # Bei einer Aussparung steht ein Minus vor der ganzen Rechnung
    if teil.aussparung:
        titel = f"Teilfläche {nummer}: {name} (Aussparung)"
        text = ("Eine Aussparung wird mit negativer Fläche gezählt. "
                "Ihr Schwerpunkt wird wie bei einer normalen Teilfläche "
                "berechnet.")
        formel = f"A_i = -({flaeche_formel})"
        einsetzen = f"A_{nummer} = -({flaeche_einsetzen})"
    else:
        titel = f"Teilfläche {nummer}: {name}"
        text = None
        formel = f"A_i = {flaeche_formel}"
        einsetzen = f"A_{nummer} = {flaeche_einsetzen}"

    schritt_flaeche = _schritt(
        titel=titel, text=text, formel=formel, einsetzen=einsetzen,
        ergebnis=f"A_{nummer} = {formatiere_wert(flaeche, 'm²')}")
    schritt_schwerpunkt = _schritt(
        titel=f"Schwerpunkt der Teilfläche {nummer}",
        formel=schwerpunkt_formel,
        einsetzen=schwerpunkt_einsetzen.replace("x_i", f"x_{nummer}")
                                       .replace("y_i", f"y_{nummer}"),
        ergebnis=(f"x_{nummer} = {formatiere_wert(x_s, 'm')};  "
                  f"y_{nummer} = {formatiere_wert(y_s, 'm')}"))
    return [schritt_flaeche, schritt_schwerpunkt]


def _summe_text(werte, einheit):
    # Summe als Text, z. B. "8 m² + (-0,7854 m²)"
    teile = []
    # Jeden Wert in Klammern setzen
    for wert in werte:
        teile.append(_klammer(_wert_text(wert, einheit)))
    return " + ".join(teile)


def _produkt_summe_text(tabelle, koordinate):
    # Summe der Produkte A_i · x_i (oder A_i · y_i) als Text.
    # koordinate: "x_s" oder "y_s" (Schlüssel in der Tabelle)
    produkte = []
    # Eine Zeile je Teilfläche: Fläche mal Lage
    for zeile in tabelle:
        flaeche = _klammer(_wert_text(zeile["flaeche"], "m²"))
        lage = _klammer(_wert_text(zeile[koordinate], "m"))
        produkte.append(f"{flaeche} · {lage}")
    return " + ".join(produkte)


def ermittle_rechenweg_bd1(daten):
    # Gleiche Berechnung wie ermittle_ergebnis_bd1, aber als Liste von
    # Schritten. Bei fehlerhaften Eingaben ist die Liste leer.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return []

    schritte = []

    # Zwei Schritte je Teilfläche
    for i, teil in enumerate(rechnung["teile"]):
        schritte.extend(_schritte_teilflaeche(i + 1, teil))

    # Gesamtfläche
    tabelle = rechnung["tabelle"]
    flaechen = []
    # Flächen aus der Tabelle sammeln
    for zeile in tabelle:
        flaechen.append(zeile["flaeche"])
    schritte.append(_schritt(
        titel="Gesamtfläche",
        text="Die Teilflächen werden mit Vorzeichen addiert.",
        formel="A = Σ A_i",
        einsetzen=f"A = {_summe_text(flaechen, 'm²')}",
        ergebnis=f"A = {formatiere_wert(rechnung['A'], 'm²')}"))

    # Schwerpunkt in x-Richtung
    schritte.append(_schritt(
        titel="Gesamtschwerpunkt x_s",
        text=("Die Summe der Produkte aus Fläche und Schwerpunkt wird "
              "durch die Gesamtfläche geteilt."),
        formel="x_s = Σ (A_i · x_i) / A",
        einsetzen=(f"x_s = ({_produkt_summe_text(tabelle, 'x_s')}) / "
                   f"{_wert_text(rechnung['A'], 'm²')}"),
        ergebnis=f"x_s = {formatiere_wert(rechnung['x_s'], 'm')}"))

    # Schwerpunkt in y-Richtung
    schritte.append(_schritt(
        titel="Gesamtschwerpunkt y_s",
        formel="y_s = Σ (A_i · y_i) / A",
        einsetzen=(f"y_s = ({_produkt_summe_text(tabelle, 'y_s')}) / "
                   f"{_wert_text(rechnung['A'], 'm²')}"),
        ergebnis=f"y_s = {formatiere_wert(rechnung['y_s'], 'm')}"))

    return schritte
