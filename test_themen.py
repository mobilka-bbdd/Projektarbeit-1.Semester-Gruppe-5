# Tests ohne Oberfläche
#
# Start: python test_themen.py   (oder: python -m pytest, falls pytest installiert ist)
#
# Aufbau der Datei:
#   Teil 1: Tests für hilfen.py (Zahlen, Seed, Rundung, Rückgabeformate)
#   Teil 2: Tests für die Themen (Auflager fertig; folgen: Schwerpunkt, Reibung)
#
# Jede Testfunktion beginnt mit "test_". Schlägt eine Prüfung (assert) fehl,
# bricht Python mit einer Fehlermeldung ab.

import random

from themen import auflager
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
# von der Antworttoleranz im Übungsmodus.
TEST_TOLERANZ = 1e-9


def vergleiche(fall, name, soll, ist):
    # Gibt Soll, Ist und Abweichung aus und prüft die Abweichung.
    abweichung = abs(ist - soll)
    print(f"      {fall}: {name}  Soll {soll:.6f}  Ist {ist:.6f}  "
          f"Abweichung {abweichung:.1e}")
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
        #     B = 10 · 2 / 6, A = 10 - B
        ("H1 Einzellast",
         auflager_daten(einzel=[{"kraft": 10, "position": 2}]),
         10 - 10 * 2 / 6, 10 * 2 / 6),
        # H2: Streckenlast q = 5 kN/m von 0 bis 4 m: Q = 20 kN bei x = 2 m
        ("H2 Streckenlast",
         auflager_daten(strecken=[{"q": 5, "von": 0, "bis": 4}]),
         20 - 20 * 2 / 6, 20 * 2 / 6),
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
    # TODO: Ein Beispiel aus der TM-Vorlesung oder einem Lehrbuch mit Quelle
    # eintragen (Datenformat, Abschnitt 11.1). Beispiel für den Aufbau:
    #
    #   daten = auflager_daten(...)               # Eingaben aus dem Buch
    #   werte = werte_von(auflager.ermittle_ergebnis_bd1(daten))
    #   vergleiche("Lehrbuch S. xx", "A", SOLL_A, werte["A"])
    #   vergleiche("Lehrbuch S. xx", "B", SOLL_B, werte["B"])
    #
    # Quelle: noch zu ergänzen
    pass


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


# --- Auflager: Konstanten ---------------------------------------------------

def test_auflager_felder_und_erklaerungen():
    # Eingabefelder wie im Datenformat (Abschnitt 8.1)
    namen = [feld["name"] for feld in auflager.EINGABEFELDER]
    assert namen == ["laenge", "lager_a", "lager_b",
                     "einzellasten", "streckenlasten"]
    for feld in auflager.EINGABEFELDER:
        assert feld["art"] in ["zahl", "liste"]
        assert feld["label"] != ""
    # Jede Erklärung hat Begriff, Text und Quelle
    assert len(auflager.ERKLAERUNGEN) >= 5
    for eintrag in auflager.ERKLAERUNGEN:
        for schluessel in ["begriff", "text", "quelle"]:
            assert eintrag[schluessel] != ""
    # Erste Zeile des Moduls
    with open(auflager.__file__, encoding="utf-8") as datei:
        assert datei.readline().strip() == "# Rechenkern M05-BD1-2627"




# ===========================================================================
# Alle Tests ausführen
# ===========================================================================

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
    test_auflager_felder_und_erklaerungen,
]


if __name__ == "__main__":
    # Jeden Test nacheinander aufrufen und den Namen ausgeben.
    # Bei einem Fehler zeigt Python die Stelle an und stoppt.
    for test in ALLE_TESTS:
        test()
        print("OK  ", test.__name__)
    print("Alle Tests bestanden:", len(ALLE_TESTS))