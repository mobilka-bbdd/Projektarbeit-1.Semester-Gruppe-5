# Rechenkern M05-BD1-2627
#
# Thema 7: Haftung und Reibung
#
# Drei Teilaufgaben (Datenformat, Abschnitt 7.3):
#   - schiefe_ebene:       Haftet oder gleitet ein Körper? Grenzwinkel der Haftung.
#   - schiefe_ebene_kraft: Zusätzlich greift eine Kraft F an. In welchem Bereich
#                          von F bleibt der Körper in Ruhe? (Entwurf, Erweiterung)
#   - seilreibung:         Seilkräfte nach Euler-Eytelwein, S1 = S2 · e^(μ · α)
# Kräfte in N, Winkel in °, Masse in kg, g = 9,81 m/s².
#
# Aufbau dieser Datei:
#   1. Konstanten
#   2. Berechnungsfunktionen (jede Größe in einer eigenen Funktion)
#   3. Klassen für die Aufgaben (SchiefeEbene, SchiefeEbeneKraft, Seil)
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
    QUELLE_AUFGABEN,
    QUELLE_BUCH,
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
        {"wert": "schiefe_ebene_kraft", "text": "Schiefe Ebene mit Kraft F"},
        {"wert": "seilreibung", "text": "Seilreibung"}]},
    {"name": "masse", "label": "Masse", "art": "zahl", "einheit": "kg",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "winkel", "label": "Neigungswinkel", "art": "zahl", "einheit": "°",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "mu0", "label": "Haftreibungskoeffizient", "art": "zahl",
     "gilt_fuer": {"aufgabe": ["schiefe_ebene", "schiefe_ebene_kraft"]}},
    {"name": "kraftrichtung", "label": "Richtung der Kraft F", "art": "auswahl",
     "gilt_fuer": {"aufgabe": "schiefe_ebene_kraft"}, "optionen": [
         {"wert": "parallel", "text": "parallel zur Ebene (nach oben)"},
         {"wert": "waagerecht", "text": "waagerecht (gegen den Hang)"}]},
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

# Erklärungen für den Theorie-Bereich (gleiches Format wie im Auflager-Modul).
# Die Seitenangaben beziehen sich auf QUELLE_BUCH (Kapitel 9, Haftung und
# Reibung) und, wo genannt, auf QUELLE_AUFGABEN. Das Lehrbuch sagt
# "Haftungskoeffizient" und "Haftungskraft"; das Tool nennt μ0 den
# Haftreibungskoeffizienten.
ERKLAERUNGEN = [
    {"begriff": "Haftung und Reibung",
     "text": ("Solange ein Körper in Ruhe bleibt, hält ihn die Haftungskraft "
              "H fest. Sie ist eine Reaktionskraft und folgt aus den "
              "Gleichgewichtsbedingungen. Rutscht der Körper, wirkt "
              "stattdessen die Reibungskraft R entgegen der Bewegung. Beides "
              "entsteht durch die Rauigkeit der Oberflächen. Das Tool "
              "behandelt nur trockene Reibung."),
     "quelle": QUELLE_BUCH + ", S. 247 f. (Abschn. 9.1)"},
    {"begriff": "Haftbedingung und Haftreibungskoeffizient",
     "text": ("Die Haftungskraft kann höchstens H0 = μ0 · N werden. N ist die "
              "Normalkraft, μ0 der Haftreibungskoeffizient. Er hängt von der "
              "Rauigkeit der Flächen ab, nicht von ihrer Größe. Ein Körper "
              "haftet, solange H ≤ μ0 · N gilt."),
     "quelle": QUELLE_BUCH + ", S. 249 (Abschn. 9.2, Gl. 9.3 und 9.4a)"},
    {"begriff": "Typische Werte von μ0",
     "text": ("Die Werte stammen aus Versuchen und sind nur in Grenzen "
              "angegeben. Beispiele: Stahl auf Eis 0,03; Stahl auf Stahl 0,15 "
              "bis 0,5; Holz auf Holz 0,5; Ski auf Schnee 0,1 bis 0,3."),
     "quelle": QUELLE_BUCH + ", S. 249 (Tab. 9.1)"},
    {"begriff": "Haften, Grenzfall und Gleiten",
     "text": ("Es gibt drei Fälle. Bei H < μ0 · N bleibt der Körper in Ruhe. "
              "Bei H = μ0 · N bleibt er gerade noch in Ruhe (Grenzfall der "
              "Haftung). Rutscht er, wirkt die Reibungskraft R = μ · N mit dem "
              "Reibungskoeffizienten μ."),
     "quelle": QUELLE_BUCH + ", S. 251 f. (Abschn. 9.2, Gl. 9.6)"},
    {"begriff": "Schiefe Ebene",
     "text": ("Ein Körper mit dem Gewicht G liegt auf einer Ebene mit dem "
              "Neigungswinkel α. Das Gewicht zerfällt in die Normalkraft "
              "N = G · cos α senkrecht zur Ebene und die Hangabtriebskraft "
              "G · sin α entlang der Ebene. Der Körper haftet, solange "
              "G · sin α ≤ μ0 · G · cos α gilt."),
     "quelle": QUELLE_BUCH + ", S. 252 f. (Beispiel 9.1)"},
    {"begriff": "Haftungswinkel und Grenzwinkel",
     "text": ("Der Haftungswinkel ρ0 ist ein Maß für den "
              "Haftreibungskoeffizienten: tan ρ0 = μ0. Ohne weitere Kraft "
              "bleibt ein Körper auf der schiefen Ebene in Ruhe, solange "
              "α ≤ ρ0 gilt. Der Grenzwinkel der Haftung ist also "
              "α_G = arctan(μ0)."),
     "quelle": QUELLE_BUCH + ", S. 250 (Gl. 9.5) und S. 254 (Beispiel 9.1)"},
    {"begriff": "Zusätzliche Kraft F auf der schiefen Ebene",
     "text": ("Greift zusätzlich eine Kraft F an, bleibt der Körper in Ruhe, "
              "wenn F zwischen zwei Grenzen liegt. Wirkt F parallel zur Ebene "
              "nach oben: G · (sin α − μ0 · cos α) ≤ F ≤ G · (sin α + μ0 · "
              "cos α). Wirkt F waagerecht gegen den Hang: "
              "tan(α − ρ0) ≤ F / G ≤ tan(α + ρ0). Ist die untere Grenze "
              "negativ, haftet der Körper schon ohne Kraft. Beim waagerechten "
              "Fall gibt es im Tool keine obere Grenze, wenn "
              "cos α − μ0 · sin α nicht positiv ist."),
     "quelle": (QUELLE_BUCH + ", S. 252-254 (Beispiel 9.1, parallele Kraft); "
                + QUELLE_AUFGABEN + ", S. 208 (Aufgabe 8.1, waagerechte "
                "Kraft)")},
    {"begriff": "Seilreibung nach Euler-Eytelwein",
     "text": ("Wird ein Seil um einen rauen Pfosten oder eine Rolle gelegt, "
              "stehen die beiden Seilkräfte im festen Verhältnis: "
              "S1 = S2 · e^(μ · α). S1 ist die größere Kraft, α der "
              "Umschlingungswinkel im Bogenmaß (180° entspricht π). Für ein "
              "haftendes Seil gilt der Haftreibungskoeffizient μ0, für ein "
              "rutschendes Seil der Reibungskoeffizient μ."),
     "quelle": QUELLE_BUCH + ", S. 259-261 (Abschn. 9.3, Gl. 9.8, 9.9 "
               "und 9.11)"},
]

# Mini-Test für den Theorie-Bereich (Aufbau wie im Schwerpunkt-Modul): drei
# Fragen mit je drei Antworten, genau eine ist richtig. "richtig" ist die
# Nummer der richtigen Antwort in "optionen" (ab 0), "begruendungen" erklärt
# zu jeder Antwort, warum sie stimmt oder nicht, "begriff" nennt die
# Erklärung in ERKLAERUNGEN mit der Quelle.
MINI_TEST = [
    {"frage": ("Wann haftet ein Körper auf einer rauen Unterlage? H ist die "
               "Haftungskraft, N die Normalkraft, μ0 der "
               "Haftreibungskoeffizient."),
     "optionen": ["Solange H ≤ μ0 · N gilt.",
                  "Solange H ≥ μ0 · N gilt.",
                  "Solange H = N gilt."],
     "richtig": 0,
     "begruendungen": [
         ("Richtig. Die Haftungskraft kann höchstens H0 = μ0 · N werden. "
          "Bis zu diesem Wert bleibt der Körper in Ruhe."),
         ("Falsch. Das Zeichen steht verkehrt herum. Wäre H größer als "
          "μ0 · N, könnte die Unterlage die Kraft nicht mehr aufnehmen und "
          "der Körper würde gleiten."),
         ("Falsch. Die Haftungskraft liegt entlang der Fläche, die "
          "Normalkraft senkrecht dazu. Der Haftreibungskoeffizient "
          "verknüpft sie, sie sind nicht gleich.")],
     "begriff": "Haftbedingung und Haftreibungskoeffizient"},
    {"frage": ("Ein Körper liegt auf einer schiefen Ebene, es wirkt keine "
               "weitere Kraft. Der Haftreibungskoeffizient ist μ0 = 0,5. Bis "
               "zu welchem Neigungswinkel bleibt er in Ruhe?"),
     "optionen": ["Bis 30,0°", "Bis 26,6°", "Bis 63,4°"],
     "richtig": 1,
     "begruendungen": [
         ("Falsch. 30° ist arcsin(0,5). Der Grenzwinkel folgt aber aus "
          "tan α_G = μ0, nicht aus dem Sinus."),
         ("Richtig. Der Grenzwinkel ist α_G = arctan(μ0) = arctan(0,5) "
          "≈ 26,6°. Bei größeren Winkeln gleitet der Körper."),
         ("Falsch. 63,4° ist arctan(1 / μ0) = arctan(2), also der "
          "Kehrwert. Der Grenzwinkel ist arctan(μ0).")],
     "begriff": "Haftungswinkel und Grenzwinkel"},
    {"frage": ("Ein Seil ist einmal halb um einen Pfosten geschlungen "
               "(Umschlingung 180°). Welchen Wert setzt man in "
               "S1 = S2 · e^(μ · α) für α ein?"),
     "optionen": ["α = 180", "α = π (≈ 3,14)", "α = 2π (≈ 6,28)"],
     "richtig": 1,
     "begruendungen": [
         ("Falsch. Im Exponenten steht der Winkel im Bogenmaß, nicht in "
          "Grad. Mit 180 würde e^(μ · 180) viel zu groß."),
         ("Richtig. α wird im Bogenmaß eingesetzt, und 180° entspricht π."),
         ("Falsch. 2π sind 360°, also ein ganzer Umlauf. Das Seil liegt hier "
          "nur über einen halben Umlauf (180°) am Pfosten.")],
     "begriff": "Seilreibung nach Euler-Eytelwein"},
]

# Erdbeschleunigung in m/s²
G_ERDE = 9.81

# Zahlenfelder je Aufgabe: (Feldname, Bezeichnung für die Fehlermeldung)
ZAHLENFELDER = {
    "schiefe_ebene": [("masse", "Masse"), ("winkel", "Neigungswinkel"),
                      ("mu0", "Haftreibungskoeffizient")],
    "schiefe_ebene_kraft": [("masse", "Masse"), ("winkel", "Neigungswinkel"),
                            ("mu0", "Haftreibungskoeffizient")],
    "seilreibung": [("mu", "Haftreibungskoeffizient"),
                    ("umschlingung", "Umschlingungswinkel"),
                    ("kraft", "Bekannte Kraft")],
}

# Anzeigenamen der Aufgaben im Dativ (für Meldungen "passt nicht zu ...")
AUFGABEN_NAMEN = {"schiefe_ebene": "der schiefen Ebene",
                  "schiefe_ebene_kraft": "der schiefen Ebene mit Kraft",
                  "seilreibung": "der Seilreibung"}

# Erlaubte Richtungen der Kraft F (Aufgabe schiefe_ebene_kraft):
#   parallel:   F wirkt parallel zur Ebene nach oben (Gross et al., Beispiel 9.1)
#   waagerecht: F wirkt waagerecht gegen den Hang (Aufgabe 8.1 der Aufgabensammlung)
KRAFTRICHTUNGEN = ("parallel", "waagerecht")

# Ist der Nenner der oberen Grenze (waagerechte Kraft) nicht größer als dieser
# Wert, gibt es keine obere Grenze für F: Der Körper haftet dann bei jeder
# großen Kraft, weil F selbst die Normalkraft stark erhöht.
NENNER_GRENZE = 1e-9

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


def berechne_cosinus(winkel):
    # cos(α) mit Winkel in Grad. Bei genau 90° ist er 0 (sonst Rechenrest).
    if winkel == 90:
        return 0.0
    return math.cos(math.radians(winkel))


def berechne_kraft_zaehler(hangabtriebskraft, haftkraft_ohne_f, vorzeichen):
    # Zähler der Grenzkräfte: G · (sin α ± μ0 · cos α) = F_H ± μ0 · G · cos α
    #   vorzeichen = +1: obere Grenze (Körper rutscht fast nach oben)
    #   vorzeichen = -1: untere Grenze (Körper rutscht fast nach unten)
    return hangabtriebskraft + vorzeichen * haftkraft_ohne_f


def berechne_kraft_nenner(winkel, mu0, richtung, vorzeichen):
    # Nenner der Grenzkräfte:
    #   parallel:   1 (die Kraft F ändert die Normalkraft nicht)
    #   waagerecht: cos α - vorzeichen · μ0 · sin α
    #               (die Kraft F erhöht die Normalkraft um F · sin α)
    if richtung == "parallel":
        return 1.0
    sinus = math.sin(math.radians(winkel))
    return berechne_cosinus(winkel) - vorzeichen * mu0 * sinus


def ist_kraft_unbegrenzt(nenner_max):
    # Keine obere Grenze, wenn der Nenner der oberen Grenze nicht positiv ist
    return nenner_max <= NENNER_GRENZE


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


class SchiefeEbeneKraft:
    # Körper auf einer schiefen Ebene mit zusätzlicher Kraft F. Gesucht ist der
    # Bereich von F, in dem der Körper in Ruhe bleibt. Die Teilgrößen ohne F
    # liefert eine SchiefeEbene.

    def __init__(self, masse, winkel, mu0, richtung):
        self.ebene = SchiefeEbene(masse, winkel, mu0)
        self.winkel = winkel          # in °
        self.mu0 = mu0                # ohne Einheit
        self.richtung = richtung      # "parallel" oder "waagerecht"

    def haftkraft_ohne_f(self):
        # μ0 · G · cos α in N (Haftkraft ohne den Einfluss von F)
        return self.ebene.haftkraft_max()

    def zaehler_max(self):
        # Zähler der oberen Grenze in N
        return berechne_kraft_zaehler(self.ebene.hangabtriebskraft(),
                                      self.haftkraft_ohne_f(), 1)

    def zaehler_min(self):
        # Zähler der unteren Grenze in N (kann negativ sein)
        return berechne_kraft_zaehler(self.ebene.hangabtriebskraft(),
                                      self.haftkraft_ohne_f(), -1)

    def nenner_max(self):
        # Nenner der oberen Grenze (ohne Einheit)
        return berechne_kraft_nenner(self.winkel, self.mu0, self.richtung, 1)

    def nenner_min(self):
        # Nenner der unteren Grenze (ohne Einheit)
        return berechne_kraft_nenner(self.winkel, self.mu0, self.richtung, -1)

    def kraft_min_roh(self):
        # Untere Grenze ohne Begrenzung auf 0 in N (kann negativ sein)
        return self.zaehler_min() / self.nenner_min()

    def haftet_ohne_kraft(self):
        # Wenn die rohe untere Grenze nicht positiv ist, haftet der Körper
        # schon ohne die Kraft F
        return self.kraft_min_roh() <= 0

    def kraft_min(self):
        # Kleinste Kraft F in N; eine negative Grenze zählt als 0
        return max(0.0, self.kraft_min_roh())

    def ist_begrenzt(self):
        # True, wenn es eine obere Grenze für F gibt
        return not ist_kraft_unbegrenzt(self.nenner_max())

    def kraft_max(self):
        # Größte Kraft F in N, oder None ohne obere Grenze
        if not self.ist_begrenzt():
            return None
        return self.zaehler_max() / self.nenner_max()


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
                       "Schiefe Ebene, Schiefe Ebene mit Kraft F und "
                       "Seilreibung.")])

    fehlerliste = []

    # Unbekannte Schlüssel ablehnen (auch Felder der anderen Aufgabe)
    erlaubt = ["aufgabe"]
    # Erlaubte Feldnamen dieser Aufgabe sammeln
    for feldname, bezeichnung in ZAHLENFELDER[aufgabe]:
        erlaubt.append(feldname)
    if aufgabe == "seilreibung":
        erlaubt.append("bekannt")
    if aufgabe == "schiefe_ebene_kraft":
        erlaubt.append("kraftrichtung")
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

    # Richtung der Kraft F
    if aufgabe == "schiefe_ebene_kraft":
        richtung = daten.get("kraftrichtung")
        if richtung is None:
            fehlerliste.append(fehler_eintrag(
                "kraftrichtung", "Es fehlt die Angabe der Richtung der Kraft F."))
        elif not isinstance(richtung, str) or richtung not in KRAFTRICHTUNGEN:
            fehlerliste.append(fehler_eintrag(
                "kraftrichtung", "Die Richtung der Kraft F muss „parallel“ "
                                 "oder „waagerecht“ sein."))
        else:
            werte["kraftrichtung"] = richtung

    # Wertebereiche (nur für Zahlen, die gelesen werden konnten)
    if aufgabe in ("schiefe_ebene", "schiefe_ebene_kraft"):
        _pruefe_bereiche_schiefe_ebene(werte, fehlerliste)
    else:
        _pruefe_bereiche_seilreibung(werte, fehlerliste)

    # Sonderfall: Eine senkrechte Wand ohne Reibung kann der Körper bei
    # waagerechter Kraft nicht halten (F wirkt dann nur senkrecht zur Wand).
    if (werte.get("kraftrichtung") == "waagerecht" and werte.get("winkel") == 90
            and werte.get("mu0") == 0):
        fehlerliste.append(fehler_eintrag(
            "mu0", "Bei 90° und μ0 = 0 kann keine waagerechte Kraft den "
                   "Körper halten."))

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

    if daten["aufgabe"] == "schiefe_ebene_kraft":
        k = SchiefeEbeneKraft(daten["masse"], daten["winkel"], daten["mu0"],
                              daten["kraftrichtung"])
        return {
            "daten": daten,
            "aufgabe": "schiefe_ebene_kraft",
            "objekt": k,
            "gewichtskraft": k.ebene.gewichtskraft(),
            "normalkraft": k.ebene.normalkraft(),
            "hangabtriebskraft": k.ebene.hangabtriebskraft(),
            "haftkraft_ohne_f": k.haftkraft_ohne_f(),
            "zaehler_max": k.zaehler_max(),
            "zaehler_min": k.zaehler_min(),
            "nenner_max": k.nenner_max(),
            "nenner_min": k.nenner_min(),
            "kraft_min_roh": k.kraft_min_roh(),
            "kraft_min": k.kraft_min(),
            "kraft_max": k.kraft_max(),
            "begrenzt": k.ist_begrenzt(),
            "haftet_ohne_kraft": k.haftet_ohne_kraft(),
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
    elif rechnung["aufgabe"] == "schiefe_ebene_kraft":
        zu_pruefen = [rechnung["gewichtskraft"], rechnung["zaehler_max"],
                      rechnung["zaehler_min"], rechnung["nenner_max"],
                      rechnung["nenner_min"], rechnung["kraft_min_roh"],
                      rechnung["kraft_min"]]
        # Die obere Grenze gibt es nur, wenn sie begrenzt ist
        if rechnung["begrenzt"]:
            zu_pruefen.append(rechnung["kraft_max"])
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


def _fazit_text_kraft(rechnung):
    # Hauptaussage der schiefen Ebene mit Kraft F
    kleinste = formatiere_wert(rechnung["kraft_min"], "N")
    if rechnung["begrenzt"]:
        groesste = formatiere_wert(rechnung["kraft_max"], "N")
        if rechnung["haftet_ohne_kraft"]:
            return (f"Der Körper haftet auch ohne Kraft, solange F höchstens "
                    f"{groesste} beträgt.")
        return (f"Der Körper haftet, wenn F zwischen {kleinste} und "
                f"{groesste} liegt.")
    if rechnung["haftet_ohne_kraft"]:
        return "Der Körper haftet bei jeder Kraft F ≥ 0 N."
    return (f"Der Körper haftet, wenn F mindestens {kleinste} beträgt. "
            f"Nach oben ist F nicht begrenzt.")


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

    if rechnung["aufgabe"] == "schiefe_ebene_kraft":
        ergebnisse = [ergebnis_eintrag(
            "kraft_min", "Kleinste Kraft F_min", rechnung["kraft_min"], "N")]
        # Die größte Kraft gibt es nur mit oberer Grenze
        if rechnung["begrenzt"]:
            ergebnisse.append(ergebnis_eintrag(
                "kraft_max", "Größte Kraft F_max", rechnung["kraft_max"], "N"))
        return {
            "ok": True,
            "daten": rechnung["daten"],
            "fazit": _fazit_text_kraft(rechnung),
            "ergebnisse": ergebnisse,
            "extra": {"kraftrichtung": rechnung["daten"]["kraftrichtung"],
                      "begrenzt": rechnung["begrenzt"],
                      "haftet_ohne_kraft": rechnung["haftet_ohne_kraft"]},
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


def _rechenweg_kraft_parallel(rechnung):
    # Schritte für die Kraft F parallel zur Ebene (nach oben)
    daten = rechnung["daten"]
    winkel = daten["winkel"]
    mu0 = daten["mu0"]
    gewicht = rechnung["gewichtskraft"]
    f_n = rechnung["normalkraft"]
    f_h = rechnung["hangabtriebskraft"]
    f_haft = rechnung["haftkraft_ohne_f"]

    schritte = []

    schritte.append(_schritt(
        titel="Gewichtskraft",
        text="Das Gewicht wirkt senkrecht nach unten (g = 9,81 m/s²).",
        formel="G = m · g",
        einsetzen=f"G = {_wert_text(daten['masse'], 'kg')} · 9,81 m/s²",
        ergebnis=f"G = {formatiere_wert(gewicht, 'N')}"))

    schritte.append(_schritt(
        titel="Normalkraft",
        text="Die Kraft F wirkt parallel zur Ebene und ändert die "
             "Normalkraft nicht.",
        formel="F_N = G · cos(α)",
        einsetzen=f"F_N = {formatiere_wert(gewicht, 'N')} · "
                  f"cos({_wert_text(winkel, '°')})",
        ergebnis=f"F_N = {formatiere_wert(f_n, 'N')}"))

    schritte.append(_schritt(
        titel="Hangabtriebskraft",
        formel="F_H = G · sin(α)",
        einsetzen=f"F_H = {formatiere_wert(gewicht, 'N')} · "
                  f"sin({_wert_text(winkel, '°')})",
        ergebnis=f"F_H = {formatiere_wert(f_h, 'N')}"))

    schritte.append(_schritt(
        titel="Größtmögliche Haftkraft",
        formel="F_H,max = μ0 · F_N",
        einsetzen=f"F_H,max = {formatiere_kurz(mu0)} · "
                  f"{formatiere_wert(f_n, 'N')}",
        ergebnis=f"F_H,max = {formatiere_wert(f_haft, 'N')}"))

    schritte.append(_schritt(
        titel="Größte Kraft F_max",
        text="Bei F_max ist der Körper kurz davor, nach oben zu rutschen. "
             "Die Haftkraft wirkt dann nach unten.",
        formel="F_max = F_H + F_H,max",
        einsetzen=f"F_max = {formatiere_wert(f_h, 'N')} + "
                  f"{formatiere_wert(f_haft, 'N')}",
        ergebnis=f"F_max = {formatiere_wert(rechnung['kraft_max'], 'N')}"))

    # Untere Grenze: Ist sie negativ, haftet der Körper schon ohne Kraft
    if rechnung["haftet_ohne_kraft"]:
        text_min = ("Der Wert ist nicht positiv: Der Körper haftet schon "
                    "ohne Kraft. Die kleinste Kraft ist daher 0.")
    else:
        text_min = ("Bei F_min ist der Körper kurz davor, nach unten zu "
                    "rutschen. Die Haftkraft wirkt dann nach oben.")
    schritte.append(_schritt(
        titel="Kleinste Kraft F_min",
        text=text_min,
        formel="F_min = F_H - F_H,max",
        einsetzen=f"F_min = {formatiere_wert(f_h, 'N')} - "
                  f"{formatiere_wert(f_haft, 'N')} = "
                  f"{formatiere_wert(rechnung['kraft_min_roh'], 'N')}",
        ergebnis=f"F_min = {formatiere_wert(rechnung['kraft_min'], 'N')}"))

    schritte.append(_bereich_schritt(rechnung))
    return schritte


def _bereich_schritt(rechnung):
    # Letzter Schritt beider Richtungen: Bereich, in dem der Körper haftet
    if rechnung["begrenzt"]:
        formel = "F_min ≤ F ≤ F_max"
        einsetzen = (f"{formatiere_wert(rechnung['kraft_min'], 'N')} ≤ F ≤ "
                     f"{formatiere_wert(rechnung['kraft_max'], 'N')}")
    else:
        formel = "F ≥ F_min"
        einsetzen = f"F ≥ {formatiere_wert(rechnung['kraft_min'], 'N')}"
    return _schritt(
        titel="Bereich der Kraft",
        text="In diesem Bereich bleibt der Körper in Ruhe.",
        formel=formel, einsetzen=einsetzen,
        ergebnis=_fazit_text_kraft(rechnung))


def _rechenweg_kraft_waagerecht(rechnung):
    # Schritte für die waagerechte Kraft F gegen den Hang
    daten = rechnung["daten"]
    winkel = daten["winkel"]
    mu0 = daten["mu0"]
    gewicht = rechnung["gewichtskraft"]
    w = _wert_text(winkel, "°")
    m = formatiere_kurz(mu0)
    g_text = formatiere_wert(gewicht, "N")

    schritte = []

    schritte.append(_schritt(
        titel="Gewichtskraft",
        text="Das Gewicht wirkt senkrecht nach unten (g = 9,81 m/s²).",
        formel="G = m · g",
        einsetzen=f"G = {_wert_text(daten['masse'], 'kg')} · 9,81 m/s²",
        ergebnis=f"G = {g_text}"))

    schritte.append(_schritt(
        titel="Gleichgewicht an den Grenzen",
        text="Die waagerechte Kraft F erhöht die Normalkraft: "
             "F_N = G · cos(α) + F · sin(α). Parallel zur Ebene gilt "
             "F · cos(α) - G · sin(α) = ± μ0 · F_N. Das Pluszeichen gehört "
             "zur oberen Grenze (Körper rutscht nach oben), das Minuszeichen "
             "zur unteren (Körper rutscht nach unten).",
        formel="F · cos(α) - G · sin(α) = ± μ0 · (G · cos(α) + F · sin(α))",
        einsetzen=f"G = {g_text}, α = {w}, μ0 = {m}",
        ergebnis="F · (cos(α) ∓ μ0 · sin(α)) = G · (sin(α) ± μ0 · cos(α))"))

    # Obere Grenze: nur mit positivem Nenner
    nenner_max = rechnung["nenner_max"]
    zeile_nenner = (f"cos({w}) - {m} · sin({w}) = "
                    f"{formatiere_zahl(nenner_max, 4)}")
    if rechnung["begrenzt"]:
        schritte.append(_schritt(
            titel="Größte Kraft F_max",
            text="Bei F_max ist der Körper kurz davor, nach oben zu rutschen.",
            formel="F_max = G · (sin(α) + μ0 · cos(α)) / "
                   "(cos(α) - μ0 · sin(α))",
            einsetzen=f"F_max = {g_text} · (sin({w}) + {m} · cos({w})) / "
                      f"(cos({w}) - {m} · sin({w}))",
            ergebnis=f"F_max = {formatiere_wert(rechnung['kraft_max'], 'N')}"))
    else:
        schritte.append(_schritt(
            titel="Größte Kraft F_max",
            text="Der Nenner der oberen Grenze ist nicht positiv. Dann gibt "
                 "es keine obere Grenze: Eine größere Kraft drückt den "
                 "Körper zugleich stärker an die Ebene, sodass er nicht nach "
                 "oben rutscht.",
            formel="cos(α) - μ0 · sin(α) ≤ 0: keine obere Grenze",
            einsetzen=zeile_nenner,
            ergebnis="F_max: keine obere Grenze"))

    # Untere Grenze
    if rechnung["haftet_ohne_kraft"]:
        text_min = ("Der Wert ist nicht positiv: Der Körper haftet schon "
                    "ohne Kraft. Die kleinste Kraft ist daher 0.")
    else:
        text_min = ("Bei F_min ist der Körper kurz davor, nach unten zu "
                    "rutschen.")
    schritte.append(_schritt(
        titel="Kleinste Kraft F_min",
        text=text_min,
        formel="F_min = G · (sin(α) - μ0 · cos(α)) / (cos(α) + μ0 · sin(α))",
        einsetzen=f"F_min = {g_text} · (sin({w}) - {m} · cos({w})) / "
                  f"(cos({w}) + {m} · sin({w})) = "
                  f"{formatiere_wert(rechnung['kraft_min_roh'], 'N')}",
        ergebnis=f"F_min = {formatiere_wert(rechnung['kraft_min'], 'N')}"))

    schritte.append(_bereich_schritt(rechnung))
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
    if rechnung["aufgabe"] == "schiefe_ebene_kraft":
        # Die Richtung der Kraft bestimmt die Formeln
        if rechnung["daten"]["kraftrichtung"] == "parallel":
            return _rechenweg_kraft_parallel(rechnung)
        return _rechenweg_kraft_waagerecht(rechnung)
    return _rechenweg_seilreibung(rechnung)
