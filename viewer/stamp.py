"""Gives the page's own files a new address whenever they change.

    python viewer/stamp.py

A browser may still have an old copy of a file, so without this a visitor could get a new index.html with an old
style.css. The script puts a short fingerprint of each file behind its address in index.html ("style.css?v=1a2b3c4d").
The lists, formations and cars need no stamp: the page asks the server each time whether they have changed.

Run it after any change to style.css or to a .js file of the viewer, and commit index.html with it.
"""
import hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); PAGE = os.path.join(HERE, "index.html")

def stamped(name):
    with open(os.path.join(HERE, name), "rb") as f: data = f.read().replace(b"\r\n", b"\n") # the same on Windows
    return f"{name}?v={hashlib.sha256(data).hexdigest()[:8]}"

with open(PAGE, encoding="utf-8", newline="") as f: page = f.read()
modules = sorted(os.path.relpath(os.path.join(d, n), HERE).replace(os.sep, "/")
                 for d, _, names in os.walk(HERE) for n in names if n.endswith(".js")
                 and not os.path.relpath(d, HERE).startswith("blueprint-generator")) # a page of its own
modules.remove("app.js")
imports = {"three": f"./{stamped('lib/three/three.module.js')}", **{f"./{n}": f"./{stamped(n)}" for n in modules}}
new = re.sub(r'href="style\.css[^"]*"', f'href="{stamped("style.css")}"', page)
new = re.sub(r'src="app\.js[^"]*"', f'src="{stamped("app.js")}"', new)
new = re.sub(r'(<script type="importmap">).*?(</script>)', lambda m: m[1] + json.dumps({"imports": imports}) + m[2], new)
if new != page:
    with open(PAGE, "w", encoding="utf-8", newline="") as f: f.write(new)
print("index.html", "updated" if new != page else "is up to date")
