"""Packs the public site: only what the page loads, as light as possible.

    python viewer/build_site.py

It writes the folder site/ in the main folder of the repo (not part of the repo itself), which Cloudflare Pages publishes:

- the page, straight in the main folder of the site, without the scripts and READMEs beside it; the comments are left out of
  its .js files, and nothing else in them changes
- the sounds, as they are
- for every train in trains.json, its formation.json and its cars. A set that is not listed there stays off the site
- the cars packed with gzip, under their usual names; the page unpacks them, see unpack() in stage.js. Nothing is lost: each
  one is unpacked again here and compared with the original
- the licences

It stops with an error when a file is missing, so that a broken site is never published. A car that has not changed comes out
the same every time, so visitors only fetch the ones that have. It needs only Python 3.
"""
import concurrent.futures, gzip, json, os, re, shutil, sys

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
    return [f"{train['path']}/{c}.glb" for c in dict.fromkeys(cars + train.get("spare", []))]

def main():
    if os.path.isdir(SITE): shutil.rmtree(SITE)
    page = 0
    for folder, _, names in os.walk(HERE):
        if "__pycache__" in folder or os.path.relpath(folder, HERE).split(os.sep)[0] == "signage": continue
        for n in sorted(names):
            if n.endswith(LEFT_OUT): continue
            data = read(os.path.join(folder, n))
            if n.endswith(".js"): data = bare(data.decode("utf-8")).encode("utf-8")
            if n == "index.html": data = moved_out(data.decode("utf-8")).encode("utf-8")
            page += write(os.path.relpath(os.path.join(folder, n), HERE).replace(os.sep, "/"), data)
    for n in ("LICENSE", "ASSETS-LICENSE.md"): page += write(n, read(os.path.join(ROOT, n)))
    page += write("_redirects", REDIRECTS.encode()) + write("404.html", NOT_FOUND.encode())

    with open(os.path.join(HERE, "trains.json"), encoding="utf-8") as f: trains = json.load(f)
    cars = []
    for t in trains:
        cars += cars_of(t)
        page += write(f"{t['path']}/formation.json", read(os.path.join(ROOT, t["path"], "formation.json")))
    with concurrent.futures.ThreadPoolExecutor() as many: done = list(many.map(pack, cars))
    before, after = (sum(d[i] for d in done) for i in (1, 2))
    files = sum(len(names) for _, _, names in os.walk(SITE))
    print(f"site/: {len(trains)} trains, {len(done)} cars, {files} files, {(page + after) / 1e6:.1f} MB (cars {after / 1e6:.1f} MB, {before / 1e6:.1f} MB unpacked)")

if __name__ == "__main__":
    try: main()
    except (OSError, ValueError, KeyError) as e: sys.exit(f"The site was not built: {e}")
