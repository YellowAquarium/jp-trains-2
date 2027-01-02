"""Checks the stamps on the blueprints in blueprints/. build_list.py and build_site.py --check run it; on its own it lists every sheet.

    python viewer/check_stamps.py

A sheet of the blueprint generator that was made with a key carries a stamp with a fingerprint of the whole file, signed by the site, see
blueprint-generator/stamp.js. Only the public half of the site's key is needed here. It is in blueprint-generator/stamps.json:

  keys     the public keys. While there is none, stamps are not asked for
  refused  {"id of a key": "2027-05-01T00:00:00Z"}: stamps made with that key from then on don't count, because it was stolen

The blank sheet blueprints/placeholder.svg needs no stamp. It needs only Python 3.
"""
import base64, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); FOLDER = os.path.join(os.path.dirname(HERE), "blueprints")
GUIDE = "Draw the train again with the blueprint generator and your key, and put its files in as they are"
with open(os.path.join(HERE, "blueprint-generator", "stamps.json"), encoding="utf-8") as f: KNOWN = json.load(f)

# The curve P-256, and as much arithmetic as checking a signature takes
P = 2**256 - 2**224 + 2**192 + 2**96 - 1; N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551; B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296, 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5, 1)

def twice(a):
    x, y, z = a
    if not y or not z: return 0, 1, 0
    s = 4 * x * y * y % P; m = 3 * (x - z * z) * (x + z * z) % P; u = (m * m - 2 * s) % P
    return u, (m * (s - u) - 8 * y**4) % P, 2 * y * z % P

def plus(a, b):
    if not a[2]: return b
    if not b[2]: return a
    u, v = a[0] * b[2]**2 % P, b[0] * a[2]**2 % P; s, t = a[1] * b[2]**3 % P, b[1] * a[2]**3 % P
    if u == v: return twice(a) if s == t else (0, 1, 0)
    h, r = v - u, t - s; x = (r * r - h**3 - 2 * u * h * h) % P
    return x, (r * (u * h * h - x) - s * h**3) % P, h * a[2] * b[2] % P

def signed(key, data, sign):
    """Whether `sign` is the signature of `data` by the owner of `key`, x.y."""
    x, y = (int.from_bytes(plain(v), "big") for v in key.split(".")); r, s = int.from_bytes(sign[:32], "big"), int.from_bytes(sign[32:], "big")
    if len(sign) != 64 or not (0 < r < N and 0 < s < N) or max(x, y) >= P or (y * y - x**3 + 3 * x - B) % P: return False
    w = pow(s, -1, N); a = int.from_bytes(hashlib.sha256(data).digest(), "big") * w % N; b = r * w % N; q = (x, y, 1); both = plus(G, q); at = (0, 1, 0)
    for i in range(255, -1, -1):
        at = twice(at); k = (a >> i & 1, b >> i & 1)
        if any(k): at = plus(at, both if all(k) else G if k[0] else q)
    return bool(at[2]) and at[0] * pow(at[2], -2, P) % P % N == r

def plain(t): return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))

def look(data, known=None):
    """The state of a file, official, none, changed or refused, and what its stamp says."""
    known = known or KNOWN; pdf = data[:5] == b"%PDF-"; a, z = (b"%JPT2 stamp ", b"\n") if pdf else (b'<metadata id="stamp">', b"</metadata></svg>"); at = data.rfind(a, max(0, len(data) - 4096))
    m = at >= 0 and re.fullmatch(rb"1\.([\w-]+)\.([\w-]+)", data[at + len(a):len(data) - len(z)], re.A)
    if not m or not data.endswith(z): return ("changed" if at >= 0 else "none"), None
    try: says, sign = json.loads(plain(m[1].decode())), plain(m[2].decode())
    except ValueError: return "changed", None
    rest = data[:at] + (b"" if pdf else b"</svg>")
    if says.get("hash") != hashlib.sha256(rest).hexdigest() or not any(signed(k, b"JPT2 blueprint stamp 1." + m[1], sign) for k in known["keys"]): return "changed", None
    late = known.get("refused", {}).get(says["key"]); return ("refused" if late and says["at"] >= late else "official"), says

def wrong(folder=FOLDER, known=None):
    """What is the matter with the sheets in blueprints/, a line for each: none when all is well, or while stamps are not asked for."""
    known = known or KNOWN; out = []
    if not known["keys"]: return out
    for d in sorted(os.listdir(folder)):
        if not os.path.isdir(os.path.join(folder, d)): continue
        for n in sorted(os.listdir(os.path.join(folder, d))):
            if not n.lower().endswith((".svg", ".pdf")): continue
            with open(os.path.join(folder, d, n), "rb") as f: state, says = look(f.read(), known)
            if state == "none": out.append(f"blueprints/{d}/{n} has no stamp, so it is not official")
            elif state == "changed": out.append(f"blueprints/{d}/{n} was changed after it was stamped")
            elif state == "refused": out.append(f"blueprints/{d}/{n} was stamped with a key that no longer counts ({says['by']})")
            elif (says["set"], says["file"]) != (d, n): out.append(f"blueprints/{d}/{n} is really {says['set']}/{says['file']}")
    return out

def all_stamped():
    """Stops when a sheet has no good stamp."""
    w = wrong()
    if w: sys.exit("\n  ".join([f"Only stamped blueprints go on the site. {GUIDE}:", *w]))

if __name__ == "__main__":
    if not KNOWN["keys"]: print("There is no public key in blueprint-generator/stamps.json yet, so stamps are not asked for")
    for d, _, names in sorted(os.walk(FOLDER)):
        for n in sorted(names):
            if d == FOLDER or not n.lower().endswith((".svg", ".pdf")): continue
            with open(os.path.join(d, n), "rb") as f: state, says = look(f.read())
            print(f"{os.path.basename(d)}/{n}: {state}" + (f", stamped by {says['by']} on {says['at'][:10]}, v{says['version']}" if says else ""))
    all_stamped()
