# Rechenkern M05-BD1-2627
#
# Thema 7: Haftung und Reibung
#
# Zwei Teilaufgaben (Datenformat, Abschnitt 7.3):
#   - schiefe_ebene: Haftet oder gleitet ein Körper? Grenzwinkel der Haftung.
#   - seilreibung:   Seilkräfte nach Euler-Eytelwein, S1 = S2 · e^(μ · α)
# Kräfte in N, Winkel in °, Masse in kg, g = 9,81 m/s².
#
# Aufbau dieser Datei:
#   1. Konstanten
#   2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
#   3. Klassen für die beiden Aufgaben (SchiefeEbene, Seil)
#   4. Eingabeprüfung: pruefe_eingabe_bd1
#   5. Berechnung:     ermittle_ergebnis_bd1
#   6. Rechenweg:      ermittle_rechenweg_bd1
#
# Für dieses Thema gibt es keine Skizze im Modul und keinen Übungsmodus.
# Hilfsfunktionen für Zahlen und Rückgabeformate stehen in hilfen.py.

import math

from hilfen import (
    ergebnis_eintrag,
    fehler_antwort,
    fehler_eintrag,
    formatiere_kurz,
    formatiere_wert,
    formatiere_zahl,
    text_zu_zahl,
)


# ---------------------------------------------------------------------------
# 1. Konstanten
# ---------------------------------------------------------------------------

# Beschreibung der Eingabefelder (Datenformat, Abschnitt 8.3).
# Die Oberfläche baut daraus das Formular.
EINGABEFELDER = [
    {"name": "aufgabe", "label": "Aufgabe", "art": "auswahl", "optionen": [
        {"wert": "schiefe_ebene", "text": "Schiefe Ebene"},
        {"wert": "seilreibung", "text": "Seilreibung"}]},
    {"name": "masse", "label": "Masse", "art": "zahl", "einheit": "kg",
     "gilt_fuer": {"aufgabe": "schiefe_ebene"}},
    {"name": "winkel", "label": "Neigungswinkel", "art": "zahl", "einheit": "°",
     "gilt_fuer": {"aufgabe": "schiefe_ebene"}},
    {"name": "mu0", "label": "Haftreibungskoeffizient", "art": "zahl",
     "gilt_fuer": {"aufgabe": "schiefe_ebene"}},
    {"name": "mu", "label": "Haftreibungskoeffizient", "art": "zahl",
     "gilt_fuer": {"aufgabe": "seilreibung"}},
    {"name": "umschlingung", "label": "Umschlingungswinkel", "art": "zahl",
     "einheit": "°", "gilt_fuer": {"aufgabe": "seilreibung"}},
    {"name": "bekannt", "label": "Bekannte Seilkraft", "art": "auswahl",
     "gilt_fuer": {"aufgabe": "seilreibung"}, "optionen": [
         {"wert": "S1", "text": "S1 (größere Kraft)"},
         {"wert": "S2", "text": "S2 (kleinere Kraft)"}]},
    {"name": "kraft", "label": "Bekannte Kraft", "art": "zahl", "einheit": "N",
     "gilt_fuer": {"aufgabe": "seilreibung"}},
]

# Erdbeschleunigung in m/s²
G_ERDE = 9.81

# Zahlenfelder je Aufgabe: (Feldname, Bezeichnung für die Fehlermeldung)
ZAHLENFELDER = {
    "schiefe_ebene": [("masse", "Masse"), ("winkel", "Neigungswinkel"),
                      ("mu0", "Haftreibungskoeffizient")],
    "seilreibung": [("mu", "Haftreibungskoeffizient"),
                    ("umschlingung", "Umschlingungswinkel"),
                    ("kraft", "Bekannte Kraft")],
}

# Anzeigenamen der Aufgaben im Dativ (für Meldungen "passt nicht zu ...")
AUFGABEN_NAMEN = {"schiefe_ebene": "der schiefen Ebene",
                  "seilreibung": "der Seilreibung"}

# Grenzfall der Haftung: Hangabtriebskraft und größte Haftkraft gelten als
# gleich, wenn math.isclose sie mit diesen Toleranzen als gleich ansieht
# (Datenformat, Abschnitt 7.3).
GRENZFALL_REL_TOL = 1e-9
GRENZFALL_ABS_TOL = 1e-9


# ---------------------------------------------------------------------------
# 2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
# ---------------------------------------------------------------------------

def berechne_gewichtskraft(masse):
    # Gewichtskraft: G = m · g   (in N)
    return masse * G_ERDE


def berechne_normalkraft(masse, winkel):
    # Normalkraft auf der schiefen Ebene: F_N = m · g · cos(α)
    # Bei genau 90° ist sie 0 (cos(90°) ergibt sonst einen Rechenrest).
    if winkel == 90:
        return 0.0
    return masse * G_ERDE * math.cos(math.radians(winkel))


def berechne_hangabtriebskraft(masse, winkel):
    # Kraft entlang der Ebene: F_H = m · g · sin(α)
    return masse * G_ERDE * math.sin(math.radians(winkel))


def berechne_haftkraft_max(mu0, normalkraft):
    # Größtmögliche Haftkraft: F_H,max = μ0 · F_N
    return mu0 * normalkraft


def berechne_grenzwinkel(mu0):
    # Grenzwinkel der Haftung: α_G = arctan(μ0), Ausgabe in Grad
    return math.degrees(math.atan(mu0))


def ist_grenzfall(hangabtriebskraft, haftkraft_max):
    # Grenzfall: beide Kräfte sind (im Rahmen der Toleranz) gleich groß
    return math.isclose(hangabtriebskraft, haftkraft_max,
                        rel_tol=GRENZFALL_REL_TOL, abs_tol=GRENZFALL_ABS_TOL)


def ist_kraftfrei(hangabtriebskraft, haftkraft_max):
    # Sonderfall: Beide Kräfte sind null (z. B. 0° und μ0 = 0). Dann wirkt
    # keine Kraft parallel zur Ebene, "haften" oder "gleiten" ist sinnlos.
    return (abs(hangabtriebskraft) <= GRENZFALL_ABS_TOL
            and abs(haftkraft_max) <= GRENZFALL_ABS_TOL)


def berechne_status(hangabtriebskraft, haftkraft_max):
    # Rückgabe: (status, grenzfall)
    #   Sind beide Kräfte null, gilt "keine_kraft" mit grenzfall = False.
    #   Im Grenzfall gilt "haftet" mit grenzfall = True.
    #   Sonst haftet der Körper, wenn die Hangabtriebskraft kleiner ist als
    #   die größtmögliche Haftkraft, und er gleitet, wenn sie größer ist.
    if ist_kraftfrei(hangabtriebskraft, haftkraft_max):
        return "keine_kraft", False
    if ist_grenzfall(hangabtriebskraft, haftkraft_max):
        return "haftet", True
    if hangabtriebskraft < haftkraft_max:
        return "haftet", False
    return "gleitet", False


def berechne_bogenmass(winkel_grad):
    # Umschlingungswinkel im Bogenmaß: α = φ · π / 180
    return math.radians(winkel_grad)


def berechne_seilfaktor(mu, alpha_rad):
    # Seilreibungsfaktor: e^(μ · α). Bei Überlauf kommt unendlich zurück;
    # das wird später als Fehler gemeldet.
    try:
        return math.exp(mu * alpha_rad)
    except OverflowError:
        return math.inf


def berechne_s1(s2, faktor):
    # Größere Seilkraft: S1 = S2 · e^(μ · α)
    return s2 * faktor


def berechne_s2(s1, faktor):
    # Kleinere Seilkraft: S2 = S1 / e^(μ · α)
    return s1 / faktor


# ---------------------------------------------------------------------------
# 3. Klassen für die beiden Aufgaben
# ---------------------------------------------------------------------------

class SchiefeEbene:
    # Körper auf einer schiefen Ebene (nur Gewicht, Normalkraft, Reibung)

    def __init__(self, masse, winkel, mu0):
        self.masse = masse      # in kg
        self.winkel = winkel    # in °
        self.mu0 = mu0          # ohne Einheit

    def gewichtskraft(self):
        # Gewichtskraft in N
        return berechne_gewichtskraft(self.masse)

    def normalkraft(self):
        # Normalkraft in N (Komponente senkrecht zur Ebene)
        return berechne_normalkraft(self.masse, self.winkel)

    def hangabtriebskraft(self):
        # Hangabtriebskraft in N (Komponente entlang der Ebene)
        return berechne_hangabtriebskraft(self.masse, self.winkel)

    def haftkraft_max(self):
        # Größtmögliche Haftkraft in N
        return berechne_haftkraft_max(self.mu0, self.normalkraft())

    def grenzwinkel(self):
        # Grenzwinkel der Haftung in °
        return berechne_grenzwinkel(self.mu0)

    def status(self):
        # Rückgabe: (status, grenzfall)
        return berechne_status(self.hangabtriebskraft(), self.haftkraft_max())


class Seil:
    # Seil über einer rauen Fläche (Euler-Eytelwein). S1 ist die größere
    # Seite, S2 die kleinere. "bekannt" nennt die gegebene Kraft.

    def __init__(self, mu, umschlingung, bekannt, kraft):
        self.mu = mu                      # ohne Einheit
        self.umschlingung = umschlingung  # in °
        self.bekannt = bekannt            # "S1" oder "S2"
        self.kraft = kraft                # in N

    def alpha_rad(self):
        # Umschlingungswinkel im Bogenmaß (rad)
        return berechne_bogenmass(self.umschlingung)

    def faktor(self):
        # Seilfaktor e^(μ · α), ohne Einheit
        return berechne_seilfaktor(self.mu, self.alpha_rad())

    def kraefte(self):
        # Rückgabe: (S1, S2); die bekannte Kraft ist unverändert enthalten
        faktor = self.faktor()
        if self.bekannt == "S2":
            return berechne_s1(self.kraft, faktor), self.kraft
        return self.kraft, berechne_s2(self.kraft, faktor)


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

    # Die Aufgabe entscheidet, welche Felder gelten
    aufgabe = daten.get("aufgabe")
    if aufgabe is None:
        return fehler_antwort([fehler_eintrag(
            "aufgabe", "Es fehlt die Auswahl der Aufgabe.")])
    if not isinstance(aufgabe, str) or aufgabe not in ZAHLENFELDER:
        return fehler_antwort([fehler_eintrag(
            "aufgabe", "Die Aufgabe ist unbekannt. Erlaubt sind "
                       "Schiefe Ebene und Seilreibung.")])

    fehlerliste = []

    # Unbekannte Schlüssel ablehnen (auch Felder der anderen Aufgabe)
    erlaubt = ["aufgabe"]
    # Erlaubte Feldnamen dieser Aufgabe sammeln
    for feldname, bezeichnung in ZAHLENFELDER[aufgabe]:
        erlaubt.append(feldname)
    if aufgabe == "seilreibung":
        erlaubt.append("bekannt")
    # Unbekannte oder fremde Angaben melden
    for name in daten:
        if name not in erlaubt:
            fehlerliste.append(fehler_eintrag(
                str(name), f"Die Angabe „{name}“ passt nicht zu "
                           f"{AUFGABEN_NAMEN[aufgabe]}."))

    # Zahlen einlesen
    werte = {"aufgabe": aufgabe}
    # Jede Zahl einlesen und prüfen
    for feldname, bezeichnung in ZAHLENFELDER[aufgabe]:
        zahl, fehler = text_zu_zahl(daten.get(feldname), feldname, bezeichnung)
        if fehler is not None:
            fehlerliste.append(fehler)
        else:
            werte[feldname] = zahl

    # Welche Seilkraft ist bekannt?
    if aufgabe == "seilreibung":
        bekannt = daten.get("bekannt")
        if bekannt is None:
            fehlerliste.append(fehler_eintrag(
                "bekannt", "Es fehlt die Angabe, ob S1 oder S2 bekannt ist."))
        elif not isinstance(bekannt, str) or bekannt not in ("S1", "S2"):
            fehlerliste.append(fehler_eintrag(
                "bekannt", "Die bekannte Seilkraft muss S1 oder S2 sein."))
        else:
            werte["bekannt"] = bekannt

    # Wertebereiche (nur für Zahlen, die gelesen werden konnten)
    if aufgabe == "schiefe_ebene":
        _pruefe_bereiche_schiefe_ebene(werte, fehlerliste)
    else:
        _pruefe_bereiche_seilreibung(werte, fehlerliste)

    # Bei Fehlern gibt es nur die Fehlermeldungen, keine Teilergebnisse
    if len(fehlerliste) > 0:
        return fehler_antwort(fehlerliste)
    return {"ok": True, "daten": werte}


def _pruefe_bereiche_schiefe_ebene(werte, fehlerliste):
    # masse > 0, 0 <= winkel <= 90, mu0 >= 0
    if "masse" in werte and werte["masse"] <= 0:
        fehlerliste.append(fehler_eintrag(
            "masse", "Die Masse muss größer als 0 sein."))
    if "winkel" in werte and not (0 <= werte["winkel"] <= 90):
        fehlerliste.append(fehler_eintrag(
            "winkel", "Der Neigungswinkel muss zwischen 0° und 90° liegen."))
    if "mu0" in werte and werte["mu0"] < 0:
        fehlerliste.append(fehler_eintrag(
            "mu0", "Der Haftreibungskoeffizient darf nicht negativ sein."))


def _pruefe_bereiche_seilreibung(werte, fehlerliste):
    # mu >= 0, umschlingung >= 0, kraft > 0
    if "mu" in werte and werte["mu"] < 0:
        fehlerliste.append(fehler_eintrag(
            "mu", "Der Haftreibungskoeffizient darf nicht negativ sein."))
    if "umschlingung" in werte and werte["umschlingung"] < 0:
        fehlerliste.append(fehler_eintrag(
            "umschlingung", "Der Umschlingungswinkel darf nicht negativ sein."))
    if "kraft" in werte and werte["kraft"] <= 0:
        fehlerliste.append(fehler_eintrag(
            "kraft", "Die bekannte Seilkraft muss größer als 0 sein."))


# ---------------------------------------------------------------------------
# 5. Berechnung
# ---------------------------------------------------------------------------

def _zu_gross_fehler():
    # Fehlerantwort, wenn ein Ergebnis nicht darstellbar ist
    return fehler_antwort([fehler_eintrag(
        "daten", "Das Ergebnis ist zu groß oder zu klein, um es darzustellen. "
                 "Bitte andere Werte eingeben.")])


def _berechne(daten):
    # Führt die ganze Rechnung mit geprüften Daten aus. Ergebnis und
    # Rechenweg verwenden beide diese Funktion, damit die Formeln nur
    # einmal im Code stehen. Rückgabe: Dictionary mit allen Werten.
    if daten["aufgabe"] == "schiefe_ebene":
        ebene = SchiefeEbene(daten["masse"], daten["winkel"], daten["mu0"])
        status, grenzfall = ebene.status()
        return {
            "daten": daten,
            "aufgabe": "schiefe_ebene",
            "objekt": ebene,
            "gewichtskraft": ebene.gewichtskraft(),
            "normalkraft": ebene.normalkraft(),
            "hangabtriebskraft": ebene.hangabtriebskraft(),
            "haftkraft_max": ebene.haftkraft_max(),
            "grenzwinkel": ebene.grenzwinkel(),
            "status": status,
            "grenzfall": grenzfall,
        }

    seil = Seil(daten["mu"], daten["umschlingung"], daten["bekannt"],
                daten["kraft"])
    s1, s2 = seil.kraefte()
    return {
        "daten": daten,
        "aufgabe": "seilreibung",
        "objekt": seil,
        "alpha_rad": seil.alpha_rad(),
        "faktor": seil.faktor(),
        "S1": s1,
        "S2": s2,
    }


def _rechne(daten):
    # Prüft die Eingaben und berechnet alles.
    # Rückgabe: (rechnung, None) bei Erfolg, (None, fehlerantwort) bei Fehlern.
    pruefung = pruefe_eingabe_bd1(daten)
    if not pruefung["ok"]:
        return None, pruefung

    rechnung = _berechne(pruefung["daten"])

    # Alle Werte müssen endliche Zahlen sein (Überlauf bei extremen Eingaben).
    if rechnung["aufgabe"] == "schiefe_ebene":
        zu_pruefen = [rechnung["gewichtskraft"], rechnung["normalkraft"],
                      rechnung["hangabtriebskraft"], rechnung["haftkraft_max"],
                      rechnung["grenzwinkel"]]
        # Jeder berechnete Wert muss endlich sein
        for wert in zu_pruefen:
            if not math.isfinite(wert):
                return None, _zu_gross_fehler()
    else:
        # Beide Seilkräfte müssen endlich und größer als 0 sein. Ein sehr
        # großer Faktor kann die kleinere Kraft auf 0 abrunden.
        zu_pruefen = [rechnung["alpha_rad"], rechnung["faktor"],
                      rechnung["S1"], rechnung["S2"]]
        # Jeder berechnete Wert muss endlich sein
        for wert in zu_pruefen:
            if not math.isfinite(wert):
                return None, _zu_gross_fehler()
        if rechnung["S1"] <= 0 or rechnung["S2"] <= 0:
            return None, _zu_gross_fehler()
    return rechnung, None


def _fazit_text(status, grenzfall):
    # Hauptaussage der schiefen Ebene
    if status == "keine_kraft":
        return "Es wirken keine Kräfte parallel zur Ebene."
    if grenzfall:
        return "Der Körper befindet sich im Grenzfall der Haftung."
    if status == "haftet":
        return "Der Körper haftet."
    return "Der Körper gleitet."


def ermittle_ergebnis_bd1(daten):
    # Prüft die Eingaben und berechnet die Ergebnisse der gewählten Aufgabe.
    # Rückgabeformat: siehe Datenformat, Abschnitt 4.2 und 7.3.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return fehler

    if rechnung["aufgabe"] == "schiefe_ebene":
        ergebnisse = [
            ergebnis_eintrag("normalkraft", "Normalkraft F_N",
                             rechnung["normalkraft"], "N"),
            ergebnis_eintrag("hangabtriebskraft", "Hangabtriebskraft F_H",
                             rechnung["hangabtriebskraft"], "N"),
            ergebnis_eintrag("haftkraft_max", "Größtmögliche Haftkraft F_H,max",
                             rechnung["haftkraft_max"], "N"),
            ergebnis_eintrag("grenzwinkel", "Grenzwinkel α_G",
                             rechnung["grenzwinkel"], "°", stellen=1),
        ]
        return {
            "ok": True,
            "daten": rechnung["daten"],
            "fazit": _fazit_text(rechnung["status"], rechnung["grenzfall"]),
            "ergebnisse": ergebnisse,
            "extra": {"status": rechnung["status"],
                      "grenzfall": rechnung["grenzfall"]},
            "hinweise": [],
        }

    ergebnisse = [
        ergebnis_eintrag("S1", "Seilkraft S1 (größere Kraft)",
                         rechnung["S1"], "N"),
        ergebnis_eintrag("S2", "Seilkraft S2 (kleinere Kraft)",
                         rechnung["S2"], "N"),
    ]
    return {
        "ok": True,
        "daten": rechnung["daten"],
        "ergebnisse": ergebnisse,
        "extra": {"faktor": rechnung["faktor"],
                  "alpha_rad": rechnung["alpha_rad"]},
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
    # Zahl mit Einheit für "einsetzen", z. B. 50 -> "50 kg"
    # Der Winkel steht ohne Leerzeichen ("25°"), alle anderen mit Leerzeichen.
    if einheit == "°":
        return formatiere_kurz(wert) + "°"
    return formatiere_kurz(wert) + " " + einheit


def _vergleich_text(links, rechts, zeichen, einheit):
    # Zwei Kräfte mit Vergleichszeichen, z. B. "207,29 N > 177,82 N".
    # Sind beide Zahlen gerundet gleich, obwohl sie sich unterscheiden
    # (und es kein Grenzfall ist), werden mehr Nachkommastellen gezeigt,
    # damit das Zeichen nicht widersprüchlich aussieht.
    stellen = 2
    # Nachkommastellen erhöhen, bis die beiden Zahlen unterscheidbar sind
    while stellen < 8:
        a = formatiere_zahl(links, stellen)
        b = formatiere_zahl(rechts, stellen)
        if a != b or zeichen == "=":
            break
        stellen += 1
    return f"{formatiere_wert(links, einheit, stellen)} {zeichen} " \
           f"{formatiere_wert(rechts, einheit, stellen)}"


def _rechenweg_schiefe_ebene(rechnung):
    # Schritte für die schiefe Ebene
    daten = rechnung["daten"]
    masse = daten["masse"]
    winkel = daten["winkel"]
    mu0 = daten["mu0"]
    gewicht = rechnung["gewichtskraft"]
    f_n = rechnung["normalkraft"]
    f_h = rechnung["hangabtriebskraft"]
    f_max = rechnung["haftkraft_max"]

    schritte = []

    schritte.append(_schritt(
        titel="Gewichtskraft",
        text="Das Gewicht wirkt senkrecht nach unten (g = 9,81 m/s²).",
        formel="G = m · g",
        einsetzen=f"G = {_wert_text(masse, 'kg')} · 9,81 m/s²",
        ergebnis=f"G = {formatiere_wert(gewicht, 'N')}"))

    # Bei genau 90° ist cos(90°) = 0 exakt gesetzt
    schritte.append(_schritt(
        titel="Normalkraft",
        text="Die Normalkraft ist die Komponente des Gewichts senkrecht "
             "zur Ebene.",
        formel="F_N = G · cos(α)",
        einsetzen=f"F_N = {formatiere_wert(gewicht, 'N')} · "
                  f"cos({_wert_text(winkel, '°')})",
        ergebnis=f"F_N = {formatiere_wert(f_n, 'N')}"))

    schritte.append(_schritt(
        titel="Hangabtriebskraft",
        text="Die Hangabtriebskraft ist die Komponente des Gewichts "
             "entlang der Ebene.",
        formel="F_H = G · sin(α)",
        einsetzen=f"F_H = {formatiere_wert(gewicht, 'N')} · "
                  f"sin({_wert_text(winkel, '°')})",
        ergebnis=f"F_H = {formatiere_wert(f_h, 'N')}"))

    schritte.append(_schritt(
        titel="Größtmögliche Haftkraft",
        formel="F_H,max = μ0 · F_N",
        einsetzen=f"F_H,max = {formatiere_kurz(mu0)} · "
                  f"{formatiere_wert(f_n, 'N')}",
        ergebnis=f"F_H,max = {formatiere_wert(f_max, 'N')}"))

    # Vergleich: Zeichen passt zum Status
    if rechnung["status"] == "keine_kraft":
        zeichen = "="
        aussage = "Beide Kräfte sind null: Es wirken keine Kräfte " \
                  "parallel zur Ebene."
    elif rechnung["grenzfall"]:
        zeichen = "="
        aussage = "Die Kräfte sind gleich groß: Grenzfall der Haftung."
    elif rechnung["status"] == "haftet":
        zeichen = "<"
        aussage = "Die Hangabtriebskraft ist kleiner als die größtmögliche " \
                  "Haftkraft: Der Körper haftet."
    else:
        zeichen = ">"
        aussage = "Die Hangabtriebskraft ist größer als die größtmögliche " \
                  "Haftkraft: Der Körper gleitet."
    schritte.append(_schritt(
        titel="Haften oder Gleiten",
        text=aussage,
        formel="F_H < F_H,max: haftet;  F_H > F_H,max: gleitet",
        einsetzen=_vergleich_text(f_h, f_max, zeichen, "N"),
        ergebnis=_fazit_text(rechnung["status"], rechnung["grenzfall"])))

    schritte.append(_schritt(
        titel="Grenzwinkel",
        text="Bis zu diesem Neigungswinkel haftet der Körper.",
        formel="α_G = arctan(μ0)",
        einsetzen=f"α_G = arctan({formatiere_kurz(mu0)})",
        ergebnis=f"α_G = {formatiere_wert(rechnung['grenzwinkel'], '°', 1)}"))
    return schritte


def _rechenweg_seilreibung(rechnung):
    # Schritte für die Seilreibung
    daten = rechnung["daten"]
    mu = daten["mu"]
    umschlingung = daten["umschlingung"]
    kraft = daten["kraft"]
    bekannt = daten["bekannt"]
    alpha = rechnung["alpha_rad"]
    faktor = rechnung["faktor"]

    schritte = []

    schritte.append(_schritt(
        titel="Umschlingungswinkel im Bogenmaß",
        formel="α = φ · π / 180°",
        einsetzen=f"α = {_wert_text(umschlingung, '°')} · π / 180°",
        ergebnis=f"α = {formatiere_zahl(alpha, 4)} rad"))

    schritte.append(_schritt(
        titel="Seilreibungsfaktor",
        text="Euler-Eytelwein: Das Verhältnis der Seilkräfte hängt nur "
             "von μ und α ab.",
        formel="e^(μ · α)",
        einsetzen=f"e^({formatiere_kurz(mu)} · {formatiere_zahl(alpha, 4)})",
        ergebnis=f"e^(μ · α) = {formatiere_zahl(faktor, 4)}"))

    if bekannt == "S2":
        schritte.append(_schritt(
            titel="Seilkraft S1",
            text="S2 ist gegeben. S1 ist die größere Kraft, sie wird mit "
                 "dem Faktor multipliziert.",
            formel="S1 = S2 · e^(μ · α)",
            einsetzen=f"S1 = {_wert_text(kraft, 'N')} · "
                      f"{formatiere_zahl(faktor, 4)}",
            ergebnis=f"S1 = {formatiere_wert(rechnung['S1'], 'N')}"))
    else:
        schritte.append(_schritt(
            titel="Seilkraft S2",
            text="S1 ist gegeben. S2 ist die kleinere Kraft, S1 wird durch "
                 "den Faktor geteilt.",
            formel="S2 = S1 / e^(μ · α)",
            einsetzen=f"S2 = {_wert_text(kraft, 'N')} / "
                      f"{formatiere_zahl(faktor, 4)}",
            ergebnis=f"S2 = {formatiere_wert(rechnung['S2'], 'N')}"))
    return schritte


def ermittle_rechenweg_bd1(daten):
    # Gleiche Berechnung wie ermittle_ergebnis_bd1, aber als Liste von
    # Schritten. Bei fehlerhaften Eingaben ist die Liste leer.
    rechnung, fehler = _rechne(daten)
    if fehler is not None:
        return []
    if rechnung["aufgabe"] == "schiefe_ebene":
        return _rechenweg_schiefe_ebene(rechnung)
    return _rechenweg_seilreibung(rechnung)
