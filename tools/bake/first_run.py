"""First start on Windows: fetches the three packages that bake.py needs into the folder python/packages beside this file, and nothing else.
Fixed versions, each checked against its known fingerprint. "Bake the trains.bat" starts this by itself."""
import hashlib, io, os, shutil, sys, time, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); TO = os.path.join(HERE, "python", "packages"); SITE = "https://files.pythonhosted.org/packages/"
WANT = [("numpy", 12.6, "36/fa/8c9210162ca1b88529ab76b41ba02d433fd54fecaf6feb70ef9f124683f1/numpy-2.2.6-cp312-cp312-win_amd64.whl", "c1f9540be57940698ed329904db803cf7a402f3fc200bfe599334c9bd84a40b2"),
        ("pillow", 7.0, "8c/ce/e7dfc873bdd9828f3b6e5c2bbb74e47a98ec23cc5c74fc4e54462f0d9204/pillow-11.3.0-cp312-cp312-win_amd64.whl", "a6444696fce635783440b7f7a9fc24b3ad10a9ea3f0ab66c5905be1c19ccf17d"),
        ("scipy", 41.0, "e6/eb/3bf6ea8ab7f1503dca3a10df2e4b9c3f6b3316df07f6c0ded94b281c7101/scipy-1.15.3-cp312-cp312-win_amd64.whl", "52092bc0472cfd17df49ff17e70624345efece4e1a12b23783a1ac59a1b728ed")]

def fetch(url):
    for go in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return r.read()
        except OSError as e: why = e; time.sleep(2 * go + 1)
    raise SystemExit(f"\nThe download didn't work: {why}\nCheck that the internet works, and start again.")

def main():
    if shutil.disk_usage(HERE).free < 5e8: raise SystemExit("\nThere isn't enough room on this disk: half a gigabyte is needed for the first start.")
    shutil.rmtree(TO, ignore_errors=True); os.makedirs(TO, exist_ok=True)
    for name, size, path, mark in WANT:
        print(f"  Fetching {name} ({size:.0f} MB) ...", flush=True); b = fetch(SITE + path)
        if hashlib.sha256(b).hexdigest() != mark: raise SystemExit(f"\n{name} arrived damaged. Start again. If it happens twice, something between this computer and the internet changes downloads, such as a virus scanner or a company network.")
        with zipfile.ZipFile(io.BytesIO(b)) as z: z.extractall(TO, [n for n in z.namelist() if "/tests/data/" not in n and "/test/data/" not in n])
    sys.path.insert(0, TO)
    import numpy, PIL.Image, scipy.ndimage, scipy.sparse.csgraph                      # they start, too
    with open(os.path.join(HERE, "python", "ready.txt"), "w") as f: f.write("Everything is here. Delete the folder \"python\" to fetch it again.\n")
    print("  Done. The next start skips this.\n")
if __name__ == "__main__": main()
