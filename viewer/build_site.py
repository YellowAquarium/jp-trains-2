"""Packs the public site: only what the page loads, as light as possible.

    python viewer/build_site.py

It writes the folder site/ in the main folder of the repo (not part of the repo itself), which Cloudflare Pages publishes:

- the page, straight in the main folder of the site, without the scripts and READMEs beside it; the comments are left out of
  its .js files, and nothing else in them changes
- the blueprint generator, a page of its own in blueprint-generator/, with the number of its version in all its addresses, see
  one_version.py
- the sounds, as they are
- for every train in trains.json, its formation.json and its cars. A set that is not listed there stays off the site
- the cars packed with gzip, under their usual names; the page unpacks them, see unpack() in stage.js. Nothing is lost: each
  one is unpacked again here and compared with the original
- the blueprints of the trains that have some, as they are and only with a good stamp, see check_stamps.py, and the blank one for all others
- the licences

It stops with an error when a file is missing, or when a car has lost a part that the page works with, see check() below, so
that a broken site is never published. `--check` only looks, and builds nothing: run it before every push. It also stops at a
placeholder whose train has a detailed set, see build_list.py. A car that has not changed comes out
the same every time, so visitors only fetch the ones that have. It needs only Python 3.
"""
import concurrent.futures, gzip, json, os, re, shutil, struct, sys
import check_stamps, one_version

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SITE = os.path.join(ROOT, "site")
LEFT_OUT = (".py", ".mjs", ".md", ".pyc") # of the files in viewer/, besides the folder signage/

# Old addresses: the page used to be in viewer/. Browsers keep the part after the # on the way
REDIRECTS = "/viewer / 301\n/viewer/* /:splat 301\n"
# With this page there, a wrong address gives an error instead of the viewer
NOT_FOUND = """<!doctype html>
<html lang="en-GB">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Not found</title>
<body style="margin:40px;background:#0b0d0f;color:#fff;font-family:sans-serif">
<p>There is nothing at this address.</p>
<p><a style="color:#ff9900" href="/">Open the model viewer</a></p>
</html>
"""

def read(path):
    with open(path, "rb") as f: return f.read()

def write(name, data):
    path = os.path.join(SITE, *name.split("/")); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f: f.write(data)
    return len(data)

def bare(code):
    """A script without the comments that have lines of their own. Notices of copyright (@license) stay."""
    code = code.replace("\r\n", "\n")
    code = re.sub(r"^[ \t]*/\*(?:(?!\*/).)*\*/[ \t]*\n", lambda m: m[0] if "@license" in m[0] else "", code, flags=re.M | re.S)
    return re.sub(r"^[ \t]*//.*\n", "", code, flags=re.M)

def drawing():
    """The files of the blueprint generator and the scripts of the viewer that it borrows, without comments, by their names in its folder."""
    top = os.path.join(HERE, "blueprint-generator"); files = {n: os.path.join(HERE, n) for n in one_version.BORROWED.values()}
    for folder, _, names in os.walk(top):
        files |= {os.path.relpath(os.path.join(folder, n), top).replace(os.sep, "/"): os.path.join(folder, n) for n in names if not n.endswith(LEFT_OUT)}
    return {n: bare(read(p).decode("utf-8")).encode("utf-8") if n.endswith(".js") else read(p) for n, p in files.items()}

def moved_out(page):
    """The page without the script that sends visitors on from the old address."""
    page, n = re.subn(r"<script>\n// The viewer has moved.*?</script>\n", "", page.replace("\r\n", "\n"), flags=re.S)
    if n != 1: raise ValueError("the script for the old address was not found in index.html")
    return page

def pack(path):
    """One car, packed. Returns its name, its size and its size when packed."""
    data = read(os.path.join(ROOT, *path.split("/")))
    if data[:4] != b"glTF": raise ValueError(f"{path} is not a .glb file")
    packed = gzip.compress(data, 9, mtime=0) # without the time, or every build would give every car a new version
    if gzip.decompress(packed) != data: raise ValueError(f"{path} did not pack properly")
    return path, len(data), write(path, packed)

def cars_of(train):
    """The files of a train that the page can ask for."""
    with open(os.path.join(ROOT, train["path"], "formation.json"), encoding="utf-8") as f: cars = [c["file"] for c in json.load(f)]
    with open(os.path.join(HERE, "formations.json"), encoding="utf-8") as f: real = [c for q in json.load(f).get(train["id"], []) for c in q["cars"]]
    return [f"{train['path']}/{c}.glb" for c in dict.fromkeys(cars + real + train.get("spare", []))]

def check(trains):
    """What is easily lost when a car is built anew, as other scripts add it at the end: the couplers of trains that couple up, and the names of the materials that take the colours of a livery."""
    with open(os.path.join(HERE, "couples.json"), encoding="utf-8") as f: pairs = json.load(f)
    with open(os.path.join(HERE, "liveries.json"), encoding="utf-8") as f: liveries = json.load(f)["trains"]
    with open(os.path.join(HERE, "formations.json"), encoding="utf-8") as f: sets = json.load(f)
    paths = {t["id"]: t["path"] for t in trains}; lost = []
    def parts(path):
        with open(os.path.join(ROOT, *path.split("/")), "rb") as f: j = json.loads(f.read(struct.unpack("<5I", f.read(20))[3]))
        return {n.get("name") for n in j["nodes"]}, {m["name"] for m in j["materials"]}
    names_of = lambda q: [c if isinstance(c, str) else c["file"] for c in q]
    first = lambda q: re.match(r"car_?0*1(?!\d)", q[0]) # whether car 1 leads
    for id in sorted({p[k] for p in pairs for k in ("front", "rear")}):
        with open(os.path.join(ROOT, paths[id], "formation.json"), encoding="utf-8") as f: cars = [c["file"] for c in json.load(f)]
        trains_of = [cars] + [q["cars"] for q in sets.get(id, []) + [p.get("second", {}) for p in pairs if id in (p["front"], p["rear"])] if q.get("cars")]
        # A train of two sets has two more ends in the middle. Where only some of its liveries run so, formations.json has the cars
        trains_of += [cs[:p["split"]] if a else cs[p["split"]:] for p in pairs if p.get("split") and p["front"] == id
                      for cs in [q[::-1] if first(q[::-1]) else q for q in map(names_of, [q["cars"] for q in sets[id] if set(q["liveries"]) & set(p["liveries"])] if p.get("liveries") else trains_of)] for a in (0, 1)]
        ends = {c if isinstance(c, str) else c["file"] for q in trains_of for c in (q[0], q[-1])}
        lost += [f"{paths[id]}/{c}.glb has no coupler: run generators/detailed/texkit/coupler.py on it" for c in sorted(ends) if "coupler" not in parts(f"{paths[id]}/{c}.glb")[0]]
    for t in trains:
        names = {f"livery_{k}" for l in liveries.get(t["id"], []) for k in l.get("colours") or {}}
        if names: lost += [f"{c} has none of the materials {', '.join(sorted(names))}: it is not the version for the liveries" for c in cars_of(t) if not names & parts(c)[1]]
    if lost: raise ValueError("\n  ".join(["a car has lost something:", *lost]))

def main():
    with open(os.path.join(HERE, "trains.json"), encoding="utf-8") as f: trains = json.load(f)
    check(trains); generator = one_version.joined(drawing())
    if "--check" in sys.argv: import build_list; build_list.once(); print("The cars have their couplers and the materials for their liveries, no train is listed twice, and the blueprints are in order"); return
    check_stamps.all_stamped()
    if os.path.isdir(SITE): shutil.rmtree(SITE)
    page = 0
    for folder, _, names in os.walk(HERE):
        if "__pycache__" in folder or os.path.relpath(folder, HERE).split(os.sep)[0] == "signage": continue
        for n in sorted(names):
            if n.endswith(LEFT_OUT): continue
            data = read(os.path.join(folder, n))
            if n.endswith(".js"): data = bare(data.decode("utf-8")).encode("utf-8")
            if n == "index.html" and folder == HERE: data = moved_out(data.decode("utf-8")).encode("utf-8")
            name = os.path.relpath(os.path.join(folder, n), HERE).replace(os.sep, "/")
            if not name.startswith("blueprint-generator/"): page += write(name, data)
    for n, data in generator.items(): page += write(f"blueprint-generator/{n}", data)
    for n in ("LICENSE", "ASSETS-LICENSE.md"): page += write(n, read(os.path.join(ROOT, n)))
    page += write("_redirects", REDIRECTS.encode()) + write("404.html", NOT_FOUND.encode())

    page += write("blueprints/placeholder.svg", read(os.path.join(ROOT, "blueprints", "placeholder.svg")))
    cars = []
    for t in trains:
        cars += cars_of(t)
        page += write(f"{t['path']}/formation.json", read(os.path.join(ROOT, t["path"], "formation.json")))
        for n in [f"{c}.svg" for c in t.get("blueprints", []) + t.get("noses", [])] + ([f"{t['id']}.pdf"] if t.get("blueprints") else []):
            page += write(f"blueprints/{t['id']}/{n}", read(os.path.join(ROOT, "blueprints", t["id"], n)))
    with concurrent.futures.ThreadPoolExecutor() as many: done = list(many.map(pack, cars))
    before, after = (sum(d[i] for d in done) for i in (1, 2))
    files = sum(len(names) for _, _, names in os.walk(SITE))
    print(f"site/: {len(trains)} trains, {len(done)} cars, {files} files, {(page + after) / 1e6:.1f} MB (cars {after / 1e6:.1f} MB, {before / 1e6:.1f} MB unpacked)")

if __name__ == "__main__":
    try: main()
    except (OSError, ValueError, KeyError) as e: sys.exit(f"The site was not built: {e}")
