"""Keeps the blueprint generator in one piece on the public site. build_site.py uses it; there is nothing to run.

A browser may still have an old copy of a script after an update, and an old script on a new page does the wrong things.
So each version of the page has a number, made from everything that the page consists of:

- it is in the address of each file ("page.js?v=1a2b3c4d"), also where one script asks for another, so a new version never
  gets an old file
- each script says which version it belongs to. When they are not all of the same one, the page asks the visitor to refresh,
  and draws nothing

Only the files in site/ get the number. The ones in the repo stay as they are, and the page also runs from there.
"""
import hashlib, json, re

BORROWED = {"../blueprint.js": "blueprint.js", "./hold.js": "hold.js"} # scripts of the viewer, which get a copy of their own beside the page

# What goes into the two pages. LIST holds the scripts that the page can't do without
GUARD = """<script>
// Whether all scripts of this page are of one version. An old one among them, kept by the browser, would do the wrong things
globalThis.version = VERSION;
globalThis.stale = () => {
  if (document.getElementById('stale')) return;
  const ja = document.documentElement.lang === 'ja', p = document.createElement('p'), row = document.createElement('p'), b = document.createElement('button');
  p.id = 'stale'; p.className = 'message'; p.setAttribute('role', 'alert'); row.className = 'row'; b.type = 'button'; b.className = 'main'; row.append(b);
  p.textContent = ja ? 'このページは更新されましたが、ブラウザに古いファイルが残っています。再読み込みしてください。' : 'This page has been updated, but your browser still has some of its old files. Please refresh.';
  b.textContent = ja ? '再読み込み' : 'Refresh';
  b.addEventListener('click', async () => { b.disabled = true; await Promise.allSettled([location.pathname, ...FILES].map((f) => fetch(f, { cache: 'reload' }))); location.reload(); });
  const main = document.querySelector('main'), rest = document.createElement('div'); rest.hidden = rest.inert = true; rest.append(...main.childNodes); main.append(p, row, rest);
  for (const k of ['drop', 'dragover']) addEventListener(k, (e) => { e.preventDefault(); e.stopImmediatePropagation(); }, true);
};
addEventListener('load', () => { if (LIST.some((n) => globalThis.parts?.[n] !== version)) stale(); });
</script>
"""

def joined(files):
    """Takes the files of the page by name, comments already left out, and gives them back with the number in them. `files` also holds the borrowed ones."""
    number = hashlib.sha256(b"".join(n.encode() + b"\0" + files[n].replace(b"\r\n", b"\n") for n in sorted(files))).hexdigest()[:8]
    at = lambda name: f"{name}?v={number}"; asks = {}; out = dict(files)
    def script(name):
        folder = name.rpartition("/")[0]; asks[name] = []
        def address(m):
            if m[1].startswith("../") and m[1].endswith(".json"): return m[0] # data of the viewer: the browser asks the server each time whether it has changed
            path = "./" + BORROWED[m[1]] if m[1] in BORROWED else m[1]; to = "/".join(filter(None, [folder, path[2:]]))
            # the page itself asks for a worker and for .json files, and these addresses count from the page
            if not path.startswith("./") or to not in files: raise ValueError(f"{name} of the blueprint generator asks for {m[1]}, which is not there")
            if re.search(r"\bfrom\s*$|\bimport\s*$", m.string[:m.start()]): asks[name].append(to)
            return f"'{at(path)}'"
        code = re.sub(r"'(\.\.?/[^'\s]+\.js(?:on)?)'", address, files[name].decode("utf-8"))
        if re.search(r"""from\s*["'`](?!\.[^"'`]*\?v=)|import\s*\(|import\s*["'`](?!\.[^"'`]*\?v=)""", code): raise ValueError(f"{name} of the blueprint generator asks for a script in a way that gets no version")
        return f"(globalThis.parts ??= {{}})[{json.dumps(name)}] = '{number}';\n{code}".encode("utf-8")
    for n in files:
        if n.endswith(".js"): out[n] = script(n)
    for n in files:
        if not n.endswith(".html"): continue
        page = files[n].decode("utf-8").replace("\r\n", "\n"); need = re.findall(r'<script type="module" src="([^"]+)"', page)
        for m in need: need += [a for a in asks[m] if a not in need] # the list grows as it goes
        page = re.sub(r'((?:href|src)=")([\w./-]+\.(?:css|js|svg))"', lambda m: f'{m[1]}{at(m[2])}"', page)
        guard = GUARD.replace("VERSION", f"'{number}'").replace("LIST", json.dumps(sorted(need))).replace("FILES", json.dumps([at(f) for f in sorted(files) if f.endswith((".js", ".json", ".css", ".svg"))]))
        page, done = re.subn(r"(?=<link rel=\"stylesheet\")", lambda m: guard, page, count=1)
        if not done or not need: raise ValueError(f"{n} of the blueprint generator has no place for its version")
        out[n] = page.encode("utf-8")
    return out
