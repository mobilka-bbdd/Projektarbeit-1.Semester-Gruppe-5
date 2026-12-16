# Tests ohne Oberfläche
#
# Start: python test_themen.py   (oder: python -m pytest, falls pytest installiert ist)
#
# Aufbau der Datei:
#   Teil 1: Tests für hilfen.py (Zahlen, Seed, Rundung, Rückgabeformate)
#   Teil 2: Tests für die Themen (Auflager, Schwerpunkt, Reibung)
#
# Jede Testfunktion beginnt mit "test_". Schlägt eine Prüfung (assert) fehl,
# bricht Python mit einer Fehlermeldung ab.

import math
import random

import hilfen
from themen import auflager, schwerpunkt, reibung
from hilfen import (
    text_zu_zahl,
    pruefe_seed,
    formatiere_zahl,
    formatiere_kurz,
    formatiere_wert,
    fehler_eintrag,
    fehler_antwort,
    ergebnis_eintrag,
)


# ===========================================================================
# Teil 1: Tests für hilfen.py
# ===========================================================================

def test_zahl_gueltige_texte():
    # Jeder Eintrag: (Eingabetext, erwartete Zahl)
    faelle = [
        ("0,71", 0.71),      # Komma
        ("0.71", 0.71),      # Punkt
        (" 5 ", 5.0),        # Leerzeichen am Rand
        ("5", 5.0),          # ganze Zahl
        ("-2", -2.0),        # Vorzeichen minus
        ("+3", 3.0),         # Vorzeichen plus
        ("-0,5", -0.5),
        ("1,234", 1.234),    # Komma ist hier ein Dezimaltrennzeichen
        ("1.234", 1.234),
        ("007", 7.0),        # führende Nullen sind erlaubt
        ("0,5", 0.5),
    ]
    for eingabe, erwartet in faelle:
        zahl, fehler = text_zu_zahl(eingabe, "x")
        assert fehler is None, f"{eingabe!r} wurde abgelehnt"
        assert zahl == erwartet, f"{eingabe!r} ergab {zahl}"


def test_zahl_python_zahlen():
    # int und float werden direkt akzeptiert und als float zurückgegeben
    zahl, fehler = text_zu_zahl(5, "x")
    assert fehler is None and zahl == 5.0 and isinstance(zahl, float)

    zahl, fehler = text_zu_zahl(2.5, "x")
    assert fehler is None and zahl == 2.5

    zahl, fehler = text_zu_zahl(0, "x")
    assert fehler is None and zahl == 0.0


def test_zahl_ungueltige_eingaben():
    # Alle diese Eingaben müssen einen Fehler ergeben
    faelle = [
        "", "   ", None,              # leer
        "abc", "5 kN", "1 000",       # Text, Einheit, inneres Leerzeichen
        "−5", "5−",                   # typografisches Minus (U+2212)
        "-", "+", ",", ".",           # keine Ziffer
        "+-5", "--5",                 # zwei Vorzeichen
        "1e3", "1e-3",                # wissenschaftliche Schreibweise
        "1_000",                      # Unterstrich
        ".5", ",5", "5.", "5,",       # Ziffer neben dem Trennzeichen fehlt
        "1.234,5", "1,234.56", "1,2,3", "1..2",   # mehrere Trennzeichen
        "inf", "nan", "Infinity",     # Unendlich und NaN als Text
        "²", "١٢",                    # Zeichen, die wie Ziffern aussehen
        "9" * 400,                    # zu groß für float
        True, False,                  # Wahrheitswerte
        float("nan"), float("inf"), float("-inf"),
        10 ** 400,                    # zu große ganze Zahl
        [1], {}, (2,),                # keine Zahl
    ]
    for eingabe in faelle:
        zahl, fehler = text_zu_zahl(eingabe, "x")
        assert zahl is None, f"{eingabe!r} wurde fälschlich akzeptiert"
        assert fehler["feld"] == "x"
        assert fehler["text"] != ""


def test_zahl_fehlermeldungen():
    # Der Wortlaut muss nicht exakt stimmen, aber die Hilfe muss enthalten sein
    _, fehler = text_zu_zahl(".5", "laenge", "Trägerlänge")
    assert "Trägerlänge" in fehler["text"]
    assert "0,5 statt ,5" in fehler["text"]

    _, fehler = text_zu_zahl("", "laenge", "Trägerlänge")
    assert "leer" in fehler["text"]

    # Ohne "name" wird der Pfad im Text verwendet
    _, fehler = text_zu_zahl("abc", "einzellasten[0].kraft")
    assert "einzellasten[0].kraft" in fehler["text"]


def test_formatiere_zahl():
    assert formatiere_zahl(3.33333) == "3,33"
    assert formatiere_zahl(10) == "10,00"
    assert formatiere_zahl(2.5, 1) == "2,5"
    assert formatiere_zahl(1234.5678) == "1234,57"    # kein Tausendertrenner
    assert formatiere_zahl(-1.5) == "-1,50"
    # Ein gerundetes "-0,00" wird zu "0,00"
    assert formatiere_zahl(-0.001) == "0,00"
    assert formatiere_zahl(-0.004) == "0,00"
    assert formatiere_zahl(-0.04, 1) == "0,0"


def test_formatiere_kurz():
    assert formatiere_kurz(6.0) == "6"
    assert formatiere_kurz(100.0) == "100"
    assert formatiere_kurz(2.5) == "2,5"
    assert formatiere_kurz(3.33333) == "3,3333"
    assert formatiere_kurz(-2.0) == "-2"
    assert formatiere_kurz(0.0) == "0"
    assert formatiere_kurz(-0.00001) == "0"
    assert formatiere_kurz(1.23456, 2) == "1,23"


def test_formatiere_wert():
    assert formatiere_wert(10 / 3, "kN") == "3,33 kN"
    assert formatiere_wert(25, "°") == "25,0°"         # Winkel: eine Stelle
    assert formatiere_wert(0.4, "") == "0,40"          # ohne Einheit
    assert formatiere_wert(-0.0001, "kN") == "0,00 kN"
    assert formatiere_wert(12.3456, "N", 3) == "12,346 N"   # feste Stellenzahl


def test_rueckgabeformate():
    # Fehler-Eintrag und Fehler-Antwort (Abschnitt 4.1)
    eintrag = fehler_eintrag("laenge", "Die Länge fehlt.")
    assert eintrag == {"feld": "laenge", "text": "Die Länge fehlt."}
    assert fehler_antwort([eintrag]) == {"ok": False, "fehler": [eintrag]}

    # Ergebnis-Eintrag (Abschnitt 4.2): "wert" ungerundet, "anzeige" gerundet
    ergebnis = ergebnis_eintrag("B", "Auflagerkraft B", 10 / 3, "kN")
    assert ergebnis["name"] == "B"
    assert ergebnis["text"] == "Auflagerkraft B"
    assert ergebnis["wert"] == 10 / 3
    assert ergebnis["einheit"] == "kN"
    assert ergebnis["anzeige"] == "3,33 kN"


def test_zahl_hinweise():
    # Einheit im Zahlenfeld: Meldung sagt, dass die Einheit neben dem Feld steht
    for eingabe in ["5 kN", "2,5m", "-5 kN", "3 kN/m", "25°", "5 %"]:
        _, fehler = text_zu_zahl(eingabe, "kraft", "Kraft")
        assert "neben dem Feld" in fehler["text"], eingabe

    # Andere ungültige Eingaben bekommen nur die allgemeine Meldung
    for eingabe in ["1 000", "abc", "1e3", "- 5", "5 ,5"]:
        _, fehler = text_zu_zahl(eingabe, "kraft", "Kraft")
        assert "keine gültige Zahl" in fehler["text"], eingabe
        assert "neben dem Feld" not in fehler["text"], eingabe

    # Typografisches Minus: eigene Meldung mit Hinweis auf das normale Minus
    _, fehler = text_zu_zahl("−5", "x", "Wert")
    assert "Minuszeichen" in fehler["text"]


def test_rundung_kaufmaennisch():
    # Halbwerte werden aufgerundet, bei negativen Zahlen vom Betrag weg
    assert formatiere_zahl(0.125) == "0,13"
    assert formatiere_zahl(2.675) == "2,68"
    assert formatiere_zahl(1.005) == "1,01"
    assert formatiere_zahl(-0.125) == "-0,13"
    assert formatiere_zahl(2.5, 0) == "3"
    assert formatiere_zahl(-2.5, 0) == "-3"
    # Normale Werte und Rechenreste
    assert formatiere_zahl(0.1 + 0.2) == "0,30"
    assert formatiere_zahl(10 / 3) == "3,33"
    # Auch der kurze Rechenweg rundet so
    assert formatiere_kurz(0.00005) == "0,0001"
    assert formatiere_kurz(1.00005) == "1,0001"


def test_rundung_sonderfaelle():
    # Sehr große Werte dürfen nicht abstürzen
    text = formatiere_zahl(1e200)
    assert text.startswith("1") and text.endswith(",00")
    assert formatiere_wert(1e300, "N").endswith(",00 N")
    # Ganze Zahlen (int) funktionieren ebenfalls
    assert formatiere_zahl(10) == "10,00"
    # Nicht endliche Werte sollten nie ankommen, stürzen aber nicht ab
    assert formatiere_zahl(float("inf")) == "–"
    assert formatiere_zahl(float("nan")) == "–"


def test_pruefe_seed_gueltig():
    # Python-Zahlen (Aufruf aus dem Modul)
    assert pruefe_seed(0) == (0, None)
    assert pruefe_seed(999999) == (999999, None)
    assert pruefe_seed(4711) == (4711, None)
    # Text nur mit text_erlaubt=True (Aufruf aus der Oberfläche)
    assert pruefe_seed("4711", text_erlaubt=True) == (4711, None)
    assert pruefe_seed("0", text_erlaubt=True) == (0, None)
    assert pruefe_seed("999999", text_erlaubt=True) == (999999, None)
    assert pruefe_seed("0004711", text_erlaubt=True) == (4711, None)
    assert pruefe_seed("000", text_erlaubt=True) == (0, None)


def test_pruefe_seed_ungueltig():
    fehlertext = "Die Aufgabe ist ungültig. Bitte eine neue Aufgabe erzeugen."
    ohne_text = [
        None, "", "abc", "4711",          # "4711" ist ohne text_erlaubt ungültig
        1.5, 5.0,                         # Kommazahlen
        True, False,                      # Wahrheitswerte
        -1, 1000000,                      # außerhalb des Bereichs
        [1], {},
    ]
    for wert in ohne_text:
        seed, fehler = pruefe_seed(wert)
        assert seed is None, f"{wert!r} wurde fälschlich akzeptiert"
        assert fehler == {"feld": "seed", "text": fehlertext}

    mit_text = [
        "", "abc", " 4711", "4711 ", "47,11", "4.7", "-1", "+5", "1e3",
        "1000000", "²", "١٢", "9" * 5000, None, 1.5, True, -1, 1000000,
    ]
    for wert in mit_text:
        seed, fehler = pruefe_seed(wert, text_erlaubt=True)
        assert seed is None, f"{wert!r} wurde fälschlich akzeptiert"
        assert fehler["feld"] == "seed"


# ===========================================================================
# Teil 2: Tests für die Themen
# ===========================================================================

# Toleranz für Zahlenvergleiche in den Tests (absolut). Sie ist unabhängig
# von der Antworttoleranz im Übungsmodus und deutlich strenger als das
# Ziel Z2 im Konzept (0,1 % relativ, bei Sollwert null oder sehr klein
# 0,001 absolut). Wer die Tests besteht, erfüllt Z2 also erst recht.
TEST_TOLERANZ = 1e-9


# Offene Punkte: Dinge, die noch fehlen. Sie lassen den Test nicht scheitern,
# werden aber laut gemeldet und am Ende der Ausgabe aufgelistet.
OFFENE_PUNKTE = []


def offen(text):
    OFFENE_PUNKTE.append(text)
    print("      OFFEN:", text)


def vergleiche(fall, name, soll, ist):
    # Gibt Soll, Ist und Abweichung (absolut und in %) aus und prüft die
    # Abweichung. Die Ausgabe passt zur Validierungstabelle (Soll, Ist,
    # Abweichung). Bei Sollwert 0 gibt es keine relative Abweichung.
    abweichung = abs(ist - soll)
    if soll != 0:
        relativ = f"{abweichung / abs(soll) * 100:.1e} %"
    else:
        relativ = "- %"
    print(f"      {fall}: {name}  Soll {soll:.6f}  Ist {ist:.6f}  "
          f"Abweichung {abweichung:.1e} ({relativ})")
    assert abweichung <= TEST_TOLERANZ, f"{fall}: {name} weicht ab"


def werte_von(ergebnis):
    # Macht aus der Liste "ergebnisse" ein Dictionary {Name: Wert}
    werte = {}
    for eintrag in ergebnis["ergebnisse"]:
        werte[eintrag["name"]] = eintrag["wert"]
    return werte


def auflager_daten(laenge=6, lager_a=0, lager_b=6, einzel=None, strecken=None):
    # Baut ein daten-Dictionary für die Auflager-Tests
    return {
        "laenge": laenge,
        "lager_a": lager_a,
        "lager_b": lager_b,
        "einzellasten": einzel if einzel is not None else [],
        "streckenlasten": strecken if strecken is not None else [],
    }


# --- Auflager: Berechnung ---------------------------------------------------

def test_auflager_handrechnung():
    # Jeder Fall: (Name, Eingaben, Soll A, Soll B)
    # Die Sollwerte sind von Hand gerechnet (Rechenweg als Anlage).
    faelle = [
        # H1: l = 6 m, F = 10 kN bei x = 2 m
        #     Handrechnung: B = 20/6 = 10/3 kN, A = 10 - 10/3 = 20/3 kN
        ("H1 Einzellast",
         auflager_daten(einzel=[{"kraft": 10, "position": 2}]),
         20 / 3, 10 / 3),
        # H2: Streckenlast q = 5 kN/m von 0 bis 4 m: Q = 20 kN bei x = 2 m
        #     Handrechnung: B = 40/6 = 20/3 kN, A = 20 - 20/3 = 40/3 kN
        ("H2 Streckenlast",
         auflager_daten(strecken=[{"q": 5, "von": 0, "bis": 4}]),
         40 / 3, 20 / 3),
        # H3: Kragarm rechts, l = 10 m, B bei 8 m
        #     F = 10 kN bei 3 m, q = 2 kN/m von 4 bis 10 m (Q = 12 kN bei 7 m)
        #     M_A = 10 · 3 + 12 · 7 = 114, B = 114 / 8 = 14,25, A = 7,75
        ("H3 Kragarm rechts",
         auflager_daten(laenge=10, lager_a=0, lager_b=8,
                        einzel=[{"kraft": 10, "position": 3}],
                        strecken=[{"q": 2, "von": 4, "bis": 10}]),
         7.75, 14.25),
        # H4: Kragarm beidseitig, l = 8 m, A bei 1 m, B bei 7 m,
        #     F = 12 kN am rechten Ende (x = 8): M_A = 12 · 7 = 84,
        #     B = 84 / 6 = 14, A = 12 - 14 = -2 (negativ)
        ("H4 Kragarm beidseitig",
         auflager_daten(laenge=8, lager_a=1, lager_b=7,
                        einzel=[{"kraft": 12, "position": 8}]),
         -2.0, 14.0),
        # H5: Last direkt über Lager A: B = 0, A = F
        ("H5 Last über Lager A",
         auflager_daten(einzel=[{"kraft": 10, "position": 0}]),
         10.0, 0.0),
        # H6: Last nach oben (negativ) bei x = 3 m, symmetrisch: A = B = -5
        ("H6 Last nach oben",
         auflager_daten(einzel=[{"kraft": -10, "position": 3}]),
         -5.0, -5.0),
    ]
    for fall, daten, soll_a, soll_b in faelle:
        ergebnis = ermittle_ergebnis_bd1_auflager(daten)
        assert ergebnis["ok"] is True, fall
        werte = werte_von(ergebnis)
        vergleiche(fall, "A", soll_a, werte["A"])
        vergleiche(fall, "B", soll_b, werte["B"])


def ermittle_ergebnis_bd1_auflager(daten):
    # Kurzer Aufruf der Berechnung des Auflager-Moduls
    return auflager.ermittle_ergebnis_bd1(daten)


def test_auflager_lehrbuchbeispiel():
    # Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1, Statik. 14. Aufl., Springer Vieweg, Berlin 2019,
    # Beispiel 5.3 (Superposition), S. 122, nur Lastfall 1 und 2 (ohne M0).
    # Das Buch rechnet mit Buchstaben, die Zahlen sind von uns gewählt:
    # a = 1 m, F = 10 kN bei 3a, q0 = 4 kN/m über 0 bis 2a, A bei 0, B bei 4a.
    # Formeln des Buchs: A = F/4 + 3 q0 a / 2, B = 3F/4 + q0 a / 2
    a = 1.0
    kraft = 10.0
    q0 = 4.0
    soll_a = kraft / 4 + 3 * q0 * a / 2        # 8,5 kN
    soll_b = 3 * kraft / 4 + q0 * a / 2        # 9,5 kN
    daten = auflager_daten(
        laenge=4 * a, lager_a=0, lager_b=4 * a,
        einzel=[{"kraft": kraft, "position": 3 * a}],
        strecken=[{"q": q0, "von": 0, "bis": 2 * a}])
    werte = werte_von(auflager.ermittle_ergebnis_bd1(daten))
    vergleiche("Lehrbuch Bsp. 5.3, S. 122", "A", soll_a, werte["A"])
    vergleiche("Lehrbuch Bsp. 5.3, S. 122", "B", soll_b, werte["B"])


def test_auflager_punkt_und_komma():
    # Zahlen als Text mit Komma und mit Punkt ergeben dasselbe Ergebnis
    mit_komma = auflager_daten(
        laenge="6,0", lager_a="0", lager_b="6,0",
        einzel=[{"kraft": "10,5", "position": "2,5"}],
        strecken=[{"q": "5,25", "von": "0,5", "bis": "4"}])
    mit_punkt = auflager_daten(
        laenge="6.0", lager_a="0", lager_b="6.0",
        einzel=[{"kraft": "10.5", "position": "2.5"}],
        strecken=[{"q": "5.25", "von": "0.5", "bis": "4"}])
    werte_komma = werte_von(auflager.ermittle_ergebnis_bd1(mit_komma))
    werte_punkt = werte_von(auflager.ermittle_ergebnis_bd1(mit_punkt))
    assert werte_komma == werte_punkt


def test_auflager_ohne_lasten():
    # Ohne Lasten sind beide Auflagerkräfte null (Listen fehlen oder leer)
    for daten in [{"laenge": 6, "lager_a": 0, "lager_b": 6},
                  auflager_daten()]:
        ergebnis = auflager.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is True
        werte = werte_von(ergebnis)
        assert werte["A"] == 0.0 and werte["B"] == 0.0
        assert ergebnis["hinweise"] == []
        # Der Rechenweg funktioniert auch ohne Lasten
        assert len(auflager.ermittle_rechenweg_bd1(daten)) == 3


def test_auflager_ergebnisformat():
    daten = auflager_daten(einzel=[{"kraft": 10, "position": 2}],
                           strecken=[{"q": 5, "von": 0, "bis": 4}])
    ergebnis = auflager.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is True
    # Reihenfolge und Anzeige: A vor B, gerundet mit Komma
    namen = [eintrag["name"] for eintrag in ergebnis["ergebnisse"]]
    assert namen == ["A", "B"]
    assert ergebnis["ergebnisse"][1]["anzeige"] == "10,00 kN"   # B = 10
    assert ergebnis["ergebnisse"][0]["anzeige"] == "20,00 kN"   # A = 20
    assert ergebnis["ergebnisse"][0]["einheit"] == "kN"
    # Geprüfte Eingaben: Zahlen statt Text, Listen immer vorhanden
    assert ergebnis["daten"]["laenge"] == 6.0
    assert isinstance(ergebnis["daten"]["laenge"], float)
    # Zusatzdaten für die Skizze
    assert ergebnis["extra"]["traeger"] == {"laenge": 6.0, "lager_a": 0.0,
                                            "lager_b": 6.0}
    assert ergebnis["extra"]["ersatzkraefte"] == [
        {"q": 5.0, "von": 0.0, "bis": 4.0, "kraft": 20.0, "position": 2.0}]
    # Kein Fazit im Auflager-Modul
    assert "fazit" not in ergebnis
    # Geprüfte Daten noch einmal berechnen ergibt dasselbe
    noch_mal = auflager.ermittle_ergebnis_bd1(ergebnis["daten"])
    assert werte_von(noch_mal) == werte_von(ergebnis)


def test_auflager_negative_reaktion_hinweis():
    # Kragarm beidseitig: A wird negativ -> genau ein Hinweis
    daten = auflager_daten(laenge=8, lager_a=1, lager_b=7,
                           einzel=[{"kraft": 12, "position": 8}])
    ergebnis = auflager.ermittle_ergebnis_bd1(daten)
    assert len(ergebnis["hinweise"]) == 1
    assert "Auflagerkraft A" in ergebnis["hinweise"][0]
    assert "Abheben" in ergebnis["hinweise"][0]
    # Normaler Fall: keine Hinweise
    normal = auflager.ermittle_ergebnis_bd1(
        auflager_daten(einzel=[{"kraft": 10, "position": 2}]))
    assert normal["hinweise"] == []


# --- Auflager: Eingabeprüfung ----------------------------------------------

def felder_der_fehler(ergebnis):
    # Liste der betroffenen Felder aus einer Fehlerantwort
    return [fehler["feld"] for fehler in ergebnis["fehler"]]


def test_auflager_mindestabstand_der_lager():
    # Der Mindestabstand ist 0,5 % der Trägerlänge. Genau diesen Abstand
    # erlaubt die Prüfung (auch bei Rundungsrest), knapp darunter nicht.
    # Bei 6 m Länge sind das 0,03 m.
    for lager_a, lager_b in [(0, 0.03), (5.97, 6), (2.3, 2.33), (0, 6)]:
        erg = auflager.ermittle_ergebnis_bd1(
            auflager_daten(lager_a=lager_a, lager_b=lager_b))
        assert erg["ok"] is True, (lager_a, lager_b, erg)
    erg = auflager.ermittle_ergebnis_bd1(
        auflager_daten(lager_a=3, lager_b=3.029))
    assert erg["ok"] is False
    assert felder_der_fehler(erg) == ["lager_b"]
    text = erg["fehler"][0]["text"]
    assert "Mindestabstand bei 6 m Trägerlänge: 0,03 m" in text, text
    # Die Grenze wächst mit der Länge: bei 100 m sind es 0,5 m
    erg = auflager.ermittle_ergebnis_bd1(
        auflager_daten(laenge=100, lager_a=10, lager_b=10.4))
    assert felder_der_fehler(erg) == ["lager_b"]
    assert "0,5 m" in erg["fehler"][0]["text"]
    erg = auflager.ermittle_ergebnis_bd1(
        auflager_daten(laenge=100, lager_a=10, lager_b=10.5))
    assert erg["ok"] is True
    # Ungültige Länge: keine zweite Meldung zum Abstand
    erg = auflager.ermittle_ergebnis_bd1(
        auflager_daten(laenge=0, lager_a=1, lager_b=1.001))
    assert "Mindestabstand" not in str(erg["fehler"])
    # Vertauschte Lager behalten ihre eigene Meldung
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(lager_a=5, lager_b=2))
    assert "links von Lager B" in erg["fehler"][0]["text"]


def test_auflager_fehlerhafte_eingaben():
    # Jeder Fall: (Beschreibung, Eingaben, erwartetes Feld im Fehler)
    faelle = [
        ("leeres Dictionary", {}, "laenge"),
        ("Länge leer", auflager_daten(laenge=""), "laenge"),
        ("Länge Text", auflager_daten(laenge="abc"), "laenge"),
        ("Länge null", auflager_daten(laenge=0), "laenge"),
        ("Länge negativ", auflager_daten(laenge=-3), "laenge"),
        ("Lager A fehlt", {"laenge": 6, "lager_b": 6}, "lager_a"),
        ("Lager A negativ", auflager_daten(lager_a=-1), "lager_a"),
        ("Lager B hinter Trägerende", auflager_daten(lager_b=7), "lager_b"),
        ("Lager gleich", auflager_daten(lager_a=3, lager_b=3), "lager_b"),
        ("Lager vertauscht", auflager_daten(lager_a=5, lager_b=2), "lager_b"),
        ("Lager zu nah (0,02 m bei 6 m)",
         auflager_daten(lager_a=3, lager_b=3.02), "lager_b"),
        ("Lager fast übereinander",
         auflager_daten(lager_a=5.9999999999, lager_b=6), "lager_b"),
        ("Kraft fehlt",
         auflager_daten(einzel=[{"position": 2}]), "einzellasten[0].kraft"),
        ("Kraft Text",
         auflager_daten(einzel=[{"kraft": "x", "position": 2}]),
         "einzellasten[0].kraft"),
        ("Position negativ",
         auflager_daten(einzel=[{"kraft": 1, "position": -1}]),
         "einzellasten[0].position"),
        ("Position hinter Trägerende",
         auflager_daten(einzel=[{"kraft": 1, "position": 6.5}]),
         "einzellasten[0].position"),
        ("zweite Last fehlerhaft",
         auflager_daten(einzel=[{"kraft": 1, "position": 2},
                                {"kraft": 1, "position": 9}]),
         "einzellasten[1].position"),
        ("Streckenlast q fehlt",
         auflager_daten(strecken=[{"von": 0, "bis": 2}]),
         "streckenlasten[0].q"),
        ("Streckenlast von gleich bis",
         auflager_daten(strecken=[{"q": 1, "von": 2, "bis": 2}]),
         "streckenlasten[0].bis"),
        ("Streckenlast von größer bis",
         auflager_daten(strecken=[{"q": 1, "von": 3, "bis": 2}]),
         "streckenlasten[0].bis"),
        ("Streckenlast von negativ",
         auflager_daten(strecken=[{"q": 1, "von": -1, "bis": 2}]),
         "streckenlasten[0].von"),
        ("Streckenlast bis hinter Trägerende",
         auflager_daten(strecken=[{"q": 1, "von": 1, "bis": 7}]),
         "streckenlasten[0].bis"),
        ("unbekannter Schlüssel", dict(auflager_daten(), farbe="rot"), "farbe"),
        ("unbekannter Schlüssel in Last",
         auflager_daten(einzel=[{"kraft": 1, "position": 2, "extra": 1}]),
         "einzellasten[0].extra"),
        ("Last kein Dictionary",
         auflager_daten(einzel=[5]), "einzellasten[0]"),
        ("Liste keine Liste",
         auflager_daten(einzel="viele"), "einzellasten"),
        ("Eingabe kein Dictionary", "hallo", "daten"),
        ("Eingabe None", None, "daten"),
        ("Wahrheitswert als Zahl", auflager_daten(laenge=True), "laenge"),
    ]
    for beschreibung, daten, erwartet in faelle:
        ergebnis = auflager.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is False, beschreibung
        assert erwartet in felder_der_fehler(ergebnis), beschreibung
        # Bei Fehlern gibt es keine Teilergebnisse
        assert "ergebnisse" not in ergebnis, beschreibung
        # Jede Meldung ist ein nicht leerer Satz
        for fehler in ergebnis["fehler"]:
            assert fehler["text"].endswith("."), beschreibung
        # Der Rechenweg ist dann leer
        assert auflager.ermittle_rechenweg_bd1(daten) == [], beschreibung
        # pruefe_eingabe_bd1 meldet dieselben Fehler
        pruefung = auflager.pruefe_eingabe_bd1(daten)
        assert pruefung["ok"] is False, beschreibung


def test_auflager_fehler_werden_gesammelt():
    # Mehrere unabhängige Fehler erscheinen gemeinsam
    daten = {"laenge": "", "lager_a": "abc",
             "einzellasten": [{"kraft": "", "position": ""}]}
    ergebnis = auflager.ermittle_ergebnis_bd1(daten)
    felder = felder_der_fehler(ergebnis)
    for erwartet in ["laenge", "lager_a", "lager_b",
                     "einzellasten[0].kraft", "einzellasten[0].position"]:
        assert erwartet in felder, erwartet


def test_auflager_grenzen_sind_erlaubt():
    # Lager und Lasten dürfen genau auf den Grenzen liegen
    daten = auflager_daten(
        einzel=[{"kraft": 5, "position": 0}, {"kraft": 5, "position": 6}],
        strecken=[{"q": 1, "von": 0, "bis": 6}])
    ergebnis = auflager.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is True
    werte = werte_von(ergebnis)
    vergleiche("Grenzen", "A", 8.0, werte["A"])
    vergleiche("Grenzen", "B", 8.0, werte["B"])


def test_auflager_ueberlauf():
    # Zu große Werte ergeben eine Fehlermeldung statt "inf"
    daten = auflager_daten(einzel=[{"kraft": 1e308, "position": 3}])
    ergebnis = auflager.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is False
    assert "zu groß" in ergebnis["fehler"][0]["text"]
    assert auflager.ermittle_rechenweg_bd1(daten) == []


# --- Auflager: Rechenweg ----------------------------------------------------

def test_auflager_rechenweg():
    daten = auflager_daten(einzel=[{"kraft": 10, "position": 2}])
    schritte = auflager.ermittle_rechenweg_bd1(daten)
    # Ohne Streckenlast: Moment, B und A
    assert len(schritte) == 3
    for schritt in schritte:
        for schluessel in ["titel", "formel", "einsetzen", "ergebnis"]:
            assert schritt[schluessel] != ""
    assert schritte[0]["einsetzen"] == "M_A = 10 kN · (2 m - 0 m)"
    assert schritte[0]["ergebnis"] == "M_A = 20,00 kNm"
    assert schritte[1]["einsetzen"] == "B = 20 kNm / (6 m - 0 m)"
    assert schritte[1]["ergebnis"] == "B = 3,33 kN"
    assert schritte[2]["einsetzen"] == "A = (10 kN) - 3,3333 kN"
    assert schritte[2]["ergebnis"] == "A = 6,67 kN"


def test_auflager_rechenweg_mit_streckenlast_und_negativen_werten():
    daten = auflager_daten(
        einzel=[{"kraft": -4, "position": 1}],
        strecken=[{"q": 5, "von": 0, "bis": 4}])
    schritte = auflager.ermittle_rechenweg_bd1(daten)
    # Zwei Schritte je Streckenlast, dazu Moment, B und A
    assert len(schritte) == 5
    assert schritte[0]["einsetzen"] == "Q = 5 kN/m · (4 m - 0 m)"
    assert schritte[0]["ergebnis"] == "Q = 20,00 kN"
    assert schritte[1]["ergebnis"] == "x = 2,00 m"
    # Negative Kraft steht in Klammern
    assert "(-4 kN) · (1 m - 0 m)" in schritte[2]["einsetzen"]
    # Ergebnis stimmt mit ermittle_ergebnis_bd1 überein
    werte = werte_von(auflager.ermittle_ergebnis_bd1(daten))
    assert schritte[3]["ergebnis"] == "B = " + \
        ("%.2f" % werte["B"]).replace(".", ",") + " kN"


# --- Auflager: Übungsmodus --------------------------------------------------

def test_auflager_uebung_aufgabe():
    # Gleicher seed ergibt gleiche Aufgabe
    assert auflager.erstelle_uebung_bd1(4711) == auflager.erstelle_uebung_bd1(4711)
    assert auflager.erstelle_uebung_bd1(4711) != auflager.erstelle_uebung_bd1(4712)

    # Bereiche und Gültigkeit für viele seeds
    for seed in range(0, 1000):
        uebung = auflager.erstelle_uebung_bd1(seed)
        assert uebung["seed"] == seed
        daten = uebung["daten"]
        laenge = daten["laenge"]
        assert laenge == int(laenge) and 4 <= laenge <= 10
        assert daten["lager_a"] == 0 and daten["lager_b"] == laenge
        assert daten["streckenlasten"] == []
        assert len(daten["einzellasten"]) == 1
        last = daten["einzellasten"][0]
        assert last["kraft"] == int(last["kraft"]) and 1 <= last["kraft"] <= 20
        assert 0 < last["position"] < laenge             # strikt zwischen den Lagern
        assert (last["position"] * 2) == int(last["position"] * 2)  # 0,5-m-Raster
        # Die Aufgabe ist gültig und lösbar
        assert auflager.ermittle_ergebnis_bd1(daten)["ok"] is True
        # Die Lösung steht nicht in der Aufgabe
        assert "loesung" not in uebung and "ergebnisse" not in uebung
        assert uebung["gesucht"] == [{"name": "A", "einheit": "kN"},
                                     {"name": "B", "einheit": "kN"}]

    # Grenzwerte werden erreicht (über viele seeds)
    laengen = set()
    kraefte = set()
    for seed in range(0, 3000):
        daten = auflager.erstelle_uebung_bd1(seed)["daten"]
        laengen.add(daten["laenge"])
        kraefte.add(daten["einzellasten"][0]["kraft"])
    assert min(laengen) == 4 and max(laengen) == 10
    assert min(kraefte) == 1 and max(kraefte) == 20


def test_auflager_uebung_seed():
    # seed=None: zufälliger, gültiger seed
    for _ in range(20):
        seed = auflager.erstelle_uebung_bd1()["seed"]
        assert isinstance(seed, int) and 0 <= seed <= 999999
    # Das globale random bleibt unberührt
    random.seed(5)
    erwartet = random.random()
    random.seed(5)
    auflager.erstelle_uebung_bd1(123)
    auflager.erstelle_uebung_bd1()
    assert random.random() == erwartet
    # Grenzen des seeds sind erlaubt
    assert auflager.erstelle_uebung_bd1(0)["seed"] == 0
    assert auflager.erstelle_uebung_bd1(999999)["seed"] == 999999
    # Ungültiger seed bei direktem Aufruf: Programmierfehler (ValueError)
    for ungueltig in [-1, 1000000, "4711", 1.5, True]:
        try:
            auflager.erstelle_uebung_bd1(ungueltig)
        except ValueError:
            pass
        else:
            assert False, f"{ungueltig!r} wurde fälschlich akzeptiert"


def soll_der_uebung(seed):
    # Sollwerte einer Übung (nur für die Tests)
    uebung = auflager.erstelle_uebung_bd1(seed)
    return werte_von(auflager.ermittle_ergebnis_bd1(uebung["daten"]))


def test_auflager_antwort_richtig_und_falsch():
    seed = 4711
    soll = soll_der_uebung(seed)

    # Exakte Werte (als Zahl, als Text mit Punkt und mit Komma)
    for antwort in [
        {"A": soll["A"], "B": soll["B"]},
        {"A": str(soll["A"]), "B": str(soll["B"])},
        {"A": str(round(soll["A"], 2)).replace(".", ","),
         "B": str(round(soll["B"], 2)).replace(".", ",")},
    ]:
        ergebnis = auflager.pruefe_antwort_bd1(seed, antwort)
        assert ergebnis["ok"] is True
        assert ergebnis["richtig"] is True
        assert ergebnis["einzeln"] == {"A": {"richtig": True},
                                       "B": {"richtig": True}}
        assert "stimmen" in ergebnis["rueckmeldung"]

    # Nur A richtig
    ergebnis = auflager.pruefe_antwort_bd1(
        seed, {"A": soll["A"], "B": soll["B"] + 5})
    assert ergebnis["ok"] is True and ergebnis["richtig"] is False
    assert ergebnis["einzeln"] == {"A": {"richtig": True},
                                   "B": {"richtig": False}}
    assert ergebnis["rueckmeldung"] == "A stimmt. B weicht zu stark ab."

    # Vertauschte Werte sind falsch (wenn A und B verschieden sind)
    assert soll["A"] != soll["B"]
    vertauscht = auflager.pruefe_antwort_bd1(
        seed, {"A": soll["B"], "B": soll["A"]})
    assert vertauscht["richtig"] is False

    # Die Sollwerte stehen nicht in der Rückgabe
    assert set(ergebnis.keys()) == {"ok", "richtig", "einzeln", "rueckmeldung"}


def test_auflager_antwort_toleranz():
    # Funktion für die Toleranz: Grenzen
    erlaubt = auflager.ist_im_toleranzbereich
    assert erlaubt(10.0, 10.0, 0.01, 0.01)
    assert erlaubt(10.09, 10.0, 0.01, 0.01)       # Grenze 0,1 (1 % von 10)
    assert not erlaubt(10.11, 10.0, 0.01, 0.01)
    assert erlaubt(9.91, 10.0, 0.01, 0.01)
    assert not erlaubt(9.89, 10.0, 0.01, 0.01)
    assert erlaubt(0.005, 0.0, 0.01, 0.01)        # Sollwert null: nur abs_tol
    assert not erlaubt(0.02, 0.0, 0.01, 0.01)
    assert erlaubt(-5.04, -5.0, 0.01, 0.01)       # negative Sollwerte
    assert not erlaubt(-5.06, -5.0, 0.01, 0.01)

    # Im Übungsmodus: knapp innerhalb und knapp außerhalb der Toleranz
    seed = 4711
    soll = soll_der_uebung(seed)
    for name in ["A", "B"]:
        grenze = max(0.01, 0.01 * abs(soll[name]))
        andere = "B" if name == "A" else "A"
        innen = auflager.pruefe_antwort_bd1(
            seed, {name: soll[name] + 0.99 * grenze, andere: soll[andere]})
        assert innen["richtig"] is True, name
        aussen = auflager.pruefe_antwort_bd1(
            seed, {name: soll[name] + 1.01 * grenze, andere: soll[andere]})
        assert aussen["richtig"] is False, name


def test_auflager_antwort_ungueltig():
    seed = 4711
    soll = soll_der_uebung(seed)

    # Fehlende oder nicht numerische Antworten
    faelle = [
        ({"A": soll["A"]}, "antwort.B"),                       # B fehlt
        ({"B": soll["B"]}, "antwort.A"),                       # A fehlt
        ({"A": "", "B": soll["B"]}, "antwort.A"),              # leer
        ({"A": "abc", "B": soll["B"]}, "antwort.A"),           # Text
        ({"A": soll["A"], "B": "5 kN"}, "antwort.B"),          # mit Einheit
        ({"A": None, "B": soll["B"]}, "antwort.A"),
        ({"A": float("nan"), "B": soll["B"]}, "antwort.A"),
        ({"A": True, "B": soll["B"]}, "antwort.A"),
    ]
    for antwort, erwartet in faelle:
        ergebnis = auflager.pruefe_antwort_bd1(seed, antwort)
        assert ergebnis["ok"] is False, antwort
        assert erwartet in felder_der_fehler(ergebnis), antwort

    # Beide Antworten ungültig: beide Fehler erscheinen
    ergebnis = auflager.pruefe_antwort_bd1(seed, {})
    assert felder_der_fehler(ergebnis) == ["antwort.A", "antwort.B"]

    # Antwort ist kein Dictionary
    for antwort in [None, "12", [1, 2]]:
        ergebnis = auflager.pruefe_antwort_bd1(seed, antwort)
        assert ergebnis["ok"] is False
        assert felder_der_fehler(ergebnis) == ["antwort"]


def test_auflager_antwort_ungueltiger_seed():
    # Ungültiger seed: Fehler mit feld "seed" (auch ohne gültige Antwort)
    text = "Die Aufgabe ist ungültig. Bitte eine neue Aufgabe erzeugen."
    for seed in [None, "", "abc", "4711", 1.5, True, -1, 1000000]:
        ergebnis = auflager.pruefe_antwort_bd1(seed, {"A": 1, "B": 1})
        assert ergebnis["ok"] is False, seed
        assert ergebnis["fehler"] == [{"feld": "seed", "text": text}], seed


def test_auflager_hinweis_bei_sehr_grossen_lasten():
    # Rundungsrauschen bei riesigen Lasten darf keine Warnung auslösen.
    # Die Streckenlast liegt symmetrisch um Lager B, wahres A ist 0.
    zufall = random.Random(1)
    for _ in range(2000):
        xb = round(zufall.uniform(1, 9), 3)
        d = round(zufall.uniform(0.1, 1.0), 3)
        daten = auflager_daten(
            laenge=xb + d + 0.5, lager_a=0, lager_b=xb,
            strecken=[{"q": 1e9, "von": xb - d, "bis": xb + d}])
        ergebnis = auflager.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is True
        assert ergebnis["hinweise"] == [], (xb, d)
    # Eine wirklich negative Reaktion bei großen Lasten wird weiter gemeldet
    daten = auflager_daten(laenge=8, lager_a=1, lager_b=7,
                           einzel=[{"kraft": 1.2e9, "position": 8}])
    assert len(auflager.ermittle_ergebnis_bd1(daten)["hinweise"]) == 1


def test_auflager_antwort_gerundet_auf_zwei_stellen():
    # Wer auf zwei Nachkommastellen rundet, hat immer recht.
    # Die Aufgabe nennt diese Rundung.
    assert "zwei Nachkommastellen" in auflager.erstelle_uebung_bd1(1)["aufgabe"]
    for seed in range(0, 2000):
        soll = soll_der_uebung(seed)
        antwort = {}
        for name in ["A", "B"]:
            antwort[name] = ("%.2f" % soll[name]).replace(".", ",")
        ergebnis = auflager.pruefe_antwort_bd1(seed, antwort)
        assert ergebnis["richtig"] is True, (seed, antwort)


# --- Auflager: Konstanten ---------------------------------------------------

def test_auflager_felder_und_erklaerungen():
    # Eingabefelder wie im Datenformat (Abschnitt 8.1)
    namen = [feld["name"] for feld in auflager.EINGABEFELDER]
    assert namen == ["laenge", "lager_a", "lager_b",
                     "einzellasten", "streckenlasten", "momente"]
    for feld in auflager.EINGABEFELDER:
        assert feld["art"] in ["zahl", "liste"]
        assert feld["label"] != ""
    # Jede Erklärung hat Begriff, Text und Quelle
    assert len(auflager.ERKLAERUNGEN) >= 5
    anzahl_ohne_quelle = 0
    for eintrag in auflager.ERKLAERUNGEN:
        for schluessel in ["begriff", "text", "quelle"]:
            assert eintrag[schluessel] != ""
        if "noch zu ergänzen" in eintrag["quelle"]:
            anzahl_ohne_quelle += 1
    if anzahl_ohne_quelle > 0:
        offen(f"Auflager: {anzahl_ohne_quelle} Erklärungen ohne echte Quelle")
    # Erste Zeile des Moduls
    with open(auflager.__file__, encoding="utf-8") as datei:
        assert datei.readline().strip() == "# Rechenkern M05-BD1-2627"




# ---------------------------------------------------------------------------
# Schwerpunkt
# ---------------------------------------------------------------------------

def sp_rechteck(x=0, y=0, breite=4, hoehe=2, aussparung=False):
    # Baut ein Rechteck für die Schwerpunkt-Tests
    return {"typ": "rechteck", "x": x, "y": y, "breite": breite,
            "hoehe": hoehe, "aussparung": aussparung}


def sp_kreis(x=0, y=0, radius=1, aussparung=False):
    # Baut einen Kreis für die Schwerpunkt-Tests
    return {"typ": "kreis", "x": x, "y": y, "radius": radius,
            "aussparung": aussparung}


def sp_dreieck(x1=0, y1=0, x2=4, y2=0, x3=0, y3=3, aussparung=False):
    # Baut ein Dreieck für die Schwerpunkt-Tests
    return {"typ": "dreieck", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "x3": x3, "y3": y3, "aussparung": aussparung}


def sp_daten(*teile):
    # Packt Teilflächen in das daten-Dictionary
    return {"teilflaechen": list(teile)}


# --- Schwerpunkt: Berechnung ------------------------------------------------

def test_schwerpunkt_handrechnung():
    # Jeder Fall: (Name, Eingaben, Soll A, Soll x_s, Soll y_s)
    # Die Sollwerte sind von Hand gerechnet (Rechenweg als Anlage).
    # Werte mit π sind mit hoher Genauigkeit gerechnet (30 Stellen).
    faelle = [
        # S1: Rechteck 4 x 2 bei (0|0): A = 8, Mitte (2|1)
        ("S1 Rechteck", sp_daten(sp_rechteck()), 8.0, 2.0, 1.0),
        # S2: L-Form aus zwei Rechtecken
        #     R1: 6 x 2 bei (0|0): A = 12, (3|1)
        #     R2: 2 x 4 bei (0|2): A = 8, (1|4)
        #     A = 20, x_s = (36 + 8) / 20 = 2,2, y_s = (12 + 32) / 20 = 2,2
        ("S2 L-Form",
         sp_daten(sp_rechteck(0, 0, 6, 2), sp_rechteck(0, 2, 2, 4)),
         20.0, 2.2, 2.2),
        # S3: Rechteck 4 x 2 mit Dreieck (0|2), (4|2), (2|5) darüber
        #     Dreieck: A = 6, Schwerpunkt (2|3)
        #     A = 14, x_s = (16 + 12) / 14 = 2, y_s = (8 + 18) / 14 = 13/7
        ("S3 Rechteck und Dreieck",
         sp_daten(sp_rechteck(), sp_dreieck(0, 2, 4, 2, 2, 5)),
         14.0, 2.0, 13 / 7),
        # S4: Rechteck 10 x 6 bei (0|0) mit Kreisloch r = 1 bei (3|3)
        #     A = 60 - π = 56,858407346410207
        #     x_s = (300 - 3π) / (60 - π) = 5,110505826673956, y_s = 3
        ("S4 Rechteck mit Kreisloch",
         sp_daten(sp_rechteck(0, 0, 10, 6), sp_kreis(3, 3, 1, True)),
         56.858407346410207, 5.110505826673956, 3.0),
        # S5: Dreieck mit negativen Koordinaten (-3|-1), (1|-1), (-1|3)
        #     D = |4 · 4 - 2 · 0| = 16, A = 8, Schwerpunkt (-1|1/3)
        ("S5 Dreieck negative Koordinaten",
         sp_daten(sp_dreieck(-3, -1, 1, -1, -1, 3)),
         8.0, -1.0, 1 / 3),
        # S6: Dreieck im Uhrzeigersinn (0|0), (0|3), (4|0)
        #     D = |0 · 0 - 4 · 3| = 12, A = 6, Schwerpunkt (4/3|1)
        ("S6 Dreieck im Uhrzeigersinn",
         sp_daten(sp_dreieck(0, 0, 0, 3, 4, 0)),
         6.0, 4 / 3, 1.0),
        # S7: Quadrat 10 x 10 bei (-5|-5), Mitte (0|0), mit Loch 2 x 2 bei
        #     (-4|-4), Mitte (-3|-3): A = 100 - 4 = 96
        #     x_s = (0 + (-4) · (-3)) / 96 = 12 / 96 = 0,125, y_s ebenso
        ("S7 Aussparung bei negativen Koordinaten",
         sp_daten(sp_rechteck(-5, -5, 10, 10),
                  sp_rechteck(-4, -4, 2, 2, True)),
         96.0, 0.125, 0.125),
        # S8: Rechteck 8 x 6 bei (0|0) mit Kreisloch r = 1 bei (6|4)
        #     A = 48 - π = 44,858407346410207
        #     x_s = (192 - 6π) / (48 - π) = 3,859932938352917
        #     y_s = (144 - 4π) / (48 - π) = 2,929966469176459
        ("S8 zweites Kreisloch",
         sp_daten(sp_rechteck(0, 0, 8, 6), sp_kreis(6, 4, 1, True)),
         44.858407346410207, 3.859932938352917, 2.929966469176459),
        # S9: Vollkreis r = 2 bei (1|-1): A = 4π = 12,566370614359172
        ("S9 Vollkreis", sp_daten(sp_kreis(1, -1, 2)),
         12.566370614359172, 1.0, -1.0),
    ]
    for fall, daten, soll_a, soll_x, soll_y in faelle:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is True, fall
        werte = werte_von(ergebnis)
        vergleiche(fall, "A", soll_a, werte["A"])
        vergleiche(fall, "x_s", soll_x, werte["x_s"])
        vergleiche(fall, "y_s", soll_y, werte["y_s"])


def test_schwerpunkt_handrechnung_hausuebung():
    # Handrechnung aus der Hausübung (Fantasiequerschnitt, vier Teilflächen,
    # Rechenweg als Anlage A2). Gegeben: a1 = 1,40; a2 = 0,77; a3 = 0,32;
    # a4 = 2,8; b1 = 1,40; b2 = 3,1; b3 = 0,38; b4 = 1,7; b5 = 4,0 (alle in m).
    # Die von Hand gerechneten Ergebnisse stehen auf Millimeter gerundet
    # auf dem Blatt (x_s = 5,423 m, y_s = 2,693 m); darum gilt hier die
    # Toleranz von einem halben Millimeter statt TEST_TOLERANZ.
    a1, a2, a3, a4 = 1.40, 0.77, 0.32, 2.8
    b1, b2, b3, b4, b5 = 1.40, 3.1, 0.38, 1.7, 4.0
    breite = b5 + 2 * b2
    hoehe = a1 + a2
    daten = sp_daten(
        # Teilfläche 1: Rechteck b1 x (a1 + a2) am Ursprung
        sp_rechteck(0, 0, b1, hoehe),
        # Teilfläche 2: Streifen der Breite b5 + 2 b2 und der Höhe a3
        sp_rechteck(0, hoehe, breite, a3),
        # Teilfläche 3: Dreieck mit Grundseite 2 b2 und Höhe a4
        sp_dreieck(b5, hoehe + a3, breite, hoehe + a3,
                   b5 + b2, hoehe + a3 + a4),
        # Teilfläche 4: Rechteck b3 x a2 unter dem Streifen
        sp_rechteck(breite - b4 - b3, a1, b3, a2))
    ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is True
    werte = werte_von(ergebnis)
    # Sollwerte laut Handrechnung (Summe der Teilflächen 15,2746 m²)
    soll = {"A": 15.2746, "x_s": 5.423, "y_s": 2.693}
    for name in ("A", "x_s", "y_s"):
        abweichung = abs(werte[name] - soll[name])
        print(f"      H-Schwerpunkt: {name}  Soll {soll[name]:.6f}  "
              f"Ist {werte[name]:.6f}  Abweichung {abweichung:.1e}")
        assert abweichung <= 5e-4, f"{name} weicht ab"


def test_schwerpunkt_lehrbuchbeispiel():
    # Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1, Statik. 14. Aufl., Springer Vieweg, Berlin 2019,
    # Beispiel 4.7 (gleichschenkliges Dreieck mit Kreisloch), S. 105 f.
    # Das Buch rechnet mit Buchstaben, die Zahlen sind von uns gewählt:
    # Grundseite a = 8 m, Höhe h = 6 m, Kreisloch r = 1 m, Mittelpunkt bei h/4.
    # Formel des Buchs: y_s = (y1 · A1 - y2 · A2) / (A1 - A2)
    #   mit A1 = a h / 2, y1 = h / 3, A2 = π r², y2 = h / 4; x_s = a / 2
    # Sollwerte mit 30 Stellen gerechnet.
    daten = sp_daten(sp_dreieck(0, 0, 8, 0, 4, 6),
                     sp_kreis(4, 1.5, 1, True))
    werte = werte_von(schwerpunkt.ermittle_ergebnis_bd1(daten))
    vergleiche("Lehrbuch Bsp. 4.7, S. 105", "A", 20.8584073464102067615, werte["A"])
    vergleiche("Lehrbuch Bsp. 4.7, S. 105", "x_s", 4.0, werte["x_s"])
    vergleiche("Lehrbuch Bsp. 4.7, S. 105", "y_s", 2.07530758704188578837, werte["y_s"])


def test_schwerpunkt_gegenprobe_gauss():
    # Unabhängige Gegenprobe: Fläche und Schwerpunkt jeder Form werden mit
    # der Gaußschen Trapezformel (Polygon) berechnet und mit dem Modul
    # verglichen. Die Formel hat nichts mit dem Code des Moduls gemeinsam.
    def polygon(punkte):
        # Fläche (mit Vorzeichen des Umlaufsinns) und Schwerpunkt
        flaeche = 0.0
        moment_x = 0.0
        moment_y = 0.0
        n = len(punkte)
        for i in range(n):
            xa, ya = punkte[i]
            xb, yb = punkte[(i + 1) % n]
            kreuz = xa * yb - xb * ya
            flaeche += kreuz / 2
            moment_x += (xa + xb) * kreuz / 6
            moment_y += (ya + yb) * kreuz / 6
        return abs(flaeche), moment_x / flaeche, moment_y / flaeche

    zufall = random.Random(7)
    for _ in range(500):
        # Zufälliges Rechteck oder Dreieck
        if zufall.random() < 0.5:
            x = zufall.uniform(-5, 5)
            y = zufall.uniform(-5, 5)
            b = zufall.uniform(0.1, 6)
            h = zufall.uniform(0.1, 6)
            teil = sp_rechteck(x, y, b, h)
            punkte = [(x, y), (x + b, y), (x + b, y + h), (x, y + h)]
        else:
            p = [(zufall.uniform(-5, 5), zufall.uniform(-5, 5))
                 for _ in range(3)]
            teil = sp_dreieck(p[0][0], p[0][1], p[1][0], p[1][1],
                              p[2][0], p[2][1])
            punkte = p
            if polygon(punkte)[0] < 0.2:
                continue                       # zu flach, überspringen
        soll_a, soll_x, soll_y = polygon(punkte)
        werte = werte_von(schwerpunkt.ermittle_ergebnis_bd1(sp_daten(teil)))
        assert abs(werte["A"] - soll_a) < 1e-9
        assert abs(werte["x_s"] - soll_x) < 1e-9
        assert abs(werte["y_s"] - soll_y) < 1e-9

    # Kreis gegen ein Polygon mit sehr vielen Ecken (Fehler ca. r² · 1e-6)
    ecken = 20000
    punkte = []
    for i in range(ecken):
        winkel = 2 * 3.141592653589793 * i / ecken
        punkte.append((2 + 3 * math.cos(winkel), -1 + 3 * math.sin(winkel)))
    soll_a, soll_x, soll_y = polygon(punkte)
    werte = werte_von(schwerpunkt.ermittle_ergebnis_bd1(
        sp_daten(sp_kreis(2, -1, 3))))
    assert abs(werte["A"] - soll_a) < 1e-4
    assert abs(werte["x_s"] - 2) < 1e-9 and abs(werte["y_s"] + 1) < 1e-9


def test_schwerpunkt_umlaufsinn_und_reihenfolge():
    # Der Umlaufsinn der Dreieckspunkte und die Reihenfolge der Teilflächen
    # ändern das Ergebnis nicht.
    zufall = random.Random(11)
    for _ in range(200):
        p = [(zufall.uniform(-5, 5), zufall.uniform(-5, 5)) for _ in range(3)]
        links = sp_dreieck(p[0][0], p[0][1], p[1][0], p[1][1], p[2][0], p[2][1])
        rechts = sp_dreieck(p[0][0], p[0][1], p[2][0], p[2][1], p[1][0], p[1][1])
        wert_links = werte_von(schwerpunkt.ermittle_ergebnis_bd1(
            sp_daten(sp_rechteck(10, 10, 3, 3), links)))
        wert_rechts = werte_von(schwerpunkt.ermittle_ergebnis_bd1(
            sp_daten(rechts, sp_rechteck(10, 10, 3, 3))))
        for name in ["A", "x_s", "y_s"]:
            assert abs(wert_links[name] - wert_rechts[name]) < 1e-9


def test_schwerpunkt_tabelle():
    # S7: Aussparung bei negativen Koordinaten
    daten = sp_daten(sp_rechteck(-5, -5, 10, 10),
                     sp_rechteck(-4, -4, 2, 2, True))
    tabelle = schwerpunkt.ermittle_ergebnis_bd1(daten)["extra"]["tabelle"]
    assert tabelle[0] == {"nr": 1, "typ": "rechteck", "aussparung": False,
                          "flaeche": 100.0, "x_s": 0.0, "y_s": 0.0,
                          "a_mal_x": 0.0, "a_mal_y": 0.0}
    # Fläche -4, x_s = -3: a_mal_x ist positiv (Datenformat, Abschnitt 7.2)
    assert tabelle[1] == {"nr": 2, "typ": "rechteck", "aussparung": True,
                          "flaeche": -4.0, "x_s": -3.0, "y_s": -3.0,
                          "a_mal_x": 12.0, "a_mal_y": 12.0}

    # S3: Beispiel aus dem Datenformat (Rechteck und Dreieck)
    daten = sp_daten(sp_rechteck(), sp_dreieck(0, 2, 4, 2, 2, 5))
    tabelle = schwerpunkt.ermittle_ergebnis_bd1(daten)["extra"]["tabelle"]
    assert tabelle[0] == {"nr": 1, "typ": "rechteck", "aussparung": False,
                          "flaeche": 8.0, "x_s": 2.0, "y_s": 1.0,
                          "a_mal_x": 16.0, "a_mal_y": 8.0}
    assert tabelle[1] == {"nr": 2, "typ": "dreieck", "aussparung": False,
                          "flaeche": 6.0, "x_s": 2.0, "y_s": 3.0,
                          "a_mal_x": 12.0, "a_mal_y": 18.0}

    # Die Summen der Tabelle ergeben das Gesamtergebnis
    werte = werte_von(schwerpunkt.ermittle_ergebnis_bd1(daten))
    summe_a = sum(zeile["flaeche"] for zeile in tabelle)
    summe_ax = sum(zeile["a_mal_x"] for zeile in tabelle)
    summe_ay = sum(zeile["a_mal_y"] for zeile in tabelle)
    vergleiche("Tabelle", "A", summe_a, werte["A"])
    vergleiche("Tabelle", "x_s", summe_ax / summe_a, werte["x_s"])
    vergleiche("Tabelle", "y_s", summe_ay / summe_a, werte["y_s"])


def test_schwerpunkt_punkt_und_komma():
    # Zahlen als Text mit Komma und mit Punkt ergeben dasselbe Ergebnis
    mit_komma = sp_daten(
        sp_rechteck("0,5", "-1,5", "4,25", "2,5"),
        sp_dreieck("0,0", "2,5", "4,5", "2,5", "2,25", "5,5"),
        sp_kreis("2,0", "1,0", "0,5", True))
    mit_punkt = sp_daten(
        sp_rechteck("0.5", "-1.5", "4.25", "2.5"),
        sp_dreieck("0.0", "2.5", "4.5", "2.5", "2.25", "5.5"),
        sp_kreis("2.0", "1.0", "0.5", True))
    assert (schwerpunkt.ermittle_ergebnis_bd1(mit_komma)
            == schwerpunkt.ermittle_ergebnis_bd1(mit_punkt))


def test_schwerpunkt_aussparung_standard():
    # Fehlt der Schlüssel "aussparung", gilt False
    ohne = {"typ": "rechteck", "x": 0, "y": 0, "breite": 4, "hoehe": 2}
    ergebnis = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": [ohne]})
    assert ergebnis["ok"] is True
    assert ergebnis["daten"]["teilflaechen"][0]["aussparung"] is False
    assert werte_von(ergebnis)["A"] == 8.0


def test_schwerpunkt_ergebnisformat():
    daten = sp_daten(sp_rechteck(), sp_dreieck(0, 2, 4, 2, 2, 5))
    ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is True
    # Reihenfolge, Texte, Einheiten und Anzeige
    namen = [eintrag["name"] for eintrag in ergebnis["ergebnisse"]]
    assert namen == ["A", "x_s", "y_s"]
    anzeigen = [eintrag["anzeige"] for eintrag in ergebnis["ergebnisse"]]
    assert anzeigen == ["14,00 m²", "2,00 m", "1,86 m"]       # y_s = 13/7
    einheiten = [eintrag["einheit"] for eintrag in ergebnis["ergebnisse"]]
    assert einheiten == ["m²", "m", "m"]
    # Geprüfte Eingaben: Zahlen als float, aussparung immer vorhanden
    teil = ergebnis["daten"]["teilflaechen"][0]
    assert teil == {"typ": "rechteck", "aussparung": False,
                    "x": 0.0, "y": 0.0, "breite": 4.0, "hoehe": 2.0}
    assert isinstance(teil["breite"], float)
    # Nur die Tabelle als Zusatz; keine Hinweise und kein Fazit
    assert list(ergebnis["extra"].keys()) == ["tabelle"]
    assert ergebnis["hinweise"] == []
    assert "fazit" not in ergebnis
    # Geprüfte Daten noch einmal berechnen ergibt dasselbe
    noch_mal = schwerpunkt.ermittle_ergebnis_bd1(ergebnis["daten"])
    assert werte_von(noch_mal) == werte_von(ergebnis)
    # pruefe_eingabe_bd1 liefert dieselben geprüften Daten
    pruefung = schwerpunkt.pruefe_eingabe_bd1(daten)
    assert pruefung == {"ok": True, "daten": ergebnis["daten"]}


def test_schwerpunkt_kein_uebungsmodus():
    # Die Oberfläche zeigt den Übungsmodus nur, wenn diese Funktionen
    # existieren (Datenformat, Abschnitt 9). Hier darf es sie nicht geben.
    assert not hasattr(schwerpunkt, "erstelle_uebung_bd1")
    assert not hasattr(schwerpunkt, "pruefe_antwort_bd1")


# --- Schwerpunkt: Dreieck und Gesamtfläche ----------------------------------

def test_schwerpunkt_dreieck_schwelle():
    # Gültige, aber sehr flache oder sehr große/kleine Dreiecke
    gueltig = [
        sp_dreieck(0, 0, 1e6, 0, 5e5, 1),            # sehr groß, flach
        sp_dreieck(0, 0, 1e-3, 0, 5e-4, 1e-9),       # sehr klein, flach
        sp_dreieck(0, 0, 1, 0, 0.5, 3e-12),          # knapp über der Schwelle
        sp_dreieck(0, 0, 1, 0, 0.5, -3e-12),         # ebenso, anderer Umlaufsinn
    ]
    for teil in gueltig:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(sp_daten(teil))
        assert ergebnis["ok"] is True, teil
        assert werte_von(ergebnis)["A"] > 0

    # Ungültige Dreiecke: auf einer Geraden, zu flach, gleiche Punkte
    ungueltig = [
        sp_dreieck(0, 0, 1, 1, 2, 2),                # Gerade
        sp_dreieck(0, 0, 4, 0, 2, 0),                # Gerade (waagerecht)
        sp_dreieck(-1, 5, -1, 3, -1, 9),             # Gerade (senkrecht)
        sp_dreieck(0, 0, 1, 0, 0.5, 1e-13),          # zu nah an der Geraden
        sp_dreieck(3, 3, 3, 3, 3, 3),                # alle Punkte gleich
        sp_dreieck(0, 0, 0, 0, 5, 7),                # zwei Punkte gleich
    ]
    for teil in ungueltig:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(sp_daten(teil))
        assert ergebnis["ok"] is False, teil
        assert felder_der_fehler(ergebnis) == ["teilflaechen[0]"], teil
        assert "Geraden" in ergebnis["fehler"][0]["text"]


def test_schwerpunkt_gesamtflaeche_muss_positiv_sein():
    gross = sp_rechteck(0, 0, 2, 2)
    faelle = [
        ("gleich große Aussparung", sp_daten(gross, sp_rechteck(0, 0, 2, 2, True))),
        ("größere Aussparung", sp_daten(gross, sp_rechteck(0, 0, 3, 3, True))),
        ("nur Aussparung", sp_daten(sp_rechteck(0, 0, 2, 2, True))),
        ("Kreis gleich Rechteck",
         sp_daten(sp_rechteck(0, 0, math.pi, 1), sp_kreis(0, 0, 1, True))),
        # Rechenrest: 0.1 · 0.7 und 0.07 · 1 unterscheiden sich um ca. 1e-17
        ("Rechenrest positiv",
         sp_daten(sp_rechteck(0, 0, 0.07, 1), sp_rechteck(0, 0, 0.1, 0.7, True))),
        ("Rechenrest negativ",
         sp_daten(sp_rechteck(0, 0, 0.1, 0.7), sp_rechteck(0, 0, 0.07, 1, True))),
    ]
    for beschreibung, daten in faelle:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is False, beschreibung
        assert felder_der_fehler(ergebnis) == ["teilflaechen"], beschreibung
        assert "Gesamtfläche" in ergebnis["fehler"][0]["text"], beschreibung
        assert schwerpunkt.ermittle_rechenweg_bd1(daten) == [], beschreibung

    # Fast gleich große Aussparung: Fläche unter 1e-9 der Summe der Beträge
    # ist ungültig (zu ungenau), knapp darüber bleibt sie gültig
    for verhaeltnis, soll_ok in [(1e-10, False), (1e-8, True)]:
        daten = sp_daten(sp_rechteck(0.1, 0.3, 10, 10),
                         sp_rechteck(0.1, 0.3, 10, 10 * (1 - verhaeltnis), True))
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is soll_ok, verhaeltnis
        if soll_ok:
            # Streifen oben: y von 0,3 + 10·(1 - v) bis 10,3, Mitte exakt
            exakt = 0.3 + (10 * (1 - verhaeltnis) + 10) / 2
            assert abs(werte_von(ergebnis)["y_s"] - exakt) < 1e-6, ergebnis

    # Fast gleich große Aussparung: bleibt gültig, wenn die Fläche deutlich
    # über dem Rechenrest liegt
    daten = sp_daten(gross, sp_rechteck(0, 0, 2, 1.999, True))
    ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
    assert ergebnis["ok"] is True
    vergleiche("Dünner Streifen", "A", 0.002, werte_von(ergebnis)["A"])


def test_schwerpunkt_ueberlauf():
    # Zu große Werte ergeben eine Fehlermeldung statt "inf"
    faelle = [
        # Fläche einer Teilfläche läuft über
        sp_daten(sp_rechteck(0, 0, 1e200, 1e200)),
        # Gesamtfläche läuft über (je Teilfläche noch endlich)
        sp_daten(sp_rechteck(0, 0, 1e154, 1e154), sp_rechteck(0, 0, 1e154, 1e154)),
        # Fläche endlich, aber Fläche mal Koordinate läuft über
        sp_daten(sp_rechteck(1e200, 1e200, 1e100, 1e100)),
    ]
    for daten in faelle:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is False, daten
        assert "zu groß" in ergebnis["fehler"][0]["text"], daten
        assert schwerpunkt.ermittle_rechenweg_bd1(daten) == [], daten


# --- Schwerpunkt: Eingabeprüfung --------------------------------------------

def test_schwerpunkt_fehlerhafte_eingaben():
    # Jeder Fall: (Beschreibung, Eingaben, erwartetes Feld im Fehler)
    rechteck = sp_rechteck()
    faelle = [
        ("leeres Dictionary", {}, "teilflaechen"),
        ("Eingabe None", None, "daten"),
        ("Eingabe kein Dictionary", "hallo", "daten"),
        ("Teilflächen None", {"teilflaechen": None}, "teilflaechen"),
        ("Teilflächen keine Liste", {"teilflaechen": "viele"}, "teilflaechen"),
        ("Teilflächen leer", {"teilflaechen": []}, "teilflaechen"),
        ("unbekannter Schlüssel", dict(sp_daten(rechteck), farbe="rot"), "farbe"),
        ("Teilfläche kein Dictionary", sp_daten(5), "teilflaechen[0]"),
        ("Form fehlt", sp_daten({"x": 0, "y": 0, "breite": 1, "hoehe": 1}),
         "teilflaechen[0].typ"),
        ("Form unbekannt", sp_daten(dict(rechteck, typ="quadrat")),
         "teilflaechen[0].typ"),
        ("Form kein Text", sp_daten(dict(rechteck, typ=5)),
         "teilflaechen[0].typ"),
        ("Breite fehlt",
         sp_daten({"typ": "rechteck", "x": 0, "y": 0, "hoehe": 1}),
         "teilflaechen[0].breite"),
        ("Breite Text", sp_daten(sp_rechteck(breite="abc")),
         "teilflaechen[0].breite"),
        ("Breite leer", sp_daten(sp_rechteck(breite="")),
         "teilflaechen[0].breite"),
        ("Breite null", sp_daten(sp_rechteck(breite=0)),
         "teilflaechen[0].breite"),
        ("Breite negativ", sp_daten(sp_rechteck(breite=-2)),
         "teilflaechen[0].breite"),
        ("Breite Wahrheitswert", sp_daten(sp_rechteck(breite=True)),
         "teilflaechen[0].breite"),
        ("Höhe null", sp_daten(sp_rechteck(hoehe=0)), "teilflaechen[0].hoehe"),
        ("Höhe negativ", sp_daten(sp_rechteck(hoehe=-1)),
         "teilflaechen[0].hoehe"),
        ("x leer", sp_daten(sp_rechteck(x="")), "teilflaechen[0].x"),
        ("Radius null", sp_daten(sp_kreis(radius=0)),
         "teilflaechen[0].radius"),
        ("Radius negativ", sp_daten(sp_kreis(radius=-1)),
         "teilflaechen[0].radius"),
        ("Radius Text", sp_daten(sp_kreis(radius="r")),
         "teilflaechen[0].radius"),
        ("Dreieck y3 fehlt",
         sp_daten({"typ": "dreieck", "x1": 0, "y1": 0, "x2": 1, "y2": 0,
                   "x3": 0}),
         "teilflaechen[0].y3"),
        ("Rechteck mit Radius", sp_daten(dict(rechteck, radius=1)),
         "teilflaechen[0].radius"),
        ("Kreis mit Breite", sp_daten(dict(sp_kreis(), breite=1)),
         "teilflaechen[0].breite"),
        ("Dreieck mit x", sp_daten(dict(sp_dreieck(), x=1)),
         "teilflaechen[0].x"),
        ("Aussparung Text", sp_daten(dict(rechteck, aussparung="ja")),
         "teilflaechen[0].aussparung"),
        ("Aussparung Zahl", sp_daten(dict(rechteck, aussparung=1)),
         "teilflaechen[0].aussparung"),
        ("Aussparung None", sp_daten(dict(rechteck, aussparung=None)),
         "teilflaechen[0].aussparung"),
        ("zweite Teilfläche fehlerhaft",
         sp_daten(rechteck, sp_rechteck(breite=-1)),
         "teilflaechen[1].breite"),
        ("Dreieck auf einer Geraden", sp_daten(sp_dreieck(0, 0, 1, 1, 2, 2)),
         "teilflaechen[0]"),
        ("nur Aussparung", sp_daten(sp_rechteck(aussparung=True)),
         "teilflaechen"),
    ]
    for beschreibung, daten, erwartet in faelle:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is False, beschreibung
        assert erwartet in felder_der_fehler(ergebnis), beschreibung
        # Bei Fehlern gibt es keine Teilergebnisse
        assert "ergebnisse" not in ergebnis, beschreibung
        # Jede Meldung ist ein ganzer Satz
        for fehler in ergebnis["fehler"]:
            assert fehler["text"].endswith("."), beschreibung
        # Der Rechenweg ist dann leer
        assert schwerpunkt.ermittle_rechenweg_bd1(daten) == [], beschreibung
        # pruefe_eingabe_bd1 meldet dieselben Fehler
        pruefung = schwerpunkt.pruefe_eingabe_bd1(daten)
        assert pruefung["ok"] is False, beschreibung
        assert pruefung["fehler"] == ergebnis["fehler"], beschreibung


def test_schwerpunkt_fehler_werden_gesammelt():
    # Mehrere unabhängige Fehler in verschiedenen Teilflächen erscheinen
    # gemeinsam
    daten = sp_daten(
        sp_rechteck(breite="", hoehe=-1),
        sp_kreis(x="abc", radius=0),
        {"typ": "dreieck", "x1": 0, "y1": 0, "x2": 1, "y2": 0, "x3": 0})
    felder = felder_der_fehler(schwerpunkt.ermittle_ergebnis_bd1(daten))
    for erwartet in ["teilflaechen[0].breite", "teilflaechen[0].hoehe",
                     "teilflaechen[1].x", "teilflaechen[1].radius",
                     "teilflaechen[2].y3"]:
        assert erwartet in felder, erwartet


def test_schwerpunkt_fehlermeldungen_nennen_teilflaeche():
    # Die Meldung nennt die Nummer der Teilfläche (Zählung ab 1)
    daten = sp_daten(sp_rechteck(), sp_rechteck(breite=-1))
    fehler = schwerpunkt.ermittle_ergebnis_bd1(daten)["fehler"][0]
    assert "Teilfläche 2" in fehler["text"]
    assert "Breite" in fehler["text"]
    daten = sp_daten(sp_kreis(x=""))
    fehler = schwerpunkt.ermittle_ergebnis_bd1(daten)["fehler"][0]
    assert "x-Koordinate der Teilfläche 1" in fehler["text"]


def test_schwerpunkt_negative_koordinaten_erlaubt():
    # Koordinaten dürfen negativ sein, Abmessungen nicht
    daten = sp_daten(sp_rechteck(-10, -10, 2, 2), sp_kreis(-5, -5, 1),
                     sp_dreieck(-1, -1, -3, -1, -2, -4))
    assert schwerpunkt.ermittle_ergebnis_bd1(daten)["ok"] is True


# --- Schwerpunkt: Rechenweg -------------------------------------------------

def test_schwerpunkt_rechenweg():
    daten = sp_daten(sp_rechteck(), sp_dreieck(0, 2, 4, 2, 2, 5))
    schritte = schwerpunkt.ermittle_rechenweg_bd1(daten)
    # Zwei Schritte je Teilfläche, dazu A, x_s und y_s
    assert len(schritte) == 7
    for schritt in schritte:
        for schluessel in ["titel", "formel", "einsetzen", "ergebnis"]:
            assert schritt[schluessel] != ""

    assert schritte[0]["titel"] == "Teilfläche 1: Rechteck"
    assert schritte[0]["einsetzen"] == "A_1 = 4 m · 2 m"
    assert schritte[0]["ergebnis"] == "A_1 = 8,00 m²"
    assert schritte[1]["einsetzen"] == "x_1 = 0 m + 4 m / 2;  y_1 = 0 m + 2 m / 2"
    assert schritte[1]["ergebnis"] == "x_1 = 2,00 m;  y_1 = 1,00 m"

    assert schritte[2]["titel"] == "Teilfläche 2: Dreieck"
    assert schritte[2]["einsetzen"] == (
        "A_2 = |(4 m - 0 m) · (5 m - 2 m) - (2 m - 0 m) · (2 m - 2 m)| / 2")
    assert schritte[2]["ergebnis"] == "A_2 = 6,00 m²"
    assert schritte[3]["einsetzen"] == (
        "x_2 = (0 m + 4 m + 2 m) / 3;  y_2 = (2 m + 2 m + 5 m) / 3")
    assert schritte[3]["ergebnis"] == "x_2 = 2,00 m;  y_2 = 3,00 m"

    assert schritte[4]["einsetzen"] == "A = 8 m² + 6 m²"
    assert schritte[4]["ergebnis"] == "A = 14,00 m²"
    assert schritte[5]["einsetzen"] == (
        "x_s = (8 m² · 2 m + 6 m² · 2 m) / 14 m²")
    assert schritte[5]["ergebnis"] == "x_s = 2,00 m"
    assert schritte[6]["einsetzen"] == (
        "y_s = (8 m² · 1 m + 6 m² · 3 m) / 14 m²")
    assert schritte[6]["ergebnis"] == "y_s = 1,86 m"


def test_schwerpunkt_rechenweg_aussparung_und_negative_werte():
    daten = sp_daten(sp_rechteck(-5, -5, 10, 10),
                     sp_rechteck(-4, -4, 2, 2, True),
                     sp_kreis(2, -1, 0.5, True))
    schritte = schwerpunkt.ermittle_rechenweg_bd1(daten)
    assert len(schritte) == 9
    # Aussparung: Titel, Erklärung und Minus vor der Rechnung
    assert schritte[2]["titel"] == "Teilfläche 2: Rechteck (Aussparung)"
    assert "negativer Fläche" in schritte[2]["text"]
    assert schritte[2]["formel"] == "A_i = -(b · h)"
    assert schritte[2]["einsetzen"] == "A_2 = -(2 m · 2 m)"
    assert schritte[2]["ergebnis"] == "A_2 = -4,00 m²"
    # Negative Koordinaten stehen in Klammern
    assert schritte[3]["einsetzen"] == (
        "x_2 = (-4 m) + 2 m / 2;  y_2 = (-4 m) + 2 m / 2")
    assert schritte[3]["ergebnis"] == "x_2 = -3,00 m;  y_2 = -3,00 m"
    assert schritte[4]["formel"] == "A_i = -(π · r²)"
    assert schritte[4]["einsetzen"] == "A_3 = -(π · (0,5 m)²)"
    assert schritte[5]["einsetzen"] == "x_3 = 2 m;  y_3 = (-1 m)"
    # Negative Flächen stehen in Klammern
    assert schritte[6]["einsetzen"].startswith("A = 100 m² + (-4 m²) + (-0,7854 m²)")
    assert "(-4 m²) · (-3 m)" in schritte[7]["einsetzen"]


def test_schwerpunkt_rechenweg_stimmt_mit_ergebnis():
    # Die letzten drei Schritte zeigen genau die Anzeige aus dem Ergebnis.
    zufall = random.Random(3)
    for _ in range(300):
        teile = [sp_rechteck(0, 0, 10, 10)]            # große Grundfläche
        for _ in range(zufall.randint(0, 4)):
            art = zufall.choice(["rechteck", "dreieck", "kreis"])
            aussparung = zufall.random() < 0.5
            if art == "rechteck":
                teile.append(sp_rechteck(
                    zufall.uniform(-2, 2), zufall.uniform(-2, 2),
                    zufall.uniform(0.1, 2), zufall.uniform(0.1, 2), aussparung))
            elif art == "kreis":
                teile.append(sp_kreis(
                    zufall.uniform(-2, 2), zufall.uniform(-2, 2),
                    zufall.uniform(0.1, 1), aussparung))
            else:
                teile.append(sp_dreieck(
                    zufall.uniform(0, 2), zufall.uniform(0, 2), 3, 0.5,
                    1, 2 + zufall.uniform(0, 1), aussparung))
        daten = sp_daten(*teile)
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        schritte = schwerpunkt.ermittle_rechenweg_bd1(daten)
        assert ergebnis["ok"] is True
        assert len(schritte) == 2 * len(teile) + 3
        anzeigen = [eintrag["anzeige"] for eintrag in ergebnis["ergebnisse"]]
        assert schritte[-3]["ergebnis"] == "A = " + anzeigen[0]
        assert schritte[-2]["ergebnis"] == "x_s = " + anzeigen[1]
        assert schritte[-1]["ergebnis"] == "y_s = " + anzeigen[2]


# --- Schwerpunkt: Konstanten ------------------------------------------------

def test_schwerpunkt_felder():
    # Eingabefelder wie im Datenformat (Abschnitt 8.2)
    assert len(schwerpunkt.EINGABEFELDER) == 1
    liste = schwerpunkt.EINGABEFELDER[0]
    assert liste["name"] == "teilflaechen" and liste["art"] == "liste"
    assert liste["min_anzahl"] == 1
    felder = {feld["name"]: feld for feld in liste["felder"]}
    assert set(felder.keys()) == {"typ", "aussparung", "x", "y", "breite",
                                  "hoehe", "radius", "x1", "y1", "x2", "y2",
                                  "x3", "y3"}
    assert felder["typ"]["art"] == "auswahl"
    optionen = [option["wert"] for option in felder["typ"]["optionen"]]
    assert optionen == ["rechteck", "dreieck", "kreis"]
    assert felder["aussparung"]["art"] == "bool"
    assert felder["aussparung"]["pflicht"] is False

    # Die Felder und die Prüfung gehören zusammen: Jedes Zahlenfeld einer
    # Form steht in den Eingabefeldern und gilt für genau diese Form.
    for typ, zahlenfelder in schwerpunkt.ZAHLENFELDER.items():
        for feldname, bezeichnung in zahlenfelder:
            bedingung = felder[feldname]["gilt_fuer"]["typ"]
            if isinstance(bedingung, str):
                bedingung = [bedingung]
            assert typ in bedingung, (typ, feldname)
    # Umgekehrt: Jedes Feld mit Bedingung gehört zu den Zahlenfeldern
    for name, feld in felder.items():
        if "gilt_fuer" not in feld:
            continue
        bedingung = feld["gilt_fuer"]["typ"]
        if isinstance(bedingung, str):
            bedingung = [bedingung]
        for typ in bedingung:
            namen = [eintrag[0] for eintrag in schwerpunkt.ZAHLENFELDER[typ]]
            assert name in namen, (typ, name)

    # Erste Zeile des Moduls
    with open(schwerpunkt.__file__, encoding="utf-8") as datei:
        assert datei.readline().strip() == "# Rechenkern M05-BD1-2627"


# ---------------------------------------------------------------------------
# Reibung (themen/reibung.py)
# ---------------------------------------------------------------------------

def rb_ebene(masse=50, winkel=25, mu0=0.4):
    # Eingaben für die schiefe Ebene
    return {"aufgabe": "schiefe_ebene", "masse": masse, "winkel": winkel,
            "mu0": mu0}


def rb_seil(mu=0.5, umschlingung=180, bekannt="S2", kraft=100):
    # Eingaben für die Seilreibung
    return {"aufgabe": "seilreibung", "mu": mu, "umschlingung": umschlingung,
            "bekannt": bekannt, "kraft": kraft}


def test_reibung_ebene_handrechnung():
    # Sollwerte von Hand und mit 30 Stellen nachgerechnet (g = 9,81 m/s²):
    # R1: 50 kg, 25°, mu0 = 0,4  -> gleitet (tan 25° = 0,466 > 0,4)
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, 0.4)))
    vergleiche("R1 Gleiten", "F_N", 444.543969541476806970, werte["normalkraft"])
    vergleiche("R1 Gleiten", "F_H", 207.294257383813073450, werte["hangabtriebskraft"])
    vergleiche("R1 Gleiten", "F_H,max", 177.817587816590722788, werte["haftkraft_max"])
    vergleiche("R1 Gleiten", "alpha_G", 21.8014094863518117702, werte["grenzwinkel"])
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, 0.4))
    assert erg["extra"] == {"status": "gleitet", "grenzfall": False}
    assert erg["fazit"] == "Der Körper gleitet."

    # R2: 20 kg, 15°, mu0 = 0,4  -> haftet
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(20, 15, 0.4))
    werte = werte_von(erg)
    vergleiche("R2 Haften", "F_N", 189.514647117915197860, werte["normalkraft"])
    vergleiche("R2 Haften", "F_H", 50.7802966491145735729, werte["hangabtriebskraft"])
    vergleiche("R2 Haften", "F_H,max", 75.8058588471660791441, werte["haftkraft_max"])
    vergleiche("R2 Haften", "alpha_G", 21.8014094863518117702, werte["grenzwinkel"])
    assert erg["extra"] == {"status": "haftet", "grenzfall": False}
    assert erg["fazit"] == "Der Körper haftet."

    # R3: 80 kg, 30°, mu0 = 0,3  -> gleitet; F_H = 80 · 9,81 · 0,5 = 392,4 N
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_ebene(80, 30, 0.3)))
    vergleiche("R3 Gleiten", "F_N", 679.656736890027449980, werte["normalkraft"])
    vergleiche("R3 Gleiten", "F_H", 392.4, werte["hangabtriebskraft"])
    vergleiche("R3 Gleiten", "F_H,max", 203.897021067008234995, werte["haftkraft_max"])
    vergleiche("R3 Gleiten", "alpha_G", 16.6992442339936218404, werte["grenzwinkel"])


def test_reibung_ebene_lehrbuchbeispiel():
    # Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1, Statik. 14. Aufl., Springer Vieweg, Berlin 2019,
    # Gl. (9.5), S. 250: tan ρ0 = μ0 (Haftungswinkel). Der Grenzwinkel der
    # Haftung ist der Haftungswinkel ρ0. Zahlen von uns gewählt: μ0 = 0,3
    # Sollwert: ρ0 = arctan 0,3 = 16,6992442339936218404° (30 Stellen gerechnet)
    # Bis zu diesem Winkel haftet der Körper, darüber gleitet er (unabhängig
    # von der Masse).
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_ebene(50, 10, 0.3)))
    vergleiche("Lehrbuch Gl. (9.5), S. 250", "alpha_G",
               16.6992442339936218404, werte["grenzwinkel"])
    erg_haftet = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 16, 0.3))
    assert erg_haftet["extra"]["status"] == "haftet"       # 16° < ρ0
    erg_gleitet = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 17, 0.3))
    assert erg_gleitet["extra"]["status"] == "gleitet"     # 17° > ρ0


def test_reibung_ebene_grenzfall():
    # mu0 = 1 bei 45°: F_H und F_H,max sind gleich (bis auf Rechenreste)
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 45, 1))
    assert erg["extra"] == {"status": "haftet", "grenzfall": True}
    assert erg["fazit"] == "Der Körper befindet sich im Grenzfall der Haftung."
    assert erg["hinweise"] == []           # kein zusätzlicher Hinweis
    vergleiche("Grenzfall 45°", "alpha_G", 45.0, werte_von(erg)["grenzwinkel"])

    # mu0 = tan 30° bei 30°
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 30, math.tan(math.radians(30))))
    assert erg["extra"]["grenzfall"] is True
    vergleiche("Grenzfall 30°", "alpha_G", 30.0, werte_von(erg)["grenzwinkel"])

    # Knapp daneben ist kein Grenzfall mehr
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 45.01, 1))
    assert erg["extra"] == {"status": "gleitet", "grenzfall": False}
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 44.99, 1))
    assert erg["extra"] == {"status": "haftet", "grenzfall": False}


def test_reibung_ebene_randwerte():
    # 0°: keine Hangabtriebskraft, F_N = Gewicht, der Körper haftet
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 0, 0.3))
    werte = werte_von(erg)
    vergleiche("0°", "F_N", 98.1, werte["normalkraft"])
    vergleiche("0°", "F_H", 0.0, werte["hangabtriebskraft"])
    assert erg["extra"] == {"status": "haftet", "grenzfall": False}

    # 0° und mu0 = 0: beide Kräfte sind 0, es wirkt keine Kraft parallel
    # zur Ebene (eigener Sonderfall, kein Grenzfall)
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 0, 0))
    assert erg["extra"] == {"status": "keine_kraft", "grenzfall": False}
    assert erg["fazit"] == "Es wirken keine Kräfte parallel zur Ebene."
    schritte = reibung.ermittle_rechenweg_bd1(rb_ebene(10, 0, 0))
    assert " = " in schritte[4]["einsetzen"]
    assert schritte[4]["ergebnis"] == erg["fazit"]
    # 0° mit mu0 > 0 und mu0 = 0 mit α > 0 sind keine Sonderfälle
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 5, 0))
    assert erg["extra"] == {"status": "gleitet", "grenzfall": False}

    # 90°: F_N ist genau 0 (kein Rechenrest von cos 90°), der Körper gleitet
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 90, 100))
    werte = werte_von(erg)
    assert werte["normalkraft"] == 0.0
    vergleiche("90°", "F_H", 98.1, werte["hangabtriebskraft"])
    vergleiche("90°", "alpha_G", 89.4270613023165140731, werte["grenzwinkel"])
    assert erg["extra"] == {"status": "gleitet", "grenzfall": False}

    # mu0 = 0: Grenzwinkel 0°
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_ebene(10, 10, 0)))
    vergleiche("mu0 = 0", "alpha_G", 0.0, werte["grenzwinkel"])


def test_reibung_seil_handrechnung():
    # R4: mu = 0,5, 180°, S2 = 100 N bekannt: S1 = 100 · e^(π/2)
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S2", 100))
    werte = werte_von(erg)
    vergleiche("R4 Seil", "S1", 481.04773809653516554730, werte["S1"])
    vergleiche("R4 Seil", "S2", 100.0, werte["S2"])
    vergleiche("R4 Seil", "Faktor", 4.8104773809653516554730, erg["extra"]["faktor"])
    vergleiche("R4 Seil", "alpha_rad", math.pi, erg["extra"]["alpha_rad"])

    # R5: S1 = 100 N bekannt: S2 = 100 · e^(-π/2)
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S1", 100)))
    vergleiche("R5 Seil", "S1", 100.0, werte["S1"])
    vergleiche("R5 Seil", "S2", 20.787957635076190854696, werte["S2"])

    # R6: mu = 0,3, 180°, S2 = 100 N
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(0.3, 180, "S2", 100)))
    vergleiche("R6 Seil", "S1", 256.63323952081353209353, werte["S1"])

    # R7: zwei volle Umschlingungen (720°), mu = 0,1
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(0.1, 720, "S2", 100))
    vergleiche("R7 Seil", "S1", 351.35856242857336377047, werte_von(erg)["S1"])


def test_reibung_seil_lehrbuchbeispiel():
    # Quelle: Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1, Statik. 14. Aufl., Springer Vieweg, Berlin 2019,
    # Euler-Eytelweinsche Formel, Gl. (9.8) bis (9.11), S. 260 f.
    # Im Buch heißt die größere Kraft S2 (bei uns S1). Zahlen von uns gewählt:
    # μ = 0,3, α = 180° (= π), kleinere Kraft 100 N.
    # Sollwert: S1 = 100 · e^(0,3 π) = 256,633239520813532094 N (30 Stellen)
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(0.3, 180, "S2", 100)))
    vergleiche("Lehrbuch Gl. (9.11), S. 261", "S1",
               256.633239520813532094, werte["S1"])
    vergleiche("Lehrbuch Gl. (9.11), S. 261", "S2", 100.0, werte["S2"])


def test_reibung_seil_faktor_eins():
    # mu = 0 oder Umschlingung 0: Faktor 1, beide Seilkräfte sind gleich
    for daten in [rb_seil(0, 180, "S2", 80), rb_seil(0.4, 0, "S2", 80),
                  rb_seil(0, 0, "S1", 80)]:
        erg = reibung.ermittle_ergebnis_bd1(daten)
        werte = werte_von(erg)
        vergleiche("Faktor 1", "Faktor", 1.0, erg["extra"]["faktor"])
        vergleiche("Faktor 1", "S1", 80.0, werte["S1"])
        vergleiche("Faktor 1", "S2", 80.0, werte["S2"])


def test_reibung_seil_umkehrprobe():
    # Aus S2 berechnetes S1 ergibt, als bekannt eingesetzt, wieder S2
    for mu, winkel in [(0.2, 90), (0.35, 270), (0.5, 540), (1.2, 30)]:
        s1 = werte_von(reibung.ermittle_ergebnis_bd1(
            rb_seil(mu, winkel, "S2", 37.5)))["S1"]
        s2 = werte_von(reibung.ermittle_ergebnis_bd1(
            rb_seil(mu, winkel, "S1", s1)))["S2"]
        vergleiche(f"Umkehr mu={mu}", "S2", 37.5, s2)


def test_reibung_punkt_und_komma():
    # Zahlen als Text mit Komma oder Punkt ergeben dasselbe
    a = reibung.ermittle_ergebnis_bd1(rb_ebene("50", "25", "0,4"))
    b = reibung.ermittle_ergebnis_bd1(rb_ebene("50", "25", "0.4"))
    c = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, 0.4))
    assert a["ok"] and b["ok"] and c["ok"]
    assert werte_von(a) == werte_von(b) == werte_von(c)
    assert a["daten"]["mu0"] == 0.4 and isinstance(a["daten"]["masse"], float)

    a = reibung.ermittle_ergebnis_bd1(rb_seil("0,5", "180", "S2", "100,0"))
    c = reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S2", 100))
    assert werte_von(a) == werte_von(c)


def test_reibung_ergebnisformat():
    # Format nach Datenformat, Abschnitt 4.2 und 7.3
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, 0.4))
    assert erg["ok"] is True and erg["hinweise"] == []
    namen = [e["name"] for e in erg["ergebnisse"]]
    assert namen == ["normalkraft", "hangabtriebskraft", "haftkraft_max", "grenzwinkel"]
    einheiten = {e["name"]: e["einheit"] for e in erg["ergebnisse"]}
    assert einheiten == {"normalkraft": "N", "hangabtriebskraft": "N",
                         "haftkraft_max": "N", "grenzwinkel": "°"}
    anzeigen = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
    assert anzeigen["normalkraft"] == "444,54 N"
    assert anzeigen["hangabtriebskraft"] == "207,29 N"
    assert anzeigen["haftkraft_max"] == "177,82 N"
    assert anzeigen["grenzwinkel"] == "21,8°"           # eine Stelle, ohne Leerzeichen
    for eintrag in erg["ergebnisse"]:
        assert set(eintrag.keys()) == {"name", "text", "wert", "einheit", "anzeige"}

    erg = reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S2", 100))
    assert [e["name"] for e in erg["ergebnisse"]] == ["S1", "S2"]
    assert [e["anzeige"] for e in erg["ergebnisse"]] == ["481,05 N", "100,00 N"]
    assert "fazit" not in erg or erg["fazit"] is None
    assert set(erg["extra"].keys()) == {"faktor", "alpha_rad"}

    # pruefe_eingabe_bd1 liefert geprüfte Zahlen
    pruefung = reibung.pruefe_eingabe_bd1(rb_ebene("50", "25", "0,4"))
    assert pruefung == {"ok": True, "daten": {
        "aufgabe": "schiefe_ebene", "masse": 50.0, "winkel": 25.0, "mu0": 0.4}}


def test_reibung_kein_uebungsmodus():
    # Nur das Hauptthema hat einen Übungsmodus (Datenformat, Abschnitt 3)
    assert not hasattr(reibung, "erstelle_uebung_bd1")
    assert not hasattr(reibung, "pruefe_antwort_bd1")


def test_reibung_fehlerhafte_eingaben():
    # Jeder Fall: (Beschreibung, Eingaben, erwartetes Feld im Fehler)
    faelle = [
        ("keine Eingaben", None, "daten"),
        ("keine Aufgabe", {"masse": 5}, "aufgabe"),
        ("Aufgabe unbekannt", {"aufgabe": "rolle"}, "aufgabe"),
        ("Aufgabe kein Text", {"aufgabe": 5}, "aufgabe"),
        ("Masse fehlt", {"aufgabe": "schiefe_ebene", "winkel": 25, "mu0": 0.4}, "masse"),
        ("Masse leer", rb_ebene("", 25, 0.4), "masse"),
        ("Masse Text", rb_ebene("abc", 25, 0.4), "masse"),
        ("Masse null", rb_ebene(0, 25, 0.4), "masse"),
        ("Masse negativ", rb_ebene(-5, 25, 0.4), "masse"),
        ("Winkel über 90", rb_ebene(50, 90.5, 0.4), "winkel"),
        ("Winkel negativ", rb_ebene(50, -1, 0.4), "winkel"),
        ("mu0 negativ", rb_ebene(50, 25, -0.1), "mu0"),
        ("mu0 mit Einheit", rb_ebene(50, 25, "0,4 kg"), "mu0"),
        ("mu fehlt", {"aufgabe": "seilreibung", "umschlingung": 180, "bekannt": "S2", "kraft": 100}, "mu"),
        ("mu negativ", rb_seil(-0.1), "mu"),
        ("Umschlingung negativ", rb_seil(0.5, -10), "umschlingung"),
        ("Umschlingung Text", rb_seil(0.5, "viel"), "umschlingung"),
        ("Kraft null", rb_seil(0.5, 180, "S2", 0), "kraft"),
        ("Kraft negativ", rb_seil(0.5, 180, "S2", -5), "kraft"),
        ("Kraft fehlt", {"aufgabe": "seilreibung", "mu": 0.5, "umschlingung": 180, "bekannt": "S2"}, "kraft"),
        ("bekannt fehlt", {"aufgabe": "seilreibung", "mu": 0.5, "umschlingung": 180, "kraft": 100}, "bekannt"),
        ("bekannt falsch", rb_seil(0.5, 180, "S3", 100), "bekannt"),
        ("bekannt klein", rb_seil(0.5, 180, "s1", 100), "bekannt"),
        ("bekannt Zahl", rb_seil(0.5, 180, 1, 100), "bekannt"),
        ("NaN", rb_ebene(float("nan"), 25, 0.4), "masse"),
        ("unendlich", rb_ebene(50, 25, float("inf")), "mu0"),
        ("Wahrheitswert", rb_ebene(True, 25, 0.4), "masse"),
        ("Unbekannter Schlüssel", dict(rb_ebene(), farbe="rot"), "farbe"),
        ("Feld der anderen Aufgabe (Ebene)", dict(rb_ebene(), kraft=5), "kraft"),
        ("Feld der anderen Aufgabe (Seil)", dict(rb_seil(), masse=5), "masse"),
    ]
    for beschreibung, daten, feld in faelle:
        erg = reibung.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is False, f"{beschreibung}: wurde nicht abgelehnt"
        assert feld in felder_der_fehler(erg), f"{beschreibung}: {erg['fehler']}"
        assert "ergebnisse" not in erg           # keine Teilergebnisse
        for eintrag in erg["fehler"]:
            assert eintrag["text"].endswith((".", "?", "!"))   # ganzer Satz
        assert reibung.ermittle_rechenweg_bd1(daten) == []
        assert reibung.pruefe_eingabe_bd1(daten)["ok"] is False


def test_reibung_fehler_werden_gesammelt():
    # Mehrere unabhängige Fehler erscheinen alle auf einmal
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene("", 120, -1))
    assert sorted(felder_der_fehler(erg)) == ["masse", "mu0", "winkel"]

    erg = reibung.ermittle_ergebnis_bd1(rb_seil(-1, -5, "S9", 0))
    assert sorted(felder_der_fehler(erg)) == ["bekannt", "kraft", "mu", "umschlingung"]


def test_reibung_fehlermeldungen_sind_verstaendlich():
    # Die Texte nennen die Größe in Worten
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(0, 25, 0.4))
    assert "Masse" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 95, 0.4))
    assert "0°" in erg["fehler"][0]["text"] and "90°" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, "0,4 kg"))
    assert "Einheit" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S3", 100))
    assert "S1" in erg["fehler"][0]["text"] and "S2" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(dict(rb_ebene(), kraft=5))
    assert "passt nicht" in erg["fehler"][0]["text"]
    # Grammatik: "passt nicht zu der schiefen Ebene / der Seilreibung"
    assert "zu der schiefen Ebene" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(dict(rb_seil(), masse=5))
    assert "zu der Seilreibung" in erg["fehler"][0]["text"]


def test_reibung_grenzen_sind_erlaubt():
    # Grenzwerte, die laut Datenformat gültig sind
    for daten in [rb_ebene(0.001, 0, 0), rb_ebene(1e6, 90, 0), rb_ebene(50, 25, 5),
                  rb_seil(0, 0, "S1", 1e-6), rb_seil(0, 720, "S2", 1e9)]:
        assert reibung.ermittle_ergebnis_bd1(daten)["ok"], daten


def test_reibung_ueberlauf():
    # Zu große oder zu kleine Ergebnisse ergeben einen Fehler statt "inf"/0
    faelle = [
        rb_ebene(1e308, 25, 0.4),                 # Gewicht läuft über
        rb_seil(1000, 10000, "S2", 100),          # e^(μ·α) läuft über
        rb_seil(5, 3600, "S2", 1e300),            # S1 läuft über
        rb_seil(5, 3600, "S1", 1e-300),           # S2 läuft auf 0 unter
    ]
    for daten in faelle:
        erg = reibung.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is False, daten
        assert erg["fehler"][0]["feld"] == "daten"
        assert reibung.ermittle_rechenweg_bd1(daten) == []
    # Ein großer, aber darstellbarer Faktor ist gültig (e^100)
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(1, 100 * 180 / math.pi, "S2", 1))
    assert erg["ok"]
    faktor = erg["extra"]["faktor"]
    assert abs(faktor - math.exp(100)) <= 1e-9 * math.exp(100)


def test_reibung_rechenweg_ebene():
    daten = rb_ebene(50, 25, 0.4)
    schritte = reibung.ermittle_rechenweg_bd1(daten)
    titel = [s["titel"] for s in schritte]
    assert titel == ["Gewichtskraft", "Normalkraft", "Hangabtriebskraft",
                     "Größtmögliche Haftkraft", "Haften oder Gleiten", "Grenzwinkel"]
    for s in schritte:
        assert s["formel"] and s["einsetzen"] and s["ergebnis"]
    assert schritte[0]["einsetzen"] == "G = 50 kg · 9,81 m/s²"
    assert schritte[0]["ergebnis"] == "G = 490,50 N"
    assert schritte[1]["einsetzen"] == "F_N = 490,50 N · cos(25°)"
    assert schritte[1]["ergebnis"] == "F_N = 444,54 N"
    assert schritte[2]["ergebnis"] == "F_H = 207,29 N"
    assert schritte[3]["einsetzen"] == "F_H,max = 0,4 · 444,54 N"
    assert schritte[4]["einsetzen"] == "207,29 N > 177,82 N"
    assert schritte[4]["ergebnis"] == "Der Körper gleitet."
    assert schritte[5]["ergebnis"] == "α_G = 21,8°"


def test_reibung_rechenweg_seil():
    schritte = reibung.ermittle_rechenweg_bd1(rb_seil(0.5, 180, "S2", 100))
    assert [s["titel"] for s in schritte] == [
        "Umschlingungswinkel im Bogenmaß", "Seilreibungsfaktor", "Seilkraft S1"]
    assert schritte[0]["ergebnis"] == "α = 3,1416 rad"
    assert schritte[1]["ergebnis"] == "e^(μ · α) = 4,8105"
    assert schritte[2]["formel"] == "S1 = S2 · e^(μ · α)"
    assert schritte[2]["einsetzen"] == "S1 = 100 N · 4,8105"
    assert schritte[2]["ergebnis"] == "S1 = 481,05 N"

    schritte = reibung.ermittle_rechenweg_bd1(rb_seil(0.5, 180, "S1", 100))
    assert schritte[2]["titel"] == "Seilkraft S2"
    assert schritte[2]["formel"] == "S2 = S1 / e^(μ · α)"
    assert schritte[2]["ergebnis"] == "S2 = 20,79 N"

    # Faktor 1
    schritte = reibung.ermittle_rechenweg_bd1(rb_seil(0, 180, "S2", 80))
    assert schritte[1]["ergebnis"] == "e^(μ · α) = 1,0000"
    assert schritte[2]["ergebnis"] == "S1 = 80,00 N"


def test_reibung_rechenweg_stimmt_mit_ergebnis():
    # Das Vergleichszeichen im Rechenweg passt immer zum Status im Ergebnis,
    # auch bei Kräften, die gerundet gleich aussehen. Die Zeichen werden
    # an vielen Zufallsfällen und an Fällen nahe am Grenzfall geprüft.
    zufall = random.Random(12345)
    faelle = []
    for _ in range(300):
        faelle.append(rb_ebene(round(zufall.uniform(0.5, 500), 2),
                               round(zufall.uniform(0, 90), 1),
                               round(zufall.uniform(0, 3), 2)))
    # nahe am Grenzfall: mu0 = tan(α) mit kleinem Versatz
    for versatz in [1e-3, 1e-5, 1e-7, -1e-5, -1e-3]:
        winkel = 30.0
        mu0 = math.tan(math.radians(winkel)) + versatz
        faelle.append(rb_ebene(1000, winkel, mu0))
    for daten in faelle:
        erg = reibung.ermittle_ergebnis_bd1(daten)
        schritte = reibung.ermittle_rechenweg_bd1(daten)
        vergleich = schritte[4]["einsetzen"]
        if erg["extra"]["grenzfall"] or erg["extra"]["status"] == "keine_kraft":
            assert " = " in vergleich, (daten, vergleich)
        elif erg["extra"]["status"] == "haftet":
            assert " < " in vergleich, (daten, vergleich)
        else:
            assert " > " in vergleich, (daten, vergleich)
        assert schritte[4]["ergebnis"] == erg["fazit"]
        # Die Werte im Rechenweg stammen aus derselben Rechnung wie die Ergebnisse
        anzeigen = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
        assert schritte[1]["ergebnis"] == "F_N = " + anzeigen["normalkraft"]
        assert schritte[2]["ergebnis"] == "F_H = " + anzeigen["hangabtriebskraft"]
        assert schritte[3]["ergebnis"] == "F_H,max = " + anzeigen["haftkraft_max"]
        assert schritte[5]["ergebnis"] == "α_G = " + anzeigen["grenzwinkel"]

    for _ in range(100):
        daten = rb_seil(round(zufall.uniform(0, 2), 2),
                        round(zufall.uniform(0, 720), 1),
                        zufall.choice(["S1", "S2"]),
                        round(zufall.uniform(1, 1000), 2))
        erg = reibung.ermittle_ergebnis_bd1(daten)
        schritte = reibung.ermittle_rechenweg_bd1(daten)
        anzeigen = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
        gesucht = "S1" if daten["bekannt"] == "S2" else "S2"
        assert schritte[2]["ergebnis"] == f"{gesucht} = " + anzeigen[gesucht]


def test_reibung_felder():
    # Eingabefelder wie im Datenformat (Abschnitt 8.3)
    felder = {feld["name"]: feld for feld in reibung.EINGABEFELDER}
    assert [f["name"] for f in reibung.EINGABEFELDER] == [
        "aufgabe", "masse", "winkel", "mu0", "kraftrichtung", "mu",
        "umschlingung", "bekannt", "kraft"]
    assert felder["aufgabe"]["art"] == "auswahl"
    assert [o["wert"] for o in felder["aufgabe"]["optionen"]] == [
        "schiefe_ebene", "schiefe_ebene_kraft", "seilreibung"]
    assert [o["wert"] for o in felder["bekannt"]["optionen"]] == ["S1", "S2"]
    assert [o["wert"] for o in felder["kraftrichtung"]["optionen"]] == [
        "parallel", "waagerecht"]
    einheiten = {"masse": "kg", "winkel": "°", "umschlingung": "°", "kraft": "N"}
    for name, einheit in einheiten.items():
        assert felder[name]["einheit"] == einheit
    assert "einheit" not in felder["mu0"] and "einheit" not in felder["mu"]

    # Jedes Feld außer "aufgabe" gilt für eine oder mehrere Aufgaben
    # ("gilt_fuer" ist ein Wert oder eine Liste), und die Prüfung kennt
    # dieselben Felder wie die Oberfläche.
    for aufgabe, zahlenfelder in reibung.ZAHLENFELDER.items():
        namen = [eintrag[0] for eintrag in zahlenfelder]
        if aufgabe == "seilreibung":
            namen.append("bekannt")
        if aufgabe == "schiefe_ebene_kraft":
            namen.append("kraftrichtung")
        gehoeren_dazu = []
        for name, feld in felder.items():
            if "gilt_fuer" not in feld:
                continue
            gilt = feld["gilt_fuer"]["aufgabe"]
            if gilt == aufgabe or (isinstance(gilt, list) and aufgabe in gilt):
                gehoeren_dazu.append(name)
        assert sorted(gehoeren_dazu) == sorted(namen), aufgabe

    # Erste Zeile des Moduls
    with open(reibung.__file__, encoding="utf-8") as datei:
        assert datei.readline().strip() == "# Rechenkern M05-BD1-2627"



# ===========================================================================
# Zusätzliche Tests (Ergebnis einer Mutationsprüfung: Stellen, an denen eine
# absichtliche Änderung im Code bisher unbemerkt blieb)
# ===========================================================================

def test_auflager_kurzer_traeger_und_optionale_listen():
    # Ein kurzer Träger (0,5 m) ist gültig, die Lastlisten sind optional
    erg = auflager.ermittle_ergebnis_bd1(
        auflager_daten(laenge=0.5, lager_a=0, lager_b=0.5,
                       einzel=[{"kraft": 2, "position": 0.25}]))
    assert erg["ok"] is True, erg
    vergleiche("Kurzer Träger", "A", 1.0, werte_von(erg)["A"])
    vergleiche("Kurzer Träger", "B", 1.0, werte_von(erg)["B"])
    for feld in auflager.EINGABEFELDER:
        if feld["art"] == "liste":
            assert feld["pflicht"] is False, feld["name"]


def test_auflager_fehlermeldungen_nennen_zeilennummer():
    # Die Nummer der Last in der Meldung zählt ab 1 (zweite Zeile = "2")
    daten = auflager_daten(
        einzel=[{"kraft": 1, "position": 2}, {"kraft": 1, "position": 9}],
        strecken=[{"q": 1, "von": 0, "bis": 2}, {"q": 1, "von": 3, "bis": 2},
                  {"q": 1, "von": 0, "bis": 1}])
    texte = [f["text"] for f in auflager.ermittle_ergebnis_bd1(daten)["fehler"]]
    assert any("Einzellast 2" in t for t in texte), texte
    assert any("Streckenlast 2" in t for t in texte), texte
    # Fehler in der ersten Zeile heißen "1"
    daten = auflager_daten(einzel=[{"kraft": "x", "position": 1}],
                           strecken=[{"q": "y", "von": 0, "bis": 1}])
    texte = [f["text"] for f in auflager.ermittle_ergebnis_bd1(daten)["fehler"]]
    assert any("Einzellast 1" in t for t in texte), texte
    assert any("Streckenlast 1" in t for t in texte), texte
    # Rechenweg: die Streckenlasten sind ebenfalls ab 1 nummeriert
    schritte = auflager.ermittle_rechenweg_bd1(auflager_daten(
        strecken=[{"q": 1, "von": 0, "bis": 1}, {"q": 2, "von": 2, "bis": 3}]))
    titel = [s["titel"] for s in schritte]
    assert "Ersatzkraft der Streckenlast 1" in titel, titel
    assert "Ersatzkraft der Streckenlast 2" in titel, titel
    assert "Lage der Ersatzkraft 1" in titel and "Lage der Ersatzkraft 2" in titel
    assert not any("Streckenlast 0" in t or "Streckenlast 3" in t for t in titel)


def test_auflager_gleiche_lager_meldung():
    # Gleiche Lagerposition: dieselbe Meldung wie bei vertauschten Lagern
    for a, b in [(3, 3), (5, 2)]:
        erg = auflager.ermittle_ergebnis_bd1(auflager_daten(lager_a=a, lager_b=b))
        assert "links von Lager B" in erg["fehler"][0]["text"], (a, b)


def test_auflager_toleranz_genau_an_der_grenze():
    # Genau an der erlaubten Abweichung gilt die Antwort noch als richtig
    ok = auflager.ist_im_toleranzbereich
    assert ok(1.5, 1.0, rel_tol=0, abs_tol=0.5) is True     # abs: |0,5| <= 0,5
    assert ok(1.5000001, 1.0, rel_tol=0, abs_tol=0.5) is False
    assert ok(10.0, 8.0, rel_tol=0.25, abs_tol=0) is True   # rel: 2 <= 0,25 · 8
    assert ok(10.0001, 8.0, rel_tol=0.25, abs_tol=0) is False
    assert ok(0.4, 0.0, rel_tol=0.25, abs_tol=0.5) is True  # Soll nahe null: abs zählt


def test_auflager_uebung_deckt_den_ganzen_bereich_ab():
    # Über viele Seeds kommen die Randwerte der Aufgabenbereiche vor:
    # Länge 4 und 10 m, Kraft 1 und 20 kN, Position 0,5 m und Länge - 0,5 m
    laengen, kraefte = set(), set()
    positionen_links, positionen_rechts = False, False
    for seed in range(3000):
        d = auflager.erstelle_uebung_bd1(seed)["daten"]
        laenge = d["laenge"]
        laengen.add(laenge)
        kraefte.add(d["einzellasten"][0]["kraft"])
        position = d["einzellasten"][0]["position"]
        if position == 0.5:
            positionen_links = True
        if position == laenge - 0.5:
            positionen_rechts = True
    assert min(laengen) == 4 and max(laengen) == 10
    assert min(kraefte) == 1 and max(kraefte) == 20
    assert positionen_links and positionen_rechts


def dreieck_rechenfall(hoehe, shift=0.0):
    # Langes flaches Dreieck (Basis 1000 m, Höhe in m), optional verschoben
    return [(shift, shift), (shift + 1000, shift), (shift + 500, shift + hoehe)]


def test_schwerpunkt_dreieck_schwelle_unabhaengig_von_lage_und_reihenfolge():
    # Schwelle: 2·A <= 1e-12 · (längste Seite)². Bei Basis 1000 m liegt sie
    # bei Höhe 1e-9 m. Das Ergebnis darf weder von der Verschiebung noch von
    # der Reihenfolge der Eckpunkte noch davon abhängen, welche Seite die
    # längste ist.
    import itertools
    for hoehe, soll_gueltig in [(1e-10, False), (1e-8, True)]:
        for shift in [0.0, 1000.0, -2500.0]:
            punkte = dreieck_rechenfall(hoehe, shift)
            for reihenfolge in itertools.permutations(punkte):
                koordinaten = [wert for punkt in reihenfolge for wert in punkt]
                erg = schwerpunkt.ermittle_ergebnis_bd1(
                    sp_daten(sp_dreieck(*koordinaten)))
                assert erg["ok"] is soll_gueltig, (hoehe, shift, reihenfolge)
    # Schräge lange Seite (45°): (x² + y²) zählt beide Richtungen. Basis von
    # (0|0) nach (1000|1000), Länge² = 2e6, Schwelle für 2·A also 2e-6.
    # Der dritte Punkt weicht um e von der Mitte ab: 2·A = 2000·e.
    for e, soll_gueltig in [(5e-10, False), (1e-8, True)]:
        punkte = [(0, 0), (1000, 1000), (500 + e, 500 - e)]
        for reihenfolge in itertools.permutations(punkte):
            koordinaten = [wert for punkt in reihenfolge for wert in punkt]
            erg = schwerpunkt.ermittle_ergebnis_bd1(
                sp_daten(sp_dreieck(*koordinaten)))
            assert erg["ok"] is soll_gueltig, (e, reihenfolge)
    # Die längste Seite liegt auch als zweite oder dritte Seite an: ein
    # spitzes Dreieck mit sehr langer Seite 23 bzw. 31
    for koordinaten in [(0, 0, 1, 0, 1001, 1e-10), (1001, 1e-10, 0, 0, 1, 0)]:
        erg = schwerpunkt.ermittle_ergebnis_bd1(sp_daten(sp_dreieck(*koordinaten)))
        assert erg["ok"] is False, koordinaten


def test_schwerpunkt_summe_der_betraege_laeuft_ueber():
    # Gesamtfläche endlich (0), aber die Summe der Beträge läuft über: die
    # Meldung sagt "zu groß" und nicht, die Gesamtfläche sei nicht positiv
    gross = sp_rechteck(0, 0, 1e154, 1.2e154)
    erg = schwerpunkt.ermittle_ergebnis_bd1(
        sp_daten(gross, sp_rechteck(0, 0, 1e154, 1.2e154, True)))
    assert erg["ok"] is False
    assert "zu groß" in erg["fehler"][0]["text"], erg["fehler"]


def test_reibung_seil_kleinere_kraft_laeuft_auf_null_unter():
    # Ein riesiger Faktor macht die kleinere Seilkraft zu 0: Fehler statt 0 N
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(2, 25000, "S1", 1))
    assert erg["ok"] is False
    assert "zu groß oder zu klein" in erg["fehler"][0]["text"], erg
    assert reibung.ermittle_rechenweg_bd1(rb_seil(2, 25000, "S1", 1)) == []


def test_reibung_vergleich_zeigt_unterschiedliche_zahlen():
    # Knapp neben dem Grenzfall würden zwei Kräfte mit 2 Nachkommastellen
    # gleich aussehen. Der Rechenweg zeigt dann mehr Stellen, sodass links und
    # rechts vom Vergleichszeichen verschiedene Zahlen stehen.
    for versatz in [1e-4, 1e-5, 1e-6, -1e-6, -1e-5, -1e-4]:
        mu0 = math.tan(math.radians(30)) * (1 + versatz)
        daten = rb_ebene(1000, 30, mu0)
        erg = reibung.ermittle_ergebnis_bd1(daten)
        vergleich = reibung.ermittle_rechenweg_bd1(daten)[4]["einsetzen"]
        zeichen = " > " if erg["extra"]["status"] == "gleitet" else " < "
        if erg["extra"]["grenzfall"]:
            zeichen = " = "
        assert zeichen in vergleich, (versatz, vergleich)
        if zeichen != " = ":
            links, rechts = vergleich.split(zeichen)
            assert links != rechts, (versatz, vergleich)


# ===========================================================================
# Tests auf Eigenschaften (Invarianten) und auf Abstürze bei riesigen Zahlen
# ===========================================================================

def ist_nahe(ist, soll, toleranz=1e-9):
    # Vergleich mit relativer Toleranz (Zahlen nahe null: absolut)
    return abs(ist - soll) <= toleranz * max(1.0, abs(soll))


def test_schwerpunkt_riesige_zahlen_ergeben_fehler_statt_absturz():
    # Früher löste "** 2" bei sehr großen Zahlen einen OverflowError aus
    faelle = [
        sp_daten(sp_dreieck(1e308, 0, 4, 0, 0, 3)),
        sp_daten(sp_dreieck(0, 0, 1e200, 0, 0, 1e200)),
        sp_daten(sp_kreis(0, 0, 1e200)),
        sp_daten(sp_kreis(0, 0, 1e154)),
        sp_daten(sp_rechteck(0, 0, 4, 2), sp_kreis(0, 0, 1e300, True)),
    ]
    for daten in faelle:
        ergebnis = schwerpunkt.ermittle_ergebnis_bd1(daten)
        assert ergebnis["ok"] is False, daten
        assert schwerpunkt.pruefe_eingabe_bd1(daten)["ok"] is False
        assert schwerpunkt.ermittle_rechenweg_bd1(daten) == []


def test_reibung_rechenweg_im_grenzfall():
    # Im Grenzfall (μ0 = tan α) zeigt der Rechenweg ein Gleichheitszeichen
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(10, 45, 1))
    assert erg["extra"]["grenzfall"] is True
    schritte = reibung.ermittle_rechenweg_bd1(rb_ebene(10, 45, 1))
    assert " = " in schritte[4]["einsetzen"], schritte[4]
    assert "Grenzfall der Haftung" in schritte[4]["text"]
    assert schritte[4]["ergebnis"] == erg["fazit"]


def test_schwerpunkt_invarianten():
    # Eigenschaften, die ohne Vergleichswert gelten müssen
    zufall = random.Random(4711)
    for _ in range(200):
        teile = []
        for _ in range(zufall.randint(2, 4)):
            art = zufall.choice(["rechteck", "kreis"])
            if art == "rechteck":
                teile.append(("rechteck", zufall.uniform(-5, 5), zufall.uniform(-5, 5),
                              zufall.uniform(1, 6), zufall.uniform(1, 6), False))
            else:
                teile.append(("kreis", zufall.uniform(-5, 5), zufall.uniform(-5, 5),
                              zufall.uniform(0.5, 3), None, False))
        # erste Teilfläche positiv, damit die Gesamtfläche sicher > 0 ist
        def bauen(teile, dx=0.0, dy=0.0, k=1.0, spiegeln=False):
            ergebnis = []
            for art, x, y, p, q, ausp in teile:
                if art == "rechteck":
                    x_neu = -(x + p) if spiegeln else x
                    ergebnis.append(sp_rechteck((x_neu + dx) * k, (y + dy) * k, p * k, q * k, ausp))
                else:
                    x_neu = -x if spiegeln else x
                    ergebnis.append(sp_kreis((x_neu + dx) * k, (y + dy) * k, p * k, ausp))
            return sp_daten(*ergebnis)

        w0 = werte_von(schwerpunkt.ermittle_ergebnis_bd1(bauen(teile)))
        # 1. Verschieben: A bleibt, Schwerpunkt wandert mit
        dx, dy = zufall.uniform(-50, 50), zufall.uniform(-50, 50)
        w1 = werte_von(schwerpunkt.ermittle_ergebnis_bd1(bauen(teile, dx, dy)))
        assert ist_nahe(w1["A"], w0["A"]) and ist_nahe(w1["x_s"], w0["x_s"] + dx, 1e-8) \
            and ist_nahe(w1["y_s"], w0["y_s"] + dy, 1e-8), (w0, w1)
        # 2. Skalieren mit k: Fläche mit k², Koordinaten mit k
        k = zufall.uniform(0.2, 5)
        w2 = werte_von(schwerpunkt.ermittle_ergebnis_bd1(bauen(teile, 0, 0, k)))
        assert ist_nahe(w2["A"], w0["A"] * k * k, 1e-8) and ist_nahe(w2["x_s"], w0["x_s"] * k, 1e-8) \
            and ist_nahe(w2["y_s"], w0["y_s"] * k, 1e-8), (w0, w2)
        # 3. Reihenfolge der Teilflächen ist egal
        gemischt = teile[:]
        zufall.shuffle(gemischt)
        w3 = werte_von(schwerpunkt.ermittle_ergebnis_bd1(bauen(gemischt)))
        assert all(ist_nahe(w3[n], w0[n], 1e-9) for n in ("A", "x_s", "y_s")), (w0, w3)
        # 4. Spiegeln an der y-Achse: x_s wechselt das Vorzeichen
        w4 = werte_von(schwerpunkt.ermittle_ergebnis_bd1(bauen(teile, spiegeln=True)))
        assert ist_nahe(w4["A"], w0["A"]) and ist_nahe(w4["x_s"], -w0["x_s"], 1e-9) \
            and ist_nahe(w4["y_s"], w0["y_s"], 1e-9), (w0, w4)

    # 5. Ein Rechteck in zwei Hälften geteilt ergibt dasselbe Ergebnis
    ganz = werte_von(schwerpunkt.ermittle_ergebnis_bd1(sp_daten(sp_rechteck(1, 2, 6, 4))))
    geteilt = werte_von(schwerpunkt.ermittle_ergebnis_bd1(
        sp_daten(sp_rechteck(1, 2, 2.5, 4), sp_rechteck(3.5, 2, 3.5, 4))))
    assert all(ist_nahe(ganz[n], geteilt[n]) for n in ("A", "x_s", "y_s"))
    # 6. Ein Dreieck, das ein Rechteck zu einem Trapez ergänzt, ändert nichts an der Summe:
    #    Rechteck + Dreieck = Rechteck, dessen eine Hälfte als Dreieck vorliegt
    halb = werte_von(schwerpunkt.ermittle_ergebnis_bd1(
        sp_daten(sp_dreieck(0, 0, 4, 0, 0, 2), sp_dreieck(4, 2, 4, 0, 0, 2))))
    rechteck = werte_von(schwerpunkt.ermittle_ergebnis_bd1(sp_daten(sp_rechteck(0, 0, 4, 2))))
    assert all(ist_nahe(halb[n], rechteck[n]) for n in ("A", "x_s", "y_s"))


def test_auflager_invarianten():
    zufall = random.Random(815)
    for _ in range(300):
        laenge = round(zufall.uniform(2, 15), 2)
        a = round(zufall.uniform(0, laenge * 0.4), 2)
        b = round(zufall.uniform(laenge * 0.6, laenge), 2)
        einzel = [{"kraft": round(zufall.uniform(-20, 20), 2),
                   "position": round(zufall.uniform(0, laenge), 2)}
                  for _ in range(zufall.randint(1, 3))]
        strecken = []
        for _ in range(zufall.randint(0, 2)):
            von = round(zufall.uniform(0, laenge * 0.8), 2)
            bis = round(zufall.uniform(von + 0.1, laenge), 2)
            strecken.append({"q": round(zufall.uniform(-10, 10), 2), "von": von, "bis": bis})
        basis = werte_von(auflager.ermittle_ergebnis_bd1(
            auflager_daten(laenge, a, b, einzel, strecken)))

        # 1. Spiegeln der ganzen Anordnung: A und B tauschen die Rollen
        gespiegelt = auflager_daten(
            laenge, round(laenge - b, 2), round(laenge - a, 2),
            [{"kraft": e["kraft"], "position": round(laenge - e["position"], 2)} for e in einzel],
            [{"q": s["q"], "von": round(laenge - s["bis"], 2), "bis": round(laenge - s["von"], 2)}
             for s in strecken])
        spiegel = werte_von(auflager.ermittle_ergebnis_bd1(gespiegelt))
        assert ist_nahe(spiegel["A"], basis["B"], 1e-9) and ist_nahe(spiegel["B"], basis["A"], 1e-9), (basis, spiegel)

        # 2. Alle Lasten mit k multipliziert: Reaktionen mit k
        k = zufall.uniform(0.1, 7)
        skaliert = auflager_daten(
            laenge, a, b,
            [{"kraft": e["kraft"] * k, "position": e["position"]} for e in einzel],
            [{"q": s["q"] * k, "von": s["von"], "bis": s["bis"]} for s in strecken])
        w = werte_von(auflager.ermittle_ergebnis_bd1(skaliert))
        assert ist_nahe(w["A"], basis["A"] * k, 1e-9) and ist_nahe(w["B"], basis["B"] * k, 1e-9)

        # 3. Überlagerung: Einzellasten und Streckenlasten getrennt gerechnet ergeben zusammen das Ganze
        nur_einzel = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, einzel, [])))
        nur_strecke = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, [], strecken)))
        assert ist_nahe(nur_einzel["A"] + nur_strecke["A"], basis["A"], 1e-9)
        assert ist_nahe(nur_einzel["B"] + nur_strecke["B"], basis["B"], 1e-9)

        # 4. Eine Streckenlast ist gleichwertig zu einer Einzellast in der Mitte
        for s in strecken:
            ersatz = [{"kraft": s["q"] * (s["bis"] - s["von"]), "position": (s["von"] + s["bis"]) / 2}]
            a1 = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, [], [s])))
            a2 = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, ersatz, [])))
            assert ist_nahe(a1["A"], a2["A"], 1e-9) and ist_nahe(a1["B"], a2["B"], 1e-9)

        # 5. Eine Streckenlast in zwei Teile geteilt ergibt dasselbe
        if strecken:
            s = strecken[0]
            mitte = round((s["von"] + s["bis"]) / 2, 4)
            teile = [{"q": s["q"], "von": s["von"], "bis": mitte}, {"q": s["q"], "von": mitte, "bis": s["bis"]}]
            ganz = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, [], [s])))
            geteilt = werte_von(auflager.ermittle_ergebnis_bd1(auflager_daten(laenge, a, b, [], teile)))
            assert ist_nahe(ganz["A"], geteilt["A"], 1e-9) and ist_nahe(ganz["B"], geteilt["B"], 1e-9)


def test_reibung_invarianten():
    zufall = random.Random(2718)
    for _ in range(300):
        mu0 = round(zufall.uniform(0.05, 3), 3)
        alpha = round(zufall.uniform(1, 89), 1)
        masse = round(zufall.uniform(0.5, 400), 2)
        basis = reibung.ermittle_ergebnis_bd1(rb_ebene(masse, alpha, mu0))
        wb = werte_von(basis)
        # 1. Andere Masse: Kräfte skalieren, Status und Grenzwinkel bleiben
        k = zufall.uniform(0.2, 6)
        anders = reibung.ermittle_ergebnis_bd1(rb_ebene(masse * k, alpha, mu0))
        wa = werte_von(anders)
        for name in ("normalkraft", "hangabtriebskraft", "haftkraft_max"):
            assert ist_nahe(wa[name], wb[name] * k, 1e-9), name
        assert ist_nahe(wa["grenzwinkel"], wb["grenzwinkel"], 1e-12)
        assert anders["extra"]["status"] == basis["extra"]["status"], (masse, alpha, mu0, k)
        # 2. Knapp unter dem Grenzwinkel haftet der Körper, knapp darüber gleitet er
        grenz = wb["grenzwinkel"]
        if grenz < 89.9:
            unter = reibung.ermittle_ergebnis_bd1(rb_ebene(masse, grenz * (1 - 1e-4), mu0))
            ueber = reibung.ermittle_ergebnis_bd1(rb_ebene(masse, min(grenz * (1 + 1e-4), 90), mu0))
            assert unter["extra"]["status"] == "haftet" and ueber["extra"]["status"] == "gleitet", (grenz, mu0)
        # 3. Pythagoras: F_N² + F_H² = G²
        g = masse * 9.81
        assert ist_nahe(wb["normalkraft"] ** 2 + wb["hangabtriebskraft"] ** 2, g * g, 1e-9)

    # Seilreibung
    for _ in range(300):
        mu = round(zufall.uniform(0, 1.5), 3)
        winkel1 = round(zufall.uniform(0, 360), 1)
        winkel2 = round(zufall.uniform(0, 360), 1)
        kraft = round(zufall.uniform(1, 500), 2)
        # 1. Zweimal umschlingen: aus S2 wird S1 und diese ist die bekannte Kraft für die nächste Umschlingung
        s1 = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(mu, winkel1, "S2", kraft)))["S1"]
        s1_zweimal = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(mu, winkel2, "S2", s1)))["S1"]
        direkt = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(mu, winkel1 + winkel2, "S2", kraft)))["S1"]
        assert ist_nahe(s1_zweimal, direkt, 1e-9), (mu, winkel1, winkel2)
        # 2. Linear in der bekannten Kraft
        doppelt = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(mu, winkel1, "S2", 2 * kraft)))["S1"]
        assert ist_nahe(doppelt, 2 * s1, 1e-9)
        # 3. S1 >= S2 und das Verhältnis ist der Seilfaktor
        w = werte_von(reibung.ermittle_ergebnis_bd1(rb_seil(mu, winkel1, "S1", kraft)))
        assert w["S1"] >= w["S2"] - 1e-12
        assert ist_nahe(w["S1"] / w["S2"], math.exp(mu * math.radians(winkel1)), 1e-9)


# ===========================================================================
# Alle Tests ausführen
# ===========================================================================

# --- Zusätzliche Tests aus dem Mutationstest (Lücken geschlossen) -----------

def test_reibung_rechenweg_seil_texte():
    # Genauer Text der Schritte "Seilreibungsfaktor" und "Seilkraft":
    # Winkel im Bogenmaß und Faktor werden mit 4 Nachkommastellen gezeigt
    # (mu = 0,3, 180°: α = 3,1416, Faktor 2,5663). Ein anderer Wert für die
    # Stellenzahl würde hier auffallen.
    schritte = reibung.ermittle_rechenweg_bd1(rb_seil(0.3, 180, "S2", 100))
    assert schritte[0]["ergebnis"] == "α = 3,1416 rad"
    assert schritte[1]["einsetzen"] == "e^(0,3 · 3,1416)"
    assert schritte[1]["ergebnis"] == "e^(μ · α) = 2,5663"
    assert schritte[2]["einsetzen"] == "S1 = 100 N · 2,5663"
    # S1 bekannt: die kleinere Kraft wird durch den Faktor geteilt
    schritte = reibung.ermittle_rechenweg_bd1(rb_seil(0.3, 180, "S1", 100))
    assert schritte[1]["einsetzen"] == "e^(0,3 · 3,1416)"
    assert schritte[2]["einsetzen"] == "S2 = 100 N / 2,5663"
    assert schritte[2]["ergebnis"] == "S2 = 38,97 N"


def test_reibung_vergleich_stellen_grenze():
    # Unterscheiden sich die Zahlen erst an der 7. Nachkommastelle, werden
    # 7 Stellen gezeigt. Unterscheiden sie sich erst an der 9. Stelle, endet
    # die Suche bei 8 Stellen (dann bleiben beide Zahlen gleich dargestellt).
    assert reibung._vergleich_text(1.0000001, 1.0000002, ">", "N") == \
        "1,0000001 N > 1,0000002 N"
    assert reibung._vergleich_text(1.000000001, 1.000000002, ">", "N") == \
        "1,00000000 N > 1,00000000 N"
    # Beim Gleichheitszeichen (Grenzfall) bleibt es bei 2 Stellen
    assert reibung._vergleich_text(2.0, 2.0, "=", "N") == "2,00 N = 2,00 N"


def test_auflager_warnschwelle_bei_kleinen_lasten():
    # Die Schwelle für die Warnung "Auflagerkraft negativ" ist relativ zur
    # Größe der Lasten, aber mindestens 1 kN (1e-9 kN). Bei winzigen Lasten
    # (1e-10 kN nach oben) sind die Reaktionen -5e-11 kN: das ist Rauschen
    # und löst keine Warnung aus. Bei einer Last von 1 kN nach oben (A = B =
    # -0,5 kN) kommt die Warnung dagegen für beide Lager.
    winzig = auflager.ermittle_ergebnis_bd1(
        auflager_daten(einzel=[{"kraft": -1e-10, "position": 3}]))
    assert winzig["ok"] is True
    assert winzig["hinweise"] == []
    normal = auflager.ermittle_ergebnis_bd1(
        auflager_daten(einzel=[{"kraft": -1, "position": 3}]))
    assert len(normal["hinweise"]) == 2
    # Knapp über der Mindestschwelle von 1e-9 kN: Reaktionen von -1,5e-9 kN
    # lösen die Warnung aus (die Schwelle beträgt hier -1e-9 kN, nicht -2e-9)
    knapp = auflager.ermittle_ergebnis_bd1(
        auflager_daten(einzel=[{"kraft": -3e-9, "position": 3}]))
    assert len(knapp["hinweise"]) == 2


def test_hilfen_sehr_lange_zahlen():
    # Text mit 308 Ziffern (1e307) ist noch eine endliche Zahl, mit 401 Ziffern
    # nicht mehr (Überlauf wird gemeldet, kein Absturz).
    wert, fehler = text_zu_zahl("1" + "0" * 307, "x", "Wert")
    assert fehler is None and wert == 1e307
    wert, fehler = text_zu_zahl("1" + "0" * 400, "x", "Wert")
    assert wert is None and "keine endliche Zahl" in fehler["text"]
    # Die größte Gleitkommazahl wird vollständig und ohne Rundungsfehler
    # angezeigt (309 Stellen vor dem Komma, dann die Nachkommastellen).
    text = formatiere_zahl(1.7976931348623157e308, 8)
    assert len(text) == 309 + 1 + 8
    assert text.startswith("17976931348623157") and text.endswith(",00000000")
    text = formatiere_zahl(-1.7976931348623157e308, 2)
    assert len(text) == 1 + 309 + 1 + 2 and text.startswith("-17976931348623157")


# ---------------------------------------------------------------------------
# Reibung: schiefe Ebene mit Kraft F (Entwurf der Erweiterung)
# ---------------------------------------------------------------------------

def rk(masse=10, winkel=30, mu0=0.4, richtung="parallel"):
    # Eingaben für die schiefe Ebene mit Kraft F
    return {"aufgabe": "schiefe_ebene_kraft", "masse": masse, "winkel": winkel,
            "mu0": mu0, "kraftrichtung": richtung}


def test_reibung_kraft_lehrbuch_beispiel_9_1():
    # Gross, Hauger, Schröder, Wall: Technische Mechanik 1, Statik, 14. Auflage,
    # Beispiel 9.1 (S. 252-254): Kraft F parallel zur Ebene, Stahl auf Stahl
    # mu0 = 0,15, Neigung alpha = 10°. Im Buch: 0,026 G <= F <= 0,32 G.
    # Mit 100 kg ist G = 981 N. Die genauen Werte stammen aus einer Rechnung
    # mit 40 Stellen: F_min / G = 0,025927015..., F_max / G = 0,32136934...
    erg = reibung.ermittle_ergebnis_bd1(rk(100, 10, 0.15, "parallel"))
    assert erg["ok"] is True, erg
    werte = werte_von(erg)
    vergleiche("Beispiel 9.1", "F_min", 25.4344014355122563, werte["kraft_min"])
    vergleiche("Beispiel 9.1", "F_max", 315.263323147005088, werte["kraft_max"])
    # Verhältnisse zu G stimmen auf die Stellen des Buches
    gewicht = 100 * 9.81
    assert round(werte["kraft_min"] / gewicht, 3) == 0.026
    assert round(werte["kraft_max"] / gewicht, 2) == 0.32
    assert erg["extra"] == {"kraftrichtung": "parallel", "begrenzt": True,
                            "haftet_ohne_kraft": False}


def test_reibung_kraft_lehrbuch_aufgabe_8_1():
    # Aufgabensammlung zu Gross et al., Technische Mechanik 1 (Formeln und
    # Aufgaben, 13. Auflage), Aufgabe 8.1 (S. 208): Kraft F waagerecht gegen
    # den Hang. Lösung: tan(alpha - rho0) < F/G < tan(alpha + rho0)
    # mit tan(rho0) = mu0. Hier mu0 = 0,15 und alpha = 10°, G = 981 N
    # (Sollwerte mit 40 Stellen: tan(alpha -/+ rho0) = 0,0256485996871 und
    # 0,335192503010).
    erg = reibung.ermittle_ergebnis_bd1(rk(100, 10, 0.15, "waagerecht"))
    assert erg["ok"] is True, erg
    werte = werte_von(erg)
    vergleiche("Aufgabe 8.1", "F_min", 25.1612762930747, werte["kraft_min"])
    vergleiche("Aufgabe 8.1", "F_max", 328.8238454530568, werte["kraft_max"])
    gewicht = 100 * 9.81
    rho = math.atan(0.15)
    alpha = math.radians(10)
    assert abs(werte["kraft_min"] / gewicht - math.tan(alpha - rho)) < 1e-12
    assert abs(werte["kraft_max"] / gewicht - math.tan(alpha + rho)) < 1e-12
    assert erg["extra"]["begrenzt"] is True


def test_reibung_kraft_handrechnung():
    # Sollwerte mit 40 Stellen nachgerechnet (g = 9,81 m/s²)
    # K1: parallel, 10 kg, 30°, mu0 = 0,4
    #     F_min = G (sin a - mu0 cos a), F_max = G (sin a + mu0 cos a)
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rk(10, 30, 0.4, "parallel")))
    vergleiche("K1 parallel", "F_min", 15.0671631554986275, werte["kraft_min"])
    vergleiche("K1 parallel", "F_max", 83.0328368445013725, werte["kraft_max"])
    # K2: waagerecht, 10 kg, 20°, mu0 = 0,3
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rk(10, 20, 0.3, "waagerecht")))
    vergleiche("K2 waagerecht", "F_min", 5.65770871192740605, werte["kraft_min"])
    vergleiche("K2 waagerecht", "F_max", 73.1194735575649419, werte["kraft_max"])


def test_reibung_kraft_ohne_kraft_haftet():
    # Flacher Winkel (10°) und mu0 = 0,3: alpha < Grenzwinkel (16,7°). Die rohe
    # untere Grenze ist negativ, die kleinste Kraft zählt als 0.
    # Rohwerte (40 Stellen): parallel -11,948005942, waagerecht -11,522789584.
    for richtung, f_max in [("parallel", 46.01777840027515), ("waagerecht", 49.33753857104643)]:
        erg = reibung.ermittle_ergebnis_bd1(rk(10, 10, 0.3, richtung))
        assert erg["ok"] is True, erg
        werte = werte_von(erg)
        assert werte["kraft_min"] == 0.0
        vergleiche("ohne Kraft " + richtung, "F_max", f_max, werte["kraft_max"])
        assert erg["extra"]["haftet_ohne_kraft"] is True
        assert "auch ohne Kraft" in erg["fazit"]
    schritte = reibung.ermittle_rechenweg_bd1(rk(10, 10, 0.3, "parallel"))
    assert "-11,95 N" in schritte[5]["einsetzen"]
    assert schritte[5]["ergebnis"] == "F_min = 0,00 N"
    assert "haftet schon ohne Kraft" in schritte[5]["text"]


def test_reibung_kraft_waagerecht_ohne_obere_grenze():
    # 60°, mu0 = 0,7: cos 60° - 0,7 sin 60° = -0,106 <= 0, keine obere Grenze
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 60, 0.7, "waagerecht"))
    assert erg["ok"] is True, erg
    assert [e["name"] for e in erg["ergebnisse"]] == ["kraft_min"]
    vergleiche("unbegrenzt", "F_min", 45.76141597545697, werte_von(erg)["kraft_min"])
    assert erg["extra"]["begrenzt"] is False
    assert erg["fazit"] == ("Der Körper haftet, wenn F mindestens 45,76 N "
                            "beträgt. Nach oben ist F nicht begrenzt.")
    schritte = reibung.ermittle_rechenweg_bd1(rk(10, 60, 0.7, "waagerecht"))
    assert schritte[2]["ergebnis"] == "F_max: keine obere Grenze"
    assert schritte[2]["einsetzen"] == "cos(60°) - 0,7 · sin(60°) = -0,1062"
    assert schritte[-1]["formel"] == "F ≥ F_min"

    # Senkrechte Wand (90°) mit Reibung: F_min = G / mu0 = 98,1 N / 0,5
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 90, 0.5, "waagerecht"))
    assert erg["ok"] is True, erg
    vergleiche("Wand", "F_min", 196.2, werte_von(erg)["kraft_min"])
    assert erg["extra"]["begrenzt"] is False

    # Unbegrenzt und zugleich ohne Kraft haftend: mu0 = 2, 30°
    # (cos 30° - 2 sin 30° < 0, und 30° < Grenzwinkel 63,4°)
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 30, 2, "waagerecht"))
    assert erg["ok"] is True, erg
    assert werte_von(erg)["kraft_min"] == 0.0
    assert erg["extra"] == {"kraftrichtung": "waagerecht", "begrenzt": False,
                            "haftet_ohne_kraft": True}
    assert erg["fazit"] == "Der Körper haftet bei jeder Kraft F ≥ 0 N."


def test_reibung_kraft_kleine_positive_untere_grenze():
    # Eine kleine, aber positive untere Grenze (hier 0,657 N, also unter 1 N; 9,81 N · (0,5 - 0,5 · cos 30°))
    # ist keine Haftung ohne Kraft: F_min bleibt stehen.
    erg = reibung.ermittle_ergebnis_bd1(rk(1, 30, 0.5, "parallel"))
    assert erg["extra"]["haftet_ohne_kraft"] is False
    vergleiche("kleine Grenze", "F_min", 0.6571453944373282, werte_von(erg)["kraft_min"])


def test_reibung_kraft_randwerte():
    # 0°: F_min = -mu0 G (negativ, also 0), F_max = mu0 G (beide Richtungen)
    for richtung in ("parallel", "waagerecht"):
        erg = reibung.ermittle_ergebnis_bd1(rk(10, 0, 0.4, richtung))
        werte = werte_von(erg)
        assert werte["kraft_min"] == 0.0
        vergleiche("0° " + richtung, "F_max", 0.4 * 98.1, werte["kraft_max"])
    # mu0 = 0: beide Grenzen gleich G tan(alpha) bzw. G sin(alpha)
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 30, 0, "parallel"))
    vergleiche("mu0 = 0 parallel", "F_min", 98.1 * 0.5, werte_von(erg)["kraft_min"])
    vergleiche("mu0 = 0 parallel", "F_max", 98.1 * 0.5, werte_von(erg)["kraft_max"])
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 30, 0, "waagerecht"))
    soll = 98.1 * math.tan(math.radians(30))
    vergleiche("mu0 = 0 waagerecht", "F_min", soll, werte_von(erg)["kraft_min"])
    vergleiche("mu0 = 0 waagerecht", "F_max", soll, werte_von(erg)["kraft_max"])
    # 90° parallel mit mu0 = 0: F = G (senkrechte Wand, Kraft nach oben)
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 90, 0, "parallel"))
    vergleiche("90° parallel", "F_min", 98.1, werte_von(erg)["kraft_min"])
    vergleiche("90° parallel", "F_max", 98.1, werte_von(erg)["kraft_max"])


def test_reibung_kraft_senkrechte_wand_ohne_reibung():
    # Waagerechte Kraft an einer senkrechten Wand ohne Reibung: nicht lösbar
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 90, 0, "waagerecht"))
    assert erg["ok"] is False
    assert felder_der_fehler(erg) == ["mu0"]
    assert "90°" in erg["fehler"][0]["text"]
    assert reibung.ermittle_rechenweg_bd1(rk(10, 90, 0, "waagerecht")) == []


def test_reibung_kraft_gleichgewicht_der_grenzfaelle():
    # Probe an vielen Fällen: Setzt man F_min und F_max in die Gleichgewichts-
    # bedingungen ein, wird die Reibkraft genau mu0 mal Normalkraft.
    zufall = random.Random(2026)
    for _ in range(300):
        masse = round(zufall.uniform(0.5, 200), 2)
        winkel = round(zufall.uniform(0, 89), 1)
        mu0 = round(zufall.uniform(0, 2), 2)
        gewicht = masse * 9.81
        a = math.radians(winkel)
        for richtung in ("parallel", "waagerecht"):
            erg = reibung.ermittle_ergebnis_bd1(rk(masse, winkel, mu0, richtung))
            assert erg["ok"] is True, (masse, winkel, mu0, richtung)
            werte = werte_von(erg)
            kandidaten = []
            if werte["kraft_min"] > 0:
                kandidaten.append((werte["kraft_min"], -1))
            if "kraft_max" in werte:
                kandidaten.append((werte["kraft_max"], 1))
            for kraft, vorzeichen in kandidaten:
                if richtung == "parallel":
                    normal = gewicht * math.cos(a)
                    hang = kraft - gewicht * math.sin(a)
                else:
                    normal = gewicht * math.cos(a) + kraft * math.sin(a)
                    hang = kraft * math.cos(a) - gewicht * math.sin(a)
                # Reibkraft = vorzeichen * mu0 * Normalkraft
                assert abs(hang - vorzeichen * mu0 * normal) <= 1e-7 * (1 + gewicht + kraft), (
                    masse, winkel, mu0, richtung, kraft)
            # Ohne obere Grenze: Nenner der oberen Grenze nicht positiv
            if "kraft_max" not in werte:
                assert math.cos(a) - mu0 * math.sin(a) <= 1e-9


def test_reibung_kraft_ergebnisformat():
    # Aufbau der Antwort: Ergebnisse, Fazit, extra
    erg = reibung.ermittle_ergebnis_bd1(rk(10, 30, 0.4, "parallel"))
    assert erg["ok"] is True
    assert [e["name"] for e in erg["ergebnisse"]] == ["kraft_min", "kraft_max"]
    assert [e["anzeige"] for e in erg["ergebnisse"]] == ["15,07 N", "83,03 N"]
    for eintrag in erg["ergebnisse"]:
        assert set(eintrag.keys()) == {"name", "text", "wert", "einheit", "anzeige"}
        assert eintrag["einheit"] == "N"
    assert erg["fazit"] == "Der Körper haftet, wenn F zwischen 15,07 N und 83,03 N liegt."
    assert erg["hinweise"] == []
    assert erg["daten"] == {"aufgabe": "schiefe_ebene_kraft", "masse": 10.0,
                            "winkel": 30.0, "mu0": 0.4, "kraftrichtung": "parallel"}
    # Dezimalkomma und Text für Zahlen
    erg2 = reibung.ermittle_ergebnis_bd1(rk("10", "30", "0,4", "parallel"))
    assert erg2 == erg


def test_reibung_kraft_fehlerhafte_eingaben():
    # Jeder Fall: (Beschreibung, Eingaben, erwartetes Feld im Fehler)
    ohne_richtung = {"aufgabe": "schiefe_ebene_kraft", "masse": 10, "winkel": 30, "mu0": 0.4}
    faelle = [
        ("Richtung fehlt", ohne_richtung, "kraftrichtung"),
        ("Richtung unbekannt", rk(10, 30, 0.4, "schraeg"), "kraftrichtung"),
        ("Richtung Zahl", rk(10, 30, 0.4, 1), "kraftrichtung"),
        ("Richtung groß", rk(10, 30, 0.4, "Parallel"), "kraftrichtung"),
        ("Masse null", rk(0), "masse"),
        ("Masse Text", rk("abc"), "masse"),
        ("Winkel über 90", rk(10, 91), "winkel"),
        ("Winkel negativ", rk(10, -1), "winkel"),
        ("mu0 negativ", rk(10, 30, -0.1), "mu0"),
        ("mu0 leer", rk(10, 30, ""), "mu0"),
        ("Feld der Seilreibung", dict(rk(), kraft=5), "kraft"),
        ("Unbekannter Schlüssel", dict(rk(), farbe="rot"), "farbe"),
    ]
    for beschreibung, daten, feld in faelle:
        erg = reibung.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is False, f"{beschreibung}: wurde nicht abgelehnt"
        assert feld in felder_der_fehler(erg), f"{beschreibung}: {erg['fehler']}"
        assert "ergebnisse" not in erg
        for eintrag in erg["fehler"]:
            assert eintrag["text"].endswith((".", "?", "!"))
        assert reibung.ermittle_rechenweg_bd1(daten) == []
        assert reibung.pruefe_eingabe_bd1(daten)["ok"] is False
    # Die Richtung gehört nur zu dieser Aufgabe
    erg = reibung.ermittle_ergebnis_bd1(dict(rb_ebene(), kraftrichtung="parallel"))
    assert felder_der_fehler(erg) == ["kraftrichtung"]
    assert "zu der schiefen Ebene" in erg["fehler"][0]["text"]
    erg = reibung.ermittle_ergebnis_bd1(dict(rk(), kraft=5))
    assert "zu der schiefen Ebene mit Kraft" in erg["fehler"][0]["text"]
    # Mehrere Fehler zugleich
    erg = reibung.ermittle_ergebnis_bd1(rk("", 120, -1, "x"))
    assert sorted(felder_der_fehler(erg)) == ["kraftrichtung", "masse", "mu0", "winkel"]
    # Meldung bei unbekannter Aufgabe nennt alle drei Aufgaben
    erg = reibung.ermittle_ergebnis_bd1({"aufgabe": "rolle"})
    assert "Schiefe Ebene mit Kraft F" in erg["fehler"][0]["text"]


def test_reibung_kraft_ueberlauf():
    # Zu große Ergebnisse ergeben einen Fehler statt "inf"
    for richtung in ("parallel", "waagerecht"):
        daten = rk(1e308, 30, 0.4, richtung)
        erg = reibung.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is False, richtung
        assert erg["fehler"][0]["feld"] == "daten"
        assert reibung.ermittle_rechenweg_bd1(daten) == []


def test_reibung_kraft_rechenweg_parallel():
    schritte = reibung.ermittle_rechenweg_bd1(rk(10, 30, 0.4, "parallel"))
    assert [s["titel"] for s in schritte] == [
        "Gewichtskraft", "Normalkraft", "Hangabtriebskraft",
        "Größtmögliche Haftkraft", "Größte Kraft F_max",
        "Kleinste Kraft F_min", "Bereich der Kraft"]
    for s in schritte:
        assert s["formel"] and s["einsetzen"] and s["ergebnis"]
    assert schritte[0]["ergebnis"] == "G = 98,10 N"
    assert schritte[1]["einsetzen"] == "F_N = 98,10 N · cos(30°)"
    assert schritte[1]["ergebnis"] == "F_N = 84,96 N"
    assert schritte[2]["ergebnis"] == "F_H = 49,05 N"
    assert schritte[3]["einsetzen"] == "F_H,max = 0,4 · 84,96 N"
    assert schritte[3]["ergebnis"] == "F_H,max = 33,98 N"
    assert schritte[4]["formel"] == "F_max = F_H + F_H,max"
    assert schritte[4]["ergebnis"] == "F_max = 83,03 N"
    assert schritte[5]["formel"] == "F_min = F_H - F_H,max"
    assert schritte[5]["ergebnis"] == "F_min = 15,07 N"
    assert schritte[6]["einsetzen"] == "15,07 N ≤ F ≤ 83,03 N"


def test_reibung_kraft_rechenweg_waagerecht():
    schritte = reibung.ermittle_rechenweg_bd1(rk(10, 20, 0.3, "waagerecht"))
    assert [s["titel"] for s in schritte] == [
        "Gewichtskraft", "Gleichgewicht an den Grenzen",
        "Größte Kraft F_max", "Kleinste Kraft F_min", "Bereich der Kraft"]
    for s in schritte:
        assert s["formel"] and s["einsetzen"] and s["ergebnis"]
    assert schritte[2]["formel"] == (
        "F_max = G · (sin(α) + μ0 · cos(α)) / (cos(α) - μ0 · sin(α))")
    assert schritte[2]["einsetzen"] == (
        "F_max = 98,10 N · (sin(20°) + 0,3 · cos(20°)) / "
        "(cos(20°) - 0,3 · sin(20°))")
    assert schritte[2]["ergebnis"] == "F_max = 73,12 N"
    assert schritte[3]["ergebnis"] == "F_min = 5,66 N"
    assert schritte[4]["einsetzen"] == "5,66 N ≤ F ≤ 73,12 N"


def test_reibung_kraft_rechenweg_stimmt_mit_ergebnis():
    # Die Zahlen im Rechenweg stammen aus derselben Rechnung wie die Ergebnisse
    zufall = random.Random(77)
    for _ in range(300):
        richtung = zufall.choice(["parallel", "waagerecht"])
        daten = rk(round(zufall.uniform(0.5, 500), 2),
                   round(zufall.uniform(0, 90), 1),
                   round(zufall.uniform(0, 3), 2), richtung)
        erg = reibung.ermittle_ergebnis_bd1(daten)
        schritte = reibung.ermittle_rechenweg_bd1(daten)
        if not erg["ok"]:
            assert schritte == []
            continue
        anzeigen = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
        titel = [s["titel"] for s in schritte]
        assert titel[-1] == "Bereich der Kraft"
        assert schritte[-1]["ergebnis"] == erg["fazit"]
        assert schritte[-2]["ergebnis"] == "F_min = " + anzeigen["kraft_min"]
        if "kraft_max" in anzeigen:
            assert schritte[-3]["ergebnis"] == "F_max = " + anzeigen["kraft_max"]
        else:
            assert schritte[-3]["ergebnis"] == "F_max: keine obere Grenze"


def test_reibung_kraft_unveraendert_andere_aufgaben():
    # Die alten Aufgaben liefern weiterhin dieselben Ergebnisse wie vorher
    erg = reibung.ermittle_ergebnis_bd1(rb_ebene(50, 25, 0.4))
    assert [e["name"] for e in erg["ergebnisse"]] == [
        "normalkraft", "hangabtriebskraft", "haftkraft_max", "grenzwinkel"]
    assert erg["extra"] == {"status": "gleitet", "grenzfall": False}
    erg = reibung.ermittle_ergebnis_bd1(rb_seil(0.5, 180, "S2", 100))
    assert [e["anzeige"] for e in erg["ergebnisse"]] == ["481,05 N", "100,00 N"]


# ---------------------------------------------------------------------------
# Auflager: schräge Einzellast, Einzelmoment, A_H (Entwurf der Erweiterung)
# ---------------------------------------------------------------------------

def test_auflager_schraege_kraft_lehrbuch_beispiel_5_1():
    # Gross, Hauger, Schröder, Wall: Technische Mechanik 1, Statik, 14. Auflage,
    # Beispiel 5.1 (S. 119 f.): Balken auf zwei Stützen, Kraft F unter dem Winkel
    # alpha im Abstand a von A. Ergebnis: A_V = (b/l) F sin(alpha),
    # B = (a/l) F sin(alpha), A_H = F cos(alpha) (im Betrag).
    # Hier l = 10 m, a = 3 m, b = 7 m, F = 10 kN, alpha = 30°.
    daten = auflager_daten(laenge=10, lager_a=0, lager_b=10,
                           einzel=[{"kraft": 10, "position": 3, "winkel": 30}])
    erg = auflager.ermittle_ergebnis_bd1(daten)
    assert erg["ok"] is True, erg
    werte = werte_von(erg)
    vergleiche("Beispiel 5.1", "A", 0.7 * 10 * 0.5, werte["A"])
    vergleiche("Beispiel 5.1", "B", 0.3 * 10 * 0.5, werte["B"])
    # Die Kraft zeigt (Winkel 30° gegen die Trägerachse) nach rechts,
    # das Festlager hält sie mit einer Kraft nach links: A_H ist negativ.
    vergleiche("Beispiel 5.1", "A_H", -10 * math.cos(math.radians(30)), werte["A_H"])
    assert [e["name"] for e in erg["ergebnisse"]] == ["A", "B", "A_H"]
    # Zeigt die Kraft nach links (150°), ist A_H positiv
    daten["einzellasten"][0]["winkel"] = 150
    werte = werte_von(auflager.ermittle_ergebnis_bd1(daten))
    vergleiche("Beispiel 5.1 (150°)", "A_H", 10 * math.cos(math.radians(30)), werte["A_H"])
    vergleiche("Beispiel 5.1 (150°)", "A", 3.5, werte["A"])


def test_auflager_winkel_randwerte():
    # 90° (auch ausdrücklich angegeben) ist die senkrechte Last: kein A_H
    grund = auflager_daten(einzel=[{"kraft": 10, "position": 2}])
    mit_90 = auflager_daten(einzel=[{"kraft": 10, "position": 2, "winkel": 90}])
    erg_grund = auflager.ermittle_ergebnis_bd1(grund)
    erg_90 = auflager.ermittle_ergebnis_bd1(mit_90)
    assert [e["name"] for e in erg_90["ergebnisse"]] == ["A", "B"]
    assert werte_von(erg_90) == werte_von(erg_grund)
    # Leerer Winkel (Text, None) gilt als 90°
    for leer in ["", "  ", None]:
        erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
            einzel=[{"kraft": 10, "position": 2, "winkel": leer}]))
        assert werte_von(erg) == werte_von(erg_grund), repr(leer)
    # 0°: Kraft in Richtung der Trägerachse, kein senkrechter Anteil
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
        einzel=[{"kraft": 10, "position": 2, "winkel": 0}]))
    werte = werte_von(erg)
    assert werte["A"] == 0.0 and werte["B"] == 0.0
    assert werte["A_H"] == -10.0
    # 180°: Kraft nach links
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
        einzel=[{"kraft": 10, "position": 2, "winkel": 180}]))
    assert werte_von(erg)["A_H"] == 10.0
    assert werte_von(erg)["A"] == 0.0
    # Winkel mit Komma
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
        einzel=[{"kraft": 10, "position": 2, "winkel": "37,5"}]))
    assert erg["ok"] is True
    assert erg["daten"]["einzellasten"][0]["winkel"] == 37.5


def test_auflager_einzelmoment_handrechnung():
    # Von Hand: l = 8 m, A bei 0, B bei 6 m.
    # Einzellast 10 kN bei x = 2 m, Streckenlast q = 2 kN/m von 3 m bis 7 m
    # (Q = 8 kN bei x = 5 m), Einzelmoment 6 kNm (im Uhrzeigersinn).
    # M_A = 10 · 2 + 8 · 5 + 6 = 66 kNm,  B = 66 / 6 = 11 kN,  A = 18 - 11 = 7 kN.
    daten = auflager_daten(laenge=8, lager_a=0, lager_b=6,
                           einzel=[{"kraft": 10, "position": 2}],
                           strecken=[{"q": 2, "von": 3, "bis": 7}])
    daten["momente"] = [{"moment": 6, "position": 4}]
    erg = auflager.ermittle_ergebnis_bd1(daten)
    assert erg["ok"] is True, erg
    werte = werte_von(erg)
    vergleiche("Moment", "A", 7.0, werte["A"])
    vergleiche("Moment", "B", 11.0, werte["B"])
    assert [e["name"] for e in erg["ergebnisse"]] == ["A", "B"]
    assert erg["daten"]["momente"] == [{"moment": 6.0, "position": 4.0}]


def test_auflager_einzelmoment_allein():
    # Ein Moment M im Uhrzeigersinn wird von einem Kräftepaar gehalten:
    # B = M / l nach oben, A = -M / l (nach unten), unabhängig von der Position
    for position in [0, 1.5, 6]:
        daten = auflager_daten(laenge=6, lager_a=0, lager_b=6)
        daten["momente"] = [{"moment": 12, "position": position}]
        erg = auflager.ermittle_ergebnis_bd1(daten)
        werte = werte_von(erg)
        vergleiche("Moment allein", "B", 2.0, werte["B"])
        vergleiche("Moment allein", "A", -2.0, werte["A"])
        assert len(erg["hinweise"]) == 1        # A zeigt nach unten
    # Gegen den Uhrzeigersinn: umgekehrt
    daten["momente"] = [{"moment": -12, "position": 1}]
    werte = werte_von(auflager.ermittle_ergebnis_bd1(daten))
    vergleiche("Moment allein", "B", -2.0, werte["B"])
    vergleiche("Moment allein", "A", 2.0, werte["A"])
    # Eine leere Liste ist erlaubt und ändert nichts
    daten["momente"] = []
    erg = auflager.ermittle_ergebnis_bd1(daten)
    assert erg["ok"] is True and erg["daten"]["momente"] == []
    assert werte_von(erg) == {"A": 0.0, "B": 0.0}


def test_auflager_ohne_neue_felder_unveraendert():
    # Ohne Winkel und Momente gibt es weder A_H noch einen Eintrag "momente"
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
        einzel=[{"kraft": 10, "position": 2}]))
    assert [e["name"] for e in erg["ergebnisse"]] == ["A", "B"]
    assert "momente" not in erg["daten"]
    assert erg["daten"]["einzellasten"] == [{"kraft": 10.0, "position": 2.0}]


def test_auflager_superposition():
    # Superpositionsprinzip (Gross et al., Abschn. 5.1.4, S. 121): Die Reaktionen
    # eines Lastfalls aus mehreren Lasten sind die Summe der Reaktionen der
    # einzelnen Lasten. Geprüft mit schrägen Kräften und Momenten.
    zufall = random.Random(5)
    for _ in range(200):
        laenge = round(zufall.uniform(2, 12), 1)
        lager_a = round(zufall.uniform(0, laenge / 3), 1)
        lager_b = round(zufall.uniform(2 * laenge / 3, laenge), 1)
        kraefte = []
        # zufällige schräge Einzelkräfte
        for _ in range(zufall.randint(1, 3)):
            kraefte.append({"kraft": round(zufall.uniform(-20, 20), 1),
                            "position": round(zufall.uniform(0, laenge), 1),
                            "winkel": round(zufall.uniform(0, 180), 0)})
        momente = []
        # zufällige Einzelmomente
        for _ in range(zufall.randint(0, 2)):
            momente.append({"moment": round(zufall.uniform(-30, 30), 1),
                            "position": round(zufall.uniform(0, laenge), 1)})
        gesamt = auflager_daten(laenge=laenge, lager_a=lager_a, lager_b=lager_b,
                                einzel=kraefte)
        gesamt["momente"] = momente
        erg = auflager.ermittle_ergebnis_bd1(gesamt)
        assert erg["ok"] is True, gesamt
        summe = {"A": 0.0, "B": 0.0, "A_H": 0.0}
        teile = []
        # jeden Teil für sich rechnen
        for kraft in kraefte:
            teile.append(auflager_daten(laenge=laenge, lager_a=lager_a,
                                        lager_b=lager_b, einzel=[kraft]))
        # jedes Moment für sich rechnen
        for moment in momente:
            teil = auflager_daten(laenge=laenge, lager_a=lager_a, lager_b=lager_b)
            teil["momente"] = [moment]
            teile.append(teil)
        for teil in teile:
            werte = werte_von(auflager.ermittle_ergebnis_bd1(teil))
            for name in summe:
                summe[name] += werte.get(name, 0.0)
        ist = werte_von(erg)
        for name in ["A", "B"]:
            assert abs(ist[name] - summe[name]) <= 1e-9 * (1 + abs(ist[name])), (name, gesamt)
        assert abs(ist.get("A_H", 0.0) - summe["A_H"]) <= 1e-9 * (1 + abs(summe["A_H"])), gesamt


def test_auflager_gleichgewichtsprobe_mit_schraegen_lasten():
    # Probe mit dem Momentengleichgewicht um B (unabhängig vom Rechenweg um A):
    #   Σ F_y · (x - x_B) + Σ M + A · (x_B - x_A) = 0   (im Uhrzeigersinn positiv)
    # und mit dem Kräftegleichgewicht: A + B = Σ F_y, A_H + Σ F_x = 0.
    zufall = random.Random(11)
    for _ in range(300):
        laenge = round(zufall.uniform(2, 12), 1)
        lager_a = round(zufall.uniform(0, laenge / 3), 1)
        lager_b = round(zufall.uniform(2 * laenge / 3, laenge), 1)
        kraefte = []
        # zufällige Einzelkräfte mit Winkel
        for _ in range(zufall.randint(1, 4)):
            kraefte.append({"kraft": round(zufall.uniform(-20, 20), 1),
                            "position": round(zufall.uniform(0, laenge), 1),
                            "winkel": round(zufall.uniform(0, 180), 1)})
        strecken = [{"q": round(zufall.uniform(-5, 5), 1), "von": 0, "bis": laenge}]
        momente = [{"moment": round(zufall.uniform(-30, 30), 1),
                    "position": round(zufall.uniform(0, laenge), 1)}]
        daten = auflager_daten(laenge=laenge, lager_a=lager_a, lager_b=lager_b,
                               einzel=kraefte, strecken=strecken)
        daten["momente"] = momente
        erg = auflager.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is True, daten
        werte = werte_von(erg)
        fy = []
        fx = 0.0
        # senkrechte und waagerechte Anteile der Einzelkräfte
        for k in kraefte:
            a = math.radians(k["winkel"])
            fy.append((k["kraft"] * math.sin(a), k["position"]))
            fx += k["kraft"] * math.cos(a)
        fy.append((strecken[0]["q"] * laenge, laenge / 2))
        summe_fy = sum(f for f, x in fy)
        assert abs(werte["A"] + werte["B"] - summe_fy) <= 1e-9 * (1 + abs(summe_fy))
        moment_b = sum(f * (x - lager_b) for f, x in fy) + momente[0]["moment"] \
            + werte["A"] * (lager_b - lager_a)
        assert abs(moment_b) <= 1e-9 * (1 + abs(moment_b) + abs(werte["A"]) * laenge), daten
        assert abs(werte.get("A_H", 0.0) + fx) <= 1e-9 * (1 + abs(fx)), daten


def test_auflager_neue_felder_fehlerhafte_eingaben():
    # Jeder Fall: (Beschreibung, Eingaben, erwartetes Feld im Fehler)
    def mit_winkel(winkel):
        return auflager_daten(einzel=[{"kraft": 1, "position": 2, "winkel": winkel}])

    def mit_moment(eintrag):
        daten = auflager_daten()
        daten["momente"] = eintrag
        return daten

    faelle = [
        ("Winkel negativ", mit_winkel(-1), "einzellasten[0].winkel"),
        ("Winkel über 180", mit_winkel(180.5), "einzellasten[0].winkel"),
        ("Winkel Text", mit_winkel("schräg"), "einzellasten[0].winkel"),
        ("Winkel mit Einheit", mit_winkel("30 °"), "einzellasten[0].winkel"),
        ("Winkel Wahrheitswert", mit_winkel(True), "einzellasten[0].winkel"),
        ("Moment fehlt", mit_moment([{"position": 1}]), "momente[0].moment"),
        ("Position fehlt", mit_moment([{"moment": 1}]), "momente[0].position"),
        ("Moment Text", mit_moment([{"moment": "viel", "position": 1}]), "momente[0].moment"),
        ("Position negativ", mit_moment([{"moment": 1, "position": -1}]), "momente[0].position"),
        ("Position hinter dem Träger", mit_moment([{"moment": 1, "position": 7}]), "momente[0].position"),
        ("Moment unbekanntes Feld", mit_moment([{"moment": 1, "position": 1, "x": 2}]), "momente[0].x"),
        ("Momente keine Liste", mit_moment({"moment": 1}), "momente"),
        ("Moment kein Dictionary", mit_moment([5]), "momente[0]"),
    ]
    for beschreibung, daten, feld in faelle:
        erg = auflager.ermittle_ergebnis_bd1(daten)
        assert erg["ok"] is False, f"{beschreibung}: wurde nicht abgelehnt"
        assert feld in felder_der_fehler(erg), f"{beschreibung}: {erg['fehler']}"
        for eintrag in erg["fehler"]:
            assert eintrag["text"].endswith((".", "?", "!"))
        assert auflager.ermittle_rechenweg_bd1(daten) == []
    # Grenzen sind erlaubt: 0° und 180° und Momente an den Trägerenden
    for winkel in [0, 180]:
        assert auflager.ermittle_ergebnis_bd1(mit_winkel(winkel))["ok"]
    for position in [0, 6]:
        assert auflager.ermittle_ergebnis_bd1(
            mit_moment([{"moment": 1, "position": position}]))["ok"]
    # Texte nennen die Last mit Nummer
    erg = auflager.ermittle_ergebnis_bd1(mit_winkel(200))
    assert "Einzellast 1" in erg["fehler"][0]["text"]
    assert "0°" in erg["fehler"][0]["text"] and "180°" in erg["fehler"][0]["text"]
    erg = auflager.ermittle_ergebnis_bd1(
        mit_moment([{"moment": 1, "position": 1}, {"moment": 1, "position": -2}]))
    assert "Moments 2" in erg["fehler"][0]["text"]


def test_auflager_ueberlauf_mit_neuen_feldern():
    # Zu große Momente ergeben einen Fehler statt "inf"
    daten = auflager_daten()
    daten["momente"] = [{"moment": 1e308, "position": 1}, {"moment": 1e308, "position": 2}]
    erg = auflager.ermittle_ergebnis_bd1(daten)
    assert erg["ok"] is False
    assert erg["fehler"][0]["feld"] == "daten"
    assert auflager.ermittle_rechenweg_bd1(daten) == []


def test_auflager_rechenweg_schraege_kraft_und_moment():
    daten = auflager_daten(laenge=10, lager_a=0, lager_b=10,
                           einzel=[{"kraft": 10, "position": 3, "winkel": 30}])
    daten["momente"] = [{"moment": 5, "position": 6}]
    schritte = auflager.ermittle_rechenweg_bd1(daten)
    assert [s["titel"] for s in schritte] == [
        "Komponenten der Einzellast 1",
        "Moment der Lasten um Lager A",
        "Auflagerkraft B aus dem Momentengleichgewicht",
        "Auflagerkraft A aus dem Kräftegleichgewicht",
        "Horizontalkraft A_H aus dem Kräftegleichgewicht"]
    for s in schritte:
        assert s["formel"] and s["einsetzen"] and s["ergebnis"]
    assert schritte[0]["formel"] == "F_x = F · cos(α);  F_y = F · sin(α)"
    assert schritte[0]["einsetzen"] == "F_x = 10 kN · cos(30°);  F_y = 10 kN · sin(30°)"
    assert schritte[0]["ergebnis"] == "F_x = 8,66 kN;  F_y = 5,00 kN"
    assert schritte[1]["formel"] == "M_A = Σ F_i · (x_i - x_A) + Σ M_j"
    assert schritte[1]["einsetzen"] == "M_A = 5 kN · (3 m - 0 m) + 5 kNm"
    assert schritte[1]["ergebnis"] == "M_A = 20,00 kNm"
    assert schritte[2]["ergebnis"] == "B = 2,00 kN"
    assert schritte[3]["ergebnis"] == "A = 3,00 kN"
    assert schritte[4]["formel"] == "A_H = -ΣF_x"
    assert schritte[4]["einsetzen"] == "A_H = -(8,6603 kN)"
    assert schritte[4]["ergebnis"] == "A_H = -8,66 kN"
    # Die Zahlen im Rechenweg stammen aus derselben Rechnung wie die Ergebnisse
    erg = auflager.ermittle_ergebnis_bd1(daten)
    anzeigen = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
    assert schritte[2]["ergebnis"] == "B = " + anzeigen["B"]
    assert schritte[3]["ergebnis"] == "A = " + anzeigen["A"]
    assert schritte[4]["ergebnis"] == "A_H = " + anzeigen["A_H"]
    # Ohne Winkel und Momente bleibt der Rechenweg wie vorher
    schritte = auflager.ermittle_rechenweg_bd1(
        auflager_daten(einzel=[{"kraft": 10, "position": 2}]))
    assert [s["titel"] for s in schritte] == [
        "Moment der Lasten um Lager A",
        "Auflagerkraft B aus dem Momentengleichgewicht",
        "Auflagerkraft A aus dem Kräftegleichgewicht"]
    assert schritte[0]["formel"] == "M_A = Σ F_i · (x_i - x_A)"
    # Nur ein Moment, keine Lasten
    daten = auflager_daten()
    daten["momente"] = [{"moment": -3, "position": 1}]
    schritte = auflager.ermittle_rechenweg_bd1(daten)
    assert schritte[0]["einsetzen"] == "M_A = (-3 kNm)"


def test_auflager_rechenweg_a_h_nennt_nur_waagerechte_anteile():
    # Im Schritt für A_H stehen nur Lasten mit waagerechtem Anteil
    # (hier die Kraft 1 kN bei 0°; die senkrechte Last fehlt in der Summe)
    daten = auflager_daten(einzel=[{"kraft": 5, "position": 1},
                                   {"kraft": 1, "position": 2, "winkel": 0}])
    schritte = auflager.ermittle_rechenweg_bd1(daten)
    assert schritte[-1]["einsetzen"] == "A_H = -(1 kN)"
    assert schritte[-1]["ergebnis"] == "A_H = -1,00 kN"
    # Das Winkelfeld ist in der Oberfläche freiwillig, die Momente ebenso
    felder = {feld["name"]: feld for feld in auflager.EINGABEFELDER}
    unter = {feld["name"]: feld for feld in felder["einzellasten"]["felder"]}
    assert unter["winkel"]["pflicht"] is False and unter["winkel"]["einheit"] == "°"
    assert "pflicht" not in unter["kraft"]
    assert felder["momente"]["pflicht"] is False
    assert [f["name"] for f in felder["momente"]["felder"]] == ["moment", "position"]
    assert felder["momente"]["felder"][0]["einheit"] == "kNm"


def test_auflager_erklaerung_schraege_einzellast():
    # Die neue Erklärung hat Text und Quelle mit Seitenangabe
    eintraege = [e for e in auflager.ERKLAERUNGEN if e["begriff"] == "Schräge Einzellast"]
    assert len(eintraege) == 1
    assert "S. 119" in eintraege[0]["quelle"] and "Beispiel 5.1" in eintraege[0]["quelle"]


# ---------------------------------------------------------------------------
# Erklärungen (Theorie) für Schwerpunkt und Reibung (Entwurf der Erweiterung)
# ---------------------------------------------------------------------------

def pruefe_erklaerungen(modul, begriffe):
    # Gleiche Regeln wie im Auflager-Modul: Begriff, Text und Quelle sind
    # nicht leer, jede Quelle nennt eine Seite, keine Quelle ist offen.
    liste = modul.ERKLAERUNGEN
    assert [e["begriff"] for e in liste] == begriffe
    for eintrag in liste:
        assert set(eintrag.keys()) == {"begriff", "text", "quelle"}
        for schluessel in ["begriff", "text", "quelle"]:
            assert eintrag[schluessel].strip() != ""
        assert "noch zu ergänzen" not in eintrag["quelle"]
        assert "Gross" in eintrag["quelle"] and "S. " in eintrag["quelle"]
        assert eintrag["text"].endswith(".")
    # Jeder Begriff kommt nur einmal vor
    assert len(set(begriffe)) == len(begriffe)


def test_schwerpunkt_erklaerungen():
    pruefe_erklaerungen(schwerpunkt, [
        "Flächenschwerpunkt", "Symmetrie und Schwerachsen",
        "Zusammengesetzte Flächen", "Aussparung (negative Fläche)",
        "Schwerpunkt eines Dreiecks"])
    quellen = {e["begriff"]: e["quelle"] for e in schwerpunkt.ERKLAERUNGEN}
    assert "Gl. 4.13" in quellen["Zusammengesetzte Flächen"]
    assert "Beispiel 4.7" in quellen["Aussparung (negative Fläche)"]
    assert "Tab. 4.1" in quellen["Schwerpunkt eines Dreiecks"]
    # Die Formel im Text zum Dreieck stimmt mit der Rechnung des Moduls überein:
    # Mittelwert der Eckpunkte, Fläche aus dem Betrag des Kreuzprodukts
    erg = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": [
        {"typ": "dreieck", "x1": 0, "y1": 0, "x2": 6, "y2": 0, "x3": 0, "y3": 3,
         "aussparung": False}]})
    werte = werte_von(erg)
    vergleiche("Dreieck laut Erklärung", "x_s", (0 + 6 + 0) / 3, werte["x_s"])
    vergleiche("Dreieck laut Erklärung", "y_s", (0 + 0 + 3) / 3, werte["y_s"])
    vergleiche("Dreieck laut Erklärung", "A", 0.5 * abs(6 * 3 - 0 * 0), werte["A"])


def pruefe_mini_test_aufbau(modul, anzahl):
    # Gemeinsame Regeln für den Mini-Test eines Moduls: genau die erwartete
    # Anzahl Fragen, je drei verschiedene Antworten mit Begründung, eine
    # richtige Antwort, und der Begriff gibt es in ERKLAERUNGEN.
    liste = modul.MINI_TEST
    assert len(liste) == anzahl
    begriffe = [e["begriff"] for e in modul.ERKLAERUNGEN]
    fragen = []
    for frage in liste:
        assert set(frage.keys()) == {"frage", "optionen", "richtig",
                                     "begruendungen", "begriff"}
        assert frage["frage"].strip() != ""
        assert len(frage["optionen"]) == hilfen.MINI_TEST_OPTIONEN
        assert len(frage["begruendungen"]) == hilfen.MINI_TEST_OPTIONEN
        # Die Antworten unterscheiden sich, keine ist leer
        assert len(set(frage["optionen"])) == hilfen.MINI_TEST_OPTIONEN
        for text in frage["optionen"] + frage["begruendungen"]:
            assert text.strip() != ""
        # "richtig" ist eine gültige Nummer (ab 0, keine Wahrheitswerte)
        assert type(frage["richtig"]) is int
        assert 0 <= frage["richtig"] < hilfen.MINI_TEST_OPTIONEN
        # Die Begründung sagt, ob die Antwort stimmt
        for nr in range(hilfen.MINI_TEST_OPTIONEN):
            if nr == frage["richtig"]:
                assert frage["begruendungen"][nr].startswith("Richtig.")
            else:
                assert frage["begruendungen"][nr].startswith("Falsch.")
        assert frage["begriff"] in begriffe
        fragen.append(frage["frage"])
    assert len(set(fragen)) == len(fragen)


def test_schwerpunkt_mini_test():
    pruefe_mini_test_aufbau(schwerpunkt, 3)
    liste = schwerpunkt.MINI_TEST
    # Frage 3: Die richtige Antwort (2 m | 1 m) stimmt mit der Rechnung des
    # Moduls überein, die beiden falschen nicht
    erg = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": [
        {"typ": "dreieck", "x1": 0, "y1": 0, "x2": 6, "y2": 0, "x3": 0, "y3": 3,
         "aussparung": False}]})
    werte = werte_von(erg)
    vergleiche("Mini-Test Dreieck", "x_s", 2, werte["x_s"])
    vergleiche("Mini-Test Dreieck", "y_s", 1, werte["y_s"])
    assert liste[2]["optionen"][liste[2]["richtig"]] == "(2 m | 1 m)"
    # Frage 2: Mit −A_i entsteht der richtige Schwerpunkt. Quadrat 4 x 4 mit
    # Loch 2 x 2 in der rechten oberen Ecke (Schwerpunkte bei 2 und 3 m):
    # x_s = y_s = (2 * 16 - 3 * 4) / 12
    erg = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": [
        {"typ": "rechteck", "x": 0, "y": 0, "breite": 4, "hoehe": 4,
         "aussparung": False},
        {"typ": "rechteck", "x": 2, "y": 2, "breite": 2, "hoehe": 2,
         "aussparung": True}]})
    werte = werte_von(erg)
    vergleiche("Mini-Test Aussparung", "x_s", (2 * 16 - 3 * 4) / 12, werte["x_s"])
    vergleiche("Mini-Test Aussparung", "A", 12, werte["A"])


def test_reibung_mini_test():
    pruefe_mini_test_aufbau(reibung, 3)
    liste = reibung.MINI_TEST
    # Frage 2: Der Grenzwinkel für μ0 = 0,5 ist 26,6° (Modul), 30,0° wäre
    # arcsin(0,5) und 63,4° arctan(1 / μ0)
    erg = reibung.ermittle_ergebnis_bd1({
        "aufgabe": "schiefe_ebene", "masse": 10, "winkel": 20, "mu0": 0.5})
    eintraege = {e["name"]: e for e in erg["ergebnisse"]}
    vergleiche("Mini-Test Grenzwinkel", "α_G",
               math.degrees(math.atan(0.5)), eintraege["grenzwinkel"]["wert"])
    frage = liste[1]
    assert frage["optionen"][frage["richtig"]] == \
        "Bis " + eintraege["grenzwinkel"]["anzeige"]
    assert frage["optionen"][0] == "Bis " + hilfen.formatiere_wert(
        math.degrees(math.asin(0.5)), "°")
    assert frage["optionen"][2] == "Bis " + hilfen.formatiere_wert(
        math.degrees(math.atan(1 / 0.5)), "°")
    # Frage 3: 180° sind π im Bogenmaß, ein ganzer Umlauf wäre 2π
    assert math.isclose(math.radians(180), math.pi)
    assert "π" in liste[2]["optionen"][liste[2]["richtig"]]
    assert "2π" not in liste[2]["optionen"][liste[2]["richtig"]]
    # Frage 3 passt zur Seilreibung des Moduls: Bei 180° ist S1 = S2 · e^(μ · π)
    erg = reibung.ermittle_ergebnis_bd1({
        "aufgabe": "seilreibung", "mu": 0.3, "umschlingung": 180,
        "bekannt": "S2", "kraft": 100})
    assert erg["ok"] is True
    vergleiche("Mini-Test Seilreibung", "S1", 100 * math.exp(0.3 * math.pi),
               werte_von(erg)["S1"])


def test_auflager_mini_test():
    pruefe_mini_test_aufbau(auflager, 3)
    liste = auflager.MINI_TEST
    # Frage 2: Ersatzkraft 12 kN bei 3,5 m laut Modul
    vergleiche("Mini-Test Streckenlast", "Q",
               12, auflager.berechne_ersatzkraft(4, 2, 5))
    vergleiche("Mini-Test Streckenlast", "x_Q",
               3.5, auflager.berechne_angriffspunkt(2, 5))
    assert liste[1]["optionen"][liste[1]["richtig"]] == "12 kN bei x = 3,5 m"
    # Frage 3: Mit Bezugspunkt A folgt B direkt: B = Q · (x_Q - x_A) / Abstand
    erg = auflager.ermittle_ergebnis_bd1(auflager_daten(
        laenge=10, lager_a=0, lager_b=10,
        strecken=[{"q": 4, "von": 2, "bis": 5}]))
    werte = werte_von(erg)
    vergleiche("Mini-Test Bezugspunkt A", "B", 12 * 3.5 / 10, werte["B"])
    vergleiche("Mini-Test Bezugspunkt A", "A", 12 - 12 * 3.5 / 10, werte["A"])


def test_mini_test_antwort_pruefen():
    liste = schwerpunkt.MINI_TEST
    # Richtige Antwort (Nummern zählen ab 1)
    antwort = hilfen.pruefe_mini_test_antwort(liste, 1, liste[0]["richtig"] + 1)
    assert antwort["ok"] is True
    assert antwort["richtig"] is True
    assert antwort["richtige_option"] == liste[0]["richtig"] + 1
    assert antwort["begruendung"] == antwort["begruendung_richtig"]
    assert antwort["begruendung"].startswith("Richtig.")
    # Jede falsche Antwort zu jeder Frage
    for modul in [auflager, schwerpunkt, reibung]:
        for frage_nr in range(1, len(modul.MINI_TEST) + 1):
            frage = modul.MINI_TEST[frage_nr - 1]
            for option_nr in range(1, 4):
                antwort = hilfen.pruefe_mini_test_antwort(
                    modul.MINI_TEST, frage_nr, option_nr)
                assert antwort["ok"] is True
                assert antwort["richtig"] == (option_nr - 1 == frage["richtig"])
                assert antwort["richtige_option"] == frage["richtig"] + 1
                assert antwort["begruendung"] == frage["begruendungen"][option_nr - 1]
                assert antwort["begruendung_richtig"].startswith("Richtig.")
                if not antwort["richtig"]:
                    assert antwort["begruendung"].startswith("Falsch.")
    # Ungültige Nummern ergeben eine Fehlerantwort mit Feldnamen
    for frage_nr, option_nr, feld in [
            (0, 1, "frage_nr"), (4, 1, "frage_nr"), ("1", 1, "frage_nr"),
            (1.0, 1, "frage_nr"), (True, 1, "frage_nr"), (None, 1, "frage_nr"),
            (1, 0, "option_nr"), (1, 4, "option_nr"), (1, "2", "option_nr"),
            (1, 2.0, "option_nr"), (1, False, "option_nr"), (1, None, "option_nr")]:
        antwort = hilfen.pruefe_mini_test_antwort(liste, frage_nr, option_nr)
        assert antwort["ok"] is False
        assert antwort["fehler"][0]["feld"] == feld
        assert antwort["fehler"][0]["text"].strip() != ""


def test_reibung_erklaerungen():
    pruefe_erklaerungen(reibung, [
        "Haftung und Reibung", "Haftbedingung und Haftreibungskoeffizient",
        "Typische Werte von μ0", "Haften, Grenzfall und Gleiten",
        "Schiefe Ebene", "Haftungswinkel und Grenzwinkel",
        "Zusätzliche Kraft F auf der schiefen Ebene",
        "Seilreibung nach Euler-Eytelwein"])
    quellen = {e["begriff"]: e["quelle"] for e in reibung.ERKLAERUNGEN}
    assert "Tab. 9.1" in quellen["Typische Werte von μ0"]
    assert "Beispiel 9.1" in quellen["Schiefe Ebene"]
    assert "Gl. 9.5" in quellen["Haftungswinkel und Grenzwinkel"]
    # Die Aufgabensammlung wird mit ihrem eigenen Titel genannt
    kraft = quellen["Zusätzliche Kraft F auf der schiefen Ebene"]
    assert "Aufgabe 8.1" in kraft and "Formeln und Aufgaben" in kraft
    assert "9.9" in quellen["Seilreibung nach Euler-Eytelwein"]
    # Der Grenzwinkel im Text (arctan μ0) stimmt mit der Rechnung überein
    werte = werte_von(reibung.ermittle_ergebnis_bd1(rb_ebene(10, 20, 0.15)))
    vergleiche("Grenzwinkel laut Erklärung", "alpha_G",
               math.degrees(math.atan(0.15)), werte["grenzwinkel"])
    # Die Werte aus Tab. 9.1 im Text stehen genau so im Text
    text = [e["text"] for e in reibung.ERKLAERUNGEN
            if e["begriff"] == "Typische Werte von μ0"][0]
    for teil in ["Stahl auf Eis 0,03", "Stahl auf Stahl 0,15 bis 0,5",
                 "Holz auf Holz 0,5", "Ski auf Schnee 0,1 bis 0,3"]:
        assert teil in text, teil


def test_hilfen_quellenangaben():
    # Die gemeinsamen Quellenangaben nennen Buch, Auflage und Verlag; das
    # Auflager-Modul verwendet dieselbe Angabe wie die anderen Module
    assert "Technische Mechanik 1, Statik, 14. Aufl." in hilfen.QUELLE_BUCH
    assert "13. Aufl." in hilfen.QUELLE_AUFGABEN
    assert auflager.QUELLE_BUCH == hilfen.QUELLE_BUCH == schwerpunkt.QUELLE_BUCH


ALLE_TESTS = [
    test_zahl_gueltige_texte,
    test_zahl_python_zahlen,
    test_zahl_ungueltige_eingaben,
    test_zahl_fehlermeldungen,
    test_zahl_hinweise,
    test_formatiere_zahl,
    test_rundung_kaufmaennisch,
    test_rundung_sonderfaelle,
    test_formatiere_kurz,
    test_formatiere_wert,
    test_pruefe_seed_gueltig,
    test_pruefe_seed_ungueltig,
    test_rueckgabeformate,
    # Auflager
    test_auflager_handrechnung,
    test_auflager_lehrbuchbeispiel,
    test_auflager_punkt_und_komma,
    test_auflager_ohne_lasten,
    test_auflager_ergebnisformat,
    test_auflager_negative_reaktion_hinweis,
    test_auflager_mindestabstand_der_lager,
    test_auflager_fehlerhafte_eingaben,
    test_auflager_fehler_werden_gesammelt,
    test_auflager_grenzen_sind_erlaubt,
    test_auflager_ueberlauf,
    test_auflager_rechenweg,
    test_auflager_rechenweg_mit_streckenlast_und_negativen_werten,
    test_auflager_uebung_aufgabe,
    test_auflager_uebung_seed,
    test_auflager_antwort_richtig_und_falsch,
    test_auflager_antwort_toleranz,
    test_auflager_antwort_ungueltig,
    test_auflager_antwort_ungueltiger_seed,
    test_auflager_hinweis_bei_sehr_grossen_lasten,
    test_auflager_antwort_gerundet_auf_zwei_stellen,
    test_auflager_felder_und_erklaerungen,
    test_auflager_kurzer_traeger_und_optionale_listen,
    test_auflager_fehlermeldungen_nennen_zeilennummer,
    test_auflager_gleiche_lager_meldung,
    test_auflager_toleranz_genau_an_der_grenze,
    test_auflager_uebung_deckt_den_ganzen_bereich_ab,
    test_auflager_invarianten,
    # Schwerpunkt
    test_schwerpunkt_handrechnung,
    test_schwerpunkt_handrechnung_hausuebung,
    test_schwerpunkt_lehrbuchbeispiel,
    test_schwerpunkt_gegenprobe_gauss,
    test_schwerpunkt_umlaufsinn_und_reihenfolge,
    test_schwerpunkt_tabelle,
    test_schwerpunkt_punkt_und_komma,
    test_schwerpunkt_aussparung_standard,
    test_schwerpunkt_ergebnisformat,
    test_schwerpunkt_kein_uebungsmodus,
    test_schwerpunkt_dreieck_schwelle,
    test_schwerpunkt_gesamtflaeche_muss_positiv_sein,
    test_schwerpunkt_ueberlauf,
    test_schwerpunkt_fehlerhafte_eingaben,
    test_schwerpunkt_fehler_werden_gesammelt,
    test_schwerpunkt_fehlermeldungen_nennen_teilflaeche,
    test_schwerpunkt_negative_koordinaten_erlaubt,
    test_schwerpunkt_rechenweg,
    test_schwerpunkt_rechenweg_aussparung_und_negative_werte,
    test_schwerpunkt_rechenweg_stimmt_mit_ergebnis,
    test_schwerpunkt_felder,
    test_schwerpunkt_dreieck_schwelle_unabhaengig_von_lage_und_reihenfolge,
    test_schwerpunkt_summe_der_betraege_laeuft_ueber,
    test_schwerpunkt_riesige_zahlen_ergeben_fehler_statt_absturz,
    test_schwerpunkt_invarianten,
    # Reibung
    test_reibung_ebene_handrechnung,
    test_reibung_ebene_lehrbuchbeispiel,
    test_reibung_ebene_grenzfall,
    test_reibung_ebene_randwerte,
    test_reibung_seil_handrechnung,
    test_reibung_seil_lehrbuchbeispiel,
    test_reibung_seil_faktor_eins,
    test_reibung_seil_umkehrprobe,
    test_reibung_punkt_und_komma,
    test_reibung_ergebnisformat,
    test_reibung_kein_uebungsmodus,
    test_reibung_fehlerhafte_eingaben,
    test_reibung_fehler_werden_gesammelt,
    test_reibung_fehlermeldungen_sind_verstaendlich,
    test_reibung_grenzen_sind_erlaubt,
    test_reibung_ueberlauf,
    test_reibung_rechenweg_ebene,
    test_reibung_rechenweg_seil,
    test_reibung_rechenweg_stimmt_mit_ergebnis,
    test_reibung_felder,
    test_reibung_seil_kleinere_kraft_laeuft_auf_null_unter,
    test_reibung_vergleich_zeigt_unterschiedliche_zahlen,
    test_reibung_rechenweg_im_grenzfall,
    test_reibung_invarianten,
    # Aus dem Mutationstest
    test_reibung_rechenweg_seil_texte,
    test_reibung_vergleich_stellen_grenze,
    # Auflager mit schrägen Kräften und Momenten (Erweiterung)
    test_auflager_schraege_kraft_lehrbuch_beispiel_5_1,
    test_auflager_winkel_randwerte,
    test_auflager_einzelmoment_handrechnung,
    test_auflager_einzelmoment_allein,
    test_auflager_ohne_neue_felder_unveraendert,
    test_auflager_superposition,
    test_auflager_gleichgewichtsprobe_mit_schraegen_lasten,
    test_auflager_neue_felder_fehlerhafte_eingaben,
    test_auflager_ueberlauf_mit_neuen_feldern,
    test_auflager_rechenweg_schraege_kraft_und_moment,
    test_auflager_rechenweg_a_h_nennt_nur_waagerechte_anteile,
    test_auflager_erklaerung_schraege_einzellast,
    # Erklärungen für Schwerpunkt und Reibung
    test_schwerpunkt_erklaerungen,
    test_reibung_erklaerungen,
    test_schwerpunkt_mini_test,
    test_reibung_mini_test,
    test_auflager_mini_test,
    test_mini_test_antwort_pruefen,
    test_hilfen_quellenangaben,
    # Reibung mit Kraft F (Erweiterung)
    test_reibung_kraft_lehrbuch_beispiel_9_1,
    test_reibung_kraft_lehrbuch_aufgabe_8_1,
    test_reibung_kraft_handrechnung,
    test_reibung_kraft_ohne_kraft_haftet,
    test_reibung_kraft_waagerecht_ohne_obere_grenze,
    test_reibung_kraft_kleine_positive_untere_grenze,
    test_reibung_kraft_randwerte,
    test_reibung_kraft_senkrechte_wand_ohne_reibung,
    test_reibung_kraft_gleichgewicht_der_grenzfaelle,
    test_reibung_kraft_ergebnisformat,
    test_reibung_kraft_fehlerhafte_eingaben,
    test_reibung_kraft_ueberlauf,
    test_reibung_kraft_rechenweg_parallel,
    test_reibung_kraft_rechenweg_waagerecht,
    test_reibung_kraft_rechenweg_stimmt_mit_ergebnis,
    test_reibung_kraft_unveraendert_andere_aufgaben,
    test_auflager_warnschwelle_bei_kleinen_lasten,
    test_hilfen_sehr_lange_zahlen,
]


if __name__ == "__main__":
    # Jeden Test nacheinander aufrufen und den Namen ausgeben.
    # Bei einem Fehler zeigt Python die Stelle an und stoppt.
    for test in ALLE_TESTS:
        test()
        print("OK  ", test.__name__)
    print("Alle Tests bestanden:", len(ALLE_TESTS))
    if len(OFFENE_PUNKTE) > 0:
        print()
        print("Offene Punkte (vor der Abgabe erledigen):")
        for punkt in OFFENE_PUNKTE:
            print(" -", punkt)
