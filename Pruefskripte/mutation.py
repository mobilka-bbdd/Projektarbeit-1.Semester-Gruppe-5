# Mutationstest: ändert je eine Stelle im Code und prüft, ob test_themen.py (und
# optional das Orakel) den Fehler bemerkt. Überlebende Mutanten = Prüflücken.
#
# Aufruf: python Pruefskripte/mutation.py <Projektordner> <Modul>
#   z. B.: python Pruefskripte/mutation.py . themen/auflager.py
# Optional: Umgebungsvariable MUTATION_PROZESSE (Anzahl paralleler Prozesse,
# Standard: Anzahl der Prozessorkerne, höchstens 6).
# Ein Mutant, bei dem der Test länger als 30 s braucht, wird als "zeitlimit"
# gezählt und separat ausgewiesen (er zählt nicht automatisch als erkannt).
import sys, os, io, shutil, subprocess, tokenize, tempfile, json
from multiprocessing import Pool
if len(sys.argv) < 3:
    sys.exit("Aufruf: python Pruefskripte/mutation.py <Projektordner> <Modul>")
QUELLE = sys.argv[1]            # Projektordner
ZIEL = sys.argv[2]              # Modul, z. B. themen/auflager.py
ORAKEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orakel.py")

OPS = {"+": "-", "-": "+", "*": "/", "/": "*", "<": "<=", "<=": "<", ">": ">=", ">=": ">",
       "==": "!=", "!=": "=="}
def mutanten(text):
    toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    zeilen = text.split("\n")
    result = []
    for t in toks:
        neu = None
        if t.type == tokenize.OP and t.string in OPS and t.string not in ("-",) or (t.type == tokenize.OP and t.string == "-"):
            neu = OPS.get(t.string)
        elif t.type == tokenize.NAME and t.string in ("and", "or", "True", "False"):
            neu = {"and": "or", "or": "and", "True": "False", "False": "True"}[t.string]
        elif t.type == tokenize.NUMBER:
            try:
                v = float(t.string)
            except ValueError:
                continue
            neu = repr(v + 1) if "." in t.string or "e" in t.string.lower() else str(int(v) + 1)
        if neu is None:
            continue
        (r, c), (r2, c2) = t.start, t.end
        if r != r2:
            continue
        z = zeilen[r - 1]
        mut = z[:c] + neu + z[c2:]
        result.append((r, t.string, neu, mut))
    return result

def arbeit(args):
    idx, r, alt, neu, mut = args
    d = tempfile.mkdtemp(prefix="mut")
    try:
        shutil.copytree(os.path.join(QUELLE, "themen"), os.path.join(d, "themen"), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(os.path.join(QUELLE, "hilfen.py"), d)
        shutil.copy(os.path.join(QUELLE, "test_themen.py"), d)
        p = os.path.join(d, ZIEL)
        zeilen = open(p, encoding="utf-8").read().split("\n")
        zeilen[r - 1] = mut
        open(p, "w", encoding="utf-8").write("\n".join(zeilen))
        try:
            compile("\n".join(zeilen), p, "exec")
        except SyntaxError:
            return (idx, r, alt, neu, "ungueltig")
        try:
            x = subprocess.run([sys.executable, "test_themen.py"], cwd=d, capture_output=True, timeout=30)
            if x.returncode != 0:
                return (idx, r, alt, neu, "getestet")
        except subprocess.TimeoutExpired:
            return (idx, r, alt, neu, "zeitlimit")
        try:
            y = subprocess.run([sys.executable, ORAKEL, d, "1500"], capture_output=True, timeout=60)
            out = y.stdout.decode()
            if y.returncode != 0 or "Fehler: 0" not in out:
                return (idx, r, alt, neu, "nur_orakel")
        except subprocess.TimeoutExpired:
            return (idx, r, alt, neu, "nur_orakel")
        return (idx, r, alt, neu, "ueberlebt")
    finally:
        shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    text = open(os.path.join(QUELLE, ZIEL), encoding="utf-8").read()
    ms = mutanten(text)
    aufgaben = [(i, r, a, n, m) for i, (r, a, n, m) in enumerate(ms)]
    prozesse = int(os.environ.get("MUTATION_PROZESSE", min(6, os.cpu_count() or 1)))
    with Pool(prozesse) as pool:
        res = pool.map(arbeit, aufgaben, chunksize=4)
    zaehl = {}
    for x in res:
        zaehl[x[4]] = zaehl.get(x[4], 0) + 1
    print(ZIEL, zaehl)
    zeilen = text.split("\n")
    for x in res:
        if x[4] in ("ueberlebt", "nur_orakel", "zeitlimit"):
            print(f"  {x[4]:10} Zeile {x[1]}: {x[2]} -> {x[3]} | {zeilen[x[1]-1].strip()[:90]}")
