# Unabhängige Prüfung der drei Module mit exakter Arithmetik (Fraction)
# und hoher Genauigkeit (mpmath). Ruft die Module nur über die öffentliche
# Schnittstelle auf.
#
# Aufruf: python Pruefskripte/orakel.py <Projektordner> <Anzahl>
import sys, random
from fractions import Fraction as F
if len(sys.argv) < 3:
    sys.exit("Aufruf: python Pruefskripte/orakel.py <Projektordner> <Anzahl>")
sys.path.insert(0, sys.argv[1])
import mpmath as mp
mp.mp.dps = 50
from themen import auflager, schwerpunkt, reibung

# Schwelle für die Gesamtfläche: muss zu FLAECHE_SCHWELLE in themen/schwerpunkt.py
# passen (wird unten geprüft)
FLAECHE_SCHWELLE = "1e-9"
assert float(FLAECHE_SCHWELLE) == schwerpunkt.FLAECHE_SCHWELLE, \
    "FLAECHE_SCHWELLE im Orakel weicht von schwerpunkt.py ab"

zufall = random.Random(2026)
fehler = []

def melde(bereich, text):
    fehler.append((bereich, text))

def zahl_text(x, komma):
    # Zahl mit höchstens 2 Nachkommastellen als Text (Punkt oder Komma)
    t = f"{x}"
    return t.replace(".", ",") if komma else t

def d2(a, b):
    return F(zufall.randint(a * 100, b * 100), 100)

def als_float_text(f):
    return zahl_text(float(f), zufall.random() < 0.3)

def abweichung(ist, soll):
    soll = mp.mpf(soll.numerator) / soll.denominator if isinstance(soll, F) else mp.mpf(soll)
    return abs(mp.mpf(ist) - soll), abs(mp.mpf(ist) - soll) / max(abs(soll), mp.mpf(1))

# ---------------------------------------------------------------- Auflager
def auflager_pruefung(n):
    maxrel = 0
    for _ in range(n):
        laenge = d2(1, 20)
        xa = d2(0, 0) if zufall.random() < 0.3 else F(zufall.randint(0, int(laenge * 100) // 2), 100)
        xb = laenge if zufall.random() < 0.3 else F(zufall.randint(int(laenge * 100) // 2 + 1, int(laenge * 100)), 100)
        if xb - xa < laenge * F(5, 1000) or xa >= xb:
            continue
        einzel, strecken = [], []
        for _ in range(zufall.randint(0, 3)):
            einzel.append((d2(-30, 30), F(zufall.randint(0, int(laenge * 100)), 100)))
        for _ in range(zufall.randint(0, 3)):
            a = zufall.randint(0, int(laenge * 100) - 1)
            b = zufall.randint(a + 1, int(laenge * 100))
            strecken.append((d2(-20, 20), F(a, 100), F(b, 100)))
        daten = {"laenge": als_float_text(laenge), "lager_a": als_float_text(xa), "lager_b": als_float_text(xb),
                 "einzellasten": [{"kraft": als_float_text(k), "position": als_float_text(p)} for k, p in einzel],
                 "streckenlasten": [{"q": als_float_text(q), "von": als_float_text(v), "bis": als_float_text(b)} for q, v, b in strecken]}
        # Sollwerte exakt
        summe = sum(k for k, _ in einzel) + sum(q * (b - v) for q, v, b in strecken)
        moment = sum(k * (p - xa) for k, p in einzel) + sum(q * (b - v) * ((v + b) / 2 - xa) for q, v, b in strecken)
        B = moment / (xb - xa)
        A = summe - B
        erg = auflager.ermittle_ergebnis_bd1(daten)
        if not erg["ok"]:
            melde("Auflager", f"unerwartet Fehler {erg['fehler']} bei {daten}")
            continue
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        for name, soll in (("A", A), ("B", B)):
            a_abs, a_rel = abweichung(w[name], soll)
            maxrel = max(maxrel, a_rel)
            if a_rel > 1e-12:
                melde("Auflager", f"{name}: ist {w[name]} soll {float(soll)} bei {daten}")
        # Hinweis bei negativer Reaktion
        negativ = (A < 0 or B < 0)
        schw = F(1, 10**9) * max(1, sum(abs(k) for k, _ in einzel) + sum(abs(q * (b - v)) for q, v, b in strecken))
        deutlich = (A < -2 * schw) or (B < -2 * schw)
        if deutlich and not erg["hinweise"]:
            melde("Auflager", f"Hinweis fehlt bei negativer Reaktion {daten}")
        if not negativ and erg["hinweise"]:
            melde("Auflager", f"unnötiger Hinweis {daten}")
        # Rechenweg: letzter Schritt nennt A und B wie die Anzeige
        schritte = auflager.ermittle_rechenweg_bd1(daten)
        anz = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
        text = " ".join(str(s.get("ergebnis", "")) for s in schritte)
        for name in ("A", "B"):
            if anz[name] not in text:
                melde("Auflager", f"Rechenweg zeigt {name}={anz[name]} nicht: {text[-120:]}")
    return maxrel

# Auflager mit schrägen Einzelkräften und Einzelmomenten (Erweiterung)
def auflager_erweiterung_pruefung(n):
    maxrel = 0
    for _ in range(n):
        laenge = d2(1, 20)
        xa = F(zufall.randint(0, int(laenge * 100) // 2), 100)
        xb = F(zufall.randint(int(laenge * 100) // 2 + 1, int(laenge * 100)), 100)
        if xb - xa < laenge * F(5, 1000):
            continue
        einzel, momente = [], []
        for _ in range(zufall.randint(1, 3)):
            einzel.append((d2(-30, 30), F(zufall.randint(0, int(laenge * 100)), 100), F(zufall.randint(0, 1800), 10)))
        for _ in range(zufall.randint(0, 2)):
            momente.append((d2(-40, 40), F(zufall.randint(0, int(laenge * 100)), 100)))
        daten = {"laenge": als_float_text(laenge), "lager_a": als_float_text(xa), "lager_b": als_float_text(xb),
                 "einzellasten": [{"kraft": als_float_text(k), "position": als_float_text(p), "winkel": als_float_text(w)} for k, p, w in einzel],
                 "momente": [{"moment": als_float_text(m), "position": als_float_text(p)} for m, p in momente]}
        # Sollwerte mit hoher Genauigkeit; 0° und 180° sind exakt waagerecht
        def mpf(x):
            return mp.mpf(x.numerator) / x.denominator
        fy = []
        fx = mp.mpf(0)
        for k, p, w in einzel:
            wi = mp.radians(mpf(w))
            sinus = mp.mpf(0) if w in (0, 180) else mp.sin(wi)
            cosinus = mp.mpf(0) if w == 90 else mp.cos(wi)
            fy.append((mpf(k) * sinus, mpf(p)))
            fx += mpf(k) * cosinus
        moment = sum(f * (p - mpf(xa)) for f, p in fy) + sum(mpf(m) for m, _ in momente)
        B = moment / mpf(xb - xa)
        A = sum(f for f, _ in fy) - B
        erg = auflager.ermittle_ergebnis_bd1(daten)
        if not erg["ok"]:
            melde("Auflager+", f"unerwartet Fehler {erg['fehler']} bei {daten}")
            continue
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        soll = {"A": A, "B": B}
        if any(wi != 90 for _, _, wi in einzel):
            soll["A_H"] = -fx
        elif "A_H" in w:
            melde("Auflager+", f"A_H ohne schräge Last {daten}")
        if set(w) != set(soll):
            melde("Auflager+", f"Ergebnisse {sorted(w)} statt {sorted(soll)} bei {daten}")
            continue
        for name, s in soll.items():
            d = abs(mp.mpf(w[name]) - s) / max(abs(s), mp.mpf(1))
            maxrel = max(maxrel, d)
            if d > 1e-12:
                melde("Auflager+", f"{name}: ist {w[name]} soll {mp.nstr(s, 15)} bei {daten}")
        # Rechenweg zeigt die Anzeigewerte
        text = " ".join(str(s.get("ergebnis", "")) for s in auflager.ermittle_rechenweg_bd1(daten))
        for e in erg["ergebnisse"]:
            if e["anzeige"] not in text:
                melde("Auflager+", f"Rechenweg zeigt {e['name']}={e['anzeige']} nicht bei {daten}")
    return maxrel

# Übung: Aufgabe lösen und Antwort prüfen
def uebung_pruefung(n):
    for seed in range(n):
        u = auflager.erstelle_uebung_bd1(seed)
        d = u["daten"]
        if u != auflager.erstelle_uebung_bd1(seed):
            melde("Übung", f"seed {seed} nicht reproduzierbar")
        L = F(d["laenge"]).limit_denominator(100)
        k = F(d["einzellasten"][0]["kraft"]).limit_denominator(100)
        p = F(d["einzellasten"][0]["position"]).limit_denominator(100)
        if not (L == int(L) and 4 <= L <= 10 and k == int(k) and 1 <= k <= 20 and 0 < p < L and (p * 2) == int(p * 2)):
            melde("Übung", f"seed {seed} außerhalb Grenzen {d}")
        B = k * p / L
        A = k - B
        antw = {"A": round(float(A), 2), "B": round(float(B), 2)}
        r = auflager.pruefe_antwort_bd1(seed, antw)
        if not r.get("richtig"):
            melde("Übung", f"seed {seed} richtige Antwort abgelehnt {r}")
        falsch = {"A": round(float(A) + 1, 2), "B": round(float(B), 2)}
        if auflager.pruefe_antwort_bd1(seed, falsch).get("richtig"):
            melde("Übung", f"seed {seed} falsche Antwort akzeptiert")

# --------------------------------------------------------------- Schwerpunkt
def schwerpunkt_pruefung(n):
    maxfehler = 0
    for _ in range(n):
        teile = []
        for _ in range(zufall.randint(1, 5)):
            art = zufall.choice(["rechteck", "dreieck", "kreis"])
            ausp = zufall.random() < 0.25
            if art == "rechteck":
                teile.append(("rechteck", ausp, d2(-10, 10), d2(-10, 10), d2(1, 8), d2(1, 8)))
            elif art == "dreieck":
                teile.append(("dreieck", ausp, *[d2(-10, 10) for _ in range(6)]))
            else:
                teile.append(("kreis", ausp, d2(-10, 10), d2(-10, 10), d2(1, 5)))
        daten_teile = []
        for t in teile:
            art, ausp = t[0], t[1]
            if art == "rechteck":
                daten_teile.append({"typ": art, "aussparung": ausp, "x": als_float_text(t[2]), "y": als_float_text(t[3]), "breite": als_float_text(t[4]), "hoehe": als_float_text(t[5])})
            elif art == "dreieck":
                daten_teile.append({"typ": art, "aussparung": ausp, **{k: als_float_text(v) for k, v in zip(["x1", "y1", "x2", "y2", "x3", "y3"], t[2:])}})
            else:
                daten_teile.append({"typ": art, "aussparung": ausp, "x": als_float_text(t[2]), "y": als_float_text(t[3]), "radius": als_float_text(t[4])})
        # Soll mit mpmath
        sa = mp.mpf(0); sx = mp.mpf(0); sy = mp.mpf(0); betrag = mp.mpf(0)
        entartet = False
        for t in teile:
            art, ausp = t[0], t[1]
            if art == "rechteck":
                _, _, x, y, b, h = t
                A = mp.mpf(b.numerator) / b.denominator * mp.mpf(h.numerator) / h.denominator
                xs = mp.mpf((x + b / 2).numerator) / (x + b / 2).denominator
                ys = mp.mpf((y + h / 2).numerator) / (y + h / 2).denominator
            elif art == "dreieck":
                x1, y1, x2, y2, x3, y3 = t[2:]
                D = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1))
                if D == 0:
                    entartet = True
                    break
                A = mp.mpf(D.numerator) / D.denominator / 2
                xs = mp.mpf(((x1 + x2 + x3) / 3).numerator) / ((x1 + x2 + x3) / 3).denominator
                ys = mp.mpf(((y1 + y2 + y3) / 3).numerator) / ((y1 + y2 + y3) / 3).denominator
            else:
                _, _, x, y, r = t
                A = mp.pi * (mp.mpf(r.numerator) / r.denominator) ** 2
                xs = mp.mpf(x.numerator) / x.denominator
                ys = mp.mpf(y.numerator) / y.denominator
            v = -A if ausp else A
            sa += v; sx += v * xs; sy += v * ys; betrag += A
        if entartet:
            continue
        erg = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": daten_teile})
        if sa <= betrag * mp.mpf(FLAECHE_SCHWELLE):
            if erg["ok"]:
                melde("Schwerpunkt", f"Fläche {sa} sollte abgelehnt werden: {daten_teile}")
            continue
        if not erg["ok"]:
            melde("Schwerpunkt", f"unerwartet Fehler {erg['fehler']} bei {daten_teile}")
            continue
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        soll = {"A": sa, "x_s": sx / sa, "y_s": sy / sa}
        for name, s in soll.items():
            d = abs(mp.mpf(w[name]) - s) / max(abs(s), mp.mpf(1))
            maxfehler = max(maxfehler, d)
            if d > 1e-9:
                melde("Schwerpunkt", f"{name}: ist {w[name]} soll {mp.nstr(s, 12)} bei {daten_teile}")
        schritte = schwerpunkt.ermittle_rechenweg_bd1({"teilflaechen": daten_teile})
        text = " ".join(str(s.get("ergebnis", "")) for s in schritte)
        anz = {e["name"]: e["anzeige"] for e in erg["ergebnisse"]}
        for name in ("A", "x_s", "y_s"):
            if anz[name].split(" ")[0] not in text:
                melde("Schwerpunkt", f"Rechenweg zeigt {name}={anz[name]} nicht")
    return maxfehler

# ------------------------------------------------------------------ Reibung
def reibung_pruefung(n):
    maxfehler = 0
    g = mp.mpf("9.81")
    for _ in range(n):
        m = d2(1, 500); alpha = F(zufall.randint(0, 900), 10); mu0 = d2(0, 3)
        daten = {"aufgabe": "schiefe_ebene", "masse": als_float_text(m), "winkel": als_float_text(alpha), "mu0": als_float_text(mu0)}
        erg = reibung.ermittle_ergebnis_bd1(daten)
        if not erg["ok"]:
            melde("Reibung", f"unerwartet Fehler {erg['fehler']} {daten}"); continue
        mm = mp.mpf(m.numerator) / m.denominator
        a = mp.radians(mp.mpf(alpha.numerator) / alpha.denominator)
        mm0 = mp.mpf(mu0.numerator) / mu0.denominator
        fn = mm * g * (mp.cos(a) if alpha != 90 else 0)
        fh = mm * g * mp.sin(a)
        fmax = mm0 * fn
        soll = {"normalkraft": fn, "hangabtriebskraft": fh, "haftkraft_max": fmax, "grenzwinkel": mp.degrees(mp.atan(mm0))}
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        for name, s in soll.items():
            d = abs(mp.mpf(w[name]) - s) / max(abs(s), mp.mpf(1))
            maxfehler = max(maxfehler, d)
            if d > 1e-12:
                melde("Reibung", f"{name}: ist {w[name]} soll {mp.nstr(s, 15)} {daten}")
        # Status
        status = erg["extra"]["status"]
        nahe = abs(fh - fmax) <= mp.mpf("1e-7") * max(1, fh, fmax)
        if fh <= 1e-9 and fmax <= 1e-9:
            erwartet = "keine_kraft"
        elif nahe:
            erwartet = None   # Grenzfall-Zone, nicht eindeutig
        else:
            erwartet = "haftet" if fh < fmax else "gleitet"
        if erwartet and status != erwartet:
            melde("Reibung", f"Status {status}, erwartet {erwartet} bei {daten}")
        if erg["extra"]["grenzfall"] and status != "haftet":
            melde("Reibung", f"Grenzfall ohne haftet {daten}")
    # Schiefe Ebene mit Kraft F (beide Richtungen), Sollwerte aus den Winkelfunktionen
    for _ in range(n):
        m = d2(1, 500); alpha = F(zufall.randint(0, 900), 10); mu0 = d2(0, 3)
        richtung = zufall.choice(["parallel", "waagerecht"])
        daten = {"aufgabe": "schiefe_ebene_kraft", "masse": als_float_text(m), "winkel": als_float_text(alpha),
                 "mu0": als_float_text(mu0), "kraftrichtung": richtung}
        erg = reibung.ermittle_ergebnis_bd1(daten)
        mm = mp.mpf(m.numerator) / m.denominator
        a = mp.radians(mp.mpf(alpha.numerator) / alpha.denominator)
        mm0 = mp.mpf(mu0.numerator) / mu0.denominator
        gg = mm * g
        cosa = mp.cos(a) if alpha != 90 else mp.mpf(0)
        zmax = gg * (mp.sin(a) + mm0 * cosa)
        zmin = gg * (mp.sin(a) - mm0 * cosa)
        if richtung == "parallel":
            nmax = nmin = mp.mpf(1)
        else:
            nmax = cosa - mm0 * mp.sin(a)
            nmin = cosa + mm0 * mp.sin(a)
        if nmin == 0:
            # 90° und mu0 = 0 mit waagerechter Kraft: muss abgelehnt werden
            if erg["ok"]:
                melde("Reibung", f"Kraft: Fehler erwartet bei {daten}")
            continue
        if not erg["ok"]:
            melde("Reibung", f"Kraft unerwartet Fehler {erg['fehler']} {daten}"); continue
        soll = {"kraft_min": max(mp.mpf(0), zmin / nmin)}
        if nmax > mp.mpf("1e-9"):
            soll["kraft_max"] = zmax / nmax
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        if set(w) != set(soll):
            melde("Reibung", f"Kraft: Ergebnisse {sorted(w)}, erwartet {sorted(soll)} bei {daten}"); continue
        for name, s in soll.items():
            d = abs(mp.mpf(w[name]) - s) / max(abs(s), mp.mpf(1))
            maxfehler = max(maxfehler, d)
            if d > 1e-12:
                melde("Reibung", f"{name}: ist {w[name]} soll {mp.nstr(s, 15)} {daten}")
    # Seilreibung
    for _ in range(n):
        mu = d2(0, 2); phi = F(zufall.randint(0, 7200), 10); kraft = d2(1, 1000)
        bek = zufall.choice(["S1", "S2"])
        daten = {"aufgabe": "seilreibung", "mu": als_float_text(mu), "umschlingung": als_float_text(phi), "kraft": als_float_text(kraft), "bekannt": bek}
        erg = reibung.ermittle_ergebnis_bd1(daten)
        k = mp.mpf(kraft.numerator) / kraft.denominator
        fak = mp.e ** (mp.mpf(mu.numerator) / mu.denominator * mp.radians(mp.mpf(phi.numerator) / phi.denominator))
        s1, s2 = (k, k / fak) if bek == "S1" else (k * fak, k)
        if not erg["ok"]:
            melde("Reibung", f"Seil unerwartet Fehler {erg['fehler']} {daten}"); continue
        w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
        for name, s in (("S1", s1), ("S2", s2)):
            d = abs(mp.mpf(w[name]) - s) / max(abs(s), mp.mpf(1e-300))
            maxfehler = max(maxfehler, d)
            if d > 1e-12:
                melde("Reibung", f"{name}: ist {w[name]} soll {mp.nstr(s, 15)} {daten}")
    return maxfehler

n = int(sys.argv[2])
print("Auflager max. rel. Abweichung:", auflager_pruefung(n))
print("Auflager (schräg, Momente) max. rel. Abweichung:", mp.nstr(auflager_erweiterung_pruefung(n), 3))
uebung_pruefung(3000)
print("Schwerpunkt max. rel. Abweichung:", mp.nstr(schwerpunkt_pruefung(n), 3))
print("Reibung max. rel. Abweichung:", mp.nstr(reibung_pruefung(n), 3))
print("Fehler:", len(fehler))
for b, t in fehler[:15]:
    print(" -", b, t[:300])
