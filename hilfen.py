# Gemeinsame Hilfsfunktionen für alle Themenmodule (kein Themenmodul)
#
# Inhalt:
#   1. Rückgabeformate:     fehler_eintrag, fehler_antwort, ergebnis_eintrag
#   2. Zahlen einlesen:     text_zu_zahl
#   3. Seed prüfen:         pruefe_seed
#   4. Zahlen anzeigen:     formatiere_zahl, formatiere_kurz, formatiere_wert
#   5. Mini-Test:           pruefe_mini_test_antwort
#
# Die Regeln stehen im Datenformat (Notizen/Datenformat.md),
# Abschnitt 3.1 (Funktionen), 4 (Rückgabeformate) und 6 (Zahlen, Rundung).

import math
import sys
from decimal import Context, Decimal, ROUND_HALF_UP

# Alle erlaubten Ziffern. Wir prüfen mit dieser Liste selbst, weil die
# Python-Funktion isdigit() auch andere Zeichen (z. B. "²" oder arabische
# Ziffern) als Ziffer ansieht.
ZIFFERN = "0123456789"

# Größter erlaubter Seed (der kleinste ist 0)
SEED_MAX = 999999

# Lehrbuch, aus dem die Seitenangaben der Erklärungen stammen
# (Literaturverzeichnis im README). Für alle Themenmodule gemeinsam.
QUELLE_BUCH = ("Gross, Hauger, Schröder, Wall: Technische Mechanik 1, Statik, "
               "14. Aufl., Springer Vieweg, 2019")

# Aufgabensammlung zum Lehrbuch (Literaturverzeichnis im README)
QUELLE_AUFGABEN = ("Gross, Ehlers, Wriggers, Schröder, Müller: Formeln und "
                   "Aufgaben zur Technischen Mechanik 1, Statik, 13. Aufl., "
                   "Springer Vieweg, 2021")

# Meldung bei ungültigem Seed (Text aus dem Datenformat, Abschnitt 7.1)
SEED_FEHLERTEXT = "Die Aufgabe ist ungültig. Bitte eine neue Aufgabe erzeugen."


# ---------------------------------------------------------------------------
# 1. Rückgabeformate
# ---------------------------------------------------------------------------

def fehler_eintrag(feld, text):
    # Ein einzelner Fehler im Format aus Abschnitt 4.1 des Datenformats.
    # feld: Pfad der Eingabe, z. B. "einzellasten[0].kraft" (oder "daten")
    # text: ein ganzer, verständlicher deutscher Satz
    return {"feld": feld, "text": text}


def fehler_antwort(fehlerliste):
    # Packt eine Liste von Fehlern in die Antwort, die ein Modul bei
    # falscher Eingabe zurückgibt.
    return {"ok": False, "fehler": fehlerliste}


def ergebnis_eintrag(name, text, wert, einheit, stellen=None):
    # Ein Eintrag für die Liste "ergebnisse" (Abschnitt 4.2 des Datenformats).
    # "wert" bleibt ungerundet, nur "anzeige" ist gerundet.
    return {
        "name": name,
        "text": text,
        "wert": wert,
        "einheit": einheit,
        "anzeige": formatiere_wert(wert, einheit, stellen),
    }


# ---------------------------------------------------------------------------
# 2. Zahlen einlesen
# ---------------------------------------------------------------------------

def text_zu_zahl(wert, feld, name=None):
    # Wandelt einen Eingabewert (Text oder Zahl) in eine Zahl (float) um.
    #
    # wert: der Wert aus der Eingabe, z. B. "0,71", " 5 ", 5 oder 2.5
    # feld: Pfad des Feldes für die Fehlermeldung, z. B. "laenge"
    # name: lesbarer Name für den Meldungstext, z. B. "Trägerlänge"
    #       (ohne Angabe wird der Pfad verwendet)
    #
    # Rückgabe: ein Paar (zahl, fehler)
    #   - Erfolg:  (2.5, None)
    #   - Fehler:  (None, {"feld": ..., "text": ...})
    # Es wird kein Fehler "geworfen", daher braucht man beim Aufruf
    # kein try/except.
    if name is None:
        name = feld

    # Kein Wert angegeben
    if wert is None:
        return None, fehler_eintrag(feld, f"Das Feld „{name}“ ist leer.")

    # True und False zählen in Python als Zahlen (1 und 0). Das lehnen wir ab.
    if isinstance(wert, bool):
        return None, _keine_zahl(feld, name)

    # Echte Python-Zahlen (int oder float) müssen nur noch geprüft werden
    if isinstance(wert, (int, float)):
        return _endlich_pruefen(wert, feld, name)

    # Text aus dem Formular
    if isinstance(wert, str):
        return _text_lesen(wert, feld, name)

    # Alles andere (Liste, Dictionary, ...) ist keine Zahl
    return None, _keine_zahl(feld, name)


def _keine_zahl(feld, name, einheit_hinweis=False):
    # Fehler "keine gültige Zahl" mit einem Beispiel zur Hilfe.
    # Mit einheit_hinweis=True steht zusätzlich der Satz, dass die Einheit
    # schon neben dem Feld steht (für Eingaben wie "5 kN").
    text = (f"Der Wert für „{name}“ ist keine gültige Zahl. "
            "Erlaubt sind Ziffern mit höchstens einem Komma oder Punkt, "
            "zum Beispiel 0,71.")
    if einheit_hinweis:
        text += (" Die Einheit steht bereits neben dem Feld "
                 "und muss nicht eingegeben werden.")
    return fehler_eintrag(feld, text)


def _endlich_pruefen(zahl, feld, name):
    # Prüft, ob die Zahl endlich ist (nicht NaN, nicht unendlich).
    # Sehr große int-Werte vergleichen wir vorher, weil float() sie
    # sonst nicht umwandeln könnte.
    if isinstance(zahl, int) and abs(zahl) > sys.float_info.max:
        return None, fehler_eintrag(
            feld, f"Der Wert für „{name}“ ist keine endliche Zahl.")

    zahl = float(zahl)
    if not math.isfinite(zahl):
        return None, fehler_eintrag(
            feld, f"Der Wert für „{name}“ ist keine endliche Zahl.")
    return zahl, None


def _sieht_nach_einheit_aus(text):
    # Prüft, ob der Text wie eine Zahl mit angehängter Einheit aussieht,
    # z. B. "5 kN", "2,5m" oder "25°": vorne eine Ziffer, danach Buchstaben
    # (oder ° bzw. %) und keine Ziffer mehr nach dem ersten solchen Zeichen.
    # Kein Treffer: "abc" (beginnt nicht mit Ziffer), "1 000" (keine
    # Buchstaben) und "1e3" (Ziffer nach dem Buchstaben).
    hat_einheit = False
    # Zeichen für Zeichen: Buchstaben, ° oder % gelten als Einheit
    for zeichen in text:
        if zeichen.isalpha() or zeichen in "°%":
            hat_einheit = True
        elif zeichen in ZIFFERN and hat_einheit:
            return False
    return hat_einheit and text[0] in ZIFFERN


def _text_lesen(text, feld, name):
    # Liest einen Eingabetext wie "0,71" oder "-2" und prüft das Format
    # Schritt für Schritt, bevor float() benutzt wird.

    # Leerzeichen am Rand entfernen
    text = text.strip()
    if text == "":
        return None, fehler_eintrag(feld, f"Das Feld „{name}“ ist leer.")

    # Vorzeichen abtrennen (ein einzelnes + oder - am Anfang ist erlaubt)
    vorzeichen = ""
    if text[0] in "+-":
        if text[0] == "-":
            vorzeichen = "-"
        text = text[1:]

    # Jedes Zeichen prüfen: erlaubt sind nur Ziffern, Komma und Punkt.
    # Damit sind auch "1e3", "1_000", "5 kN" und innere Leerzeichen draußen.
    anzahl_ziffern = 0
    anzahl_trenner = 0
    # Ziffern und Trennzeichen zählen, andere Zeichen abweisen
    for zeichen in text:
        if zeichen in ZIFFERN:
            anzahl_ziffern += 1
        elif zeichen in ",.":
            anzahl_trenner += 1
        elif zeichen == "−":
            # Typografisches Minus (U+2212), z. B. aus einem PDF kopiert
            meldung = (f"Der Wert für „{name}“ enthält ein typografisches "
                       "Minuszeichen (−). Bitte das gewöhnliche "
                       "Minuszeichen (-) verwenden.")
            return None, fehler_eintrag(feld, meldung)
        else:
            hinweis = _sieht_nach_einheit_aus(text)
            return None, _keine_zahl(feld, name, einheit_hinweis=hinweis)

    # Ohne eine einzige Ziffer ist es keine Zahl (z. B. "-", "," oder ".")
    if anzahl_ziffern == 0:
        return None, _keine_zahl(feld, name)

    # Mehr als ein Trennzeichen ist ungültig (z. B. "1.234,5" oder "1,2,3").
    # Tausendertrennzeichen gibt es nicht.
    if anzahl_trenner > 1:
        meldung = (f"Der Wert für „{name}“ enthält mehrere "
                   "Dezimaltrennzeichen. Bitte nur ein Komma oder einen "
                   "Punkt verwenden (keine Tausendertrennzeichen).")
        return None, fehler_eintrag(feld, meldung)

    # Genau ein Trennzeichen: davor und danach muss eine Ziffer stehen
    if anzahl_trenner == 1:
        text = text.replace(",", ".")      # Komma wird zum Punkt
        vorne, hinten = text.split(".")
        if vorne == "" or hinten == "":
            meldung = (f"Der Wert für „{name}“ ist ungültig. Vor und nach "
                       "dem Dezimaltrennzeichen muss eine Ziffer stehen "
                       "(z. B. 0,5 statt ,5 und 5 statt 5,). "
                       "Ein Punkt ist ebenfalls erlaubt.")
            return None, fehler_eintrag(feld, meldung)

    # Jetzt ist das Format sicher in Ordnung, float() kann umwandeln
    zahl = float(vorzeichen + text)
    return _endlich_pruefen(zahl, feld, name)


# ---------------------------------------------------------------------------
# 3. Seed prüfen
# ---------------------------------------------------------------------------

def pruefe_seed(wert, text_erlaubt=False):
    # Prüft den Seed einer Übungsaufgabe (Datenformat, Abschnitt 7.1).
    # Gültig ist eine ganze Zahl von 0 bis 999999 (kein bool).
    #
    # text_erlaubt=True: Der Wert darf auch ein Text aus den Ziffern 0 bis 9
    #                    sein, z. B. "4711" (so kommt er aus dem Formular).
    #
    # Rückgabe: ein Paar (seed, fehler)
    #   - Erfolg:  (4711, None)
    #   - Fehler:  (None, {"feld": "seed", "text": ...})
    ungueltig = (None, fehler_eintrag("seed", SEED_FEHLERTEXT))

    # Fall 1: Text (nur erlaubt, wenn text_erlaubt=True)
    if isinstance(wert, str):
        if not text_erlaubt or wert == "":
            return ungueltig
        # Alle Zeichen müssen Ziffern sein
        for zeichen in wert:
            if zeichen not in ZIFFERN:
                return ungueltig
        # Führende Nullen weglassen. Dann darf der Rest höchstens 6 Ziffern
        # haben; so wird int() nie mit einer riesigen Zahl aufgerufen.
        ohne_nullen = wert.lstrip("0")
        if len(ohne_nullen) > len(str(SEED_MAX)):
            return ungueltig
        if ohne_nullen == "":
            return 0, None
        return int(ohne_nullen), None

    # Fall 2: bool und alle anderen Typen (float, None, ...) sind ungültig
    if isinstance(wert, bool) or not isinstance(wert, int):
        return ungueltig

    # Fall 3: echte ganze Zahl, Bereich prüfen
    if wert < 0 or wert > SEED_MAX:
        return ungueltig
    return wert, None


# ---------------------------------------------------------------------------
# 4. Zahlen anzeigen
# ---------------------------------------------------------------------------

def _runde_text(wert, stellen):
    # Rundet kaufmännisch (Halbwerte vom Betrag weg: 0,125 -> 0,13) und gibt
    # die Zahl als Text mit Punkt zurück, z. B. "0.13".
    #
    # Warum nicht einfach f"{wert:.2f}"? Das rundet 0.125 auf "0.12"
    # (Python rundet exakte Halbwerte zur geraden Ziffer). Mit Decimal und
    # ROUND_HALF_UP bekommt man das gewohnte Ergebnis eines Taschenrechners.
    # repr(wert) ist die kürzeste Schreibweise des Wertes (2.675 -> "2.675").

    # Nicht endliche Werte sollten nie ankommen; falls doch, kein Absturz
    if isinstance(wert, float) and not math.isfinite(wert):
        return "–"

    # Genug Stellen, damit auch sehr große Werte (bis 1e308) passen
    kontext = Context(prec=400)
    schritt = Decimal(10) ** -stellen            # z. B. 0.01 bei 2 Stellen
    gerundet = Decimal(repr(wert)).quantize(
        schritt, rounding=ROUND_HALF_UP, context=kontext)
    text = format(gerundet, "f")

    # Ein gerundetes "-0.00" soll als "0.00" erscheinen
    if text.startswith("-") and float(text) == 0:
        text = text[1:]
    return text


def formatiere_zahl(wert, stellen=2):
    # Rundet auf eine feste Zahl von Nachkommastellen und schreibt mit
    # Dezimalkomma, z. B. 3.33333 -> "3,33". Es gibt kein Tausendertrennzeichen.
    return _runde_text(wert, stellen).replace(".", ",")


def formatiere_kurz(wert, max_stellen=4):
    # Für den Rechenweg ("einsetzen"): höchstens max_stellen Nachkommastellen,
    # überflüssige Nullen am Ende fallen weg.
    # Beispiele: 6.0 -> "6", 2.5 -> "2,5", 3.33333 -> "3,3333"
    text = _runde_text(wert, max_stellen)

    # Nullen und ein übrig gebliebenes Punkt-Zeichen am Ende entfernen
    if "." in text:
        text = text.rstrip("0").rstrip(".")

    return text.replace(".", ",")


def formatiere_wert(wert, einheit="", stellen=None):
    # Zahl mit Einheit für die Anzeige, z. B. "3,33 kN" oder "25,0°".
    # Ohne Angabe von "stellen": Winkel (°) mit einer, alles andere mit
    # zwei Nachkommastellen.
    if stellen is None:
        if einheit == "°":
            stellen = 1
        else:
            stellen = 2

    text = formatiere_zahl(wert, stellen)

    if einheit == "":
        return text                    # dimensionslos: nur die Zahl
    if einheit == "°":
        return text + "°"              # Gradzeichen ohne Leerzeichen
    return text + " " + einheit


# ---------------------------------------------------------------------------
# 5. Mini-Test (Theorie-Bereich)
# ---------------------------------------------------------------------------

# Anzahl der Antwortmöglichkeiten je Frage (eine richtig, zwei falsch)
MINI_TEST_OPTIONEN = 3


def pruefe_mini_test_antwort(mini_test, frage_nr, option_nr):
    # Prüft die gewählte Antwort zu einer Frage des Mini-Tests eines Moduls.
    #
    # mini_test: die Liste MINI_TEST des Moduls
    # frage_nr:  Nummer der Frage, 1 bis Anzahl der Fragen (ganze Zahl)
    # option_nr: Nummer der gewählten Antwort, 1 bis 3 (ganze Zahl)
    #
    # Rückgabe bei gültiger Eingabe:
    #   {"ok": True, "richtig": True/False, "richtige_option": Nummer,
    #    "begruendung": Text zur gewählten Antwort,
    #    "begruendung_richtig": Text zur richtigen Antwort}
    # Sonst die Fehlerantwort (fehler_antwort) mit einer verständlichen Meldung.
    # Die Nummern zählen ab 1, damit sie zur Anzeige passen. Die Oberfläche
    # darf die Antworten mischen, wenn sie die Nummern der Daten zurückgibt.

    # Die Nummern müssen ganze Zahlen sein (bool zählt in Python auch als int)
    if (not isinstance(frage_nr, int) or isinstance(frage_nr, bool)
            or frage_nr < 1 or frage_nr > len(mini_test)):
        text = "Die Frage gibt es nicht. Erlaubt sind die Nummern 1 bis " \
               + str(len(mini_test)) + "."
        return fehler_antwort([fehler_eintrag("frage_nr", text)])
    if (not isinstance(option_nr, int) or isinstance(option_nr, bool)
            or option_nr < 1 or option_nr > MINI_TEST_OPTIONEN):
        text = "Die Antwort gibt es nicht. Erlaubt sind die Nummern 1 bis " \
               + str(MINI_TEST_OPTIONEN) + "."
        return fehler_antwort([fehler_eintrag("option_nr", text)])

    frage = mini_test[frage_nr - 1]
    richtige_option = frage["richtig"] + 1
    return {
        "ok": True,
        "richtig": option_nr == richtige_option,
        "richtige_option": richtige_option,
        "begruendung": frage["begruendungen"][option_nr - 1],
        "begruendung_richtig": frage["begruendungen"][frage["richtig"]],
    }
