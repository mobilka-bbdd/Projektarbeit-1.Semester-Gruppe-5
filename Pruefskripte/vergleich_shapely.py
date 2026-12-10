# Vergleich des Schwerpunktmoduls mit der Bibliothek shapely (Geometrie).
# Die Flächen werden hier als Polygone aufgebaut (Kreise als Vieleck mit sehr
# vielen Ecken), die Bibliothek bildet Vereinigung und Differenz und liefert
# Fläche und Schwerpunkt. Aufruf: python Pruefskripte/vergleich_shapely.py <Projektordner> <Anzahl>
import sys, random
if len(sys.argv) < 3:
    sys.exit("Aufruf: python Pruefskripte/vergleich_shapely.py <Projektordner> <Anzahl>")
sys.path.insert(0, sys.argv[1])
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from themen import schwerpunkt

zufall = random.Random(7)
ZELLE = 12.0          # Teilflächen liegen in getrennten Zellen: keine Überlappung

def kreis(x, y, r):
    return Point(x, y).buffer(r, quad_segs=4000)

def fall():
    teile, formen = [], []
    for zelle in range(zufall.randint(1, 5)):
        ox = zelle * ZELLE                # Zellen liegen nebeneinander
        oy = zufall.uniform(-50, 50)
        art = zufall.choice(["rechteck", "dreieck", "kreis"])
        if art == "rechteck":
            b, h = zufall.uniform(3, 10), zufall.uniform(3, 10)
            x, y = ox + zufall.uniform(0, 12 - b - 0.01), oy
            teile.append({"typ": "rechteck", "x": x, "y": y, "breite": b, "hoehe": h, "aussparung": False})
            form = box(x, y, x + b, y + h)
            if zufall.random() < 0.5:
                cx, cy = x + b / 2 + zufall.uniform(-0.1, 0.1) * b, y + h / 2
                r = 0.4 * min(b, h) * zufall.uniform(0.3, 0.9)
                teile.append({"typ": "kreis", "x": cx, "y": cy, "radius": r, "aussparung": True})
                form = form.difference(kreis(cx, cy, r))
            elif zufall.random() < 0.5:
                bb, hh = b * 0.4, h * 0.4
                teile.append({"typ": "rechteck", "x": x + b * 0.3, "y": y + h * 0.3, "breite": bb, "hoehe": hh, "aussparung": True})
                form = form.difference(box(x + b * 0.3, y + h * 0.3, x + b * 0.7, y + h * 0.7))
        elif art == "dreieck":
            punkte = [(ox + zufall.uniform(0, 10), oy + zufall.uniform(0, 10)) for _ in range(3)]
            form = Polygon(punkte)
            if form.area < 5:
                continue
            teile.append({"typ": "dreieck", "aussparung": False,
                          **{k: v for k, v in zip(["x1", "y1", "x2", "y2", "x3", "y3"], [c for p in punkte for c in p])}})
        else:
            r = zufall.uniform(1, 5)
            cx, cy = ox + 6, oy + zufall.uniform(0, 3)
            teile.append({"typ": "kreis", "x": cx, "y": cy, "radius": r, "aussparung": False})
            form = kreis(cx, cy, r)
            if zufall.random() < 0.5:
                teile.append({"typ": "kreis", "x": cx, "y": cy, "radius": r * 0.5, "aussparung": True})
                form = form.difference(kreis(cx, cy, r * 0.5))
        formen.append(form)
    return teile, formen

maxfehler, anzahl, probleme = 0.0, 0, []
for _ in range(int(sys.argv[2])):
    teile, formen = fall()
    if not formen:
        continue
    gesamt = unary_union(formen)
    erg = schwerpunkt.ermittle_ergebnis_bd1({"teilflaechen": teile})
    if not erg["ok"]:
        probleme.append(("Fehler", erg["fehler"], teile))
        continue
    w = {e["name"]: e["wert"] for e in erg["ergebnisse"]}
    soll = {"A": gesamt.area, "x_s": gesamt.centroid.x, "y_s": gesamt.centroid.y}
    for name, s in soll.items():
        d = abs(w[name] - s) / max(abs(s), 1.0)
        maxfehler = max(maxfehler, d)
        if d > 2e-6:
            probleme.append((name, w[name], s, teile))
    anzahl += 1
print("Fälle:", anzahl, "· größte relative Abweichung:", f"{maxfehler:.2e}", "· Probleme:", len(probleme))
for p in probleme[:5]:
    print(" -", str(p)[:300])
