# Rechenkern M05-BD1-2627
#
# Thema 2: Auflagerreaktionen am Einfeldträger (Hauptthema)
#
# Modell (Datenformat, Abschnitt 7.1): gerader, statisch bestimmter Träger,
# Festlager A links von Loslager B, nur senkrechte Lasten.
# Die x-Achse beginnt am linken Trägerende. Lasten nach unten und
# Auflagerkräfte nach oben sind positiv. Einheiten: m, kN, kN/m.
#
# Aufbau dieser Datei:
#   1. Konstanten
#   2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
#   3. Klassen für Lasten (Einzellast, Streckenlast)
#   4. Eingabeprüfung: pruefe_eingabe_bd1
#   5. Berechnung:     ermittle_ergebnis_bd1
#   6. Rechenweg:      ermittle_rechenweg_bd1
#   7. Übungsmodus:    erstelle_uebung_bd1, pruefe_antwort_bd1
#
# Hilfsfunktionen für Zahlen und Rückgabeformate stehen in hilfen.py.

import math
import random

from hilfen import (
    SEED_MAX,
    ergebnis_eintrag,
    fehler_antwort,
    fehler_eintrag,
    formatiere_kurz,
    formatiere_wert,
    pruefe_seed,
    text_zu_zahl,
)


# ---------------------------------------------------------------------------
# 1. Konstanten
# ---------------------------------------------------------------------------

# Beschreibung der Eingabefelder (Datenformat, Abschnitt 8.1).
# Die Oberfläche baut daraus das Formular.
EINGABEFELDER = [
    {"name": "laenge", "label": "Trägerlänge", "art": "zahl", "einheit": "m"},
    {"name": "lager_a", "label": "Position Lager A", "art": "zahl", "einheit": "m"},
    {"name": "lager_b", "label": "Position Lager B", "art": "zahl", "einheit": "m"},
    {"name": "einzellasten", "label": "Einzellasten", "art": "liste",
     "pflicht": False,
     "felder": [
         {"name": "kraft", "label": "Kraft", "art": "zahl", "einheit": "kN"},
         {"name": "position", "label": "Position", "art": "zahl", "einheit": "m"},
     ]},
    {"name": "streckenlasten", "label": "Gleichstreckenlasten", "art": "liste",
     "pflicht": False,
     "felder": [
         {"name": "q", "label": "Last q", "art": "zahl", "einheit": "kN/m"},
         {"name": "von", "label": "Anfang", "art": "zahl", "einheit": "m"},
         {"name": "bis", "label": "Ende", "art": "zahl", "einheit": "m"},
     ]},
]

# Erklärungen für den Lernbereich des Hauptthemas.
# Die Quellen stammen aus dem Lehrbuch (QUELLE_BUCH, mit Seitenangabe).
# Für "Kragarm" steht die Quelle noch aus (QUELLE_OFFEN): Das Buch nennt
# nur den Kragträger (einseitig eingespannter Balken), nicht den
# überstehenden Teil eines Trägers auf zwei Lagern.
QUELLE_OFFEN = "Quelle noch zu ergänzen (Vorlesungsskript oder Lehrbuch)"

# Lehrbuch, aus dem die Seitenangaben stammen (Literaturverzeichnis im README)
QUELLE_BUCH = ("Gross, Hauger, Schröder, Wall: Technische Mechanik 1, Statik, "
               "14. Aufl., Springer Vieweg, 2019")

ERKLAERUNGEN = [
    {"begriff": "Auflagerreaktion",
     "text": ("Die Auflagerreaktion ist die Kraft, die ein Auflager auf den "
              "Träger ausübt. Sie hält den Träger im Gleichgewicht, "
              "sodass er sich unter den Lasten nicht bewegt."),
     "quelle": QUELLE_BUCH + ", S. 113 (Abschn. 5.1.1, Lagerreaktionen)"},
    {"begriff": "Festlager und Loslager",
     "text": ("Ein Festlager nimmt senkrechte und waagerechte Kräfte auf, "
              "ein Loslager nur Kräfte senkrecht zur Auflagerfläche. Hier "
              "ist A das Festlager und B das Loslager. Da nur senkrechte "
              "Lasten wirken, ist die waagerechte Reaktion in A gleich null."),
     "quelle": QUELLE_BUCH + ", S. 114 f. (Abschn. 5.1.1, einwertige und zweiwertige Lager)"},
    {"begriff": "Einzellast",
     "text": ("Eine Einzellast ist eine Kraft F (in kN), die an einer "
              "einzelnen Stelle des Trägers angreift."),
     "quelle": QUELLE_BUCH + ", S. 6 (Abschn. 1.4, Einzelkraft)"},
    {"begriff": "Gleichstreckenlast und Ersatzkraft",
     "text": ("Eine Gleichstreckenlast q (in kN/m) wirkt gleichmäßig über "
              "einen Bereich der Länge l. Für die Rechnung wird sie durch "
              "die Ersatzkraft Q = q · l ersetzt. Diese greift in der Mitte "
              "des belasteten Bereichs an."),
     "quelle": QUELLE_BUCH + ", S. 90 f. (Abschn. 4.1) und Beispiel 5.3, S. 122"},
    {"begriff": "Gleichgewichtsbedingungen",
     "text": ("Ein ruhender Träger erfüllt: Die Summe aller senkrechten "
              "Kräfte ist null und die Summe aller Momente um einen "
              "beliebigen Punkt ist null. Wählt man als Bezugspunkt das "
              "Lager A, fällt die unbekannte Kraft A aus der "
              "Momentengleichung heraus und B lässt sich direkt berechnen. "
              "Danach folgt A aus dem Kräftegleichgewicht."),
     "quelle": QUELLE_BUCH + ", S. 54 f. (Abschn. 3.1.4, Gl. 3.12) und S. 119 (Gl. 5.2)"},
    {"begriff": "Vorzeichen",
     "text": ("Lasten nach unten sind positiv, Auflagerkräfte nach oben "
              "sind positiv. Ein negatives Ergebnis bedeutet, dass die "
              "Auflagerkraft nach unten zeigt."),
     "quelle": QUELLE_BUCH + ", S. 118 (Abschn. 5.1.3, Deutung des Vorzeichens) und S. 114 (Abheben des Lagers)"},
    {"begriff": "Kragarm",
     "text": ("Ein Kragarm ist der Teil des Trägers, der über ein Lager "
              "hinausragt. Er entsteht, wenn ein Lager nicht am Trägerende "
              "liegt."),
     "quelle": QUELLE_OFFEN},
]

# Erlaubte Schlüssel in den Eingaben (alles andere wird abgelehnt)
ERLAUBTE_SCHLUESSEL = ["laenge", "lager_a", "lager_b",
                       "einzellasten", "streckenlasten"]

# Eine Auflagerkraft gilt erst als negativ, wenn sie kleiner ist als
# -NEGATIV_GRENZE mal die Summe der Beträge aller Lasten (mindestens 1 kN).
# So löst Rundungsrauschen, das mit der Größe der Lasten wächst, keine
# Warnung aus.
NEGATIV_GRENZE = 1e-9

# Kleinster erlaubter Abstand zwischen Lager A und Lager B als Anteil der
# Trägerlänge (0,5 %). Liegen die Lager fast übereinander, wird durch eine
# sehr kleine Zahl geteilt und die Auflagerkräfte werden unsinnig groß.
# Die Toleranz (relativ, 1e-9) fängt Rundungsreste ab.
MIN_LAGERABSTAND_ANTEIL = 0.005
LAGERABSTAND_TOLERANZ = 1e-9

# Grenzen für Übungsaufgaben (Datenformat, Abschnitt 7.1)
UEBUNG_LAENGE_MIN = 4        # m
UEBUNG_LAENGE_MAX = 10       # m
UEBUNG_KRAFT_MIN = 1         # kN
UEBUNG_KRAFT_MAX = 20        # kN


# ---------------------------------------------------------------------------
# 2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
# ---------------------------------------------------------------------------

def berechne_ersatzkraft(q, von, bis):
    # Ersatzkraft einer Gleichstreckenlast: Q = q · (bis - von)
    return q * (bis - von)


def berechne_angriffspunkt(von, bis):
    # Lage der Ersatzkraft: Mitte des belasteten Bereichs
    return (von + bis) / 2


def berechne_summe_kraefte(lasten):
    # Summe aller Lasten (Ersatzkräfte und Einzelkräfte) in kN
    summe = 0.0
    # Ersatzkräfte aller Lasten addieren
    for last in lasten:
        summe += last.ersatzkraft()
    return summe


def berechne_summe_betraege(lasten):
    # Summe der Beträge aller Lasten in kN. Sie gibt die Größenordnung der
    # Rechnung an (für die Schwelle der Warnung bei negativen Reaktionen).
    summe = 0.0
    # Beträge der Ersatzkräfte addieren
    for last in lasten:
        summe += abs(last.ersatzkraft())
    return summe


def berechne_moment_um_a(lasten, lager_a):
    # Moment aller Lasten um das Lager A: Summe aus F · (x - x_A) in kNm
    moment = 0.0
    # Moment jeder Last um Lager A addieren: Kraft mal Hebelarm
    for last in lasten:
        hebelarm = last.angriffspunkt() - lager_a
        moment += last.ersatzkraft() * hebelarm
    return moment


def berechne_lager_b(moment_a, lager_a, lager_b):
    # Aus dem Momentengleichgewicht um A: B · (x_B - x_A) = M_A
    return moment_a / (lager_b - lager_a)


def berechne_lager_a(summe_kraefte, kraft_b):
    # Aus dem Kräftegleichgewicht: A + B = Summe der Lasten
    return summe_kraefte - kraft_b


def ist_im_toleranzbereich(ist, soll, rel_tol, abs_tol):
    # Prüft, ob die Antwort eines Studenten nah genug am Sollwert liegt.
    # Erlaubte Abweichung: der größere Wert aus absoluter und relativer
    # Toleranz. Der absolute Anteil deckt Sollwerte nahe null ab.
    erlaubt = max(abs_tol, rel_tol * abs(soll))
    return abs(ist - soll) <= erlaubt


# ---------------------------------------------------------------------------
# 3. Klassen für Lasten
# ---------------------------------------------------------------------------
# Beide Klassen haben dieselben zwei Methoden. Dadurch können alle Lasten
# in einer Schleife gleich behandelt werden.

class Einzellast:
    # Eine Kraft F, die an einer Stelle des Trägers angreift
    def __init__(self, kraft, position):
        self.kraft = kraft          # in kN
        self.position = position    # in m

    def ersatzkraft(self):
        # Bei einer Einzellast ist die Ersatzkraft die Kraft selbst
        return self.kraft

    def angriffspunkt(self):
        # Angriffspunkt der Einzellast: ihre Position in m
        return self.position


class Streckenlast:
    # Eine Gleichstreckenlast q über den Bereich von bis bis
    def __init__(self, q, von, bis):
        self.q = q                  # in kN/m
        self.von = von              # in m
        self.bis = bis              # in m

    def ersatzkraft(self):
        # Ersatzkraft der Streckenlast in kN: Q = q · (bis - von)
        return berechne_ersatzkraft(self.q, self.von, self.bis)

    def angriffspunkt(self):
        # Angriffspunkt der Ersatzkraft: Mitte des belasteten Bereichs in m
        return berechne_angriffspunkt(self.von, self.bis)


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
        if schluessel not in ERLAUBTE_SCHLUESSEL:
            fehlerliste.append(fehler_eintrag(
                str(schluessel), f"Die Angabe „{schluessel}“ ist nicht bekannt."))

    # Die drei Pflichtfelder einlesen (None bedeutet: ungültig)
    laenge, fehler = text_zu_zahl(daten.get("laenge"), "laenge", "Trägerlänge")
    if fehler is not None:
        fehlerliste.append(fehler)

    lager_a, fehler = text_zu_zahl(
        daten.get("lager_a"), "lager_a", "Position von Lager A")
    if fehler is not None:
        fehlerliste.append(fehler)

    lager_b, fehler = text_zu_zahl(
        daten.get("lager_b"), "lager_b", "Position von Lager B")
    if fehler is not None:
        fehlerliste.append(fehler)

    # Trägerlänge muss größer als 0 sein
    laenge_gueltig = None        # gültige Länge oder None
    if laenge is not None:
        if laenge > 0:
            laenge_gueltig = laenge
        else:
            fehlerliste.append(fehler_eintrag(
                "laenge", "Die Trägerlänge muss größer als 0 sein."))

    # Beide Lager müssen auf dem Träger liegen: 0 <= Position <= Länge
    lager_liste = [("lager_a", "Lager A", lager_a),
                   ("lager_b", "Lager B", lager_b)]
    # Beide Lager prüfen: Position vorhanden, nicht negativ, auf dem Träger
    for feld, bezeichnung, position in lager_liste:
        if position is None:
            continue
        if position < 0:
            fehlerliste.append(fehler_eintrag(
                feld, f"Die Position von {bezeichnung} darf nicht negativ sein."))
        elif laenge_gueltig is not None and position > laenge_gueltig:
            fehlerliste.append(fehler_eintrag(
                feld, f"{bezeichnung} muss auf dem Träger liegen "
                      f"(höchstens {formatiere_kurz(laenge_gueltig)} m)."))

    # Lager A muss links von Lager B liegen
    if lager_a is not None and lager_b is not None and lager_a >= lager_b:
        fehlerliste.append(fehler_eintrag(
            "lager_b", "Lager A muss links von Lager B liegen "
                       "(die Position von A muss kleiner sein als die von B)."))
    # Lager dürfen nicht fast übereinander liegen
    elif (lager_a is not None and lager_b is not None and
          laenge_gueltig is not None):
        mindestabstand = MIN_LAGERABSTAND_ANTEIL * laenge_gueltig
        if lager_b - lager_a < mindestabstand * (1 - LAGERABSTAND_TOLERANZ):
            fehlerliste.append(fehler_eintrag(
                "lager_b",
                "Die Lager A und B liegen zu nah beieinander "
                f"(Mindestabstand bei {formatiere_kurz(laenge_gueltig)} m "
                f"Trägerlänge: {formatiere_kurz(mindestabstand)} m, "
                "das sind 0,5 % der Länge)."))

    # Lastlisten einlesen und prüfen
    einzellasten = _lese_lasten(
        daten, "einzellasten", "Einzellast",
        [("kraft", "Kraft"), ("position", "Position")], fehlerliste)
    # Jede Einzellast prüfen
    for i, werte in enumerate(einzellasten):
        _pruefe_einzellast(werte, i, laenge_gueltig, fehlerliste)

    streckenlasten = _lese_lasten(
        daten, "streckenlasten", "Streckenlast",
        [("q", "Last q"), ("von", "Anfang"), ("bis", "Ende")], fehlerliste)
    # Jede Streckenlast prüfen
    for i, werte in enumerate(streckenlasten):
        _pruefe_streckenlast(werte, i, laenge_gueltig, fehlerliste)

    # Bei Fehlern gibt es nur die Fehlermeldungen, keine Teilergebnisse
    if len(fehlerliste) > 0:
        return fehler_antwort(fehlerliste)

    sauber = {
        "laenge": laenge,
        "lager_a": lager_a,
        "lager_b": lager_b,
        "einzellasten": einzellasten,
        "streckenlasten": streckenlasten,
    }
    return {"ok": True, "daten": sauber}


def _lese_lasten(daten, schluessel, singular, felder, fehlerliste):
    # Liest eine Lastliste (Einzellasten oder Streckenlasten) ein.
    # felder: Liste aus (Feldname, Bezeichnung), z. B. [("kraft", "Kraft")]
    # Rückgabe: Liste von Dictionaries mit Zahlen. Gefundene Fehler kommen
    # in fehlerliste. Fehlt die Liste ganz, ist sie leer.
    rohe_liste = daten.get(schluessel)
    if rohe_liste is None:
        return []
    if not isinstance(rohe_liste, list):
        fehlerliste.append(fehler_eintrag(
            schluessel, f"Die Angaben zu „{schluessel}“ müssen eine Liste sein."))
        return []

    feldnamen = []
    # Namen der erwarteten Felder sammeln
    for feldname, bezeichnung in felder:
        feldnamen.append(feldname)

    ergebnis = []
    for i, eintrag in enumerate(rohe_liste):
        nummer = i + 1                      # Zählung für Menschen: ab 1
        pfad = f"{schluessel}[{i}]"
        werte = {}

        if not isinstance(eintrag, dict):
            fehlerliste.append(fehler_eintrag(
                pfad, f"Die Angaben zur {singular} {nummer} haben ein "
                      "falsches Format."))
            ergebnis.append(werte)
            continue

        # Unbekannte Schlüssel in diesem Eintrag ablehnen
        for name in eintrag:
            if name not in feldnamen:
                fehlerliste.append(fehler_eintrag(
                    f"{pfad}.{name}",
                    f"Die Angabe „{name}“ bei der {singular} {nummer} "
                    "ist nicht bekannt."))

        # Jedes Feld als Zahl einlesen
        for feldname, bezeichnung in felder:
            zahl, fehler = text_zu_zahl(
                eintrag.get(feldname), f"{pfad}.{feldname}",
                f"{bezeichnung} der {singular} {nummer}")
            if fehler is not None:
                fehlerliste.append(fehler)
            else:
                werte[feldname] = zahl
        ergebnis.append(werte)
    return ergebnis


def _pruefe_einzellast(werte, index, laenge, fehlerliste):
    # Prüft eine Einzellast: 0 <= Position <= Trägerlänge.
    # laenge ist die gültige Trägerlänge oder None (dann entfällt die
    # Prüfung gegen die Länge). Fehlt die Position, wurde das schon gemeldet.
    position = werte.get("position")
    if position is None:
        return
    feld = f"einzellasten[{index}].position"
    nummer = index + 1
    if position < 0:
        fehlerliste.append(fehler_eintrag(
            feld, f"Die Position der Einzellast {nummer} darf nicht "
                  "negativ sein."))
    elif laenge is not None and position > laenge:
        fehlerliste.append(fehler_eintrag(
            feld, f"Die Einzellast {nummer} muss auf dem Träger liegen "
                  f"(Position höchstens {formatiere_kurz(laenge)} m)."))


def _pruefe_streckenlast(werte, index, laenge, fehlerliste):
    # Prüft eine Streckenlast: 0 <= von < bis <= Trägerlänge.
    von = werte.get("von")
    bis = werte.get("bis")
    pfad = f"streckenlasten[{index}]"
    nummer = index + 1

    if von is not None and von < 0:
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.von", f"Der Anfang der Streckenlast {nummer} darf "
                           "nicht negativ sein."))
    if bis is not None and laenge is not None and bis > laenge:
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.bis", f"Das Ende der Streckenlast {nummer} muss auf "
                           f"dem Träger liegen (höchstens "
                           f"{formatiere_kurz(laenge)} m)."))
    if von is not None and bis is not None and von >= bis:
        fehlerliste.append(fehler_eintrag(
            f"{pfad}.bis", f"Bei der Streckenlast {nummer} muss der "
                           "Anfang kleiner sein als das Ende."))


# ---------------------------------------------------------------------------
# 5. Berechnung
# ---------------------------------------------------------------------------

def _berechne(daten):
    # Führt die ganze Rechnung mit geprüften Daten aus. Ergebnis und
    # Rechenweg verwenden beide diese Funktion, damit die Formeln nur
    # einmal im Code stehen.
    einzellasten = []
    # Einzellasten als Objekte anlegen
    for eintrag in daten["einzellasten"]:
        einzellasten.append(Einzellast(eintrag["kraft"], eintrag["position"]))

    streckenlasten = []
    # Streckenlasten als Objekte anlegen
    for eintrag in daten["streckenlasten"]:
        streckenlasten.append(
            Streckenlast(eintrag["q"], eintrag["von"], eintrag["bis"]))

    lasten = einzellasten + streckenlasten
    lager_a = daten["lager_a"]
    lager_b = daten["lager_b"]

    summe_kraefte = berechne_summe_kraefte(lasten)
    summe_betraege = berechne_summe_betraege(lasten)
    moment_a = berechne_moment_um_a(lasten, lager_a)
    kraft_b = berechne_lager_b(moment_a, lager_a, lager_b)
    kraft_a = berechne_lager_a(summe_kraefte, kraft_b)

    return {
        "daten": daten,
        "einzellasten": einzellasten,
        "streckenlasten": streckenlasten,
        "lasten": lasten,
        "summe_kraefte": summe_kraefte,
        "summe_betraege": summe_betraege,
        "moment_a": moment_a,
        "A": kraft_a,
        "B": kraft_b,
    }


def _rechne(daten):
    # Prüft die Eingaben und berechnet alles.
    # Rückgabe: (rechnung, None) bei Erfolg, (None, fehlerantwort) bei Fehlern.
    pruefung = pruefe_eingabe_bd1(daten)
    if not pruefung["ok"]:
        return None, pruefung

    rechnung = _berechne(pruefung["daten"])

    # Alle Zwischen- und Endwerte müssen endliche Zahlen sein. Bei extrem
    # großen Eingaben kann ein Wert zu groß werden (Überlauf).
    zu_pruefen = [rechnung["summe_kraefte"], rechnung["summe_betraege"],
                  rechnung["moment_a"], rechnung["A"], rechnung["B"]]
    # Ersatzkräfte der Streckenlasten ebenfalls auf Überlauf prüfen
    for last in rechnung["streckenlasten"]:
        zu_pruefen.append(last.ersatzkraft())
    # Jeder berechnete Wert muss endlich sein
    for wert in zu_pruefen:
        if not math.isfinite(wert):
            return None, fehler_antwort([fehler_eintrag(
                "daten", "Das Ergebnis ist zu groß, um es darzustellen. "
                         "Bitte kleinere Werte eingeben.")])
    return rechnung, None


def _baue_hinweise(kraft_a, kraft_b, summe_betraege):
    # Warnungen, die die Berechnung nicht verhindern (negative Auflagerkraft)
    hinweise = []
    # Schwelle: relativ zur Größe der Lasten, mindestens 1 kN
    schwelle = -NEGATIV_GRENZE * max(1.0, summe_betraege)
    # Warnung für jede deutlich negative Auflagerkraft
    for name, wert in [("A", kraft_a), ("B", kraft_b)]:
        if wert < schwelle:
            hinweise.append(
                f"Die Auflagerkraft {name} ist negativ (sie zeigt nach "
                "unten). Bei einem nicht zugfesten Lager wäre Abheben "
                "möglich; das Modell prüft das nicht.")
    return hinweise


def ermittle_ergebnis_bd1(daten):
    # Prüft die Eingaben und berechnet die Auflagerreaktionen A und B.
    # Rückgabeformat: siehe Datenformat, Abschnitt 4.2 und 7.1.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return fehler

    sauber = rechnung["daten"]

    ergebnisse = [
        ergebnis_eintrag("A", "Auflagerkraft A", rechnung["A"], "kN"),
        ergebnis_eintrag("B", "Auflagerkraft B", rechnung["B"], "kN"),
    ]

    # Zusatzdaten für die Systemskizze (zeichnet die Oberfläche)
    ersatzkraefte = []
    # Ersatzkräfte der Streckenlasten für die Skizze sammeln
    for last in rechnung["streckenlasten"]:
        ersatzkraefte.append({
            "q": last.q,
            "von": last.von,
            "bis": last.bis,
            "kraft": last.ersatzkraft(),
            "position": last.angriffspunkt(),
        })
    extra = {
        "traeger": {"laenge": sauber["laenge"],
                    "lager_a": sauber["lager_a"],
                    "lager_b": sauber["lager_b"]},
        "ersatzkraefte": ersatzkraefte,
    }

    return {
        "ok": True,
        "daten": sauber,
        "ergebnisse": ergebnisse,
        "extra": extra,
        "hinweise": _baue_hinweise(rechnung["A"], rechnung["B"],
                                   rechnung["summe_betraege"]),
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
    # Negative Zahlen stehen in Klammern: "(-5 kN)"
    if text.startswith("-"):
        return "(" + text + ")"
    return text


def ermittle_rechenweg_bd1(daten):
    # Gleiche Berechnung wie ermittle_ergebnis_bd1, aber als Liste von
    # Schritten. Bei fehlerhaften Eingaben ist die Liste leer.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return []

    sauber = rechnung["daten"]
    lager_a = sauber["lager_a"]
    lager_b = sauber["lager_b"]
    schritte = []

    # Schritt je Streckenlast: Ersatzkraft und Lage
    for i, last in enumerate(rechnung["streckenlasten"]):
        nummer = i + 1
        q_text = _klammer(_wert_text(last.q, "kN/m"))
        bereich = (f"({_wert_text(last.bis, 'm')} - "
                   f"{_wert_text(last.von, 'm')})")
        schritte.append(_schritt(
            titel=f"Ersatzkraft der Streckenlast {nummer}",
            text=("Eine Gleichstreckenlast wird durch eine Einzelkraft "
                  "ersetzt: Last mal Länge des belasteten Bereichs."),
            formel="Q = q · (bis - von)",
            einsetzen=f"Q = {q_text} · {bereich}",
            ergebnis=f"Q = {formatiere_wert(last.ersatzkraft(), 'kN')}"))
        schritte.append(_schritt(
            titel=f"Lage der Ersatzkraft {nummer}",
            text="Die Ersatzkraft greift in der Mitte des belasteten Bereichs an.",
            formel="x = (von + bis) / 2",
            einsetzen=(f"x = ({_wert_text(last.von, 'm')} + "
                       f"{_wert_text(last.bis, 'm')}) / 2"),
            ergebnis=f"x = {formatiere_wert(last.angriffspunkt(), 'm')}"))

    # Schritt: Moment aller Lasten um A
    if len(rechnung["lasten"]) == 0:
        moment_einsetzen = "M_A = 0 kNm (keine Lasten vorhanden)"
    else:
        terme = []
        # Moment jeder Last als Term aufschreiben
        for last in rechnung["lasten"]:
            kraft_text = _klammer(_wert_text(last.ersatzkraft(), "kN"))
            hebelarm = (f"({_wert_text(last.angriffspunkt(), 'm')} - "
                        f"{_wert_text(lager_a, 'm')})")
            terme.append(f"{kraft_text} · {hebelarm}")
        moment_einsetzen = "M_A = " + " + ".join(terme)
    schritte.append(_schritt(
        titel="Moment der Lasten um Lager A",
        text=("Jede Last erzeugt um das Lager A ein Moment: Kraft mal "
              "Hebelarm. Die unbekannte Kraft A hat um ihren eigenen "
              "Punkt keinen Hebelarm und fällt deshalb heraus."),
        formel="M_A = Σ F_i · (x_i - x_A)",
        einsetzen=moment_einsetzen,
        ergebnis=f"M_A = {formatiere_wert(rechnung['moment_a'], 'kNm')}"))

    # Schritt: Auflagerkraft B
    schritte.append(_schritt(
        titel="Auflagerkraft B aus dem Momentengleichgewicht",
        text=("Die Summe aller Momente um A ist null: "
              "B · (x_B - x_A) = M_A."),
        formel="B = M_A / (x_B - x_A)",
        einsetzen=(f"B = {_wert_text(rechnung['moment_a'], 'kNm')} / "
                   f"({_wert_text(lager_b, 'm')} - "
                   f"{_wert_text(lager_a, 'm')})"),
        ergebnis=f"B = {formatiere_wert(rechnung['B'], 'kN')}"))

    # Schritt: Auflagerkraft A
    if len(rechnung["lasten"]) == 0:
        summe_text = "0 kN"
    else:
        summanden = []
        # Ersatzkräfte aller Lasten als Summanden aufschreiben
        for last in rechnung["lasten"]:
            summanden.append(_klammer(_wert_text(last.ersatzkraft(), "kN")))
        summe_text = " + ".join(summanden)
    b_text = _klammer(_wert_text(rechnung["B"], "kN"))
    schritte.append(_schritt(
        titel="Auflagerkraft A aus dem Kräftegleichgewicht",
        text=("Die Summe aller senkrechten Kräfte ist null: "
              "A + B = Summe der Lasten."),
        formel="A = ΣF - B",
        einsetzen=f"A = ({summe_text}) - {b_text}",
        ergebnis=f"A = {formatiere_wert(rechnung['A'], 'kN')}"))

    return schritte


# ---------------------------------------------------------------------------
# 7. Übungsmodus
# ---------------------------------------------------------------------------

def erstelle_uebung_bd1(seed=None):
    # Erzeugt eine Übungsaufgabe. Derselbe seed ergibt dieselbe Aufgabe.
    # seed=None: ein zufälliger seed wird gewählt.
    # Die Lösung steht nicht im Rückgabewert; sie wird bei der Prüfung
    # aus den Daten neu berechnet.
    if seed is None:
        # Eigener Zufallsgenerator, das globale random bleibt unberührt
        seed = random.Random().randint(0, SEED_MAX)
    else:
        seed, fehler = pruefe_seed(seed)
        if fehler is not None:
            # Ein ungültiger seed ist hier ein Programmierfehler: Die
            # Oberfläche prüft ihn vorher mit pruefe_seed.
            raise ValueError(fehler["text"])

    zufall = random.Random(seed)

    # Version 1: Träger ohne Kragarm mit genau einer Einzellast.
    # Die Reihenfolge der Aufrufe darf nicht geändert werden, sonst
    # ergibt derselbe seed eine andere Aufgabe.
    laenge = zufall.randint(UEBUNG_LAENGE_MIN, UEBUNG_LAENGE_MAX)
    kraft = zufall.randint(UEBUNG_KRAFT_MIN, UEBUNG_KRAFT_MAX)
    # Position im 0,5-m-Raster, strikt zwischen den Lagern
    position = zufall.randint(1, 2 * laenge - 1) * 0.5

    daten = {
        "laenge": float(laenge),
        "lager_a": 0.0,
        "lager_b": float(laenge),
        "einzellasten": [{"kraft": float(kraft), "position": position}],
        "streckenlasten": [],
    }
    return {
        "seed": seed,
        "daten": daten,
        "aufgabe": ("Berechne die Auflagerkräfte A und B in kN "
                    "(auf zwei Nachkommastellen gerundet)."),
        "gesucht": [{"name": "A", "einheit": "kN"},
                    {"name": "B", "einheit": "kN"}],
    }


def pruefe_antwort_bd1(seed, antwort, rel_tol=0.01, abs_tol=0.01):
    # Prüft die Antwort eines Studenten zu der Aufgabe, die zu seed gehört.
    # antwort: z. B. {"A": "12,5", "B": "7,4"} (immer in kN)
    # Rückgabeformat: siehe Datenformat, Abschnitt 7.1.

    # 1. seed prüfen
    seed, fehler = pruefe_seed(seed)
    if fehler is not None:
        return fehler_antwort([fehler])

    # 2. Aufgabe neu erzeugen und die Sollwerte berechnen
    uebung = erstelle_uebung_bd1(seed)
    ergebnis = ermittle_ergebnis_bd1(uebung["daten"])
    soll = {}
    # Sollwerte nach Namen ablegen
    for eintrag in ergebnis["ergebnisse"]:
        soll[eintrag["name"]] = eintrag["wert"]

    # 3. Antworten in Zahlen umwandeln (fehlende oder ungültige melden)
    if not isinstance(antwort, dict):
        return fehler_antwort([fehler_eintrag(
            "antwort", "Bitte für jede gesuchte Größe einen Wert eingeben.")])

    fehlerliste = []
    ist = {}
    namen = []
    # Jede gesuchte Antwort in eine Zahl umwandeln
    for gesucht in uebung["gesucht"]:
        name = gesucht["name"]
        namen.append(name)
        zahl, fehler = text_zu_zahl(
            antwort.get(name), f"antwort.{name}", f"Antwort {name}")
        if fehler is not None:
            fehlerliste.append(fehler)
        else:
            ist[name] = zahl
    if len(fehlerliste) > 0:
        return fehler_antwort(fehlerliste)

    # 4. Mit Toleranz vergleichen
    einzeln = {}
    saetze = []
    alle_richtig = True
    # Jede Antwort mit dem Sollwert vergleichen
    for name in namen:
        richtig = ist_im_toleranzbereich(ist[name], soll[name],
                                         rel_tol, abs_tol)
        einzeln[name] = {"richtig": richtig}
        if richtig:
            saetze.append(f"{name} stimmt.")
        else:
            saetze.append(f"{name} weicht zu stark ab.")
            alle_richtig = False

    if alle_richtig:
        rueckmeldung = " und ".join(namen) + " stimmen. Richtig!"
    else:
        rueckmeldung = " ".join(saetze)

    # Die Sollwerte stehen bewusst nicht in der Rückgabe
    return {
        "ok": True,
        "richtig": alle_richtig,
        "einzeln": einzeln,
        "rueckmeldung": rueckmeldung,
    }
