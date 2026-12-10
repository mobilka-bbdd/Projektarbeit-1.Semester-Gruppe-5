# Prüft Stilregeln des Projekts in den Rechenmodulen:
#  1. Erste Zeile jedes Themenmoduls: "# Rechenkern M05-BD1-2627"
#  2. Jede Funktion enthält mindestens einen Kommentar (oder Docstring)
#  3. Kein eval() oder exec(), kein Flask/HTML/matplotlib in den Rechenmodulen
#  4. Die drei Pflichtfunktionen und EINGABEFELDER sind vorhanden
#  5. Information: Verzweigungen und Schleifen ohne Kommentar in der Nähe
# Aufruf: python Pruefskripte/stil.py <Projektordner>
import ast, io, os, sys, tokenize

if len(sys.argv) < 2:
    sys.exit("Aufruf: python Pruefskripte/stil.py <Projektordner>")
ordner = sys.argv[1]
module = [os.path.join("themen", n) for n in sorted(os.listdir(os.path.join(ordner, "themen")))
          if n.endswith(".py") and n != "__init__.py"] + ["hilfen.py"]
fehler, hinweise = [], []

for pfad in module:
    text = open(os.path.join(ordner, pfad), encoding="utf-8").read()
    baum = ast.parse(text)
    zeilen = text.split("\n")
    kommentare = {t.start[0] for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.COMMENT}

    if pfad.startswith("themen"):
        if zeilen[0].strip() != "# Rechenkern M05-BD1-2627":
            fehler.append(f"{pfad}: erste Zeile ist nicht '# Rechenkern M05-BD1-2627'")
        namen = {n.name for n in baum.body if isinstance(n, ast.FunctionDef)}
        for pflicht in ("pruefe_eingabe_bd1", "ermittle_ergebnis_bd1", "ermittle_rechenweg_bd1"):
            if pflicht not in namen:
                fehler.append(f"{pfad}: Funktion {pflicht} fehlt")
        konstanten = {t.id for n in baum.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
        if "EINGABEFELDER" not in konstanten:
            fehler.append(f"{pfad}: EINGABEFELDER fehlt")

    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.Call) and isinstance(knoten.func, ast.Name) and knoten.func.id in ("eval", "exec"):
            fehler.append(f"{pfad}:{knoten.lineno}: {knoten.func.id}() verwendet")
        if isinstance(knoten, (ast.Import, ast.ImportFrom)):
            namen = [a.name for a in knoten.names] + ([knoten.module] if isinstance(knoten, ast.ImportFrom) and knoten.module else [])
            if any(n.split(".")[0] in ("flask", "matplotlib", "jinja2", "werkzeug") for n in namen if n):
                fehler.append(f"{pfad}:{knoten.lineno}: Oberflächenbibliothek im Rechenmodul")
        if isinstance(knoten, (ast.FunctionDef, ast.ClassDef)):
            bis = knoten.end_lineno
            hat_docstring = ast.get_docstring(knoten) is not None
            hat_kommentar = any(knoten.lineno <= z <= bis for z in kommentare)
            if not (hat_docstring or hat_kommentar):
                fehler.append(f"{pfad}:{knoten.lineno}: {knoten.name} hat keinen Kommentar")
        if isinstance(knoten, (ast.For, ast.While)):
            # Schleife: Kommentar in der Zeile davor, in derselben Zeile oder als erste Zeile im Körper
            erste = knoten.body[0].lineno
            if not ({knoten.lineno - 1, knoten.lineno, erste - 1, erste} & kommentare):
                hinweise.append(f"{pfad}:{knoten.lineno}: Schleife ohne Kommentar in der Nähe")

print("Geprüfte Dateien:", ", ".join(module))
print("Verstöße:", len(fehler))
for f in fehler:
    print(" -", f)
print("Hinweise (Schleifen ohne Kommentar in der Nähe):", len(hinweise))
for h in hinweise:
    print("   ", h)
sys.exit(1 if fehler else 0)
