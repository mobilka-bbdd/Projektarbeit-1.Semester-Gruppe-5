# Fuzzing: Die Module bekommen zufälligen Unsinn und dürfen nie abstürzen.
# Erwartet wird immer ein Dictionary mit "ok" (True oder False). Aufruf:
#   python Pruefskripte/fuzz.py <Projektordner> <Anzahl>
import sys, random, math, copy, traceback
if len(sys.argv) < 3:
    sys.exit("Aufruf: python Pruefskripte/fuzz.py <Projektordner> <Anzahl> [Startwert]")
sys.path.insert(0, sys.argv[1])
from themen import auflager, schwerpunkt, reibung

zufall = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 99)
SONDER = [None, "", " ", "abc", "1e3", "−5", "1,5", "1.5", "1,234.5", "٣", "5 kN", "0x10", "nan", "inf",
          True, False, 0, -0.0, 1, -1, 1e308, -1e308, 1e-308, 5e-324, float("inf"), float("-inf"),
          float("nan"), 10**400, -10**400, [], {}, [1], {"a": 1}, (1, 2), b"1", 2 ** 63, "9" * 5000,
          "0," + "0" * 400 + "1", "\x00", "ä", "1\n", "\t2"]

def zufallswert():
    r = zufall.random()
    if r < 0.45:
        return zufall.choice(SONDER)
    if r < 0.7:
        return round(zufall.uniform(-100, 100), zufall.randint(0, 4))
    if r < 0.85:
        return str(round(zufall.uniform(-100, 100), zufall.randint(0, 4))).replace(".", zufall.choice([".", ","]))
    return zufall.choice([0, 1, 2, 6, 10, 90, 180, 360])

def mutiere(daten):
    # Kopiert ein gültiges daten-Dictionary und verändert an zufälliger Stelle
    daten = copy.deepcopy(daten)
    for _ in range(zufall.randint(1, 3)):
        ziel = daten
        pfad = []
        while isinstance(ziel, (dict, list)) and ziel:
            schluessel = zufall.choice(list(ziel.keys())) if isinstance(ziel, dict) else zufall.randrange(len(ziel))
            if zufall.random() < 0.35 or not isinstance(ziel[schluessel], (dict, list)):
                aktion = zufall.random()
                if aktion < 0.15 and isinstance(ziel, dict):
                    del ziel[schluessel]
                elif aktion < 0.25 and isinstance(ziel, dict):
                    ziel[zufall.choice(["extra", "x", "kraft", "aufgabe", "typ"])] = zufallswert()
                else:
                    ziel[schluessel] = zufallswert()
                break
            ziel = ziel[schluessel]
    return daten

GUELTIG = {
    auflager: [{"laenge": 6, "lager_a": 0, "lager_b": 6,
                "einzellasten": [{"kraft": 10, "position": 2}],
                "streckenlasten": [{"q": 5, "von": 0, "bis": 4}]},
               {"laenge": 6, "lager_a": 0, "lager_b": 6,
                "einzellasten": [{"kraft": 10, "position": 2, "winkel": 30}],
                "momente": [{"moment": 4, "position": 3}]}],
    schwerpunkt: [{"teilflaechen": [
        {"typ": "rechteck", "x": 0, "y": 0, "breite": 4, "hoehe": 2, "aussparung": False},
        {"typ": "dreieck", "x1": 0, "y1": 2, "x2": 4, "y2": 2, "x3": 2, "y3": 5, "aussparung": False},
        {"typ": "kreis", "x": 2, "y": 1, "radius": 0.5, "aussparung": True}]}],
    reibung: [{"aufgabe": "schiefe_ebene", "masse": 10, "winkel": 25, "mu0": 0.3},
              {"aufgabe": "schiefe_ebene_kraft", "masse": 10, "winkel": 25, "mu0": 0.3, "kraftrichtung": "parallel"},
              {"aufgabe": "schiefe_ebene_kraft", "masse": 10, "winkel": 25, "mu0": 0.3, "kraftrichtung": "waagerecht"},
              {"aufgabe": "seilreibung", "mu": 0.3, "umschlingung": 180, "bekannt": "S2", "kraft": 100}],
}

def pruefe_antwort(modul, daten, funktion, ergebnis):
    if not isinstance(ergebnis, (dict, list)):
        return f"{funktion}: Rückgabe {type(ergebnis)}"
    if funktion == "ergebnis":
        if not isinstance(ergebnis, dict) or ergebnis.get("ok") not in (True, False):
            return "ergebnis ohne ok"
        if ergebnis["ok"]:
            for e in ergebnis["ergebnisse"]:
                if not (isinstance(e["wert"], float) and math.isfinite(e["wert"])):
                    return f"nicht endlicher Wert {e}"
                if not e["anzeige"] or "nan" in e["anzeige"].lower() or "inf" in e["anzeige"].lower():
                    return f"Anzeige unbrauchbar {e}"
        else:
            if not ergebnis["fehler"] or any(not f["text"] for f in ergebnis["fehler"]):
                return "Fehlerliste leer oder Text leer"
    return None

def lauf(n):
    probleme = []
    for i in range(n):
        modul = zufall.choice(list(GUELTIG))
        basis = zufall.choice(GUELTIG[modul])
        daten = mutiere(basis) if zufall.random() < 0.85 else zufallswert()
        for name, f in (("eingabe", modul.pruefe_eingabe_bd1), ("ergebnis", modul.ermittle_ergebnis_bd1),
                        ("rechenweg", modul.ermittle_rechenweg_bd1)):
            try:
                erg = f(daten)
                grund = pruefe_antwort(modul, daten, name, erg)
                if name == "rechenweg" and not isinstance(erg, list):
                    grund = "Rechenweg keine Liste"
                if grund:
                    probleme.append((modul.__name__, name, grund, repr(daten)[:300]))
            except Exception as ex:
                probleme.append((modul.__name__, name, f"Ausnahme {type(ex).__name__}: {ex}", repr(daten)[:300]))
        # Konsistenz: Ergebnis ok genau dann, wenn Rechenweg nicht leer
        try:
            ok = modul.ermittle_ergebnis_bd1(daten)["ok"]
            rw = modul.ermittle_rechenweg_bd1(daten)
            if ok != bool(rw):
                probleme.append((modul.__name__, "konsistenz", f"ok={ok}, Rechenweg {len(rw)} Schritte", repr(daten)[:300]))
        except Exception:
            pass
    # Übung des Hauptthemas
    for i in range(n):
        seed = zufallswert()
        antwort = zufall.choice([zufallswert(), {"A": zufallswert(), "B": zufallswert()}, {"A": 1}, {}, None, [], "x"])
        for name, f in (("uebung", lambda: auflager.erstelle_uebung_bd1(seed)),
                        ("antwort", lambda: auflager.pruefe_antwort_bd1(seed, antwort))):
            try:
                f()
            except Exception as ex:
                # erstelle_uebung_bd1 darf bei ungültigem seed ValueError melden (Datenformat 7.1)
                if name == "uebung" and isinstance(ex, ValueError):
                    continue
                probleme.append(("auflager", name, f"Ausnahme {type(ex).__name__}: {ex}", repr((seed, antwort))[:200]))
    return probleme

if __name__ == "__main__":
    n = int(sys.argv[2])
    probleme = lauf(n)
    print("Fuzz-Läufe:", n, "· Probleme:", len(probleme))
    gesehen = set()
    for p in probleme:
        schluessel = (p[0], p[1], p[2][:60])
        if schluessel in gesehen:
            continue
        gesehen.add(schluessel)
        print(" -", *p)
        if len(gesehen) >= 15:
            break
