"""Writes trains.json, the list of trains that the viewer shows.

    python viewer/build_list.py
    python viewer/build_list.py --check    only looks for placeholders whose train has a detailed set, and writes nothing

Run it again whenever a set or a placeholder is added, renamed or taken away, or when a README's car table changes. It needs
nothing but Python 3, reads only the files in this repo and changes only viewer/trains.json. A set that is merely updated (new
.glb files or a new formation.json under the same names) needs no new list, because the viewer reads those itself.

Where the names come from:
  detailed sets    the "Detailed sets" table in the main README, and the title and car table of the set's own README
  placeholders     models/trains.csv
A car that no table names is called by its file name.

A train is listed once. The column "Mod entry" of the "Detailed sets" table says which placeholders a set stands for, by their
ids, as the names often differ. The list is not written while one of them is still there, or while a set has no row in the
table; see twice_over() below. `build_site.py --check` looks for the same.
"""
import csv, json, os, re, sys
import check_stamps

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DETAILED = os.path.join(ROOT, "models", "detailed"); PLACEHOLDERS = os.path.join(ROOT, "models", "placeholders")
TYPES = {t.lower(): t for t in ("KuHa", "MoHa", "SaHa", "KuMoHa", "SaRo", "KuRo", "MoRo", "KuMoRo", "SaRoHa", "DeHa")}

def read(path):
    with open(path, encoding="utf-8") as f: return f.read()

def plain(s):
    """Markdown to plain text."""
    return re.sub(r"\s+", " ", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s).replace("`", "").replace("**", "")).strip()

def tables(text):
    """Every table in a README: a list of rows, each a dict by column heading."""
    out, block = [], []
    for line in text.splitlines() + [""]:
        if line.startswith("|"): block.append([c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]); continue
        if len(block) > 2 and all(re.fullmatch(r":?-+:?", c) for c in block[1]): out.append([dict(zip(block[0], r)) for r in block[2:]])
        block = []
    return out

def number(file):
    m = re.match(r"car_?(\d+)", file); return int(m[1]) if m else None

def numbers(cell):
    """The car numbers in a table cell: "3, 7, 12" or "11 to 8"."""
    m = re.fullmatch(r"(\d+)\s*(?:to|-)\s*(\d+)", cell)
    if m: a, b = sorted((int(m[1]), int(m[2]))); return set(range(a, b + 1))
    return {int(n) for n in re.findall(r"\d+", cell)} if re.fullmatch(r"[\d,\s]+|\d+(,\s*\d+)*\s+and\s+\d+", cell) else set()

def from_file(file):
    """car03_moha_e231_1500: MoHa E231-1500."""
    m = re.match(r"(?:car_?p?\d+|spare)_?([a-z]*?)_?([a-z]?\d.*)?$", file)
    if not m or not (m[1] or m[2]): return file
    return " ".join(x for x in (TYPES.get(m[1], m[1].capitalize()), re.sub(r"\be(?=\d)", "E", (m[2] or "").replace("_", "-", 1).replace("_", " "))) if x)

def car_names(folder, files):
    """{file: [number shown, name, note]} for one detailed set."""
    path = os.path.join(folder, "README.md"); rows = [r for t in (tables(read(path)) if os.path.exists(path) else []) if "Car" in t[0] and "Type" in t[0] for r in t]
    named = {}
    for f in files:
        n = number(f)
        row = next((r for r in rows if plain(r.get("File", "")).removesuffix(".glb") == f), None) or next((r for r in rows if n and not plain(r.get("File", "")).startswith("car") and n in numbers(plain(r["Car"]))), None)
        p = re.match(r"car_p(\d+)", f); shown = str(n) if n else f"増{p[1]}" if p else ""
        name, note = from_file(f), ""
        if row:
            kind = plain(row["Type"]); note = plain(row.get("Notes", ""))
            if kind and not re.match(r"as |same", kind):
                name, _, more = kind.partition(", "); note = ", ".join(x for x in f"{more}, {note}".split(", ") if x and x != "turned round")      # which way it points depends on the end you look from
        named[f] = [shown, name, note]
    return named

def folder_key(name):
    """The README's name of a set as its folder is called: "JR West 223-0" is 223-0."""
    return re.sub(r"[^a-z0-9-]+", "-", re.sub(r"^jr (west|east) |\bnew ", "", name.lower())).strip("-")

def drawings(d, files):
    """The cars of a set that have a sheet in blueprints/<set>/, for the viewer's blueprint window. The file with all of them, <set>.pdf, has to be there too.
    <set>_nose.svg, or <set>_nose_car01.svg and so on where the two ends differ, is the nose in contour lines: the window has it after the cars.
    <set>_whole_set.svg may lie beside them: the page does not show it, the .pdf has it."""
    folder = os.path.join(ROOT, "blueprints", d)
    if not os.path.isdir(folder): return {}
    sheets = [f for f in files if os.path.exists(os.path.join(folder, f + ".svg"))]; odd = sorted({n[:-4] for n in os.listdir(folder) if n.endswith(".svg")} - set(sheets) - {d + "_whole_set"}); noses = [n for n in odd if re.fullmatch(re.escape(d) + r"_nose(_car\d+)?", n)]; odd = [n for n in odd if n not in noses]
    if odd: sys.exit(f"blueprints/{d}: no car of the set is called {', '.join(odd)}. A sheet has the name of its .glb file")
    if sheets and not os.path.exists(os.path.join(folder, d + ".pdf")): sys.exit(f"blueprints/{d}: {d}.pdf is missing")
    return dict(blueprints=sheets, **(dict(noses=noses) if noses else {})) if sheets else {}

def track(cls, gauge, row=None):
    """What the train runs on, for the viewer's track."""
    half = float(row["wheelCentreSpacing"]) / 2 if row and row.get("wheelCentreSpacing") else 0.85
    if cls == "straddle": return dict(kind="beam")
    if cls == "suspended": return dict(kind="girder", tyreBottom=round(float(row["height"]) + 0.9, 3))
    if cls in ("agt", "rubber_metro", "maglev"): return dict(kind="slab", half=round(half, 3))
    return dict(kind="rail", gauge=(gauge or 1067) / 1000)

def formation(folder):
    path = os.path.join(folder, "formation.json")
    if not os.path.exists(path): return None
    return json.loads(read(path))

def sets_table():
    return next((t for t in tables(read(os.path.join(ROOT, "README.md"))) if "Set" in t[0] and "Mod entry" in t[0]), [])

def set_name(row):
    """"E217 (Yokosuka and Sobu Rapid lines, 11 + 4 cars)": the name, and the note in brackets."""
    m = re.match(r"([^(]+?)\s*(?:\((.*)\))?$", plain(row["Set"])); return m[1], m[2] or ""

def mod_entry(row):
    """The mod entries a set stands for, and the ones that its row rules out: "none yet, not ABC 1000 Tram (`abc-1000-tram`)"."""
    stands, _, others = row["Mod entry"].partition(", not "); return stands, others

def twice_over():
    """What keeps a train from being listed once, a line for each: none when all is well."""
    ids = lambda cell: re.findall(r"\(`([^`]+)`\)", cell)
    with open(os.path.join(ROOT, "models", "trains.csv"), encoding="utf-8", newline="") as f: mod = {r["id"]: r for r in csv.DictReader(f)}
    left = {d: f"models/placeholders/{city}/{d}" for city in sorted(os.listdir(PLACEHOLDERS)) for d in sorted(os.listdir(os.path.join(PLACEHOLDERS, city)))}
    lists = [n for n in ("liveries.json", "make_routes.py", "routes.json", "routes-close.json") if os.path.exists(os.path.join(HERE, n))]
    texts = {n: read(os.path.join(HERE, n)) for n in lists}
    rows, wrong = {folder_key(set_name(r)[0]): r for r in sets_table()}, []
    for d in sorted(d for d in os.listdir(DETAILED) if os.path.isdir(os.path.join(DETAILED, d))):
        if d not in rows:
            wrong.append(f'{d}: has no row in the "Detailed sets" table of the main README. Add one, with the placeholders that it stands for under "Mod entry", or "none yet"'); continue
        stands, others = mod_entry(rows[d])
        if not ids(stands) and not stands.startswith("none yet"): wrong.append(f'{d}: "Mod entry" in the main README has neither an id, as in JRE E217 Commuter (`tyo-e217-commuter`), nor "none yet"')
        for i in ids(stands):
            if i not in mod: wrong.append(f"{d}: stands for {i}, which is not in models/trains.csv"); continue
            if i in left: wrong.append(f"{d}: its placeholder is still there. Remove the folder {left[i]}")
            if mod[i]["model"] != f"detailed/{d}": wrong.append(f"{d}: in the row of {i} in models/trains.csv, put detailed/{d} under model and leave the three columns after it empty")
            for n in lists:
                if re.search(f"[\"']{re.escape(i)}[\"']", texts[n]): wrong.append(f"{d}: viewer/{n} still names {i}. Put {d} there instead, or take it out where {d} is named already")
        if stands.startswith("none yet"): # it is quickly written: is there a placeholder with the same number?
            number = re.search(r"[A-Z]*\d+[A-Z]*", set_name(rows[d])[0].upper())
            for i in left if number else ():
                if i in mod and i not in ids(others) and re.search(rf"(?<![A-Z0-9]){number[0]}(?![A-Z0-9])", mod[i]["name"].upper()):
                    wrong.append(f'{d}: has "none yet" under "Mod entry", but there is a placeholder {mod[i]["name"]} ({i}). The same train: put {mod[i]["name"]} (`{i}`) there. Another train: write "none yet, not {mod[i]["name"]} (`{i}`)"')
    return wrong

def once():
    """Stops when a train would be listed twice, or when a blueprint is not official, see check_stamps.py."""
    wrong = twice_over()
    if wrong: sys.exit("\n  ".join(["A train with a detailed set has no placeholder beside it. To put right:", *wrong]))
    check_stamps.all_stamped()

REAL = json.loads(read(os.path.join(HERE, "formations.json")))

def main():
    once()
    if "--check" in sys.argv: print("No train has both a detailed set and a placeholder"); return
    trains, notes = [], []
    with open(os.path.join(ROOT, "models", "trains.csv"), encoding="utf-8", newline="") as f: mod = {r["id"]: r for r in csv.DictReader(f)}
    known = {folder_key(set_name(r)[0]): (*set_name(r), r) for r in sets_table()}

    for d in sorted(os.listdir(DETAILED)):
        folder = os.path.join(DETAILED, d); F = formation(folder)
        if F is None: notes.append(f"{d}: no formation.json, left out"); continue
        files = list(dict.fromkeys(c["file"] for c in F)); gone = [f for f in files if not os.path.exists(os.path.join(folder, f + ".glb"))]
        if gone: notes.append(f"{d}: formation.json names files that are not there: {', '.join(gone)}")
        files += [c for c in dict.fromkeys(c for q in REAL.get(d, []) for c in q["cars"]) if c not in files] # cars that only another make-up of the train has
        spare = sorted(f[:-4] for f in os.listdir(folder) if f.endswith(".glb") and f[:-4] not in files)
        name, note, r = known[d]; gauge = int(re.sub(r"\D", "", r.get("Gauge", "")) or 1067); entry = plain(mod_entry(r)[0])
        note = re.sub(r", (textured|(livery|stripes?) in grey)(?=,|$)", "", note) # the viewer paints the livery on, see liveries.json
        trains.append(dict(id=d, kind="detailed", group="Detailed sets", name=name, note=note, search=entry.replace("none yet", ""), path=f"models/detailed/{d}", count=len(F), track=track("rail", gauge), cars=car_names(folder, files + spare), spare=spare, **drawings(d, files)))

    order = lambda t: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", re.sub(r"^(JR West|JNR|Odakyu|Keikyu New) ", r"~\1 ", t["name"]))]
    trains.sort(key=lambda t: [(isinstance(x, str), x) for x in order(t)])

    for city in sorted(os.listdir(PLACEHOLDERS)):
        for d in sorted(os.listdir(os.path.join(PLACEHOLDERS, city))):
            folder = os.path.join(PLACEHOLDERS, city, d); F = formation(folder)
            if F is None: notes.append(f"{city}/{d}: no formation.json, left out"); continue
            r = mod.get(d)
            if r is None: notes.append(f"{city}/{d}: not in trains.csv, called by its folder name")
            gauge = int(r["gauge_mm"]) if r and r["gauge_mm"].isdigit() else None
            trains.append(dict(id=d, kind="placeholder", group=city.replace("-", " ").title(), name=r["name"] if r else d, path=f"models/placeholders/{city}/{d}", count=len(F), track=track(r["cls"] if r else "rail", gauge, r)))

    twice = {t["id"] for t in trains if sum(u["id"] == t["id"] for u in trains) > 1}
    if twice: sys.exit("Two trains share a folder name: " + ", ".join(sorted(twice)))
    with open(os.path.join(HERE, "trains.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":")) for t in trains) + "\n]\n")
    for n in notes: print("note:", n)
    print(sum(t["kind"] == "detailed" for t in trains), "detailed sets and", sum(t["kind"] == "placeholder" for t in trains), "placeholders in trains.json")

if __name__ == "__main__":
    main()
